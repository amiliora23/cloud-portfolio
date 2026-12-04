data "aws_iam_policy_document" "lambda_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "scanner" {
  name               = "cost-optimizer-scanner"
  assume_role_policy = data.aws_iam_policy_document.lambda_trust.json

  tags = {
    Project = "cost-optimizer"
  }
}

data "aws_iam_policy_document" "scanner_permissions" {
  statement {
    sid = "ReadResources"
    actions = [
      "ec2:DescribeVolumes",
      "ec2:DescribeAddresses",
      "ec2:DescribeRegions",
    ]
    resources = ["*"]
  }

  statement {
    sid       = "ReadPrices"
    actions   = ["pricing:GetProducts"]
    resources = ["*"]
  }

  statement {
    sid       = "WriteReports"
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.reports.arn}/*"]
  }
}

resource "aws_iam_role_policy" "scanner" {
  name   = "scanner-permissions"
  role   = aws_iam_role.scanner.id
  policy = data.aws_iam_policy_document.scanner_permissions.json
}

resource "aws_iam_role_policy_attachment" "logs" {
  role       = aws_iam_role.scanner.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}
