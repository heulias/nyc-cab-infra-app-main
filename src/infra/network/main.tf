resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr          
  enable_dns_hostnames = true
  enable_dns_support   = true
  tags = { Name = "nyc-cab-vpc" }
}

resource "aws_subnet" "priv_a" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.private_cidr_a 
  availability_zone       = "${var.region}a"
  map_public_ip_on_launch = false
  tags = { Name = "nyc-cab-private-a" }
}

resource "aws_subnet" "priv_b" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.private_cidr_b 
  availability_zone       = "${var.region}b"
  map_public_ip_on_launch = false
  tags = { Name = "nyc-cab-private-b" }
}

resource "aws_route_table" "priv" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "nyc-cab-rt-private" }
}

resource "aws_route_table_association" "a" {
  subnet_id      = aws_subnet.priv_a.id
  route_table_id = aws_route_table.priv.id
}

resource "aws_route_table_association" "b" {
  subnet_id      = aws_subnet.priv_b.id
  route_table_id = aws_route_table.priv.id
}

# 
resource "aws_security_group" "glue" {
  name        = "nyc-cab-glue-sg"
  description = "Glue in VPC to talk only to endpoints"
  vpc_id      = aws_vpc.main.id
  tags        = { Name = "nyc-cab-glue-sg" }
}
