import os, time
import boto3

ACCOUNT_ID = os.environ.get("AWS_ACCOUNT_ID")

athena = boto3.client("athena")

WORKGROUP       = os.environ["ATHENA_WORKGROUP"]

CATALOG = "glue_catalog"                 
SOR_DB  = "nyc_cab_database_sor"    
SOR_LOCATION = f's3://nyc-cab-{ACCOUNT_ID}-sor/'    
SOR_YELLOW_TAXI_TABLE = "yellow_taxi_sor"  
SOR_GREEN_TAXI_TABLE  = "green_taxi_sor"   
SOR_FHV_TRIP_TABLE    = "fhv_trip_sor"
SOR_NYC_ZONES_TABLE      = "nyc_zones_sor"
# 
mapping_sor = {
    "catalog": CATALOG,
    "db": SOR_DB,
    "yellow": SOR_YELLOW_TAXI_TABLE,   
    "green": SOR_GREEN_TAXI_TABLE,
    "fhv":   SOR_FHV_TRIP_TABLE,
    "nyc_zones": SOR_NYC_ZONES_TABLE,
    "location": SOR_LOCATION
}              
#
SOT_DB  = "nyc_cab_database_sot"    
SOT_LOCATION = f's3://nyc-cab-{ACCOUNT_ID}-sot/'    
SOT_YELLOW_TAXI_TABLE = "yellow_taxi_sot"  
SOT_GREEN_TAXI_TABLE  = "green_taxi_sot"   
SOT_FHV_TRIP_TABLE    = "fhv_trip_sot"
#               
mapping_sot = {
    "catalog": CATALOG,
    "db": SOT_DB,
    "yellow": SOT_YELLOW_TAXI_TABLE,   
    "green": SOT_GREEN_TAXI_TABLE,
    "fhv":   SOT_FHV_TRIP_TABLE,
    "location": SOT_LOCATION
} 
#
SPEC_DB               = "nyc_cab_database_spec"
SPEC_LOCATION         = f"s3://nyc-cab-{ACCOUNT_ID}-spec/"
SPEC_TAXI_TBL         = "full_taxi_spec"

mapping_spec = {
    "catalog": CATALOG,
    "db": SPEC_DB,                 
    "trips": SPEC_TAXI_TBL,
    "location": SPEC_LOCATION,
}

DDL = [
    f"CREATE DATABASE IF NOT EXISTS {mapping_sor['db']};",
    f"CREATE DATABASE IF NOT EXISTS {mapping_sot['db']};",
    f"CREATE DATABASE IF NOT EXISTS nyc_cab_database_spec;",
    f"""
    CREATE TABLE IF NOT EXISTS {mapping_sor['db']}.{mapping_sor['yellow']} (
        VendorID STRING,
        tpep_pickup_datetime STRING,
        tpep_dropoff_datetime STRING,
        passenger_count STRING,
        trip_distance STRING,
        RatecodeID STRING,
        store_and_fwd_flag STRING,
        PULocationID STRING,
        DOLocationID STRING,
        payment_type STRING,
        fare_amount STRING,
        extra STRING,
        mta_tax STRING,
        tip_amount STRING,
        tolls_amount STRING,
        improvement_surcharge STRING,
        total_amount STRING,
        congestion_surcharge STRING,
        airport_fee STRING,
        _row_hash STRING,
        _source_file STRING,
        _ingestion_timestamp_utc TIMESTAMP,
        _ingestion_batch_id STRING
    )
    LOCATION '{mapping_sor['location']}yellow/'
    TBLPROPERTIES ('table_type'='ICEBERG')
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {mapping_sot['db']}.{mapping_sot['yellow']} (
        vendor_id             INT,
        pickup_ts             TIMESTAMP,
        dropoff_ts            TIMESTAMP,
        passenger_count       INT,
        trip_distance         DOUBLE,
        ratecode_id           INT,
        store_and_fwd         BOOLEAN,
        pu_location_id        INT,
        do_location_id        INT,
        payment_type          INT,
        fare_amount           DECIMAL(12, 2),
        extra                 DECIMAL(12, 2),
        mta_tax               DECIMAL(12, 2),
        tip_amount            DECIMAL(12, 2),
        tolls_amount          DECIMAL(12, 2),
        improvement_surcharge DECIMAL(12, 2),
        congestion_surcharge  DECIMAL(12, 2),
        airport_fee           DECIMAL(12, 2),
        total_amount          DECIMAL(12, 2),
        pickup_borough        STRING,
        pickup_zone           STRING,
        pickup_service_zone   STRING,
        dropoff_borough       STRING,
        dropoff_zone          STRING,
        dropoff_service_zone  STRING,
        pickup_ym             STRING,
        hash_idt              STRING,
        id_lote               STRING,
        current_version       BOOLEAN,
        updated_at            TIMESTAMP,
        _payload_hash          STRING,
        _source_file                STRING,
        _ingestion_timestamp_utc    TIMESTAMP
        
    )
    LOCATION '{mapping_sot['location']}yellow/'
    TBLPROPERTIES ('table_type'='ICEBERG')
    """,

    f"""
    CREATE TABLE IF NOT EXISTS {mapping_sor['db']}.{mapping_sor['green']} (
        vendorid STRING,
        lpep_pickup_datetime STRING,
        lpep_dropoff_datetime STRING,
        store_and_fwd_flag STRING,
        ratecodeid STRING,
        pulocationid STRING,
        dolocationid STRING,
        passenger_count STRING,
        trip_distance STRING,
        fare_amount STRING,
        extra STRING,
        mta_tax STRING,
        tip_amount STRING,
        tolls_amount STRING,
        ehail_fee STRING,
        improvement_surcharge STRING,
        total_amount STRING,
        payment_type STRING,
        trip_type STRING,
        congestion_surcharge STRING,
        _row_hash STRING,
        _source_file STRING,
        _ingestion_timestamp_utc TIMESTAMP,
        _ingestion_batch_id STRING
    )
    LOCATION '{mapping_sor['location']}green/'
    TBLPROPERTIES ('table_type'='ICEBERG')
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {mapping_sot['db']}.{mapping_sot['green']} (
        vendor_id             INT,
        pickup_ts             TIMESTAMP,
        dropoff_ts            TIMESTAMP,
        passenger_count       INT,
        trip_distance         DOUBLE,
        ratecode_id           INT,
        store_and_fwd         BOOLEAN,
        pu_location_id        INT,
        do_location_id        INT,
        payment_type          INT,
        fare_amount           DECIMAL(12, 2),
        extra                 DECIMAL(12, 2),
        mta_tax               DECIMAL(12, 2),
        tip_amount            DECIMAL(12, 2),
        tolls_amount          DECIMAL(12, 2),
        ehail_fee             DECIMAL(12, 2),
        improvement_surcharge DECIMAL(12, 2),
        total_amount          DECIMAL(12, 2),
        trip_type             INT,
        congestion_surcharge  DECIMAL(12, 2),
        pickup_borough        STRING,
        pickup_zone           STRING,
        pickup_service_zone   STRING,
        dropoff_borough       STRING,
        dropoff_zone          STRING,
        dropoff_service_zone  STRING,
        pickup_ym             STRING,
        hash_idt              STRING,
        id_lote               STRING,
        current_version       BOOLEAN,
        updated_at            TIMESTAMP,
        _payload_hash          STRING,
        _source_file                STRING,
        _ingestion_timestamp_utc    TIMESTAMP
        
    )
    LOCATION '{mapping_sot['location']}green/'
    TBLPROPERTIES ('table_type'='ICEBERG')
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {mapping_sor['db']}.{mapping_sor['nyc_zones']} (
        LocationID BIGINT,
        Borough    STRING,
        Zone       STRING,
        service_zone STRING,
        _source_file STRING,
        _ingestion_timestamp_utc TIMESTAMP,
        _ingestion_batch_id STRING
    )
    LOCATION '{mapping_sor['location']}nyc_zones/'
    TBLPROPERTIES ('table_type'='ICEBERG')
    """,
    f"""
        CREATE TABLE IF NOT EXISTS {mapping_spec['db']}.{mapping_spec['trips']} (
        vendorid               INT,
        passenger_count        INT,
        total_amount           DECIMAL(12,2),
        pickup_ts              TIMESTAMP,
        dropoff_ts             TIMESTAMP,
        taxi_type              STRING
        )
        LOCATION '{mapping_spec['location']}'
        TBLPROPERTIES ('table_type'='ICEBERG');
    """
]


def _run(sql: str, timeout_s: int = 180):
    resp = athena.start_query_execution(QueryString=sql, WorkGroup=WORKGROUP)
    qid = resp["QueryExecutionId"]
    start = time.time()
    while True:
        q = athena.get_query_execution(QueryExecutionId=qid)["QueryExecution"]
        st = q["Status"]["State"]
        if st in ("SUCCEEDED", "FAILED", "CANCELLED"):
            if st != "SUCCEEDED":
                raise RuntimeError(f"Athena {st}: {q['Status'].get('StateChangeReason','')}\nSQL:\n{sql}")
            return
        if time.time() - start > timeout_s:
            raise TimeoutError("Timeout esperando Athena.")
        time.sleep(1.5)

def handler(event, context):
    for stmt in DDL:
        sql = " ".join(l.strip() for l in stmt.splitlines() if l.strip())
        _run(sql)
    return {"ok": True, "executed": len(DDL)}