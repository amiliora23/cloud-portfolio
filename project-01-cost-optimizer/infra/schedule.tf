resource "aws_cloudwatch_event_rule" "weekly" {
  name                = "cost-optimizer-weekly"
  description         = "Runs the cost optimizer every Monday"
  schedule_expression = "cron(0 14 ? * MON *)"
}

resource "aws_cloudwatch_event_target" "scanner" {
  rule = aws_cloudwatch_event_rule.weekly.name
  arn  = aws_lambda_function.scanner.arn
}

resource "aws_lambda_permission" "eventbridge" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.scanner.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.weekly.arn
}
