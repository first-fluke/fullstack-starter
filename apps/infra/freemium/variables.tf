variable "project_prefix" {
  type        = string
  description = "Prefix for all resource names. The apps are served from <prefix>-api.vercel.app and <prefix>-web.vercel.app, so it must be free on Vercel"
}

variable "github_repo" {
  type        = string
  description = "GitHub repository (owner/repo)"
}

variable "supabase_org_id" {
  type        = string
  description = "Supabase organization slug"
}

variable "supabase_db_password" {
  type        = string
  sensitive   = true
  description = "Supabase database password"
}

variable "jwe_secret_key" {
  type        = string
  sensitive   = true
  description = "Secret the API uses to encrypt auth tokens"
}

variable "supabase_region" {
  type        = string
  default     = "ap-northeast-2"
  description = "Supabase project region"
}
