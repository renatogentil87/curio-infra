output "dashboard_name" {
  value = aws_cloudwatch_dashboard.this.dashboard_name
}

output "dashboard_arn" {
  value = aws_cloudwatch_dashboard.this.dashboard_arn
}

output "slack_webhook" {
  value = "/shopflow/config/slack-webhook-url"
}

output "prod_slack_webhook" {
  value = "/curio/config/slack-webhook-url"
}