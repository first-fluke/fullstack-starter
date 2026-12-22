# Settings passed to the apps, and the load balancer paths.
# Every provider is mocked and nothing is applied, so no cloud account is needed.
mock_provider "aws" {}

variables {
  github_repository   = "owner/repo"
  DATABASE_PASSWORD   = "p@ss word"
  JWT_SECRET          = "jwt"
  WORKER_INTERNAL_KEY = "internal"
  GOOGLE_AI_API_KEY   = "gemini"
}

# Known at plan time so the database URL can be compared.
override_resource {
  target          = aws_rds_cluster.main
  override_during = plan
  values          = { endpoint = "db.internal" }
}

run "app_settings" {
  command = plan

  assert {
    condition = length(setsubtract(
      ["PROJECT_ENV", "DATABASE_URL", "JWE_SECRET_KEY", "API_PUBLIC_URL", "CORS_ORIGINS", "REDIS_HOST", "GEMINI_API_KEY", "STORAGE_BACKEND", "STORAGE_BUCKET", "AWS_REGION"],
      concat(local.api_environment[*].name, local.api_secrets[*].name)
    )) == 0
    error_message = "The API task misses a setting the API reads."
  }

  assert {
    condition = length(setsubtract(
      ["PROJECT_ENV", "WORKER_INTERNAL_KEY"],
      concat(local.backend_environment[*].name, local.worker_secrets[*].name)
    )) == 0
    error_message = "The worker task misses a setting the worker reads."
  }

  assert {
    condition     = one([for e in local.api_environment : e.value if e.name == "FORWARDED_ALLOW_IPS"]) == "10.0.0.0/24,10.0.1.0/24"
    error_message = "The API must trust only the proxy that adds the client address."
  }

  assert {
    condition     = local.project_env == "staging"
    error_message = "A dev stack must not run the apps in local mode."
  }

  assert {
    condition     = nonsensitive(local.database_url) == "postgresql+asyncpg://app:p%40ss%20word@db.internal:5432/app?ssl=require"
    error_message = "DATABASE_URL must be an asyncpg URL with an encoded password."
  }
}

run "load_balancer_paths" {
  command = plan

  assert {
    condition     = contains(flatten([for c in aws_lb_listener_rule.api_http[0].condition : [for p in c.path_pattern : tolist(p.values)]]), "/api/*")
    error_message = "/api/auth and /api/ai must reach the API."
  }
}
