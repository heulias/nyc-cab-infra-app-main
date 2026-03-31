variable "lambda_function_name" {
  description = "Nome da função Lambda"
  type        = string
}

variable "lambda_runtime" {
  description = "Runtime da Lambda"
  type        = string
  default     = "python3.11"
}

variable "lambda_handler" {
  description = "Handler da função Lambda"
  type        = string
  default     = "handler.lambda_handler"
}

variable "stf_arn" {
  description = "ARN do step functions"
  type        = string
}

variable "transient_bucket_name" {
  description = "Nome do bucket S3 transitório"
  type        = string
}

