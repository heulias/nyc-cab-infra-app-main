resource "aws_iam_user" "github_actions_nycab" {
  name = "nycab-actions-user"
}

resource "aws_iam_policy" "github_actions_nycab_policy_v2" {
  name   = "nycab-actions-user-policy"
  policy = file("${path.module}/../policies/terraform_deploy_policy.json")
}

resource "aws_iam_user_policy_attachment" "github_actions_nycab_attach_v2" {
  user       = aws_iam_user.github_actions_nycab.name
  policy_arn = aws_iam_policy.github_actions_nycab_policy_v2.arn
}

resource "aws_iam_access_key" "github_actions_nycab" {
  user = aws_iam_user.github_actions_nycab.name
}