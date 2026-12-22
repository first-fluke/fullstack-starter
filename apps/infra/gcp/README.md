# GCP Infrastructure

Terraform configuration for GCP infrastructure provisioning. See [`../README.md`](../README.md) for the stack overview and the AWS counterpart at [`../aws/`](../aws/).

## Prerequisites

### Enable Required GCP APIs

Before running `terraform apply`, enable the following APIs in your GCP project:

- [Compute Engine API](https://console.cloud.google.com/apis/api/compute.googleapis.com/metrics)
- [Cloud Run API](https://console.cloud.google.com/apis/library/run.googleapis.com)
- [Cloud Tasks API](https://console.cloud.google.com/apis/library/cloudtasks.googleapis.com)
- [IAM Service Account Credentials API](https://console.cloud.google.com/marketplace/product/google/iamcredentials.googleapis.com)
- [Service Networking API](https://console.cloud.google.com/apis/api/servicenetworking.googleapis.com/metrics)

### Domain Configuration

If you use third-party DNS services (Cloudflare, Route53, etc.), you must map your domains at [Cloud Run Domains](https://console.cloud.google.com/run/domains).

## Scheduled jobs

Cloud Scheduler publishes each entry of the `schedules` variable to the Pub/Sub tasks topic. Pub/Sub pushes the payload to `POST /tasks/process` on the worker and sends the message attributes as request headers. The worker's internal key (`WORKER_INTERNAL_KEY`) travels as the `X-Internal-Key` attribute, so anyone who can read the Scheduler jobs or the messages on the tasks and dead-letter topics can read the key.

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
