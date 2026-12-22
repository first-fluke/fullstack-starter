locals {
  name_prefix = "${var.app_name}-${var.environment}"

  # SQS queues mirror the GCP Cloud Tasks queue tiers (cloudtasks.tf)
  queue_names = ["default", "high-priority", "low-priority"]

  api_url = var.domain != "" ? "https://${var.api_subdomain}.${var.domain}" : "http://${aws_lb.main.dns_name}"
  web_url = var.domain != "" ? "https://${var.domain}" : "http://${aws_lb.main.dns_name}"

  # The apps accept local, staging or prod. A deployed dev stack runs as staging
  # so that it never falls back to the local defaults.
  project_env = var.environment == "prod" ? "prod" : "staging"

  # urlencode() writes a space as "+", which is not decoded in the userinfo part.
  database_url = "postgresql+asyncpg://${var.db_user}:${replace(urlencode(var.DATABASE_PASSWORD), "+", "%20")}@${aws_rds_cluster.main.endpoint}:5432/${var.db_name}?ssl=require"

  # Gemini is the app default. Use OpenAI when only its key is set.
  ai_provider = nonsensitive(var.GOOGLE_AI_API_KEY == "" && var.OPENAI_API_KEY != "") ? "openai" : "gemini"

  # Paths served by the API when it shares one host with the web app.
  api_paths = ["/api/*", "/health", "/health/*", "/docs", "/docs/*"]
}
