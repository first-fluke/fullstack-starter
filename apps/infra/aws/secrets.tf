# App secrets, one JSON document keyed by the environment variable the apps read.
# ECS resolves them through the execution role when a task starts (ecs.tf), so a
# changed value needs a new deployment.
resource "aws_secretsmanager_secret" "app" {
  name                    = "${local.name_prefix}-app"
  recovery_window_in_days = var.environment == "prod" ? 30 : 0

  tags = { Name = "${local.name_prefix}-app" }
}

resource "aws_secretsmanager_secret_version" "app" {
  secret_id = aws_secretsmanager_secret.app.id
  secret_string = jsonencode({
    DATABASE_URL           = local.database_url
    JWT_SECRET             = var.JWT_SECRET
    JWE_SECRET_KEY         = var.JWT_SECRET
    WORKER_INTERNAL_KEY    = var.WORKER_INTERNAL_KEY
    GOOGLE_CLIENT_SECRET   = var.GOOGLE_CLIENT_SECRET
    GITHUB_CLIENT_SECRET   = var.GITHUB_CLIENT_SECRET
    FACEBOOK_CLIENT_SECRET = var.FACEBOOK_CLIENT_SECRET
    GEMINI_API_KEY         = var.GOOGLE_AI_API_KEY
    OPENAI_API_KEY         = var.OPENAI_API_KEY
    ANTHROPIC_API_KEY      = var.ANTHROPIC_API_KEY
  })
}
