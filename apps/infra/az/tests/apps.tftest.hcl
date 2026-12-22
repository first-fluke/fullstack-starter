# Settings passed to the apps. Container Apps gives the API its own host, so there are
# no load balancer paths to check.
# Every provider is mocked and nothing is applied, so no cloud account is needed.
mock_provider "azurerm" {}
mock_provider "azuread" {}

variables {
  github_repository   = "owner/repo"
  DATABASE_PASSWORD   = "p@ss word"
  JWT_SECRET          = "jwt"
  WORKER_INTERNAL_KEY = "internal"
  GOOGLE_AI_API_KEY   = "gemini"
}

# Known at plan time so the database URL can be compared. The provider parses the id.
override_resource {
  target          = azurerm_postgresql_flexible_server.main
  override_during = plan
  values = {
    fqdn = "db.internal"
    id   = "/subscriptions/12345678-1234-9876-4563-123456789012/resourceGroups/rg/providers/Microsoft.DBforPostgreSQL/flexibleServers/db"
  }
}

run "app_settings" {
  command = plan

  assert {
    condition = length(setsubtract(
      ["PROJECT_ENV", "DATABASE_URL", "JWE_SECRET_KEY", "API_PUBLIC_URL", "CORS_ORIGINS", "REDIS_HOST", "AZURE_STORAGE_ACCOUNT_NAME", "GEMINI_API_KEY"],
      concat(keys(local.api_environment), keys(local.api_secrets))
    )) == 0
    error_message = "The API container misses a setting the API reads."
  }

  assert {
    condition = length(setsubtract(
      ["PROJECT_ENV", "WORKER_INTERNAL_KEY"],
      concat(keys(local.backend_environment), keys(local.worker_secrets))
    )) == 0
    error_message = "The worker container misses a setting the worker reads."
  }

  assert {
    condition     = !contains(keys(local.api_secrets), "OPENAI_API_KEY")
    error_message = "Container Apps rejects empty secrets, so unset ones must be left out."
  }

  assert {
    condition     = local.api_environment.FORWARDED_ALLOW_IPS == "100.100.0.0/16"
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
