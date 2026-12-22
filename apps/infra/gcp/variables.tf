variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "region" {
  description = "GCP region"
  type        = string
  default     = "asia-northeast3"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "app_name" {
  description = "Application name prefix for resources"
  type        = string
  default     = "fullstack-starter"
}

# Network
variable "vpc_cidr" {
  description = "CIDR block for VPC subnet"
  type        = string
  default     = "10.0.0.0/16"
}

# Database
variable "db_tier" {
  description = "Cloud SQL instance tier"
  type        = string
  default     = "db-f1-micro"
}

variable "db_name" {
  description = "Database name"
  type        = string
  default     = "app"
}

variable "db_user" {
  description = "Database user"
  type        = string
  default     = "app"
}

# Redis
variable "redis_memory_size_gb" {
  description = "Redis memory size in GB"
  type        = number
  default     = 1
}

# Cloud Run
variable "services" {
  description = "Cloud Run size of each service. Omitted fields keep their defaults"
  type = object({
    api = optional(object({
      cpu           = optional(string, "1")
      memory        = optional(string, "512Mi")
      min_instances = optional(number, 1)
      max_instances = optional(number, 10)
    }), {})
    web = optional(object({
      cpu           = optional(string, "1")
      memory        = optional(string, "512Mi")
      min_instances = optional(number, 0)
      max_instances = optional(number, 10)
    }), {})
    worker = optional(object({
      cpu           = optional(string, "1")
      memory        = optional(string, "512Mi")
      min_instances = optional(number, 0)
      max_instances = optional(number, 5)
    }), {})
  })
  default = {}

  validation {
    condition     = var.services.api.min_instances >= 1
    error_message = "services.api.min_instances must be at least 1 to avoid cold starts."
  }
}

# Domain
variable "domain" {
  description = "Custom domain for the application"
  type        = string
  default     = ""
}

variable "api_subdomain" {
  description = "API subdomain"
  type        = string
  default     = "api"
}

variable "MOBILE_ANDROID_PACKAGE_NAME" {
  description = "Android package name used by Digital Asset Links"
  type        = string
  default     = "com.example.mobile"
}

variable "MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS" {
  description = "Debug, release, and Play signing SHA-256 certificate fingerprints"
  type        = list(string)
  default     = []
}

variable "MOBILE_APPLE_APP_IDS" {
  description = "Apple application IDs in TeamID.BundleID format used by AASA"
  type        = list(string)
  default     = []
}

variable "API_PUBLIC_URL" {
  description = "Public API origin used when no custom domain is configured"
  type        = string
  default     = ""
}

variable "WEB_PUBLIC_URL" {
  description = "Public web origin used when no custom domain is configured"
  type        = string
  default     = ""
}

variable "WEBAUTHN_RP_ID" {
  description = "WebAuthn relying-party hostname used when no custom domain is configured"
  type        = string
  default     = "localhost"
}

# GitHub Repository (for WIF)
variable "github_repository" {
  description = "GitHub repository in format 'owner/repo'"
  type        = string
}

# Scheduler
variable "schedules" {
  description = "Cloud Scheduler jobs that publish to the Pub/Sub tasks topic. Use this instead of in-worker cron so each tick runs exactly once across worker instances"
  type = map(object({
    schedule_expression = string # unix-cron, e.g. "0 3 * * *"
    payload             = string # JSON body for POST /tasks/process on the worker
  }))
  default = {}
}

# Secrets (passed via Infisical)
variable "DATABASE_PASSWORD" {
  description = "Database user password"
  type        = string
  sensitive   = true
}

variable "JWT_SECRET" {
  description = "JWT signing secret"
  type        = string
  sensitive   = true
}

variable "WORKER_INTERNAL_KEY" {
  description = "Shared secret task callers present to the worker (X-Internal-Key header)"
  type        = string
  sensitive   = true
}

# OAuth Providers
variable "GOOGLE_CLIENT_ID" {
  description = "Google OAuth client ID"
  type        = string
  default     = ""
}

variable "GOOGLE_CLIENT_SECRET" {
  description = "Google OAuth client secret"
  type        = string
  sensitive   = true
  default     = ""
}

variable "GITHUB_CLIENT_ID" {
  description = "GitHub OAuth client ID"
  type        = string
  default     = ""
}

variable "GITHUB_CLIENT_SECRET" {
  description = "GitHub OAuth client secret"
  type        = string
  sensitive   = true
  default     = ""
}

variable "FACEBOOK_CLIENT_ID" {
  description = "Facebook OAuth client ID"
  type        = string
  default     = ""
}

variable "FACEBOOK_CLIENT_SECRET" {
  description = "Facebook OAuth client secret"
  type        = string
  sensitive   = true
  default     = ""
}

# AI/ML
variable "OPENAI_API_KEY" {
  description = "OpenAI API key"
  type        = string
  sensitive   = true
  default     = ""
}

variable "ANTHROPIC_API_KEY" {
  description = "Anthropic API key"
  type        = string
  sensitive   = true
  default     = ""
}

variable "GOOGLE_AI_API_KEY" {
  description = "Google AI (Gemini) API key"
  type        = string
  sensitive   = true
  default     = ""
}
