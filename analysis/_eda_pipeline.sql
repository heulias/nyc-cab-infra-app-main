/*
- Você precisa garantir que as colunas **VendorID**,
**passenger\_count**, **total\_amount**,
**tpep\_pickup\_datetime** e **tpep\_dropoff\_datetime**
estejam presentes na camada de consumo. As outras colunas podem
ser ignoradas;
*/
select vendorid, 
tpep_pickup_datetime,
tpep_dropoff_datetime,
pulocationid,
dolocationid, 
count(*)
from yellow_taxi_sor
group by 1,2,3,4,5
having count(*) >1
order by 6 desc
## ~22k registros que tem mais do que 1 versao com as chaves vendorid tpep_pickup_datetime tpep_dropoff_datetime pulocationid dolocationid
###
select vendorid, 
lpep_pickup_datetime,
lpep_dropoff_datetime,
pulocationid,
dolocationid, 
count(*)
from green_taxi_sor
group by 1,2,3,4,5
having count(*) >1
order by 6 desc
## ~174 registros que tem mais do que 1 versao com as chaves vendorid tpep_pickup_datetime tpep_dropoff_datetime pulocationid dolocationid


select 
  count(*) as rows
  ,sum(case when _row_hash is null then 1 else 0 end) as null_hash
  ,sum(case when vendorid is null then 1 else 0 end) as null_vendor
  ,sum(case when pulocationid is null then 1 else 0 end) as null_pu
  ,sum(case when dolocationid is null then 1 else 0 end) as null_do
  from green_taxi_sor
  ## tudo ok. sem nulos aqui.


SELECT *
FROM yellow_taxi_sor
WHERE vendorid='2'
  AND tpep_pickup_datetime='2023-01-25 16:13:54'
  AND tpep_dropoff_datetime='2023-01-25 16:24:07'
  AND pulocationid='262' AND dolocationid='237'
ORDER BY _ingestion_timestamp_utc;
## registro aparece 3 vezes. Para validar efetividade, na camada SOT essa consulta nao pode retornar >1 registro.

#################
select vendor_id, 
pickup_ts,
dropoff_ts,
pu_location_id,
do_location_id, 
count(*)
from green_taxi_sot
where current_version
group by 1,2,3,4,5
having count(*) >1
order by 6 desc
## retornou zero na SOT. Dedup ok com valdiacao canonica. vou fazer agora com base em colunas de negocio e separar
# hash em hash de negocio e hash full 


select vendor_id, 
pickup_ts,
dropoff_ts,
pu_location_id,
do_location_id, 
count(*)
from green_taxi_sot
where current_version
group by 1,2,3,4,5
having count(*) >1
order by 6 desc
## retornou zero na SOT. Dedup ok com valdiacao canonica.

## com hash de negocio
select hash_idt, count(*) hits
from green_taxi_sot
where current_version = true
group by hash_idt
having count(*) > 1
order by hits desc;
# ok


##### ICEBERG
WITH
snaps AS (
  SELECT
    COUNT(*)                                  AS snapshot_count,
    MAX(committed_at)                         AS last_commit_at,
    MIN(committed_at)                         AS first_commit_at,
    max_by(snapshot_id, committed_at)         AS current_snapshot_id
  FROM "nyc_cab_database_spec"."full_taxi_spec$snapshots"
),
files AS (
  SELECT
    SUM(CASE WHEN content = 0 THEN 1 ELSE 0 END)  AS total_data_files,
    SUM(CASE WHEN content IN (1,2) THEN 1 ELSE 0 END) AS total_delete_files,
    SUM(CASE WHEN content = 0 THEN record_count ELSE 0 END) AS total_records,
    SUM(CASE WHEN content = 0 THEN file_size_in_bytes ELSE 0 END) AS total_data_size_bytes
  FROM "nyc_cab_database_spec"."full_taxi_spec$files"
),
manif AS (
  SELECT
    COUNT(*)                 AS manifest_count,
    SUM(added_data_files_count)   AS manifests_added_files,
    SUM(deleted_data_files_count) AS manifests_deleted_files
  FROM "nyc_cab_database_spec"."full_taxi_spec$manifests"
),
parts AS (
  SELECT COUNT(*) AS partition_count
  FROM "nyc_cab_database_spec"."full_taxi_spec$partitions"
)
SELECT
  (SELECT current_snapshot_id FROM snaps)               AS current_snapshot_id,
  (SELECT snapshot_count      FROM snaps)               AS snapshot_count,
  (SELECT first_commit_at     FROM snaps)               AS first_commit_at,
  (SELECT last_commit_at      FROM snaps)               AS last_commit_at,
  (SELECT partition_count     FROM parts)               AS partition_count,
  (SELECT total_data_files    FROM files)               AS total_data_files,
  (SELECT total_delete_files  FROM files)               AS total_delete_files,
  (SELECT total_records       FROM files)               AS total_records,
  (SELECT total_data_size_bytes FROM files)             AS total_data_size_bytes,
  (SELECT manifest_count         FROM manif)            AS manifest_count,
  (SELECT manifests_added_files  FROM manif)            AS manifests_added_files,
  (SELECT manifests_deleted_files FROM manif)           AS manifests_deleted_files