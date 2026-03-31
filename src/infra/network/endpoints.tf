locals {
  interface_services = var.enable_interface_endpoints ? toset(["glue", "logs", "sts"]) : toset([])
  interface_subnets  = var.single_az_only ? [aws_subnet.priv_a.id] : [aws_subnet.priv_a.id, aws_subnet.priv_b.id]
}

# S3: Gateway endpoint (sem custo por hora)
resource "aws_vpc_endpoint" "s3" {
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [aws_route_table.priv.id]
  tags              = { Name = "vpce-s3" }
}

# SG usado pelos endpoints de Interface
resource "aws_security_group" "endpoints" {
  name        = "nyc-cab-endpoints-sg"
  description = "Security group for VPC Interface Endpoints"
  vpc_id      = aws_vpc.main.id

  # egress liberado (os ENIs dos endpoints precisam responder)
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "nyc-cab-endpoints-sg" }
}

# Permite tráfego HTTPS *apenas* do SG dos workers Glue -> endpoints
resource "aws_vpc_security_group_ingress_rule" "endpoints_from_glue_https" {
  security_group_id            = aws_security_group.endpoints.id
  referenced_security_group_id = aws_security_group.glue.id
  ip_protocol                  = "tcp"
  from_port                    = 443
  to_port                      = 443
}

# Regras de egress: workers Glue -> endpoints (HTTPS)
resource "aws_vpc_security_group_egress_rule" "glue_https" {
  security_group_id = aws_security_group.glue.id
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = aws_vpc.main.cidr_block
}

# 
resource "aws_vpc_endpoint" "interfaces" {
  for_each            = local.interface_services
  vpc_id              = aws_vpc.main.id
  service_name        = "com.amazonaws.${var.region}.${each.key}"
  vpc_endpoint_type   = "Interface"
  private_dns_enabled = true
  subnet_ids          = local.interface_subnets         
  security_group_ids  = [aws_security_group.endpoints.id]
  tags                = { Name = "vpce-${each.key}" }
}
