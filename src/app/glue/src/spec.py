import os
from utils.commons import SparkSessioNycCab, Logger
from utils.mapping  import mapping_sot, mapping_spec
from pyspark.sql import functions as F
from utils.commons import Args
import sys
ACCOUNT_ID = os.environ.get("AWS_ACCOUNT_ID")

args = Args(["processing_window_id"]).get_args()
processing_window_id = args["processing_window_id"]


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

class BuildSpec(SparkSessioNycCab):
    def __init__(self, batch_id: str, app_name="build_spec_sot_to_spec"):
        Logger.__init__(self, name=app_name)
        self.spark    = self.init_session(app_name, spark_confs)
        self.batch_id = batch_id

        
        for key in ("db", "yellow", "green"):
            if key not in mapping_sot:
                raise KeyError(f"mapping_sot sem chave obrigatória: {key}")
        if "db" not in mapping_spec or "trips" not in mapping_spec:
            raise KeyError("mapping_spec precisa conter 'db' e 'trips'")
        #
        self.db_sot   = mapping_sot["db"]
        self.tbl_y    = f"glue.{self.db_sot}.{mapping_sot['yellow']}"
        self.tbl_g    = f"glue.{self.db_sot}.{mapping_sot['green']}"
        #
        self.db_spec  = mapping_spec["db"]
        self.tbl_spec = f"glue.{self.db_spec}.{mapping_spec['trips']}"

    def _read_sot_filtered(self, table_fqn: str):
        """
        Lê apenas versões vigentes do LOTE atual (id_lote == batch)
        para evitar duplicidade ao reprocessar.
        """
        df = (
            self.spark.table(table_fqn)
            .filter(F.col("current_version") == F.lit(True))
            .filter(F.col("id_lote") == F.lit(self.batch_id))
        )
        return df

    def run(self):
        try:
            self.log.info(f"SPEC build | batch_id={self.batch_id}")

            # --- YELLOW 
            y = self._read_sot_filtered(self.tbl_y).select(
                F.col("vendor_id").cast("int").alias("vendorid"),
                F.col("passenger_count").cast("int").alias("passenger_count"),
                F.col("total_amount").cast("decimal(12,2)").alias("total_amount"),
                F.col("pickup_ts").cast("timestamp").alias("pickup_ts"),
                F.col("dropoff_ts").cast("timestamp").alias("dropoff_ts"),
                F.lit("yellow").alias("taxi_type")
            )

            # --- GREEN 
            g = self._read_sot_filtered(self.tbl_g).select(
                F.col("vendor_id").cast("int").alias("vendorid"),
                F.col("passenger_count").cast("int").alias("passenger_count"),
                F.col("total_amount").cast("decimal(12,2)").alias("total_amount"),
                F.col("pickup_ts").cast("timestamp").alias("pickup_ts"),
                F.col("dropoff_ts").cast("timestamp").alias("dropoff_ts"),
                F.lit("green").alias("taxi_type")
            )
            # 
            trips = y.unionByName(g, allowMissingColumns=False)
            n = trips.count()
            if n == 0:
                self.log.info(f"Nenhuma linha na SPEC para o lote {self.batch_id} (talvez não houve harmonização?).")
                return
            #
            (trips.writeTo(self.tbl_spec).append())
            self.log.info(f"Wrote {n} rows to {self.tbl_spec} for batch_id={self.batch_id}")

        except Exception as e:
            self.log.error(f"Error building SPEC: {e}")
            raise
        finally:
            self.spark.stop()
            self.log.info("Spark session stopped.")

if __name__ == "__main__":
    job = BuildSpec(processing_window_id)
    job.run()