import os
from utils.commons import SparkSessioNycCab, Logger, Markers
import pyspark.sql.functions as F
from utils.commons import Args
import sys
from utils.mapping import mapping_sor, default_read_options
ACCOUNT_ID = os.environ.get("AWS_ACCOUNT_ID")

args = Args(["input_s3_path", "processing_window_id", "dataset", "file_format"]).get_args()
input_path = args["input_s3_path"].rstrip("/")
processing_window_id = args["processing_window_id"]
dataset = args["dataset"]
file_format = args["file_format"]

spark_confs = {
    "spark.sql.catalog.glue": "org.apache.iceberg.spark.SparkCatalog",
    "spark.sql.extensions": "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
    "spark.sql.catalog.glue.catalog-impl": "org.apache.iceberg.aws.glue.GlueCatalog",
    "spark.sql.catalog.glue.warehouse": f"s3://{ACCOUNT_ID}-iceberg-warehouse/warehouse/",
    "spark.sql.catalog.glue.io-impl": "org.apache.iceberg.aws.s3.S3FileIO",
    "spark.sql.defaultCatalog": "glue",
    "spark.sql.iceberg.handle-timestamp-without-timezone": "true",
}

class Ingestor(SparkSessioNycCab):
    """Lê arquivos (csv/parquet/...) do transient e escreve no SOR (Iceberg)."""

    def __init__(
        self,
        input_s3_path: str,
        processing_window_id: str,
        dataset: str,
        file_format: str,
        default_schema=False,
        app_name="ingestion_app_transient_to_raw",
    ):
        Logger.__init__(self, name=app_name)
        self.spark = self.init_session(app_name, spark_confs)

        self.s3_path = input_s3_path
        self.batch_id = processing_window_id
        self.dataset = (dataset or "").lower().strip()
        self.file_format = (file_format or "").lower().strip()
        self.default_schema = default_schema
        self.process_ts = Markers.generate_process_ts()

        #
        if self.dataset not in mapping_sor:
            raise ValueError(
                f"Dataset '{self.dataset}' não reconhecido em mapping_sor. "
                f"Opções: {list(mapping_sor.keys())}"
            )

    def _get_table_name(self) -> str:
        table_name = mapping_sor[self.dataset]
        self.log.info(f"Dataset '{self.dataset}' -> SOR table '{table_name}'")
        return table_name

    @staticmethod
    def _hash_cols_for(dataset: str) -> list[str]:
        """Base de colunas para compor o hash por dataset."""
        dataset = (dataset or "").lower().strip()
        if dataset == "yellow":
            return ["vendorid", "tpep_pickup_datetime", "tpep_dropoff_datetime", "pulocationid", "dolocationid"]
        if dataset == "green":
            return ["vendorid", "lpep_pickup_datetime", "lpep_dropoff_datetime", "pulocationid", "dolocationid"]
        #
        return ["vendorid", "pulocationid", "dolocationid"]

    def _markers(self, df):
        base_cols = self._hash_cols_for(self.dataset)
        self.log.info(f"If cols exist, adding hash column based on {base_cols} ...")
        df = Markers.add_row_hash(df, base_cols, self.file_format, self.dataset)
        return (
            df.withColumn("_source_file", F.input_file_name())
              .withColumn("_ingestion_timestamp_utc", F.lit(self.process_ts).cast("timestamp"))
              .withColumn("_ingestion_batch_id", F.lit(self.batch_id))
        )

    def read(self):
        self.log.info(f"Reading {self.file_format} from {self.s3_path}.")
        opts = default_read_options.get(self.file_format, {})
        reader = self.spark.read.format(self.file_format).options(**opts)
        if self.default_schema:
            reader = reader.schema(self.default_schema)
        df = reader.load(self.s3_path)
        count = df.count()
        self.log.info(f"Read completed. Number of records read: {count}.")
        if count == 0:
            raise ValueError(f"No data under input prefix {self.s3_path} (format={self.file_format}). Is that correct?")
        return df

    def write(self, df):
        sor_table_name = self._get_table_name()
        db_sor = mapping_sor["db"]
        fqn = f"glue.{db_sor}.{sor_table_name}"
        self.log.info(f"Writing data to {fqn}")
        (df.writeTo(fqn).append())
        self.log.info(f"Writing to table {fqn} completed.")

    def execute(self):
        try:
            self.log.info(
                f"Starting ingestion | batch_id={self.batch_id} | dataset={self.dataset} | "
                f"format={self.file_format} | ts_utc={self.process_ts}"
            )
            df = self.read()
            df_processed = self._markers(df)
            self.write(df_processed)
            self.log.info("The ingestion process has completed successfully.")
        except Exception as e:
            self.log.error(f"Error while running ingestion: {e}")
            raise
        finally:
            self.spark.stop()
            self.log.info("Spark session stopped.")

if __name__ == "__main__":
    process = Ingestor(input_path, processing_window_id, dataset, file_format)
    process.execute()