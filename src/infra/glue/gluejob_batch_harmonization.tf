resource "aws_glue_job" "harmonization-job" {
  name              = "nyc-cab-glue-harmonization-job"
  role_arn          = var.glue_role_arn
  #connections            = [aws_glue_connection.vpc.name]
  glue_version      = var.glue_version
  number_of_workers = var.glue_number_of_workers
  worker_type       = var.glue_worker_type
  execution_property { max_concurrent_runs = 5 }

  command {
    name            = "glueetl"
    python_version  = "3"
    script_location = "s3://nyc-cab-${var.account_id}-artifactory/scripts/harmonization.py"
  }

  default_arguments = {
    "--job-language"                = "python"
    "--enable-metrics"              = "true"
    "--enable-glue-datacatalog"     = "true"
    "--datalake-formats"            = "iceberg"
    "--extra-py-files" = "s3://nyc-cab-${var.account_id}-artifactory/libs/nyccab_libs.zip"
    "--enable-spark-ui"         = "true"
    "--spark-event-logs-path"   = "s3://${var.spark_ui_logs_bucket}/${var.spark_ui_logs_prefix}/harmonization/"
  }
}
