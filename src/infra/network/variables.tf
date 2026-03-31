variable "region"          { type = string }
variable "vpc_cidr"        { type = string }
variable "private_cidr_a"  { type = string }
variable "private_cidr_b"  { type = string }
variable "enable_interface_endpoints" {
  type    = bool
  default = true
}

variable "single_az_only" {
  description = "Usa apenas 1 AZ para endpoints"
  type        = bool
  default     = true
}
