# Container Instances (mirror aws/ecs.tf services).
#
# OCI Container Instances have NO autoscaling and NO rolling deploys — each
# instance is a fixed-size unit. Scale by raising api_count / web_count /
# worker_count; deploy new images by restarting (image tag "latest" is
# re-pulled on restart) or recreating instances. See README Notes.

locals {
  availability_domain = data.oci_identity_availability_domains.main.availability_domains[0].name

  # Shared backend environment (api + worker), mirrors aws/ecs.tf.
  # Container Instances cannot read OCI Vault into the environment (Vault is only
  # supported for image pull secrets), so secrets are plain variables here. Anyone
  # who can read the container instance can read them (see README Secrets).
  backend_environment = {
    PROJECT_ENV       = local.project_env
    OCI_REGION        = var.region
    DATABASE_URL      = local.database_url
    REDIS_HOST        = oci_redis_redis_cluster.main.primary_fqdn
    REDIS_PORT        = "6379"
    REDIS_TLS         = "true"
    GEMINI_API_KEY    = var.GOOGLE_AI_API_KEY
    OPENAI_API_KEY    = var.OPENAI_API_KEY
    STORAGE_BUCKET    = oci_objectstorage_bucket.uploads.name
    STORAGE_NAMESPACE = local.namespace
    QUEUE_IDS = jsonencode({
      for name in local.queue_names : name => oci_queue_queue.main[name].id
    })
    QUEUE_MESSAGES_ENDPOINT = oci_queue_queue.main["default"].messages_endpoint
  }

  api_environment = merge(local.backend_environment, {
    JWT_SECRET     = var.JWT_SECRET
    JWE_SECRET_KEY = var.JWT_SECRET
    # The load balancer sits in the public subnet and appends the client to X-Forwarded-For.
    FORWARDED_ALLOW_IPS                       = oci_core_subnet.public.cidr_block
    API_PUBLIC_URL                            = local.api_url
    CORS_ORIGINS                              = jsonencode([local.web_url])
    OAUTH_ALLOWED_WEB_ORIGINS                 = jsonencode([local.web_url])
    WEBAUTHN_RP_ID                            = var.domain != "" ? var.domain : local.lb_public_ip
    WEBAUTHN_ORIGINS                          = jsonencode([local.web_url])
    WEBAUTHN_ANDROID_SHA256_CERT_FINGERPRINTS = jsonencode(var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS)
    GOOGLE_CLIENT_ID                          = var.GOOGLE_CLIENT_ID
    GOOGLE_CLIENT_SECRET                      = var.GOOGLE_CLIENT_SECRET
    GITHUB_CLIENT_ID                          = var.GITHUB_CLIENT_ID
    GITHUB_CLIENT_SECRET                      = var.GITHUB_CLIENT_SECRET
    FACEBOOK_CLIENT_ID                        = var.FACEBOOK_CLIENT_ID
    FACEBOOK_CLIENT_SECRET                    = var.FACEBOOK_CLIENT_SECRET
    AI_PROVIDER                               = local.ai_provider
  })

  worker_environment = merge(local.backend_environment, {
    WORKER_INTERNAL_KEY = var.WORKER_INTERNAL_KEY
    ANTHROPIC_API_KEY   = var.ANTHROPIC_API_KEY
  })
}

# API
resource "oci_container_instances_container_instance" "api" {
  count = var.api_count

  compartment_id                       = oci_identity_compartment.main.id
  availability_domain                  = local.availability_domain
  display_name                         = "${local.name_prefix}-api-${count.index}"
  graceful_shutdown_timeout_in_seconds = 120

  shape = var.container_shape
  shape_config {
    ocpus         = var.api_ocpus
    memory_in_gbs = var.api_memory_in_gbs
  }

  container_restart_policy = "ALWAYS"

  containers {
    display_name = "api"
    image_url    = local.api_image

    environment_variables = local.api_environment

    health_checks {
      health_check_type        = "HTTP"
      port                     = 8000
      path                     = "/health"
      interval_in_seconds      = 30
      timeout_in_seconds       = 5
      failure_threshold        = 3
      initial_delay_in_seconds = 60
      failure_action           = "KILL"
    }
  }

  vnics {
    subnet_id             = oci_core_subnet.private.id
    nsg_ids               = [oci_core_network_security_group.apps.id]
    is_public_ip_assigned = false
  }

  freeform_tags = local.common_tags
}

# Web
resource "oci_container_instances_container_instance" "web" {
  count = var.web_count

  compartment_id                       = oci_identity_compartment.main.id
  availability_domain                  = local.availability_domain
  display_name                         = "${local.name_prefix}-web-${count.index}"
  graceful_shutdown_timeout_in_seconds = 120

  shape = var.container_shape
  shape_config {
    ocpus         = var.web_ocpus
    memory_in_gbs = var.web_memory_in_gbs
  }

  container_restart_policy = "ALWAYS"

  containers {
    display_name = "web"
    image_url    = local.web_image

    environment_variables = {
      NEXT_PUBLIC_API_URL                     = local.api_url
      MOBILE_ANDROID_PACKAGE_NAME             = var.MOBILE_ANDROID_PACKAGE_NAME
      MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS = join(",", var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS)
      MOBILE_APPLE_APP_IDS                    = join(",", var.MOBILE_APPLE_APP_IDS)
    }

    health_checks {
      health_check_type        = "HTTP"
      port                     = 3000
      path                     = "/api/health"
      interval_in_seconds      = 30
      timeout_in_seconds       = 5
      failure_threshold        = 3
      initial_delay_in_seconds = 60
      failure_action           = "KILL"
    }
  }

  vnics {
    subnet_id             = oci_core_subnet.private.id
    nsg_ids               = [oci_core_network_security_group.apps.id]
    is_public_ip_assigned = false
  }

  freeform_tags = local.common_tags
}

# Worker (no ingress — consumes queues)
resource "oci_container_instances_container_instance" "worker" {
  count = var.worker_count

  compartment_id                       = oci_identity_compartment.main.id
  availability_domain                  = local.availability_domain
  display_name                         = "${local.name_prefix}-worker-${count.index}"
  graceful_shutdown_timeout_in_seconds = 120

  shape = var.container_shape
  shape_config {
    ocpus         = var.worker_ocpus
    memory_in_gbs = var.worker_memory_in_gbs
  }

  container_restart_policy = "ALWAYS"

  containers {
    display_name = "worker"
    image_url    = local.worker_image

    environment_variables = local.worker_environment
  }

  vnics {
    subnet_id             = oci_core_subnet.private.id
    nsg_ids               = [oci_core_network_security_group.apps.id]
    is_public_ip_assigned = false
  }

  freeform_tags = local.common_tags
}

# The container instance resource exports only vnic_id — resolve private IPs
# for the LB backends through the VNIC data source.
data "oci_core_vnic" "api" {
  count   = var.api_count
  vnic_id = oci_container_instances_container_instance.api[count.index].vnics[0].vnic_id
}

data "oci_core_vnic" "web" {
  count   = var.web_count
  vnic_id = oci_container_instances_container_instance.web[count.index].vnics[0].vnic_id
}
