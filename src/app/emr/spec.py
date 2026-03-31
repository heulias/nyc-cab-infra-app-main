import argparse
from utils.commons import SparkSessioNycCab, Logger
from utils.mapping import mapping_sot, mapping_spec

parser = argparse.ArgumentParser()
parser.add_argument("--processing_window_id")
args = parser.parse_args()

class BuildSpec(SparkSessioNycCab):

    def __init__(self):
        Logger.__init__(self, name="emr_spec")
        self.spark = self.init_session("emr_spec")

    def run(self):
        df = self.spark.sql(f"""
            SELECT * FROM glue.{mapping_sot['db']}.{mapping_sot['yellow']}
            WHERE id_lote = '{args.processing_window_id}'
        """)

        df.writeTo(f"glue.{mapping_spec['db']}.{mapping_spec['trips']}").append()

        self.spark.stop()

if __name__ == "__main__":
    BuildSpec().run()