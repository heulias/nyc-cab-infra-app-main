# Bucket policy: 1) obriga TLS; 2) obriga vir do VPCE de S3
data "aws_iam_policy_document" "bucket" {
  for_each = aws_s3_bucket.this

  # 1) nega tráfego sem TLS
  statement {
    sid     = "DenyInsecureTransport"
    effect  = "Deny"
    actions = ["s3:*"]
    principals { 
        type = "*" 
        identifiers = ["*"] 
    }

    resources = [
      each.value.arn,
      "${each.value.arn}/*"
    ]
    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }

  # 2) nega acessos que não venham do VPCE S3
  # statement {
  #   sid     = "DenyAccessOutsideVpcEndpoint"
  #   effect  = "Deny"
  #   actions = ["s3:*"]
  #   principals { 
  #       type = "*" 
  #       identifiers = ["*"] 
  #   }
    
  #   resources = [
  #     each.value.arn,
  #     "${each.value.arn}/*"
  #   ]
  #   condition {
  #     test     = "StringEquals"
  #     variable = "aws:SourceVpce"
  #     values   = [var.s3_vpc_endpoint_id]
  #   }
  # }
}

resource "aws_s3_bucket_policy" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  policy   = data.aws_iam_policy_document.bucket[each.key].json

  depends_on = [aws_s3_bucket_public_access_block.this]
}
