resource "aws_iam_role" "glue_job_role" {
  name = "nyc-cab-glue-batch-job-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Action = "sts:AssumeRole",
      Effect = "Allow",
      Principal = { Service = "glue.amazonaws.com" }
    }]
  })
}

resource "aws_iam_policy" "glue_job_policy" {
  name   = "nyc-cab-glue-batch-job-policy"
  policy = templatefile("${path.module}/../policies/glue_job_policy.json", {
  })
}

resource "aws_iam_role_policy_attachment" "glue_attach" {
  role       = aws_iam_role.glue_job_role.name
  policy_arn = aws_iam_policy.glue_job_policy.arn
}
