# Get current project
data "google_project" "current" {
  project_id = var.project_id
}

resource "google_service_account" "main" {
  for_each = {
    api    = ["API", "API Cloud Run service"]
    web    = ["Web", "Web Cloud Run service"]
    worker = ["Worker", "Worker Cloud Run service"]
    tasks  = ["Cloud Tasks", "Cloud Tasks to invoke Cloud Run"]
    pubsub = ["Pub/Sub", "Pub/Sub to invoke Cloud Run"]
    github = ["GitHub Actions", "GitHub Actions CI/CD"]
  }

  account_id   = "${local.name_prefix}-${each.key}"
  display_name = "${each.value[0]} Service Account"
  description  = "Service account for ${each.value[1]}"
}

resource "google_project_iam_member" "main" {
  for_each = {
    api_storage            = ["api", "roles/storage.objectUser"]
    api_pubsub             = ["api", "roles/pubsub.publisher"]
    api_tasks              = ["api", "roles/cloudtasks.enqueuer"]
    worker_storage         = ["worker", "roles/storage.objectUser"]
    worker_pubsub          = ["worker", "roles/pubsub.publisher"]
    github_artifact_writer = ["github", "roles/artifactregistry.writer"]
    github_run_developer   = ["github", "roles/run.developer"]
    github_sa_user         = ["github", "roles/iam.serviceAccountUser"]
  }

  project = var.project_id
  role    = each.value[1]
  member  = "serviceAccount:${google_service_account.main[each.value[0]].email}"
}

# The API signs download URLs for the uploads bucket with its own identity
resource "google_service_account_iam_member" "api_sign_urls" {
  service_account_id = google_service_account.main["api"].name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "serviceAccount:${google_service_account.main["api"].email}"
}

# Vertex AI Service Identity
# This creates the Vertex AI Service Agent for the project
resource "google_project_service_identity" "vertex_ai" {
  provider = google-beta
  project  = var.project_id
  service  = "aiplatform.googleapis.com"

  depends_on = [google_project_service.apis]
}

# Grant Vertex AI Service Agent access to GCS buckets
# Required for model training, batch prediction, and artifact storage
resource "google_project_iam_member" "vertex_ai_storage" {
  project = var.project_id
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_project_service_identity.vertex_ai.email}"
}
