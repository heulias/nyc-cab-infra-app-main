output "vpc_id"              { value = aws_vpc.main.id }
output "private_subnet_ids"  { value = [aws_subnet.priv_a.id, aws_subnet.priv_b.id] }
output "glue_sg_id"          { value = aws_security_group.glue.id }
output "vpce_s3_id"          { value = aws_vpc_endpoint.s3.id }
