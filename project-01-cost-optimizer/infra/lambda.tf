data "archive_file" "scanner" {
  type        = "zip"
  output_path = "${path.module}/scanner.zip"

  source {
    content  = file("${path.module}/../main.py")
    filename = "main.py"
  }
  source {
    content  = file("${path.module}/../pricing.py")
    filename = "pricing.py"
  }
  source {
    content  = file("${path.module}/../scanners.py")
    filename = "scanners.py"
  }
  source {
    content  = file("${path.module}/../report.py")
    filename = "report.py"
  }
  source {
    content  = file("${path.module}/../lambda_function.py")
    filename = "lambda_function.py"
  }
}

resource "aws_cloudwatch_log_group" "scanner" {
  name              = "/aws/lambda/cost-optimizer-scanner"
  retention_in_days = 30
}

resource "aws_lambda_function" "scanner" {
  function_name = "cost-optimizer-scanner"
  role          = aws_iam_role.scanner.arn
  runtime       = "python3.13"
  handler       = "lambda_function.lambda_handler"
  timeout       = 300
  memory_size   = 256

  filename         = data.archive_file.scanner.output_path
  source_code_hash = data.archive_file.scanner.output_base64sha256

  environment {
    variables = {
      REPORT_BUCKET = aws_s3_bucket.reports.bucket
    }
  }

  depends_on = [aws_cloudwatch_log_group.scanner]
}
