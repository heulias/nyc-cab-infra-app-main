output "workgroup_name" {
  value = aws_athena_workgroup.wg.name
}

output "athena_results_bucket" {
  value = var.athena_results_bucket
}