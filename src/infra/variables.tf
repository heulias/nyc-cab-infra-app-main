variable "buckets" {
  description = "Creating bucktets with eventbridge notifications enabled or not"
  type = list(object({
    name          = string
    enable_events = bool
  }))

}

variable stf_arn {
  description = "ARN do step functions"
  type        = string
}

variable "transient_bucket_name" {
  description = "Nome do bucket S3 transitório"
  type        = string
  

}

variable "lambda_function_name" {
  description = "Nome da função Lambda"
  type        = string
  
}

variable "region"         { 
  type = string 
}

variable "vpc_cidr"       { 
  type = string 
}

variable "private_cidr_a" { 
  type = string 
}

variable "private_cidr_b" { 
  type = string 
}

variable "account_id" {
  description = "AWS account id (passed from CI via TF_VAR_account_id)"
  type        = string
}
