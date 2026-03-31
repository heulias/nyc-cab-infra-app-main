import os
ACCOUNT_ID = os.environ.get("AWS_ACCOUNT_ID")
# Default table Options 
CATALOG = "glue_catalog"  
###############################################               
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
################################################  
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
###############################################  
SPEC_DB               = "nyc_cab_database_spec"
SPEC_LOCATION         = f"s3://nyc-cab-{ACCOUNT_ID}-spec/"
SPEC_TAXI_TBL         = "full_taxi_spec"

mapping_spec = {
    "catalog": CATALOG,
    "db": SPEC_DB,                 
    "trips": SPEC_TAXI_TBL,
    "location": SPEC_LOCATION,
}

################################################  
default_read_options = {
    "csv": {
        "header": "true",
        "inferSchema": "true",
        "sep": ",",
        "quote": '"',
        "escape": '"',
        "multiLine": "true",
        "mode": "PERMISSIVE",
        "ignoreLeadingWhiteSpace": "true",
        "ignoreTrailingWhiteSpace": "true",
    },
    "json": {"multiLine": "true"},
    "parquet": {},
    "orc": {},
    "avro": {},
}