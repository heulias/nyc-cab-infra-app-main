import logging
from pyspark.sql import SparkSession as SparkSessionBuilder
from pyspark.sql import functions as F
from pyspark.sql import types as T
import sys, hashlib, uuid, datetime as dt
#
class Logger:
    def __init__(self, name: str = "nyc-cab"):
        root = logging.getLogger()
        if not root.handlers:
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s %(levelname)s %(name)s - %(message)s",
            )
        self._logger = logging.getLogger(name)

    @property
    def log(self):
        return self._logger

class Markers:

        @staticmethod
        def generate_batch_id():
            batch_id = f"{uuid.uuid4().hex[:26]}"
            return batch_id
        
        @staticmethod
        def generate_process_ts():
             process_ts = dt.datetime.utcnow().replace(microsecond=0)
             return process_ts
        
        @staticmethod
        def _norm(colname: str):
            if colname in ("tpep_pickup_datetime", "tpep_dropoff_datetime"):
                return F.coalesce(
                    F.date_format(F.col(colname).cast("timestamp"), "yyyy-MM-dd'T'HH:mm:ss"),
                    F.lit("")
                )
            else:
                return F.coalesce(F.col(colname).cast("string"), F.lit(""))
            
        @staticmethod
        def add_row_hash(df,base_cols, file_format, nyc_cab_origin):
            if file_format == 'csv':
                return df
            parts = [Markers._norm(c) for c in base_cols if c in df.columns]
            parts.append(F.lit(str(nyc_cab_origin))) 
            concat = F.concat_ws("|", *parts)
            df = df.withColumn("_row_hash", F.xxhash64(concat).cast("string"))
            return df


class SparkSessioNycCab(Logger):
    
    @staticmethod
    def init_session(app_name: str, extra_confs = None) -> SparkSessionBuilder:
        '''
        Cria e retorna uma SparkSession padrão.
        '''
        try:
            spark = (
                SparkSessionBuilder.builder
                .appName(app_name)
                .config("spark.sql.shuffle.partitions", "20")
                .config("spark.sql.execution.arrow.pyspark.enabled", "true")
                .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
                .config("spark.sql.adaptive.enabled", "true")
                .config("spark.sql.adaptive.shuffle.targetPostShuffleInputSize", "64MB")
                .config("spark.sql.broadcastTimeout", "600")
                .config("spark.sql.autoBroadcastJoinThreshold", "-1")
                .config("spark.sql.parquet.filterPushdown", "true")
                .config("spark.sql.parquet.mergeSchema", "false")
            )
            if extra_confs:
                for k, v in extra_confs.items():
                    spark = spark.config(k, v)
            spark_session = spark.getOrCreate()
            Logger(app_name).log.info("SparkSession criada com sucesso.")
            return spark_session
        except Exception as e:
            Logger(app_name).log.error(f"Erro ao criar SparkSession: {e}")
            raise

class Args:
    def __init__(self, expected_args):
        self.expected_args = expected_args

    def get_args(self):
        try:
            from awsglue.utils import getResolvedOptions
            import sys
            return getResolvedOptions(sys.argv, self.expected_args)
        except Exception:
            import argparse
            parser = argparse.ArgumentParser()
            for arg in self.expected_args:
                parser.add_argument(f"--{arg}", required=True)
            return vars(parser.parse_args())