terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region  = "us-east-2"
  profile = "myaws"
}

data "aws_caller_identity" "current" {}

resource "aws_s3_bucket" "reports" {
  bucket = "cost-optimizer-reports-${data.aws_caller_identity.current.account_id}"

  tags = {
    Name    = "cost-optimizer-reports"
    Project = "cost-optimizer"
  }
}

resource "aws_s3_bucket_public_access_block" "reports" {
  bucket = aws_s3_bucket.reports.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

output "reports_bucket_name" {
  value = aws_s3_bucket.reports.bucket
}
