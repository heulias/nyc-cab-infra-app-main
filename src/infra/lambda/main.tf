data "aws_iam_policy_document" "lambda_assume" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}


resource "aws_iam_role" "lambda_exec" {
  name               = "${var.lambda_function_name}-exec"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

data "aws_iam_policy_document" "lambda_policy" {
  statement {
    sid     = "Logs"
    actions = ["logs:CreateLogGroup","logs:CreateLogStream","logs:PutLogEvents"]
    resources = ["arn:aws:logs:*:*:*"]
  }
  statement {
    sid     = "StartStateMachine"
    actions = ["states:StartExecution"]
    resources = [var.stf_arn]
  }
}

resource "aws_iam_policy" "lambda_policy" {
  name   = "${var.lambda_function_name}-policy"
  policy = data.aws_iam_policy_document.lambda_policy.json
}

resource "aws_iam_role_policy_attachment" "lambda_attach" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = aws_iam_policy.lambda_policy.arn
}

data "archive_file" "lambda_package" {
  type        = "zip"
  source_dir  = "${path.module}/../../app/lambda/src"
  output_path = "${path.module}/../../app/lambda.zip"
}

resource "aws_lambda_function" "lambda_handler" {
  function_name = var.lambda_function_name
  role          =  aws_iam_role.lambda_exec.arn
  runtime       = "python3.11"
  handler       = "lambda_handler.handler" 
  filename      = data.archive_file.lambda_package.output_path
  timeout       = 15
  environment {
    variables = {
      STATE_MACHINE_ARN = var.stf_arn
    }
  }
}

resource "aws_cloudwatch_log_group" "lambda_handler" {
  name              = "/aws/lambda/${aws_lambda_function.lambda_handler.function_name}"
  retention_in_days = 14
}

resource "aws_lambda_permission" "allow_s3_invoke" {
  statement_id  = "AllowS3Invoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.lambda_handler.function_name
  principal     = "s3.amazonaws.com"
  source_arn    = "arn:aws:s3:::${var.transient_bucket_name}"
}

resource "aws_s3_bucket_notification" "transient_events" {
  bucket = var.transient_bucket_name

  lambda_function {
    lambda_function_arn = aws_lambda_function.lambda_handler.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "yellow/"
  }
  lambda_function {
    lambda_function_arn = aws_lambda_function.lambda_handler.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "green/"
  }
  lambda_function {
    lambda_function_arn = aws_lambda_function.lambda_handler.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "nyc_zones/"
  }

  lambda_function {
    lambda_function_arn = aws_lambda_function.lambda_handler.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "fhv/"
  }

  depends_on = [aws_lambda_permission.allow_s3_invoke]
}
