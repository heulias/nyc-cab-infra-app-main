# module "network" {
#   source         = "./network"
#   region         = var.region
#   vpc_cidr       = var.vpc_cidr
#   private_cidr_a = var.private_cidr_a
#   private_cidr_b = var.private_cidr_b
# }
locals {
  name_prefix           = "nyc-cab-${var.account_id}"
  bucket_athena_results = "${local.name_prefix}-athena-query-results"

  bucket_sor = "${local.name_prefix}-sor"
  bucket_sot = "${local.name_prefix}-sot"
  bucket_spec = "${local.name_prefix}-spec"

  warehouse_sor = "${local.name_prefix}-warehouse-sor"
  warehouse_sot = "${local.name_prefix}-warehouse-sot"
}

module "iam_roles" {
  source = "./iam/roles"
}

module "s3_buckets" {
  source             = "./s3"
  buckets            = var.buckets
  depends_on         = [module.iam_roles]
  #s3_vpc_endpoint_id = module.network.vpce_s3_id
  #, module.network]
}

module "glue" {
  source                 = "./glue"
  glue_role_arn          = module.iam_roles.glue_job_role_arn
  spark_ui_logs_bucket   = "nyc-cab-${var.account_id}-artifactory"  
  spark_ui_logs_prefix   = "spark-ui-logs"  
  account_id  = var.account_id
  depends_on             = [module.iam_roles, module.s3_buckets]#, module.network]
}

module "step_functions" {
  source                    = "./stf"
  glue_job_ingestion        =  module.glue.glue_job_ingestion
  glue_job_harmonization    =  module.glue.glue_job_harmonization
  glue_job_build_spec       =   module.glue.glue_job_spec
  depends_on                = [module.iam_roles, module.glue]
  account_id = var.account_id
}

module "lambda" {
  source = "./lambda"
  lambda_function_name  = var.lambda_function_name
  stf_arn               = var.stf_arn
  transient_bucket_name = var.transient_bucket_name
}

module "athena" {
  source                      = "./athena"
  athena_results_bucket = local.bucket_athena_results
  depends_on = [
    module.s3_buckets   
  ]
}

module "lambda_bootstrap" {
  source                 = "./lambda_bootstrap"
  lambda_name            = "nyc-bootstrap-ddl"
  athena_workgroup_name  = module.athena.workgroup_name            
  athena_results_bucket  = module.athena.athena_results_bucket 

  sor_db        = module.glue.aws_glue_catalog_database_sor
  sot_db        = module.glue.aws_glue_catalog_database_sot
  warehouse_sor = local.warehouse_sor
  warehouse_sot = local.warehouse_sot
  sor_bucket  = local.bucket_sor
  sot_bucket  = local.bucket_sot
  spec_bucket = local.bucket_spec

  depends_on = [
    module.iam_roles,
    module.s3_buckets,
    module.glue,
    module.step_functions,   
    module.lambda           
  ]
}

resource "null_resource" "run_bootstrap" {
  triggers = {
    lambda_version = module.lambda_bootstrap.lambda_arn
  }

  provisioner "local-exec" {
    command = "aws lambda invoke --function-name ${module.lambda_bootstrap.lambda_name} --payload '{}' --cli-binary-format raw-in-base64-out /tmp/bootstrap.out && cat /tmp/bootstrap.out"
  }

  depends_on = [
    module.lambda_bootstrap
  ]
}
