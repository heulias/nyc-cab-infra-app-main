variable "glue_version"           { 
  type = string 
  default = "4.0" 
}

variable "glue_worker_type"       { 
  type = string
  default = "G.1X" 
  }

variable "glue_number_of_workers" { 
  type = number
  default = 2 
  }


variable "glue_role_arn" {
  type = string
}

# variable "glue_vpc_subnet_id"     { 
#   type = string 

# }

# variable "glue_security_group_id" { 
#   type = string 
# }

variable "spark_ui_logs_bucket" {
  description = "Bucket S3 para armazenar event logs do Spark UI"
  type        = string
}
variable "spark_ui_logs_prefix" {
  description = "Prefixo base para event logs do Spark UI"
  type        = string
  default     = "spark-ui-logs"
}

variable "account_id" {
  type = string
}