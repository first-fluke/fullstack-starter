# Infrastructure

Terraform configurations for provisioning the fullstack-starter stack. Each cloud target lives in its own self-contained root module — pick one (or run several side by side for different environments).

## Stacks

| Directory | Target | Best for |
|-----------|--------|----------|
| [`gcp/`](./gcp/) | GCP — Cloud Run, Cloud SQL, Memorystore, Cloud Tasks, Pub/Sub, GCS, Cloud CDN | Serverless-first, scale-to-zero workloads |
| [`aws/`](./aws/) | AWS — ECS Fargate, Aurora PostgreSQL, ElastiCache, SQS/SNS, S3, CloudFront, SES | Container-first, AWS-native shops |
| [`az/`](./az/) | Azure — Container Apps, PostgreSQL Flexible Server, Azure Cache for Redis, Service Bus, Blob Storage, Front Door | Azure-native shops, KEDA-based scaling |
| [`oci/`](./oci/) | Oracle Cloud — Container Instances, Database with PostgreSQL, OCI Cache, OCI Queue, Object Storage, LB + WAF | Generous free tier, cost-sensitive deployments |
| [`freemium/`](./freemium/) | Vercel + Supabase + Backblaze B2 | Zero-cost prototypes and side projects |
| [`vm/`](./vm/) | GCP — one Compute Engine VM running PostgreSQL, Redis, API, Web and Worker under Docker Compose behind host nginx with Let's Encrypt (Terraform + Ansible) | Lowest fixed cost for stateful small products; one box, no managed services |

### Service mapping

| Component | `gcp/` | `aws/` | `az/` | `oci/` | `vm/` |
|-----------|--------|--------|-------|--------|-------|
| API / Web / Worker | Cloud Run | ECS Fargate | Container Apps | Container Instances (fixed counts) | Docker Compose on one Compute Engine VM |
| Container registry | Artifact Registry | ECR | ACR | OCIR | Artifact Registry (deploy by digest) |
| Database (PostgreSQL 16) | Cloud SQL | Aurora | PostgreSQL Flexible Server | Database with PostgreSQL | `postgres:16-alpine` container on a dedicated persistent disk |
| Cache (Redis 7) | Memorystore | ElastiCache | Azure Cache for Redis | OCI Cache | `redis:7-alpine` container (optional) |
| Task queues | Cloud Tasks (default / high / low priority) | SQS (default / high-priority / low-priority + DLQ) | Service Bus subscriptions (SQL filter + DLQ) | OCI Queue ×3 (built-in DLQ) | — |
| Event bus | Pub/Sub | SNS → SQS fan-out | Service Bus topic fan-out | — (direct queue produce) | — |
| Scheduled jobs | Cloud Scheduler → Pub/Sub (`schedules` var) | EventBridge Scheduler → SNS (`schedules` var) | Container Apps Jobs cron (`schedules` var) | — (no native cron→queue; see oci/scheduler.tf) | In-process APScheduler from `apps/worker/schedules.toml` (single worker) |
| Uploads / static assets | GCS + Cloud CDN | S3 + CloudFront (OAC) | Blob Storage + Front Door | Object Storage (no first-party CDN) | GCS uploads bucket (no CDN) |
| WAF / rate limiting | Cloud Armor | WAFv2 (rate limit + AWS managed rules) | Front Door WAF (rate limit; managed rules need Premium) | OCI WAF on LB (rate limit) | nginx `limit_req` per IP + scanner-path 404s |
| TLS | Google-managed cert | ACM | Front Door managed | LB certificate | Let's Encrypt HTTP-01 via certbot (auto-renew) |
| Email | — | SES (opt-in via `ses_domain`) | — | — | — |
| CI/CD auth | Workload Identity Federation | GitHub Actions OIDC role | Entra ID federated credential | Identity Propagation Trust (GitHub OIDC) | Workload Identity Federation for image pushes (optional); deploys via IAP SSH + Ansible |
| Backups | Cloud SQL automated | Aurora automated | Flexible Server automated | Managed | Daily `pg_dump` → GCS bucket + daily disk snapshots |

## Shared conventions

- **Secrets via Infisical.** Managed-stack `plan`/`apply`/`destroy` tasks run Terraform directly through `infisical run --env=<env> --path=/infra`, which supplies secrets as `TF_VAR_*` environment variables (`DATABASE_PASSWORD`, `JWT_SECRET`, `WORKER_INTERNAL_KEY`, OAuth and AI keys). Freemium Terraform tasks use provider credentials exported in the process environment. Nothing sensitive is committed; `*.tfvars` is gitignored.
- **Remote state.** GCS backend for `gcp/`, S3 + DynamoDB locking for `aws/`, Azure Storage (`azurerm` backend) for `az/`, native `oci` backend for `oci/` (requires Terraform >= 1.12). All are configured at `terraform init` time via `-backend-config`.
- **Naming.** Resources are prefixed with `${app_name}-${environment}` (default `fullstack-starter-dev`).
- **Environment sizing.** `terraform.tfvars` for dev, `terraform.prod.tfvars` for production. Copy from the `.example` files in each stack.
- **API availability.** The API service keeps a minimum of 1 instance/task in every stack (no cold starts).
- **Cron via scheduler services.** Recurring jobs are declared in the `schedules` variable (Cloud Scheduler / EventBridge Scheduler) and flow through the task queue, so each tick runs exactly once regardless of worker count — workers never run in-process cron.

## Usage

All stacks expose the same mise tasks:

```bash
# GCP
mise //apps/infra:gcp:init
mise //apps/infra:gcp:plan
mise //apps/infra:gcp:apply
mise //apps/infra:gcp:plan:prod
mise //apps/infra:gcp:apply:prod

# AWS
mise //apps/infra:aws:init
mise //apps/infra:aws:plan
mise //apps/infra:aws:apply
mise //apps/infra:aws:plan:prod
mise //apps/infra:aws:apply:prod

# Azure
mise //apps/infra:az:init
mise //apps/infra:az:plan
mise //apps/infra:az:apply
mise //apps/infra:az:plan:prod
mise //apps/infra:az:apply:prod

# Oracle Cloud
mise //apps/infra:oci:init
mise //apps/infra:oci:plan
mise //apps/infra:oci:apply
mise //apps/infra:oci:plan:prod
mise //apps/infra:oci:apply:prod

# Freemium (Vercel + Supabase + Backblaze)
mise //apps/infra:freemium:setup
mise //apps/infra:freemium:status
mise //apps/infra:freemium:teardown

# VM (Terraform for the host, Ansible for everything on it)
mise //apps/infra:vm:init
mise //apps/infra:vm:plan:prod
mise //apps/infra:vm:apply:prod
mise //apps/infra:vm:deploy            # configure host + deploy image digests
mise //apps/infra:vm:deploy:schedules  # push worker cron file only
mise //apps/infra:vm:check             # terraform fmt + validate, ansible syntax + lint (pre-commit runs this)

# Formatting / validation (any stack)
mise //apps/infra:gcp:fmt
mise //apps/infra:aws:validate

# Static checks: terraform fmt + validate (+ ansible syntax/lint for vm).
# Terraform CI and the pre-commit hook run exactly this task per stack.
mise //apps/infra:gcp:check
```

See each stack's README for prerequisites (API enablement, state bucket setup, certificates) and stack-specific notes.
