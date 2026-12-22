locals {
  supabase_url = "https://${supabase_project.main.id}.supabase.co"
  api_url      = "https://${vercel_project.api.name}.vercel.app"
  web_domain   = "${vercel_project.web.name}.vercel.app"
  web_origins  = jsonencode(["https://${local.web_domain}"])

  # Supabase only guarantees the transaction pooler URL. Its host also serves
  # session mode on port 5432, which the prepared statements of asyncpg need.
  # urlencode() writes a space as "+", which is not decoded in the userinfo part.
  database_url = replace(replace(replace(
    data.supabase_pooler.main.url["transaction"],
    "/^postgres(ql)?:/", "postgresql+asyncpg:"),
    ":6543/", ":5432/"),
    "[YOUR-PASSWORD]", replace(urlencode(var.supabase_db_password), "+", "%20")
  )

  api_env_vars = {
    PROJECT_ENV    = "prod"
    DATABASE_URL   = "${local.database_url}?ssl=require"
    JWE_SECRET_KEY = var.jwe_secret_key
    # Vercel starts uvicorn behind a local proxy and overwrites X-Forwarded-For.
    FORWARDED_ALLOW_IPS       = "127.0.0.1"
    API_PUBLIC_URL            = local.api_url
    CORS_ORIGINS              = local.web_origins
    OAUTH_ALLOWED_WEB_ORIGINS = local.web_origins
    WEBAUTHN_RP_ID            = local.web_domain
    WEBAUTHN_ORIGINS          = local.web_origins
    SUPABASE_URL              = local.supabase_url
    # B2 speaks the S3 API, so it fills the settings of the MinIO backend.
    MINIO_ENDPOINT   = data.b2_account_info.main.s3_api_url
    MINIO_ACCESS_KEY = b2_application_key.main.application_key_id
    MINIO_SECRET_KEY = b2_application_key.main.application_key
    STORAGE_BUCKET   = b2_bucket.main.bucket_name
  }

  web_env_vars = {
    NEXT_PUBLIC_API_URL      = local.api_url
    NEXT_PUBLIC_SITE_URL     = "https://${local.web_domain}"
    NEXT_PUBLIC_SUPABASE_URL = local.supabase_url
  }

  # vercel provider >= 4.8 requires an explicit `sensitive` on every env var.
  # Only real secrets are marked sensitive (write-only in the Vercel API and
  # dashboard); a team-wide sensitive-env policy may force the rest to true.
  sensitive_env_keys = ["DATABASE_URL", "JWE_SECRET_KEY", "MINIO_SECRET_KEY"]
}
