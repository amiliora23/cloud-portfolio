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

resource "aws_ebs_volume" "idle_small" {
  availability_zone = "us-east-2a"
  size              = 5
  type              = "gp3"

  tags = {
    Name    = "idle-volume-small"
    Purpose = "cost-optimizer-test"
  }
}

resource "aws_ebs_volume" "idle_large" {
  availability_zone = "us-east-2b"
  size              = 20
  type              = "gp3"

  tags = {
    Name    = "idle-volume-large"
    Purpose = "cost-optimizer-test"
  }
}

resource "aws_eip" "idle_ip" {
  domain = "vpc"

  tags = {
    Name    = "idle-ip"
    Purpose = "cost-optimizer-test"
  }
}
