# GCP Infrastructure

Terraform configuration for GCP infrastructure provisioning. See [`../README.md`](../README.md) for the stack overview and the AWS counterpart at [`../aws/`](../aws/).

## Prerequisites

### Enable Required GCP APIs

Before the first `terraform apply`, enable these APIs in your GCP project:

```bash
gcloud services enable --project=<project-id> \
  artifactregistry.googleapis.com \
  cloudresourcemanager.googleapis.com \
  cloudscheduler.googleapis.com \
  cloudtasks.googleapis.com \
  compute.googleapis.com \
  iam.googleapis.com \
  iamcredentials.googleapis.com \
  pubsub.googleapis.com \
  redis.googleapis.com \
  run.googleapis.com \
  servicenetworking.googleapis.com \
  serviceusage.googleapis.com \
  sqladmin.googleapis.com
```

### Domain Configuration

If you use third-party DNS services (Cloudflare, Route53, etc.), you must map your domains at [Cloud Run Domains](https://console.cloud.google.com/run/domains).

## Images

Terraform owns the Cloud Run services and their settings. The deploy workflow (`.github/workflows/deploy-service.yml`) owns the image.

The first apply does not need a pushed image: each service starts with Google's sample container and shows its page until the deploy workflow runs. Run the API, web and worker deploy workflows after the first apply. Add entries to `schedules` after that, because the sample container accepts scheduled messages without doing anything.

Later applies keep the running image and still apply every other setting, such as environment variables, size and scaling.

## Scheduled jobs

Cloud Scheduler publishes each entry of the `schedules` variable to the Pub/Sub tasks topic. Pub/Sub pushes the payload to `POST /tasks/process` on the worker and sends the message attributes as request headers. The worker's internal key (`WORKER_INTERNAL_KEY`) travels as the `X-Internal-Key` attribute, so anyone who can read the Scheduler jobs or the messages on the tasks and dead-letter topics can read the key.

The worker can also verify Google OIDC tokens. This is off by default and adds to the internal key. To turn it on, add `WORKER_VERIFY_OIDC = "true"` and `WORKER_OIDC_AUDIENCE` to the `worker` entry in `compute.tf`. The audience must match the one in the callers' tokens; Pub/Sub uses the push endpoint URL. The stack already passes the Cloud Tasks and Pub/Sub service accounts as `WORKER_OIDC_ALLOWED_ACCOUNTS`. The worker rejects every other account.

## Usage

```bash
# Initialize
mise //apps/infra:tf gcp init

# Dry-run (dev)
mise //apps/infra:tf gcp plan

# Apply (dev)
mise //apps/infra:tf gcp apply

# Dry-run (prod)
mise //apps/infra:tf gcp plan --prod

# Apply (prod)
mise //apps/infra:tf gcp apply --prod
```
