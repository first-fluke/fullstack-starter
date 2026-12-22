locals {
  name_prefix = "${var.app_name}-${var.environment}"

  # The oci provider has no default_tags — apply these as freeform_tags on
  # every taggable resource (mirrors gcp/locals.tf labels and AWS default_tags)
  common_tags = {
    app         = var.app_name
    environment = var.environment
    managed_by  = "terraform"
  }

  # Queues mirror the GCP Cloud Tasks queue tiers (gcp/cloudtasks.tf) and the
  # AWS SQS trio (aws/sqs.tf)
  queue_names = ["default", "high-priority", "low-priority"]

  # OCIR image coordinates: <region>.ocir.io/<namespace>/<app>/<service>
  ocir_server    = "${var.region}.ocir.io"
  namespace      = data.oci_objectstorage_namespace.main.namespace
  ocir_repo_base = "${local.ocir_server}/${local.namespace}/${var.app_name}"

  api_image    = "${local.ocir_repo_base}/api:latest"
  web_image    = "${local.ocir_repo_base}/web:latest"
  worker_image = "${local.ocir_repo_base}/worker:latest"

  lb_public_ip = [for ip in oci_load_balancer_load_balancer.main.ip_address_details : ip.ip_address if ip.is_public][0]

  api_url = var.domain != "" ? "https://${var.api_subdomain}.${var.domain}" : "http://${local.lb_public_ip}"
  web_url = var.domain != "" ? "https://${var.domain}" : "http://${local.lb_public_ip}"

  # The apps accept local, staging or prod. A deployed dev stack runs as staging
  # so that it never falls back to the local defaults.
  project_env = var.environment == "prod" ? "prod" : "staging"

  # urlencode() writes a space as "+", which is not decoded in the userinfo part.
  database_url = "postgresql+asyncpg://${var.db_user}:${replace(urlencode(var.DATABASE_PASSWORD), "+", "%20")}@${oci_psql_db_system.main.network_details[0].primary_db_endpoint_private_ip}:5432/${var.db_name}?ssl=require"

  # Gemini is the app default. Use OpenAI when only its key is set.
  ai_provider = nonsensitive(var.GOOGLE_AI_API_KEY == "" && var.OPENAI_API_KEY != "") ? "openai" : "gemini"

  # Path prefixes served by the API when it shares one host with the web app.
  api_path_prefixes = ["/api/", "/health", "/docs"]
}

data "oci_objectstorage_namespace" "main" {
  compartment_id = var.tenancy_ocid
}

data "oci_identity_availability_domains" "main" {
  compartment_id = var.tenancy_ocid
}
