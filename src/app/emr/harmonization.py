import argparse
from utils.commons import SparkSessioNycCab, Logger
from utils.mapping import mapping_sor, mapping_sot

parser = argparse.ArgumentParser()
parser.add_argument("--dataset")
parser.add_argument("--processing_window_id")
args = parser.parse_args()

class Harmonization(SparkSessioNycCab):

    def __init__(self):
        Logger.__init__(self, name="emr_harmonization")
        self.spark = self.init_session("emr_harmonization")

    def execute(self):
        df = self.spark.table(f"glue.{mapping_sor['db']}.{mapping_sor[args.dataset]}") \
            .filter(f"_ingestion_batch_id = '{args.processing_window_id}'")

        df.writeTo(f"glue.{mapping_sot['db']}.{mapping_sot[args.dataset]}").append()

        self.spark.stop()

if __name__ == "__main__":
    Harmonization().execute()