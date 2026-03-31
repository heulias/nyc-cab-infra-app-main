# data "aws_subnet" "glue_subnet" {
#   id = var.glue_vpc_subnet_id
# }

# resource "aws_glue_connection" "vpc" {
#   name            = "nyc-cab-glue-vpc"
#   connection_type = "NETWORK"

#   physical_connection_requirements {
#     #
#     availability_zone      = data.aws_subnet.glue_subnet.availability_zone

#     subnet_id              = var.glue_vpc_subnet_id
#     security_group_id_list = [var.glue_security_group_id]
#   }
# }
