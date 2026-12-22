# Cloud Run services. The environment of each one is in this table, its size is
# in var.services.
locals {
  service_env = {
    api = {
      PROJECT_ENV                               = local.project_env
      DATABASE_URL                              = local.database_url
      REDIS_HOST                                = google_redis_instance.main.host
      REDIS_PORT                                = tostring(google_redis_instance.main.port)
      JWE_SECRET_KEY                            = var.JWT_SECRET
      FORWARDED_ALLOW_IPS                       = local.api_proxies
      API_PUBLIC_URL                            = local.api_public_url
      CORS_ORIGINS                              = jsonencode([local.web_public_url])
      OAUTH_ALLOWED_WEB_ORIGINS                 = jsonencode([local.web_public_url])
      WEBAUTHN_RP_ID                            = local.web_rp_id
      WEBAUTHN_ORIGINS                          = jsonencode([local.web_public_url])
      WEBAUTHN_ANDROID_SHA256_CERT_FINGERPRINTS = jsonencode(var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS)
      GOOGLE_CLIENT_ID                          = var.GOOGLE_CLIENT_ID
      GOOGLE_CLIENT_SECRET                      = var.GOOGLE_CLIENT_SECRET
      GITHUB_CLIENT_ID                          = var.GITHUB_CLIENT_ID
      GITHUB_CLIENT_SECRET                      = var.GITHUB_CLIENT_SECRET
      FACEBOOK_CLIENT_ID                        = var.FACEBOOK_CLIENT_ID
      FACEBOOK_CLIENT_SECRET                    = var.FACEBOOK_CLIENT_SECRET
      AI_PROVIDER                               = local.ai_provider
      GEMINI_API_KEY                            = var.GOOGLE_AI_API_KEY
      OPENAI_API_KEY                            = var.OPENAI_API_KEY
      STORAGE_BACKEND                           = "gcs"
      GCS_BUCKET_NAME                           = google_storage_bucket.uploads.name
    }
    web = {
      NEXT_PUBLIC_API_URL                     = local.api_public_url
      MOBILE_ANDROID_PACKAGE_NAME             = var.MOBILE_ANDROID_PACKAGE_NAME
      MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS = join(",", var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS)
      MOBILE_APPLE_APP_IDS                    = join(",", var.MOBILE_APPLE_APP_IDS)
    }
    worker = {
      PROJECT_ENV         = local.project_env
      WORKER_INTERNAL_KEY = var.WORKER_INTERNAL_KEY
      # Used only when WORKER_VERIFY_OIDC is turned on.
      WORKER_OIDC_ALLOWED_ACCOUNTS = jsonencode([for name in ["tasks", "pubsub"] : google_service_account.main[name].email])
    }
  }
}

resource "google_cloud_run_v2_service" "main" {
  for_each = local.service_env

  name     = "${local.name_prefix}-${each.key}"
  location = var.region
  ingress  = each.key == "worker" ? "INGRESS_TRAFFIC_INTERNAL_ONLY" : "INGRESS_TRAFFIC_ALL"

  template {
    timeout         = "120s"
    service_account = google_service_account.main[each.key].email

    scaling {
      min_instance_count = var.services[each.key].min_instances
      max_instance_count = var.services[each.key].max_instances
    }

    # The web service only talks to the public API and needs no VPC access.
    dynamic "vpc_access" {
      for_each = each.key == "web" ? [] : [1]
      content {
        network_interfaces {
          network    = google_compute_network.main.id
          subnetwork = google_compute_subnetwork.main.id
        }
        egress = "PRIVATE_RANGES_ONLY"
      }
    }

    containers {
      # Placeholder for the first apply, before the deploy workflow has pushed an
      # image. It listens on PORT and answers 200 on every path, so the probes pass.
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      # apps/api/Dockerfile listens on a fixed port. The other two images use the
      # Cloud Run default.
      ports {
        container_port = each.key == "api" ? 8000 : 8080
      }

      resources {
        limits = {
          cpu    = var.services[each.key].cpu
          memory = var.services[each.key].memory
        }
        cpu_idle          = true
        startup_cpu_boost = true
      }

      dynamic "env" {
        for_each = each.value
        content {
          name  = env.key
          value = env.value
        }
      }

      startup_probe {
        http_get {
          path = each.key == "web" ? "/api/health" : "/health"
        }
        initial_delay_seconds = 5
        period_seconds        = 10
        failure_threshold     = 3
      }

      dynamic "liveness_probe" {
        for_each = each.key == "worker" ? [] : [1]
        content {
          http_get {
            path = each.key == "web" ? "/api/health" : "/health"
          }
          period_seconds    = 30
          failure_threshold = 3
        }
      }
    }
  }

  labels = local.labels

  lifecycle {
    # The deploy workflow owns the image and stamps its own client and labels.
    ignore_changes = [
      client,
      client_version,
      template[0].containers[0].image,
      template[0].labels,
    ]
  }
}

# The API and web are public. Only Cloud Tasks and Pub/Sub may call the worker.
resource "google_cloud_run_v2_service_iam_member" "invoker" {
  for_each = {
    api_public    = ["api", "allUsers"]
    web_public    = ["web", "allUsers"]
    worker_tasks  = ["worker", "serviceAccount:${google_service_account.main["tasks"].email}"]
    worker_pubsub = ["worker", "serviceAccount:${google_service_account.main["pubsub"].email}"]
  }

  location = var.region
  name     = google_cloud_run_v2_service.main[each.value[0]].name
  role     = "roles/run.invoker"
  member   = each.value[1]
}
