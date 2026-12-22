# Settings passed to the apps, and the load balancer paths.
# Every provider is mocked and nothing is applied, so no cloud account is needed.
mock_provider "oci" {
  # The configuration reads the first element of these lists.
  mock_data "oci_identity_availability_domains" {
    defaults = {
      availability_domains = [{ compartment_id = "tenancy", id = "ad", name = "ad-1" }]
    }
  }
  mock_data "oci_core_services" {
    defaults = {
      services = [{ cidr_block = "all-services", description = "all", id = "services", name = "all" }]
    }
  }
}

variables {
  github_repository   = "owner/repo"
  DATABASE_PASSWORD   = "p@ss word"
  JWT_SECRET          = "jwt"
  WORKER_INTERNAL_KEY = "internal"
  GOOGLE_AI_API_KEY   = "gemini"

  tenancy_ocid            = "ocid1.tenancy.oc1..test"
  parent_compartment_ocid = "ocid1.tenancy.oc1..test"
}

run "app_settings" {
  command = plan

  assert {
    condition = length(setsubtract(
      ["PROJECT_ENV", "DATABASE_URL", "JWE_SECRET_KEY", "API_PUBLIC_URL", "CORS_ORIGINS", "REDIS_HOST", "GEMINI_API_KEY"],
      keys(local.api_environment)
    )) == 0
    error_message = "The API container misses a setting the API reads."
  }

  assert {
    condition     = length(setsubtract(["PROJECT_ENV", "WORKER_INTERNAL_KEY"], keys(local.worker_environment))) == 0
    error_message = "The worker container misses a setting the worker reads."
  }

  assert {
    condition     = local.api_environment.FORWARDED_ALLOW_IPS == "10.0.0.0/24"
    error_message = "The API must trust only the proxy that adds the client address."
  }

  assert {
    condition     = local.project_env == "staging"
    error_message = "A dev stack must not run the apps in local mode."
  }
}

run "load_balancer_paths" {
  command = plan

  assert {
    condition     = strcontains(oci_load_balancer_load_balancer_routing_policy.http[0].rules[0].condition, "http.request.url.path sw '/api/'")
    error_message = "/api/auth and /api/ai must reach the API."
  }
}
