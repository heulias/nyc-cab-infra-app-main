import os, json, uuid
import boto3
from urllib.parse import unquote_plus

STATE_MACHINE_ARN = os.environ["STATE_MACHINE_ARN"] 

sfn = boto3.client("stepfunctions")

def detect_dataset(key: str) -> str:
    lowered = key.lower()
    if lowered.startswith("yellow/") or "/yellow/" in lowered:
        return "yellow", "parquet"
    if lowered.startswith("green/") or "/green/" in lowered:
        return "green", "parquet"
    if lowered.startswith("fhv/") or "/fhv/" in lowered:
        return "fhv", "parquet"
    if lowered.startswith("nyc_zones/") or "/nyc_zones/" in lowered:
        return "nyc_zones", "csv"    
    return "unknown", None

def handler(event, context):
    for rec in event.get("Records", []):
        bucket = rec["s3"]["bucket"]["name"]
        key    = unquote_plus(rec["s3"]["object"]["key"])

        dataset, file_format = detect_dataset(key)
        if dataset == "unknown":
            print(f"Dataset não suportado para key={key}; ignorando.")
            continue

        processing_window_id = uuid.uuid4().hex[:26]

        exec_name = f"{dataset}-{processing_window_id}"

        input_payload = {
            "bucket": bucket,
            "key": key,
            "dataset": dataset,
            "file_format": file_format,
            "processing_window_id": processing_window_id
        }

        resp = sfn.start_execution(
            stateMachineArn = STATE_MACHINE_ARN,
            name            = exec_name,  
            input           = json.dumps(input_payload)
        )
        print(f"Started SFN: {resp['executionArn']} payload={input_payload}")

    return {"status": "ok"}
