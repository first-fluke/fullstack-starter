# Keeps stacks applied before the services, service accounts and roles became
# tables: Terraform renames the state entries instead of recreating them.
moved {
  from = google_cloud_run_v2_service.api
  to   = google_cloud_run_v2_service.main["api"]
}

moved {
  from = google_cloud_run_v2_service.web
  to   = google_cloud_run_v2_service.main["web"]
}

moved {
  from = google_cloud_run_v2_service.worker
  to   = google_cloud_run_v2_service.main["worker"]
}

moved {
  from = google_cloud_run_v2_service_iam_member.api_public
  to   = google_cloud_run_v2_service_iam_member.invoker["api_public"]
}

moved {
  from = google_cloud_run_v2_service_iam_member.web_public
  to   = google_cloud_run_v2_service_iam_member.invoker["web_public"]
}

moved {
  from = google_cloud_run_v2_service_iam_member.worker_tasks
  to   = google_cloud_run_v2_service_iam_member.invoker["worker_tasks"]
}

moved {
  from = google_cloud_run_v2_service_iam_member.worker_pubsub
  to   = google_cloud_run_v2_service_iam_member.invoker["worker_pubsub"]
}

moved {
  from = google_service_account.api
  to   = google_service_account.main["api"]
}

moved {
  from = google_service_account.web
  to   = google_service_account.main["web"]
}

moved {
  from = google_service_account.worker
  to   = google_service_account.main["worker"]
}

moved {
  from = google_service_account.tasks
  to   = google_service_account.main["tasks"]
}

moved {
  from = google_service_account.pubsub
  to   = google_service_account.main["pubsub"]
}

moved {
  from = google_service_account.github
  to   = google_service_account.main["github"]
}

moved {
  from = google_project_iam_member.api_storage
  to   = google_project_iam_member.main["api_storage"]
}

moved {
  from = google_project_iam_member.api_pubsub
  to   = google_project_iam_member.main["api_pubsub"]
}

moved {
  from = google_project_iam_member.api_tasks
  to   = google_project_iam_member.main["api_tasks"]
}

moved {
  from = google_project_iam_member.worker_storage
  to   = google_project_iam_member.main["worker_storage"]
}

moved {
  from = google_project_iam_member.worker_pubsub
  to   = google_project_iam_member.main["worker_pubsub"]
}

moved {
  from = google_project_iam_member.github_artifact_writer
  to   = google_project_iam_member.main["github_artifact_writer"]
}

moved {
  from = google_project_iam_member.github_run_developer
  to   = google_project_iam_member.main["github_run_developer"]
}

moved {
  from = google_project_iam_member.github_sa_user
  to   = google_project_iam_member.main["github_sa_user"]
}
