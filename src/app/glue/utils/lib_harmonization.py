# utils/lib_harmonization.py
from typing import List
import re
from pyspark.sql import functions as F, types as T
from pyspark.sql import DataFrame, Column

#
_TRUE = {"Y","YES","T","TRUE","1"}
_FALSE= {"N","NO","F","FALSE","0"}

class ProcessData:
    def __init__(self, dataframe: DataFrame, dataset: str):
        self.df = dataframe
        self.dataset = dataset

    def _bool_flag(self, col: Column) -> Column:
        c = F.upper(F.trim(col.cast("string")))
        return (F.when(c.isin(list(_TRUE)), F.lit(True))
                 .when(c.isin(list(_FALSE)), F.lit(False))
                 .otherwise(F.lit(None)))

    def _ym_from_ts(self, col: Column) -> Column:
        return F.date_format(col.cast(T.TimestampType()), "yyyy-MM")

    _DECIMAL_RE = re.compile(r"decimal\((\d+),\s*(\d+)\)", re.IGNORECASE)

    def _cast(self, col: Column, type_spec: str) -> Column:
        t = type_spec.lower()
        if t in ("int","integer"):      
            return col.cast(T.IntegerType())
        if t == "double":               
            return col.cast(T.DoubleType())
        if t == "timestamp":            
            return col.cast(T.TimestampType())
        if t == "string":               
            return col.cast(T.StringType())
        if t in ("boolean","bool_flag"):
            return self._bool_flag(col)
        if t == "ym_from_ts":           
            return self._ym_from_ts(col)
        m = self._DECIMAL_RE.match(t)
        if m:                           
            return col.cast(T.DecimalType(int(m.group(1)), int(m.group(2))))

        return col.cast(T.StringType())

    def apply_sot_mapping(self) -> DataFrame:
 
        ds = self.dataset.lower()
        if ds not in SCHEMA_MAP_SOT:
            raise ValueError(f"dataset inválido: {self.dataset}. Use 'yellow' ou 'green'.")

        exprs: List[Column] = []
        for dest, src, typ in SCHEMA_MAP_SOT[ds]:
            col = F.col(src) if (src is not None and src in self.df.columns) else F.lit(None)
            exprs.append(self._cast(col, typ).alias(dest))
        out = self.df.select(*exprs)

        required = {c[0] for c in SCHEMA_MAP_SOT[ds]}
        missing = [c for c in required if c not in out.columns]
        if missing:
            raise ValueError(f"Colunas ausentes após mapping: {missing}")
        return out

SCHEMA_MAP_SOT = {
    "yellow": [
        ("vendor_id",              "vendorid",                 "int"),
        ("pickup_ts",              "tpep_pickup_datetime",     "timestamp"),
        ("dropoff_ts",             "tpep_dropoff_datetime",    "timestamp"),
        ("passenger_count",        "passenger_count",          "int"),
        ("trip_distance",          "trip_distance",            "double"),
        ("ratecode_id",            "ratecodeid",               "int"),
        ("store_and_fwd",          "store_and_fwd_flag",       "boolean"),
        ("pu_location_id",         "pulocationid",             "int"),
        ("do_location_id",         "dolocationid",             "int"),
        ("payment_type",           "payment_type",             "int"),
        ("fare_amount",            "fare_amount",              "decimal(12,2)"),
        ("extra",                  "extra",                    "decimal(12,2)"),
        ("mta_tax",                "mta_tax",                  "decimal(12,2)"),
        ("tip_amount",             "tip_amount",               "decimal(12,2)"),
        ("tolls_amount",           "tolls_amount",             "decimal(12,2)"),
        ("improvement_surcharge",  "improvement_surcharge",    "decimal(12,2)"),
        ("congestion_surcharge",   "congestion_surcharge",     "decimal(12,2)"),
        ("airport_fee",            "airport_fee",              "decimal(12,2)"),
        ("total_amount",           "total_amount",             "decimal(12,2)"),
        ("pickup_ym",              "tpep_pickup_datetime",     "ym_from_ts"),
        ("hash_idt",               "_row_hash",                "string"),
        ("id_lote",                "_ingestion_batch_id",      "string"),
        ("_source_file",           "_source_file",             "string"),
        ("_ingestion_timestamp_utc","_ingestion_timestamp_utc","timestamp")
    ],
    "green": [
        ("vendor_id",              "vendorid",                 "int"),
        ("pickup_ts",              "lpep_pickup_datetime",     "timestamp"),
        ("dropoff_ts",             "lpep_dropoff_datetime",    "timestamp"),
        ("passenger_count",        "passenger_count",          "int"),
        ("trip_distance",          "trip_distance",            "double"),
        ("ratecode_id",            "ratecodeid",               "int"),
        ("store_and_fwd",          "store_and_fwd_flag",       "boolean"),
        ("pu_location_id",         "pulocationid",             "int"),
        ("do_location_id",         "dolocationid",             "int"),
        ("payment_type",           "payment_type",             "int"),
        ("fare_amount",            "fare_amount",              "decimal(12,2)"),
        ("extra",                  "extra",                    "decimal(12,2)"),
        ("mta_tax",                "mta_tax",                  "decimal(12,2)"),
        ("tip_amount",             "tip_amount",               "decimal(12,2)"),
        ("tolls_amount",           "tolls_amount",             "decimal(12,2)"),
        ("ehail_fee",             "ehail_fee",                 "decimal(12,2)"),
        ("improvement_surcharge",  "improvement_surcharge",    "decimal(12,2)"),
        ("total_amount",           "total_amount",             "decimal(12,2)"),
        ("trip_type",              "trip_type",                "int"),
        ("congestion_surcharge",   "congestion_surcharge",     "decimal(12,2)"),
        ("pickup_ym",              "lpep_pickup_datetime",     "ym_from_ts"),
        ("hash_idt",               "_row_hash",                "string"),
        ("id_lote",                "_ingestion_batch_id",      "string"),
        ("_source_file",           "_source_file",             "string"),
        ("_ingestion_timestamp_utc","_ingestion_timestamp_utc","timestamp")
    ],
}
