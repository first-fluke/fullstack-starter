locals {
  name_prefix = "${var.app_name}-${var.environment}"

  labels = {
    app         = var.app_name
    environment = var.environment
    managed_by  = "terraform"
  }

  registry = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.main.repository_id}"

  api_public_url = var.domain != "" ? "https://${var.api_subdomain}.${var.domain}" : var.API_PUBLIC_URL
  web_public_url = var.domain != "" ? "https://${var.domain}" : var.WEB_PUBLIC_URL
  web_rp_id      = var.domain != "" ? var.domain : var.WEBAUTHN_RP_ID

  # Cloud Run connects to the container from a link-local address and appends the
  # client to X-Forwarded-For. The load balancer adds its own address after that.
  api_proxies = join(",", concat(["169.254.0.0/16"], google_compute_global_address.main[*].address))

  # The apps accept local, staging or prod. A deployed dev stack runs as staging
  # so that it never falls back to the local defaults.
  project_env = var.environment == "prod" ? "prod" : "staging"

  # urlencode() writes a space as "+", which is not decoded in the userinfo part.
  database_url = "postgresql+asyncpg://${var.db_user}:${replace(urlencode(var.DATABASE_PASSWORD), "+", "%20")}@${google_sql_database_instance.main.private_ip_address}:5432/${var.db_name}"

  # Gemini is the app default. Use OpenAI when only its key is set.
  ai_provider = var.GOOGLE_AI_API_KEY == "" && var.OPENAI_API_KEY != "" ? "openai" : "gemini"
}
