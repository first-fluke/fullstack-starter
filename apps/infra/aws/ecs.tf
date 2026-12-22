# ECS Cluster
resource "aws_ecs_cluster" "main" {
  name = local.name_prefix

  setting {
    name  = "containerInsights"
    value = "enabled"
  }

  tags = { Name = "${local.name_prefix}-cluster" }
}

# CloudWatch Log Groups
resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/${local.name_prefix}/api"
  retention_in_days = 30

  tags = { Name = "${local.name_prefix}-api-logs" }
}

resource "aws_cloudwatch_log_group" "web" {
  name              = "/ecs/${local.name_prefix}/web"
  retention_in_days = 30

  tags = { Name = "${local.name_prefix}-web-logs" }
}

resource "aws_cloudwatch_log_group" "worker" {
  name              = "/ecs/${local.name_prefix}/worker"
  retention_in_days = 30

  tags = { Name = "${local.name_prefix}-worker-logs" }
}

# Task Definitions
locals {
  # Shared backend environment (api + worker), mirrors GCP compute.tf env wiring
  backend_environment = [
    { name = "PROJECT_ENV", value = local.project_env },
    { name = "AWS_REGION", value = var.aws_region },
    { name = "REDIS_HOST", value = aws_elasticache_replication_group.main.primary_endpoint_address },
    { name = "REDIS_PORT", value = "6379" },
    { name = "REDIS_TLS", value = "true" },
    { name = "STORAGE_BACKEND", value = "s3" },
    { name = "STORAGE_BUCKET", value = aws_s3_bucket.uploads.bucket },
    { name = "SNS_TOPIC_ARN", value = aws_sns_topic.tasks.arn },
  ]

  api_environment = concat(local.backend_environment, [
    # The ALB sits in the public subnets and appends the client to X-Forwarded-For.
    { name = "FORWARDED_ALLOW_IPS", value = join(",", aws_subnet.public[*].cidr_block) },
    { name = "API_PUBLIC_URL", value = local.api_url },
    { name = "CORS_ORIGINS", value = jsonencode([local.web_url]) },
    { name = "OAUTH_ALLOWED_WEB_ORIGINS", value = jsonencode([local.web_url]) },
    { name = "WEBAUTHN_RP_ID", value = var.domain != "" ? var.domain : aws_lb.main.dns_name },
    { name = "WEBAUTHN_ORIGINS", value = jsonencode([local.web_url]) },
    { name = "WEBAUTHN_ANDROID_SHA256_CERT_FINGERPRINTS", value = jsonencode(var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS) },
    { name = "GOOGLE_CLIENT_ID", value = var.GOOGLE_CLIENT_ID },
    { name = "GITHUB_CLIENT_ID", value = var.GITHUB_CLIENT_ID },
    { name = "FACEBOOK_CLIENT_ID", value = var.FACEBOOK_CLIENT_ID },
    { name = "AI_PROVIDER", value = local.ai_provider },
  ])

  # Read from Secrets Manager (secrets.tf) when a task starts
  api_secrets = [
    for name in ["DATABASE_URL", "JWT_SECRET", "JWE_SECRET_KEY", "GOOGLE_CLIENT_SECRET", "GITHUB_CLIENT_SECRET", "FACEBOOK_CLIENT_SECRET", "GEMINI_API_KEY", "OPENAI_API_KEY"] :
    { name = name, valueFrom = "${aws_secretsmanager_secret_version.app.secret_arn}:${name}::" }
  ]
  worker_secrets = [
    for name in ["DATABASE_URL", "WORKER_INTERNAL_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"] :
    { name = name, valueFrom = "${aws_secretsmanager_secret_version.app.secret_arn}:${name}::" }
  ]
}

resource "aws_ecs_task_definition" "api" {
  family                   = "${local.name_prefix}-api"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.api_cpu
  memory                   = var.api_memory
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn

  container_definitions = jsonencode([{
    name        = "api"
    image       = "${aws_ecr_repository.api.repository_url}:latest"
    stopTimeout = 120

    portMappings = [{
      containerPort = 8000
      protocol      = "tcp"
    }]

    environment = local.api_environment
    secrets     = local.api_secrets

    logConfiguration = {
      logDriver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.api.name
        "awslogs-region"        = var.aws_region
        "awslogs-stream-prefix" = "api"
      }
    }

    healthCheck = {
      command     = ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://localhost:8000/health')\" || exit 1"]
      interval    = 30
      timeout     = 5
      retries     = 3
      startPeriod = 60
    }
  }])

  tags = { Name = "${local.name_prefix}-api-task" }
}

resource "aws_ecs_task_definition" "web" {
  family                   = "${local.name_prefix}-web"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.web_cpu
  memory                   = var.web_memory
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn

  container_definitions = jsonencode([{
    name        = "web"
    image       = "${aws_ecr_repository.web.repository_url}:latest"
    stopTimeout = 120

    portMappings = [{
      containerPort = 3000
      protocol      = "tcp"
    }]

    environment = [
      { name = "NEXT_PUBLIC_API_URL", value = local.api_url },
      { name = "MOBILE_ANDROID_PACKAGE_NAME", value = var.MOBILE_ANDROID_PACKAGE_NAME },
      { name = "MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS", value = join(",", var.MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS) },
      { name = "MOBILE_APPLE_APP_IDS", value = join(",", var.MOBILE_APPLE_APP_IDS) },
    ]

    logConfiguration = {
      logDriver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.web.name
        "awslogs-region"        = var.aws_region
        "awslogs-stream-prefix" = "web"
      }
    }
  }])

  tags = { Name = "${local.name_prefix}-web-task" }
}

resource "aws_ecs_task_definition" "worker" {
  family                   = "${local.name_prefix}-worker"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.worker_cpu
  memory                   = var.worker_memory
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn

  container_definitions = jsonencode([{
    name        = "worker"
    image       = "${aws_ecr_repository.worker.repository_url}:latest"
    stopTimeout = 120

    environment = concat(local.backend_environment, [
      {
        name = "SQS_QUEUE_URLS"
        value = jsonencode({
          for name in local.queue_names : name => aws_sqs_queue.main[name].url
        })
      },
    ])
    secrets = local.worker_secrets

    logConfiguration = {
      logDriver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.worker.name
        "awslogs-region"        = var.aws_region
        "awslogs-stream-prefix" = "worker"
      }
    }
  }])

  tags = { Name = "${local.name_prefix}-worker-task" }
}

# ECS Services
resource "aws_ecs_service" "api" {
  name            = "api"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = var.api_desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.private[*].id
    security_groups  = [aws_security_group.ecs.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "api"
    container_port   = 8000
  }

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  lifecycle {
    ignore_changes = [task_definition, desired_count]
  }

  tags = { Name = "${local.name_prefix}-api-svc" }
}

resource "aws_ecs_service" "web" {
  name            = "web"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.web.arn
  desired_count   = var.web_desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.private[*].id
    security_groups  = [aws_security_group.ecs.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.web.arn
    container_name   = "web"
    container_port   = 3000
  }

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  lifecycle {
    ignore_changes = [task_definition, desired_count]
  }

  tags = { Name = "${local.name_prefix}-web-svc" }
}

resource "aws_ecs_service" "worker" {
  name            = "worker"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.worker.arn
  desired_count   = var.worker_desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.private[*].id
    security_groups  = [aws_security_group.ecs.id]
    assign_public_ip = false
  }

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  lifecycle {
    ignore_changes = [task_definition, desired_count]
  }

  tags = { Name = "${local.name_prefix}-worker-svc" }
}
