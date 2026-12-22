# AWS Infrastructure

Terraform configuration for deploying the fullstack-starter stack to AWS (ported from [first-fluke/agogeo](https://github.com/first-fluke/agogeo)). See [`../README.md`](../README.md) for the cross-cloud stack comparison.

## Architecture

| Component | AWS Service |
|-----------|-------------|
| API / Web / Worker | ECS Fargate |
| Container registry | ECR |
| Load balancing | ALB (host/path routing) |
| Database | Aurora PostgreSQL 16 |
| Cache | ElastiCache Redis 7 |
| Queues | SQS (default / high-priority / low-priority + DLQ) |
| Events | SNS tasks topic → SQS fan-out |
| Scheduled jobs | EventBridge Scheduler → SNS (`schedules` var) |
| Uploads storage | S3 |
| Static assets / CDN | S3 + CloudFront (OAC) |
| WAF | WAFv2 on ALB (rate limit + managed rules) |
| Email | SES (optional, `ses_domain`) |
| CI/CD auth | GitHub Actions OIDC role |
| Monitoring | CloudWatch dashboard + alarms + SNS |

## Prerequisites

- Terraform >= 1.9.0
- AWS credentials with admin access (initial provisioning)
- An S3 bucket + DynamoDB table for remote state (see `versions.tf`)
- ACM certificate in the same region when using a custom domain

## Usage

```bash
cd apps/infra/aws

# Initialize with your state backend
terraform init \
  -backend-config="bucket=your-tfstate-bucket" \
  -backend-config="key=aws/terraform.tfstate" \
  -backend-config="region=ap-northeast-2" \
  -backend-config="dynamodb_table=your-tflock-table" \
  -backend-config="encrypt=true"

# Copy and edit variables
cp terraform.tfvars.example terraform.tfvars

# Plan / apply (secrets injected via Infisical)
mise //apps/infra:tf aws plan
mise //apps/infra:tf aws apply

# Production
cp terraform.prod.tfvars.example terraform.prod.tfvars
mise //apps/infra:tf aws plan --prod
mise //apps/infra:tf aws apply --prod
```

## Secrets

All sensitive variables (`DATABASE_PASSWORD`, `JWT_SECRET`, `WORKER_INTERNAL_KEY`, OAuth keys, AI API keys) are injected as `TF_VAR_*` environment variables via `infisical run`, same as the GCP setup — Infisical is the single source of truth. The DB password is set as the Aurora master password.

Terraform writes the values the apps need to one Secrets Manager secret (`<app_name>-<environment>-app`, see `secrets.tf`), and the ECS execution role reads it when a task starts. A changed value takes effect with the next deployment. `GOOGLE_AI_API_KEY` reaches the apps as `GEMINI_API_KEY`; the API uses OpenAI when only `OPENAI_API_KEY` is set.

## Routing

<!-- oma-docs:ignore-start -->
- With `domain` + `acm_certificate_arn`: HTTPS listener forwards to Web by default; `api.<domain>` forwards to API; HTTP redirects to HTTPS.
- Without a certificate: a single HTTP listener forwards to Web, with `/api/*`, `/health` and `/docs` (and their subpaths) routed to API. The web app's own `/api/health` is only reachable for the target group check, which goes to the task directly.
<!-- oma-docs:ignore-end -->

## Notes

- `environment` names the resources. The apps get `PROJECT_ENV=prod` for `prod` and `PROJECT_ENV=staging` for everything else, never `local`.
- Single NAT gateway (cost-optimized) — all private subnets share one NAT.
- ECS services ignore `task_definition` / `desired_count` drift so CI/CD deployments (new task definition revisions) are not reverted by Terraform.
- ElastiCache has transit encryption enabled — clients must connect with TLS (`REDIS_TLS=true`).
- SES is opt-in: set `ses_domain` and publish the `ses_verification_token` (TXT) and `ses_dkim_tokens` (CNAME) outputs to DNS.
