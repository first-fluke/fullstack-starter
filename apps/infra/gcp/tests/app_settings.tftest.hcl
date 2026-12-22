# What the stack hands to the apps. Providers are mocked and every run is a
# plan, so no credentials are needed.

mock_provider "google" {}
mock_provider "google-beta" {}

# Computed values are unknown in a plan. These are the ones the assertions need.
override_resource {
  target          = google_sql_database_instance.main
  override_during = plan
  values          = { private_ip_address = "10.1.0.3" }
}

override_resource {
  target          = google_redis_instance.main
  override_during = plan
  values          = { host = "10.1.0.4", port = 6379 }
}

override_resource {
  target          = google_cloud_run_v2_service.main["worker"]
  override_during = plan
  values          = { uri = "https://worker.example" }
}

override_resource {
  target          = google_service_account.main["tasks"]
  override_during = plan
  values          = { email = "tasks@test-project.iam.gserviceaccount.com" }
}

override_resource {
  target          = google_service_account.main["pubsub"]
  override_during = plan
  values          = { email = "pubsub@test-project.iam.gserviceaccount.com" }
}

override_resource {
  target          = google_compute_global_address.main
  override_during = plan
  values          = { address = "198.51.100.5" }
}

variables {
  project_id          = "test-project"
  github_repository   = "owner/repo"
  DATABASE_PASSWORD   = "p@ss word"
  JWT_SECRET          = "jwt-secret"
  WORKER_INTERNAL_KEY = "internal-key"
  schedules = {
    daily = {
      schedule_expression = "0 3 * * *"
      payload             = "{\"task_type\":\"analysis\",\"text\":\"daily report\"}"
    }
  }
}

run "dev_with_openai_key" {
  command = plan

  variables {
    OPENAI_API_KEY = "openai-key"
  }

  assert {
    condition = { for e in google_cloud_run_v2_service.main["api"].template[0].containers[0].env : e.name => e.value if contains(["PROJECT_ENV", "DATABASE_URL", "GCS_BUCKET_NAME"], e.name) } == {
      PROJECT_ENV     = "staging"
      DATABASE_URL    = "postgresql+asyncpg://app:p%40ss%20word@10.1.0.3:5432/app"
      GCS_BUCKET_NAME = "test-project-fullstack-starter-dev-uploads"
    }
    error_message = "The API must get its environment, database and bucket under the names it reads."
  }

  assert {
    condition = { for e in google_cloud_run_v2_service.main["worker"].template[0].containers[0].env : e.name => e.value } == {
      PROJECT_ENV         = "staging"
      WORKER_INTERNAL_KEY = "internal-key"
      WORKER_OIDC_ALLOWED_ACCOUNTS = jsonencode([
        "tasks@test-project.iam.gserviceaccount.com",
        "pubsub@test-project.iam.gserviceaccount.com",
      ])
    }
    error_message = "The worker must get its environment, internal key and allowed callers."
  }

  assert {
    condition = { for e in google_cloud_run_v2_service.main["api"].template[0].containers[0].env : e.name => e.value if contains(["AI_PROVIDER", "OPENAI_API_KEY"], e.name) } == {
      AI_PROVIDER    = "openai"
      OPENAI_API_KEY = "openai-key"
    }
    error_message = "The API must use OpenAI when only its key is set."
  }

  assert {
    condition = { for name, service in google_cloud_run_v2_service.main : name => service.template[0].containers[0].ports[0].container_port } == {
      api    = 8000
      web    = 8080
      worker = 8080
    }
    error_message = "Cloud Run must use the port that each image listens on."
  }

  assert {
    condition     = alltrue([for service in google_cloud_run_v2_service.main : service.template[0].containers[0].image == "us-docker.pkg.dev/cloudrun/container/hello"])
    error_message = "The first apply must use an image that exists before anything was pushed."
  }

  assert {
    condition     = google_pubsub_subscription.worker.push_config[0].push_endpoint == "https://worker.example/tasks/process"
    error_message = "Pub/Sub must push to a path that the worker serves."
  }

  assert {
    condition     = google_pubsub_subscription.worker.push_config[0].no_wrapper[0].write_metadata
    error_message = "Pub/Sub must send message attributes as request headers."
  }

  assert {
    condition     = google_cloud_scheduler_job.main["daily"].pubsub_target[0].attributes["X-Internal-Key"] == "internal-key"
    error_message = "Scheduled messages must carry the internal key."
  }

  assert {
    condition     = google_cloud_scheduler_job.main["daily"].pubsub_target[0].attributes["Content-Type"] == "application/json"
    error_message = "Scheduled messages must carry the content type."
  }

  assert {
    condition     = local.api_proxies == "169.254.0.0/16"
    error_message = "Without a domain, only Cloud Run itself is in front of the API."
  }
}

run "prod_with_gemini_key" {
  command = plan

  variables {
    environment       = "prod"
    domain            = "example.com"
    GOOGLE_AI_API_KEY = "gemini-key"
    OPENAI_API_KEY    = "openai-key"
  }

  assert {
    condition     = local.api_proxies == "169.254.0.0/16,198.51.100.5"
    error_message = "The load balancer appends its own address after the client, so the API must skip it."
  }

  assert {
    condition = { for e in google_cloud_run_v2_service.main["api"].template[0].containers[0].env : e.name => e.value if contains(["PROJECT_ENV", "AI_PROVIDER", "GEMINI_API_KEY"], e.name) } == {
      PROJECT_ENV    = "prod"
      AI_PROVIDER    = "gemini"
      GEMINI_API_KEY = "gemini-key"
    }
    error_message = "Production must run as prod and prefer Gemini when its key is set."
  }
}
