from .dataset import DatasetStrategy

class YellowStrategy(DatasetStrategy):
    name = "yellow"

    def incoming_sot_sql(self, sor_view: str, dim_view: str, out_view: str) -> str:
        return f"""
        CREATE OR REPLACE TEMP VIEW {out_view} AS
        SELECT
          s.vendor_id, s.pickup_ts, s.dropoff_ts, s.passenger_count, s.trip_distance,
          s.ratecode_id, s.store_and_fwd, s.pu_location_id, s.do_location_id,
          s.payment_type, s.fare_amount, s.extra, s.mta_tax, s.tip_amount, s.tolls_amount,
          s.improvement_surcharge, s.total_amount, s.congestion_surcharge, s.airport_fee,
          s.pickup_ym, s.hash_idt, s.id_lote, s._source_file, s._ingestion_timestamp_utc,
          pu.borough  AS pickup_borough,
          pu.zone     AS pickup_zone,
          pu.service_zone AS pickup_service_zone,
          do_.borough AS dropoff_borough,
          do_.zone    AS dropoff_zone,
          do_.service_zone AS dropoff_service_zone
        FROM {sor_view} s
        LEFT JOIN {dim_view} pu
          ON s.pu_location_id = CAST(TRIM(pu.locationid) AS INT)
        LEFT JOIN {dim_view} do_
          ON s.do_location_id = CAST(TRIM(do_.locationid) AS INT)
        """

    def enrich_sql(self, incoming_sot_view: str) -> str:
        return f"""
        CREATE OR REPLACE TEMP VIEW incoming_sot_enriched AS
        SELECT
          s.*,
          md5(concat_ws('|',
            coalesce(cast(s.vendor_id as string),''),
            coalesce(date_format(date_trunc('second', s.pickup_ts),  "yyyy-MM-dd HH:mm:ss"),''),
            coalesce(date_format(date_trunc('second', s.dropoff_ts), "yyyy-MM-dd HH:mm:ss"),''),
            coalesce(cast(s.passenger_count as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.trip_distance,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(s.ratecode_id as string),''),
            coalesce(cast(s.store_and_fwd as string),''),
            coalesce(cast(s.pu_location_id as string),''),
            coalesce(cast(s.do_location_id as string),''),
            coalesce(cast(s.payment_type as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.fare_amount,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.extra,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.mta_tax,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.tip_amount,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.tolls_amount,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.improvement_surcharge,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.congestion_surcharge,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.airport_fee,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(CAST(ROUND(coalesce(s.total_amount,0), 2) AS DECIMAL(38,2)) as string),''),
            coalesce(cast(s.pickup_borough as string),''),
            coalesce(cast(s.pickup_zone as string),''),
            coalesce(cast(s.pickup_service_zone as string),''),
            coalesce(cast(s.dropoff_borough as string),''),
            coalesce(cast(s.dropoff_zone as string),''),
            coalesce(cast(s.dropoff_service_zone as string),''),
            coalesce(cast(s.pickup_ym as string),'')
          )) as _row_payload_hash,

          abs(
            round(coalesce(s.fare_amount,0),2)
          + round(coalesce(s.extra,0),2)
          + round(coalesce(s.mta_tax,0),2)
          + round(coalesce(s.tip_amount,0),2)
          + round(coalesce(s.tolls_amount,0),2)
          + round(coalesce(s.improvement_surcharge,0),2)
          + round(coalesce(s.congestion_surcharge,0),2)
          + round(coalesce(s.airport_fee,0),2)
          - round(coalesce(s.total_amount,0),2)
          ) as _amt_diff,

          (case when
              abs(
                round(coalesce(s.fare_amount,0),2)
              + round(coalesce(s.extra,0),2)
              + round(coalesce(s.mta_tax,0),2)
              + round(coalesce(s.tip_amount,0),2)
              + round(coalesce(s.tolls_amount,0),2)
              + round(coalesce(s.improvement_surcharge,0),2)
              + round(coalesce(s.congestion_surcharge,0),2)
              + round(coalesce(s.airport_fee,0),2)
              - round(coalesce(s.total_amount,0),2)
              ) <= 0.01 then 1 else 0 end) as _amt_ok,

          (case when s.payment_type is not null then 1 else 0 end) +
          (case when s.ratecode_id   is not null then 1 else 0 end) +
          (case when s.total_amount  is not null then 1 else 0 end) +
          (case when coalesce(s.trip_distance,0) > 0 then 1 else 0 end) as _completeness
        FROM {incoming_sot_view} s
        """

    def keying_sql(self) -> str:
        return """
        CREATE OR REPLACE TEMP VIEW incoming_sot_enriched_keyed AS
        SELECT
          e.*,
          md5(concat_ws('|',
            coalesce(date_format(date_trunc('minute', e.pickup_ts),  "yyyy-MM-dd HH:mm:00"),''),
            coalesce(date_format(date_trunc('minute', e.dropoff_ts), "yyyy-MM-dd HH:mm:00"),''),
            coalesce(cast(e.pu_location_id as string),''),
            coalesce(cast(e.do_location_id as string),''),
            coalesce(cast(CAST(ROUND(coalesce(e.trip_distance,0), 1) AS DECIMAL(38,1)) as string),'')
          )) AS hash_idt2
        FROM incoming_sot_enriched e
        """

    def insert_sql(self, target_tbl: str) -> str:
        return f"""
        INSERT INTO {target_tbl} (
          vendor_id, pickup_ts, dropoff_ts, passenger_count, trip_distance,
          ratecode_id, store_and_fwd, pu_location_id, do_location_id,
          payment_type, fare_amount, extra, mta_tax, tip_amount, tolls_amount,
          improvement_surcharge, congestion_surcharge, airport_fee, total_amount,
          pickup_borough, pickup_zone, pickup_service_zone,
          dropoff_borough, dropoff_zone, dropoff_service_zone,
          pickup_ym, hash_idt, id_lote,
          _payload_hash,
          current_version, updated_at,
          _source_file, _ingestion_timestamp_utc
        )
        SELECT
          s.vendor_id, s.pickup_ts, s.dropoff_ts, s.passenger_count, s.trip_distance,
          s.ratecode_id, s.store_and_fwd, s.pu_location_id, s.do_location_id,
          s.payment_type, s.fare_amount, s.extra, s.mta_tax, s.tip_amount, s.tolls_amount,
          s.improvement_surcharge, s.congestion_surcharge, s.airport_fee, s.total_amount,
          s.pickup_borough, s.pickup_zone, s.pickup_service_zone,
          s.dropoff_borough, s.dropoff_zone, s.dropoff_service_zone,
          s.pickup_ym, coalesce(s.hash_idt2, s.hash_idt), s.id_lote,
          s._row_payload_hash,
          true, current_timestamp,
          s._source_file, s._ingestion_timestamp_utc
        FROM incoming_sot_canonical s
        WHERE NOT EXISTS (
          SELECT 1
          FROM {target_tbl} t
          WHERE t.hash_idt = coalesce(s.hash_idt2, s.hash_idt)
            AND t.current_version = true
        )
        """
