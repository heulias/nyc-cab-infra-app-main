import os
from utils.commons import SparkSessioNycCab, Logger
from utils.mapping import mapping_sor, mapping_sot
from utils.lib_harmonization import ProcessData
from pyspark.sql import functions as F
from utils.commons import Args
from interface.get_strategy import get_strategy 
import sys
ACCOUNT_ID = os.environ.get("AWS_ACCOUNT_ID")

args = Args(["processing_window_id", "dataset"]).get_args()
processing_window_id = args["processing_window_id"]
dataset = args["dataset"].lower()

spark_confs = {
    "spark.sql.catalog.glue": "org.apache.iceberg.spark.SparkCatalog",
    "spark.sql.extensions": "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
    "spark.sql.catalog.glue.catalog-impl": "org.apache.iceberg.aws.glue.GlueCatalog",
    "spark.sql.catalog.glue.warehouse": f"s3://{ACCOUNT_ID}-iceberg-warehouse/warehouse/",
    "spark.sql.catalog.glue.io-impl": "org.apache.iceberg.aws.s3.S3FileIO",
    "spark.sql.defaultCatalog": "glue",
    "spark.sql.iceberg.handle-timestamp-without-timezone": "true",
    "spark.sql.sources.partitionOverwriteMode": "dynamic",
    "spark.sql.adaptive.enabled": "true",
}

class Harmonization(SparkSessioNycCab):
    INCOMING_SOR_VIEW = "incoming_sor"
    INCOMING_SOT_VIEW = "incoming_sot"
    DIM_ZONES_VIEW    = "dim_zones"

    def __init__(self, dataset: str, processing_window_id: str, app_name="harmonization_app_sor_to_sot"):
        Logger.__init__(self, name=app_name)
        self.spark = self.init_session(app_name, spark_confs)
        self.dataset = dataset.lower()
        self.batch_id = processing_window_id
        self.db_sor = mapping_sor["db"]
        self.db_sot = mapping_sot["db"]
        if self.dataset not in mapping_sor:
            raise KeyError(f"dataset '{self.dataset}' não encontrado em mapping_sor")
        if self.dataset not in mapping_sot:
            raise KeyError(f"dataset '{self.dataset}' não encontrado em mapping_sot")
        if "nyc_zones" not in mapping_sor:
            raise KeyError("mapping_sor precisa conter a chave 'nyc_zones'")
        self.sor_tbl   = f"glue.{self.db_sor}.{mapping_sor[self.dataset]}"
        self.zones_tbl = f"glue.{self.db_sor}.{mapping_sor['nyc_zones']}"
        self.sot_tbl   = f"glue.{self.db_sot}.{mapping_sot[self.dataset]}"
        self.incoming_sor_view = self.INCOMING_SOR_VIEW
        self.incoming_sot_view = self.INCOMING_SOT_VIEW
        self.dim_zones_view    = self.DIM_ZONES_VIEW

    def _read_sor_batch(self):
        try:
            self.log.info(f"Starting to read SOR table '{self.sor_tbl}' for batch_id '{self.batch_id}'.")
            df = self.spark.table(self.sor_tbl).filter(F.col("_ingestion_batch_id") == self.batch_id)
            self.log.info("This is the schema of the incoming batch:")
            df.printSchema()
            count = df.count()
            self.log.info(f"Read {count} rows from SOR table '{self.sor_tbl}' for batch_id '{self.batch_id}'")
            if count == 0:
                raise ValueError(f"Incoming batch is empty running through batch_id: {self.batch_id}. Is that correct?")
            self.log.info("Reading from SOR layer has finished successfully. Returning df.")
            return df
        except Exception as e:
            self.log.error(f"Error reading SOR table '{self.sor_tbl}': {e}")
            raise

    def _read_zones_dim(self):
        try:
            self.log.info(f"Starting to read dimensional table '{self.zones_tbl}'.")
            zones = (
                self.spark.table(self.zones_tbl)
                .select(
                    F.col("locationid").cast("int").alias("locationid"),
                    "borough", "zone", "service_zone"
                )
                .dropDuplicates()
            )
            zones.printSchema()
            zones.createOrReplaceTempView(self.dim_zones_view)
            self.log.info(f"The process of reading and creating view {self.dim_zones_view} has finished successfully.")
        except Exception as e:
            self.log.error(f"Error reading dimensional table '{self.zones_tbl}': {e}")
            raise

    def reading_and_processing_dataset(self):
        try:
            dataframe_sor = self._read_sor_batch()
            self._read_zones_dim()
            transformed_df = ProcessData(dataframe_sor, self.dataset).apply_sot_mapping()
            self.log.info(f"creating view named {self.incoming_sor_view}")
            transformed_df.createOrReplaceTempView(self.incoming_sor_view)
            self.log.info(f"View {self.incoming_sor_view} created successfully.")
        except Exception as e:
            self.log.error(f"Error during reading and processing dataset: {e}")
            raise

    def create_incoming_dataset(self):
        try:
            st = get_strategy(self.dataset)

            # 1) incoming_sot (join com dimensão)
            sql_incoming = st.incoming_sot_sql(
                sor_view=self.incoming_sor_view,
                dim_view=self.dim_zones_view,
                out_view=self.incoming_sot_view,
            )
            self.spark.sql(sql_incoming)
            self.log.info(f"View '{self.incoming_sot_view}' created successfully (dataset={self.dataset}).")

            # 2) enriquecimento (payload hash etc.)
            self.spark.sql(st.enrich_sql(self.incoming_sot_view))

            # 3) identidade estável (hash_idt2)
            self.spark.sql(st.keying_sql())

            # 4) DEDUP canônico do lote
            self.spark.sql("""
                CREATE OR REPLACE TEMP VIEW incoming_sot_canonical AS
                WITH ranked AS (
                SELECT
                    e.*,
                    ROW_NUMBER() OVER (
                    PARTITION BY coalesce(e.hash_idt2, e.hash_idt)
                    ORDER BY
                        (case when e._amt_diff <= 0.01 then 1 else 0 end) DESC,
                        e._completeness DESC,
                        coalesce(e.total_amount, -1) DESC,
                        coalesce(e._source_file,'') DESC,
                        e._row_payload_hash DESC
                    ) as rn
                FROM incoming_sot_enriched_keyed e
                )
                SELECT * FROM ranked WHERE rn = 1
            """)
            self.log.info("Canonical view 'incoming_sot_canonical' created successfully.")

        except Exception as e:
            self.log.error(f"Error creating incoming dataset views: {e}")
            raise

    def write(self):
        try:
            self.log.info(f"Starting write process within '{self.sot_tbl}'. Merging it...")
            self.spark.sql(f"""
                MERGE INTO {self.sot_tbl} t
                USING incoming_sot_canonical s
                ON  t.hash_idt = coalesce(s.hash_idt2, s.hash_idt)
                AND t.current_version = true

                WHEN MATCHED AND coalesce(t._payload_hash,'') <> coalesce(s._row_payload_hash,'') THEN
                UPDATE SET current_version = false,
                            updated_at      = current_timestamp
            """)
            #
            st = get_strategy(self.dataset)
            self.spark.sql(st.insert_sql(self.sot_tbl))

            self.log.info("Upsert SCD2 finished successfully.")
        except Exception as e:
            self.log.error(f"Error during write process to '{self.sot_tbl}': {e}")
            raise

    def execute(self):
        try:
            self.log.info(f"Starting harmonization process | dataset={self.dataset} | batch_id={self.batch_id}")
            self.reading_and_processing_dataset()
            self.create_incoming_dataset()
            self.write()
            self.log.info("The harmonization process has completed successfully.")
        except Exception as e:
            self.log.error(f"Error during harmonization process: {e}")
            raise
        finally:
            self.spark.stop()
            self.log.info("Spark session stopped.")

if __name__ == "__main__":
    job = Harmonization(dataset, processing_window_id)
    job.execute()