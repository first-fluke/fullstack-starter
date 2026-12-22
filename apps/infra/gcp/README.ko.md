# GCP 인프라

GCP 인프라 프로비저닝을 위한 Terraform 설정입니다. 스택 전체 개요는 [`../README.md`](../README.md), AWS 버전은 [`../aws/`](../aws/)를 참고하세요.

## 사전 요구사항

### GCP API 활성화

`terraform apply` 실행 전, GCP 프로젝트에서 다음 API를 활성화하세요:

- [Compute Engine API](https://console.cloud.google.com/apis/api/compute.googleapis.com/metrics)
- [Cloud Run API](https://console.cloud.google.com/apis/library/run.googleapis.com)
- [Cloud Tasks API](https://console.cloud.google.com/apis/library/cloudtasks.googleapis.com)
- [IAM Service Account Credentials API](https://console.cloud.google.com/marketplace/product/google/iamcredentials.googleapis.com)
- [Service Networking API](https://console.cloud.google.com/apis/api/servicenetworking.googleapis.com/metrics)

### 도메인 설정

Cloudflare, Route53 등 서드파티 DNS를 사용하는 경우, [Cloud Run 도메인](https://console.cloud.google.com/run/domains)에서 도메인 매핑이 필요합니다.

## 예약 작업

Cloud Scheduler는 `schedules` 변수의 각 항목을 Pub/Sub 작업 토픽에 발행합니다. Pub/Sub은 페이로드를 워커의 `POST /tasks/process`로 보내고, 메시지 속성을 요청 헤더로 전달합니다. 워커의 내부 키(`WORKER_INTERNAL_KEY`)는 `X-Internal-Key` 속성에 담기므로, Scheduler 작업이나 작업 토픽·dead-letter 토픽의 메시지를 읽을 수 있는 사람은 이 키도 읽을 수 있습니다.

워커는 Google OIDC 토큰도 검증할 수 있습니다. 기본은 꺼져 있고, 켜도 내부 키는 계속 필요합니다. 켜려면 `compute.tf`의 `worker` 항목에 `WORKER_VERIFY_OIDC = "true"`와 `WORKER_OIDC_AUDIENCE`를 추가합니다. audience는 호출자의 토큰에 담긴 값과 같아야 하며, Pub/Sub은 push 엔드포인트 URL을 씁니다. Cloud Tasks와 Pub/Sub 서비스 계정은 스택이 `WORKER_OIDC_ALLOWED_ACCOUNTS`로 이미 넘깁니다. 워커는 그 밖의 계정을 모두 거절합니다.

## 사용법

```bash
# 초기화
mise //apps/infra:tf gcp init

# Dry-run (dev)
mise //apps/infra:tf gcp plan

# 적용 (dev)
mise //apps/infra:tf gcp apply

# Dry-run (prod)
mise //apps/infra:tf gcp plan --prod

# 적용 (prod)
mise //apps/infra:tf gcp apply --prod
```
