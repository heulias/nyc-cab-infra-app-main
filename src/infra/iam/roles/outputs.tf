output "github_actions_user_name" {
  value = aws_iam_user.github_actions_nycab.name
}

output "github_actions_access_key_id" {
  value     = aws_iam_access_key.github_actions_nycab.id
  sensitive = true
}

output "github_actions_secret_access_key" {
  value     = aws_iam_access_key.github_actions_nycab.secret
  sensitive = true
}

output "actions_user_name" {
  value = aws_iam_user.github_actions_nycab.name
}

output "glue_job_role_arn" {
  value = aws_iam_role.glue_job_role.arn
}