variable "buckets" {
  description = "Buckets a criar; enable_events habilita integração com EventBridge"
  type = list(object({
    name          = string
    enable_events = bool
  }))
}

# #
# variable "s3_vpc_endpoint_id" {
#   description = "aws_vpc_endpoint.s3.id do módulo de network"
#   type        = string
# }

#
variable "enable_versioning" {
  type    = bool
  default = true
}
