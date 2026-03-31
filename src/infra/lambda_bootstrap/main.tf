terraform {
  required_providers {
    aws     = { source = "hashicorp/aws", version = ">= 5.0" }
    archive = { source = "hashicorp/archive", version = ">= 2.4.0" }
  }
}

locals {
  src_dir  = "${path.module}/../../app/lambda_bootstrap/src"
  zip_path = "${path.module}/.build/lambda_bootstrap.zip"
}

data "archive_file" "zip" {
  type        = "zip"
  source_dir  = local.src_dir
  output_path = local.zip_path
}

data "aws_iam_policy_document" "lambda_assume" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

resource "aws_iam_role" "lambda_exec" {
  name               = "${var.lambda_name}-exec"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

data "aws_iam_policy_document" "inline" {
  # CloudWatch Logs
  statement {
    sid       = "CWLogs"
    actions   = ["logs:CreateLogGroup","logs:CreateLogStream","logs:PutLogEvents"]
    resources = ["*"]
  }

  # Athena
  statement {
    sid       = "AthenaRun"
    actions   = ["athena:StartQueryExecution","athena:GetQueryExecution"]
    resources = ["*"]
  }

  statement {
    sid     = "S3ListAndLocation"
    actions = ["s3:ListBucket", "s3:GetBucketLocation"]
    resources = ["arn:aws:s3:::${var.athena_results_bucket}"]
  }

statement {
  sid     = "S3ListDataBuckets"
  actions = ["s3:ListBucket", "s3:GetBucketLocation"]
  resources = ["*"]
}

statement {
  sid     = "S3RWDataBuckets"
  actions = [
    "s3:GetObject",
    "s3:PutObject",
    "s3:DeleteObject"
  ]
  resources = ["*"]
}

  statement {
    sid     = "S3ObjectsRW"
    actions = ["s3:PutObject", "s3:GetObject"]
    resources = ["arn:aws:s3:::${var.athena_results_bucket}/*"]
  }

  statement {
    sid     = "GlueCatalogWrite"
    actions = [
      "glue:CreateDatabase",
      "glue:GetDatabases",
      "glue:GetDatabase",
      "glue:GetTable",
      "glue:UpdateDatabase",
      "glue:DeleteDatabase"
    ]
    resources = [
      "arn:aws:glue:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:catalog"
    ]
  }

  statement {
    sid     = "GlueDatabaseLevel"
    actions = [
      "glue:GetDatabase",
      "glue:GetDatabases",
      "glue:GetTable",
      "glue:CreateTable",
      "glue:CreateDatabase",  
      "glue:UpdateDatabase",
      "glue:DeleteDatabase"
    ]
    resources = [
      "arn:aws:glue:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:database/*"
    ]
  }

  statement {
    sid     = "GlueTableLevel"
    actions = [
      "glue:GetTable",
      "glue:GetTables",
      "glue:UpdateTable",
      "glue:DeleteTable"
    ]
    resources = [
      "arn:aws:glue:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:table/*/*"
    ]
  }
}
# ----------------------------------------------------------

resource "aws_iam_role_policy" "inline" {
  role   = aws_iam_role.lambda_exec.id
  policy = data.aws_iam_policy_document.inline.json
}

resource "aws_iam_role_policy_attachment" "glue_service_role" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSGlueServiceRole"
}
resource "aws_lambda_function" "bootstrap" {
  function_name = var.lambda_name
  role          = aws_iam_role.lambda_exec.arn
  handler       = "lambda_handler.handler"  
  runtime       = "python3.12"
  filename      = data.archive_file.zip.output_path
  timeout       = 180
  memory_size   = 256
  architectures = ["x86_64"]

  environment {
    variables = {
      ATHENA_WORKGROUP = var.athena_workgroup_name
      AWS_ACCOUNT_ID   = data.aws_caller_identity.current.account_id
      SOR_DB           = var.sor_db
      SOT_DB           = var.sot_db
      WAREHOUSE_SOR    = var.warehouse_sor
      WAREHOUSE_SOT    = var.warehouse_sot
      SOR_LOCATION  = "s3://${var.sor_bucket}/"
      SOT_LOCATION  = "s3://${var.sot_bucket}/"
      SPEC_LOCATION = "s3://${var.spec_bucket}/"
    }
  }

  depends_on = [
    aws_iam_role_policy.inline,
    aws_iam_role_policy_attachment.glue_service_role
  ]
}
