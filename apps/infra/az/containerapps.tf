# Container Apps environment + api/web/worker apps
# (mirrors aws/ecs.tf ECS cluster/services and gcp/compute.tf Cloud Run)

resource "azurerm_log_analytics_workspace" "main" {
  name                = "${local.name_prefix}-logs"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  sku                 = "PerGB2018"
  retention_in_days   = 30

  tags = local.common_tags
}

resource "azurerm_container_app_environment" "main" {
  name                = "${local.name_prefix}-env"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  # azurerm 5.x: logs_destination is no longer computed and must be set to
  # "log-analytics" for log_analytics_workspace_id to take effect.
  logs_destination           = "log-analytics"
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  # VNet integration so apps reach the private PostgreSQL server
  infrastructure_subnet_id = azurerm_subnet.containerapps.id

  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }

  tags = local.common_tags
}

locals {
  # Shared backend environment (api + worker + jobs),
  # mirrors aws/ecs.tf local.backend_environment
  backend_environment = {
    PROJECT_ENV                = local.project_env
    AZURE_LOCATION             = var.location
    REDIS_HOST                 = azurerm_redis_cache.main.hostname
    REDIS_PORT                 = tostring(azurerm_redis_cache.main.ssl_port)
    REDIS_TLS                  = "true"
    STORAGE_BACKEND            = "azure"
    AZURE_STORAGE_ACCOUNT_NAME = azurerm_storage_account.main.name
    AZURE_STORAGE_CONTAINER    = azurerm_storage_container.uploads.name
    # Selects the user-assigned identity for DefaultAzureCredential
    AZURE_CLIENT_ID      = azurerm_user_assigned_identity.apps.client_id
    SERVICEBUS_NAMESPACE = azurerm_servicebus_namespace.main.name
    SERVICEBUS_TOPIC     = azurerm_servicebus_topic.tasks.name
  }

  api_environment = merge(local.backend_environment, {
    # The ingress connects from this range, which Azure reserves in every workload
    # profile environment, and appends the client to X-Forwarded-For.
    FORWARDED_ALLOW_IPS                       = "100.100.0.0/16"
    API_PUBLIC_URL                            = local.api_url
    CORS_ORIGINS                              = jsonencode([local.web_url])
    OAUTH_ALLOWED_WEB_ORIGINS                 = jsonencode([local.web_url])
    WEBAUTHN_RP_ID                            = var.domain != "" ? var.domain : "${local.name_prefix}-web.${azurerm_container_app_environment.main.default_domain}"
    WEBAUTHN_ORIGINS                          = jsonencode([local.web_url])
    WEBAUTHN_ANDROID_SHA256_CERT_FINGERPRINTS = jsonencode(var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS)
    GOOGLE_CLIENT_ID                          = var.GOOGLE_CLIENT_ID
    GITHUB_CLIENT_ID                          = var.GITHUB_CLIENT_ID
    FACEBOOK_CLIENT_ID                        = var.FACEBOOK_CLIENT_ID
    AI_PROVIDER                               = local.ai_provider
  })

  # Container Apps secrets, keyed by the environment variable that reads them.
  # The secret itself is named after the variable: DATABASE_URL -> database-url.
  backend_secrets = {
    DATABASE_URL   = local.database_url
    REDIS_PASSWORD = azurerm_redis_cache.main.primary_access_key
  }

  # Container Apps rejects empty secrets, so optional ones are left out when unset.
  api_secrets = merge(local.backend_secrets, {
    JWT_SECRET     = var.JWT_SECRET
    JWE_SECRET_KEY = var.JWT_SECRET
    }, {
    for name, value in {
      GOOGLE_CLIENT_SECRET   = var.GOOGLE_CLIENT_SECRET
      GITHUB_CLIENT_SECRET   = var.GITHUB_CLIENT_SECRET
      FACEBOOK_CLIENT_SECRET = var.FACEBOOK_CLIENT_SECRET
      GEMINI_API_KEY         = var.GOOGLE_AI_API_KEY
      OPENAI_API_KEY         = var.OPENAI_API_KEY
    } : name => value if nonsensitive(value != "")
  })
  worker_secrets = merge(local.backend_secrets, {
    WORKER_INTERNAL_KEY = var.WORKER_INTERNAL_KEY
    }, {
    for name, value in {
      GEMINI_API_KEY    = var.GOOGLE_AI_API_KEY
      OPENAI_API_KEY    = var.OPENAI_API_KEY
      ANTHROPIC_API_KEY = var.ANTHROPIC_API_KEY
    } : name => value if nonsensitive(value != "")
  })
}

# API
resource "azurerm_container_app" "api" {
  name                         = "${local.name_prefix}-api"
  container_app_environment_id = azurerm_container_app_environment.main.id
  resource_group_name          = azurerm_resource_group.main.name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.apps.id]
  }

  registry {
    server   = azurerm_container_registry.main.login_server
    identity = azurerm_user_assigned_identity.apps.id
  }

  dynamic "secret" {
    for_each = local.api_secrets
    content {
      name  = lower(replace(secret.key, "_", "-"))
      value = secret.value
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    transport        = "auto"

    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas                     = var.api_min_replicas
    termination_grace_period_seconds = 120
    max_replicas                     = var.api_max_replicas

    http_scale_rule {
      name                = "http-concurrency"
      concurrent_requests = tostring(var.api_concurrent_requests)
    }

    container {
      name   = "api"
      image  = local.api_image
      cpu    = var.api_cpu
      memory = var.api_memory

      dynamic "env" {
        for_each = local.api_environment
        content {
          name  = env.key
          value = env.value
        }
      }

      dynamic "env" {
        for_each = keys(local.api_secrets)
        content {
          name        = env.value
          secret_name = lower(replace(env.value, "_", "-"))
        }
      }

      liveness_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/health"
      }

      startup_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/health"
      }
    }
  }

  lifecycle {
    # CI/CD deploys new image tags via `az containerapp update` — don't revert
    ignore_changes = [template[0].container[0].image]
  }

  tags = local.common_tags
}

# Web
resource "azurerm_container_app" "web" {
  name                         = "${local.name_prefix}-web"
  container_app_environment_id = azurerm_container_app_environment.main.id
  resource_group_name          = azurerm_resource_group.main.name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.apps.id]
  }

  registry {
    server   = azurerm_container_registry.main.login_server
    identity = azurerm_user_assigned_identity.apps.id
  }

  ingress {
    external_enabled = true
    target_port      = 3000
    transport        = "auto"

    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas                     = var.web_min_replicas
    termination_grace_period_seconds = 120
    max_replicas                     = var.web_max_replicas

    http_scale_rule {
      name                = "http-concurrency"
      concurrent_requests = tostring(var.api_concurrent_requests)
    }

    container {
      name   = "web"
      image  = local.web_image
      cpu    = var.web_cpu
      memory = var.web_memory

      dynamic "env" {
        for_each = {
          NEXT_PUBLIC_API_URL                     = local.api_url
          MOBILE_ANDROID_PACKAGE_NAME             = var.MOBILE_ANDROID_PACKAGE_NAME
          MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS = join(",", var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS)
          MOBILE_APPLE_APP_IDS                    = join(",", var.MOBILE_APPLE_APP_IDS)
        }
        content {
          name  = env.key
          value = env.value
        }
      }
    }
  }

  lifecycle {
    ignore_changes = [template[0].container[0].image]
  }

  tags = local.common_tags
}

# Worker — no ingress (internal only), scales on Service Bus subscription depth
resource "azurerm_container_app" "worker" {
  name                         = "${local.name_prefix}-worker"
  container_app_environment_id = azurerm_container_app_environment.main.id
  resource_group_name          = azurerm_resource_group.main.name
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.apps.id]
  }

  registry {
    server   = azurerm_container_registry.main.login_server
    identity = azurerm_user_assigned_identity.apps.id
  }

  dynamic "secret" {
    for_each = local.worker_secrets
    content {
      name  = lower(replace(secret.key, "_", "-"))
      value = secret.value
    }
  }

  secret {
    name  = "servicebus-connection"
    value = azurerm_servicebus_namespace_authorization_rule.worker.primary_connection_string
  }

  template {
    min_replicas                     = var.worker_min_replicas
    termination_grace_period_seconds = 120
    max_replicas                     = var.worker_max_replicas

    # KEDA azure-servicebus scaler on the default subscription
    # (mirrors aws/autoscaling.tf worker queue-depth target tracking)
    custom_scale_rule {
      name             = "servicebus-queue-depth"
      custom_rule_type = "azure-servicebus"

      metadata = {
        topicName        = azurerm_servicebus_topic.tasks.name
        subscriptionName = "default"
        messageCount     = tostring(var.worker_queue_depth_target)
      }

      authentication {
        secret_name       = "servicebus-connection"
        trigger_parameter = "connection"
      }
    }

    container {
      name   = "worker"
      image  = local.worker_image
      cpu    = var.worker_cpu
      memory = var.worker_memory

      dynamic "env" {
        for_each = local.backend_environment
        content {
          name  = env.key
          value = env.value
        }
      }

      dynamic "env" {
        for_each = keys(local.worker_secrets)
        content {
          name        = env.value
          secret_name = lower(replace(env.value, "_", "-"))
        }
      }
    }
  }

  lifecycle {
    ignore_changes = [template[0].container[0].image]
  }

  tags = local.common_tags
}
