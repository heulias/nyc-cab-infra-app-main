output "glue_job_ingestion" {
  value = aws_glue_job.ingestion-job.name
}

output "glue_job_harmonization" {
  value = aws_glue_job.harmonization-job.name
}

output "glue_job_spec" {
  value = aws_glue_job.spec-job.name
}

output "aws_glue_catalog_database_sor" {
  value = aws_glue_catalog_database.sor.name
}

output "aws_glue_catalog_database_sot" {
  value = aws_glue_catalog_database.sot.name
}

output "aws_glue_catalog_database_spec" {
  value = aws_glue_catalog_database.spec.name
}

output "aws_glue_catalog_database_rejected" {
  value = aws_glue_catalog_database.rejected.name
}

output "aws_glue_catalog_database_featurestore" {
  value = aws_glue_catalog_database.featurestore.name
}

# output "glue_connection_name" { 
#   value = aws_glue_connection.vpc.name 
# }