
resource "aws_iam_role" "sfn_exec" {
  name               = "nyc-cab-sfn-exec"
  assume_role_policy = file("${path.module}/../iam/policies/stepfunction_assume_role.json")
}

resource "aws_iam_role_policy" "sfn_exec_policy" {
  name   = "nyc-cab-sfn-exec-policy"
  role   = aws_iam_role.sfn_exec.id
  policy = file("${path.module}/../iam/policies/state_machine_execution_policy.json")
}

locals {
  ingestion_definition = templatefile("${path.module}/stf_definition.asl.json", {
    glue_job_ingestion = var.glue_job_ingestion
    glue_job_harmonization  = var.glue_job_harmonization
    glue_job_build_spec    = var.glue_job_build_spec
    account_id              = var.account_id
  })
  ingestion_sha = sha1(local.ingestion_definition)
}

resource "aws_sfn_state_machine" "batch_workflows" {   
  name = "nyc-cab-batch-workflows"
  role_arn   = aws_iam_role.sfn_exec.arn
  type       = "STANDARD"
  definition = local.ingestion_definition

}
