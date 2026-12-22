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

## Client addresses behind a proxy

The API limits sign-in attempts per client address. uvicorn reads that address from `X-Forwarded-For`, but only when the connection comes from a proxy listed in `FORWARDED_ALLOW_IPS`. It then goes through the header from the right and takes the first address that is not a listed proxy. Values that a client sends stay to the left of the real one, so they are never used.

| Stack | `FORWARDED_ALLOW_IPS` | Who connects to the API | `X-Forwarded-For` |
|-------|-----------------------|-------------------------|-------------------|
| `gcp/` | `169.254.0.0/16`, plus the load balancer address when `domain` is set | Cloud Run, from a link-local address | Appended: client, then the load balancer |
| `aws/` | CIDRs of the public subnets | ALB nodes; the security group admits nothing else | Appended |
| `az/` | `100.100.0.0/16` | Container Apps ingress, from a range that Azure reserves | Appended |
| `oci/` | CIDR of the public subnet | Load balancer; the NSG admits nothing else | Appended |
| `freemium/` | `127.0.0.1` | Vercel's runtime, on the same host | Overwritten |
| `vm/` | `172.16.0.0/12` | nginx, through the Docker bridge | Overwritten |

Do not set `*`. uvicorn then takes the leftmost address, which the client can choose on every stack that appends. If you put a CDN or another proxy in front of a stack, add its addresses, or everyone behind it shares one limit.

On `gcp/` and `az/`, the address that connects to the container is not a documented contract. Both values come from what running deployments were seen to use. If one changes, all clients share one limit, but still nobody can choose an address. To check a deployment, compare the client address in the API's access log with your own.

## Usage

Two mise tasks take the stack name (`gcp`, `aws`, `az`, `oci`, `vm` or `freemium`). `tf` runs any Terraform command in that stack, and `check` runs its static checks.

```bash
mise //apps/infra:tf aws init
mise //apps/infra:tf aws plan
mise //apps/infra:tf aws apply
mise //apps/infra:tf aws plan --prod    # prod secrets + terraform.prod.tfvars
mise //apps/infra:tf aws apply --prod
mise //apps/infra:tf aws output -json   # more Terraform arguments go at the end

# Freemium (Vercel + Supabase + Backblaze)
mise //apps/infra:freemium:setup
mise //apps/infra:freemium:status
mise //apps/infra:freemium:teardown

# VM (Terraform for the host, Ansible for everything on it)
mise //apps/infra:tf vm apply --prod
mise //apps/infra:vm:deploy            # configure host + deploy image digests
mise //apps/infra:vm:deploy:schedules  # push worker cron file only

# Static checks: terraform fmt + validate (+ ansible syntax/lint for vm).
# Terraform CI and the pre-commit hook run exactly this task per stack.
mise //apps/infra:check gcp
```

See each stack's README for prerequisites (API enablement, state bucket setup, certificates) and stack-specific notes.
