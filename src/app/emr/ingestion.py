import argparse
import os
from utils.commons import SparkSessioNycCab, Logger, Markers
import pyspark.sql.functions as F
from utils.mapping import mapping_sor, default_read_options

ACCOUNT_ID = os.environ.get("AWS_ACCOUNT_ID")

parser = argparse.ArgumentParser()
parser.add_argument("--input_s3_path")
parser.add_argument("--processing_window_id")
parser.add_argument("--dataset")
parser.add_argument("--file_format")
args = parser.parse_args()

class Ingestor(SparkSessioNycCab):

    def __init__(self):
        Logger.__init__(self, name="emr_ingestion")
        self.spark = self.init_session("emr_ingestion")

    def execute(self):
        df = self.spark.read.format(args.file_format).load(args.input_s3_path)

        df = (
            df.withColumn("_ingestion_batch_id", F.lit(args.processing_window_id))
              .withColumn("_source_file", F.input_file_name())
        )

        table = mapping_sor[args.dataset]
        db = mapping_sor["db"]

        df.writeTo(f"glue.{db}.{table}").append()

        self.spark.stop()

if __name__ == "__main__":
    Ingestor().execute()