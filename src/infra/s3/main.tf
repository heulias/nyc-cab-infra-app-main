locals {

  buckets_by_name = { for b in var.buckets : b.name => b }
}

resource "aws_s3_bucket" "this" {
  for_each      = local.buckets_by_name
  bucket        = each.key
  force_destroy = true
}

# Ownership: desliga ACLs
resource "aws_s3_bucket_ownership_controls" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

# Bloqueia acesso público
resource "aws_s3_bucket_public_access_block" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true

  depends_on = [aws_s3_bucket_ownership_controls.this]
}

resource "aws_s3_bucket_server_side_encryption_configuration" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_versioning" "this" {
  for_each = aws_s3_bucket.this
  bucket   = each.value.id
  versioning_configuration {
    status = var.enable_versioning ? "Enabled" : "Suspended"
  }
}
# EventBridge (somente para os buckets com enable_events = true)
resource "aws_s3_bucket_notification" "eventbridge" {
  for_each = {
    for name, cfg in local.buckets_by_name : name => cfg
    if cfg.enable_events
  }
  bucket = aws_s3_bucket.this[each.key].id
  eventbridge  = true

  # 
  depends_on = [aws_s3_bucket_policy.this]
}
