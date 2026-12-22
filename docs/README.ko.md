# Fullstack Starter

[![GitHub Repo stars](https://img.shields.io/github/stars/first-fluke/fullstack-starter?logo=githubsponsors)](https://github.com/first-fluke/fullstack-starter/stargazers)
[![Last Commit](https://img.shields.io/github/last-commit/first-fluke/fullstack-starter/main?label=last%20updated&logo=github&logoColor=white)](https://github.com/first-fluke/fullstack-starter)
[![Version](https://img.shields.io/github/v/release/first-fluke/fullstack-starter?label=version)](https://github.com/first-fluke/fullstack-starter/releases)
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/first-fluke/fullstack-starter)
[![License: MITNC-1.0](https://img.shields.io/badge/license-MITNC--1.0-blue)](../LICENSE)

[English](../README.md) | 한국어 | [简体中文](./README.cn.md) | [日本語](./README.jp.md) | [Português](./README.pt.md)

> 템플릿 버전은 [Release Please](https://github.com/googleapis/release-please)로 관리됩니다 — [CHANGELOG.md](../CHANGELOG.md)에서 릴리즈 히스토리를 확인하세요.

실무에 바로 적용 가능한 풀스택 모노레포 템플릿입니다. Next.js 16, Litestar, Flutter, GCP 인프라가 통합되어 있습니다.

### 3-Tier Architecture (3계층 아키텍처)

```mermaid
graph TB
    subgraph Client["클라이언트"]
        Web[Next.js 16<br/>React 19]
        Mobile[Flutter 3.50.3<br/>Riverpod]
    end

    subgraph GCP["GCP Cloud Run"]
        API[Litestar<br/>Python 3.15]
        Worker[Worker<br/>CloudTasks]
    end

    subgraph Data["데이터"]
        DB[(PostgreSQL 16)]
        Cache[(Redis 7)]
        Storage[(Cloud Storage)]
    end

    Web --> API
    Mobile --> API
    API --> DB
    API --> Cache
    API --> Worker
    Worker --> DB
    API --> Storage

    style Web fill:#0070f3,color:#fff
    style Mobile fill:#02569B,color:#fff
    style API fill:#009688,color:#fff
    style Worker fill:#009688,color:#fff
    style DB fill:#336791,color:#fff
    style Cache fill:#DC382D,color:#fff
    style Storage fill:#4285F4,color:#fff
```

## 주요 기능

- **모던 스택**: Next.js 16 + React 19, Litestar, Flutter 3.50.3, TailwindCSS v4
- **타입 안전성**: TypeScript, msgspec, Dart 등 전 영역 타입 지원
- **통합 인증**: 이메일/비밀번호, OAuth Authorization Code (Google/GitHub PKCE, Facebook), WebAuthn 패스키
- **국제화 (i18n)**: next-intl (웹), Flutter ARB (모바일), 공용 패키지 통합
- **API 클라이언트 자동화**: Orval (웹), swagger_parser (모바일) 코드 생성
- **IaC (Infrastructure as Code)**: Terraform + GCP (Cloud Run, SQL, Storage)
- **CI/CD**: GitHub Actions + Workload Identity Federation (키리스 배포)
- **AI 에이전트 가이드**: Gemini, Claude 등 AI 코딩 에이전트 최적화
- **mise 모노레포**: 도구 버전 통합 및 효율적인 태스크 관리

## 기술 스택

| 레이어 | 기술 |
|--------|------|
| **프론트엔드** | Next.js 16, React 19, TailwindCSS v4, shadcn/ui, TanStack Query, TanStack Form, TanStack AI, Jotai |
| **백엔드** | Litestar, SQLAlchemy (async), PostgreSQL 16, Redis 7 |
| **모바일** | Flutter 3.50.3, Riverpod 3, go_router 17, Firebase Crashlytics, Fastlane |
| **워커** | Litestar + CloudTasks/PubSub |
| **인프라** | Terraform, GCP (Cloud Run, Cloud SQL, Cloud Storage, CDN) |
| **CI/CD** | GitHub Actions, Workload Identity Federation |
| **도구 관리** | mise (Node, Python, Flutter, Terraform 버전 통합) |

> **[왜 이 기술 스택인가?](./WHY.ko.md)** — 기술 선정 배경 상세 설명

![Fullstack](./fullstack.jpg)

## AI 에이전트 오케스트레이션

복잡한 크로스 도메인 작업을 위한 멀티 에이전트 협업 워크플로우가 포함되어 있습니다.

```mermaid
graph TB
    subgraph Coordination["조정 레이어"]
        User([사용자 요청])
        PM[PM 에이전트<br/>태스크 분해]
    end

    subgraph Execution["병렬 실행"]
        FE[프론트엔드 에이전트<br/>Next.js/Flutter]
        BE[백엔드 에이전트<br/>Litestar]
        Infra[인프라 에이전트<br/>Terraform]
    end

    subgraph Review["품질 보증"]
        QA[QA 에이전트<br/>보안/접근성/성능]
    end

    User --> PM
    PM --> FE & BE & Infra
    FE & BE & Infra --> QA
    QA -->|이슈 발견| FE & BE & Infra
    QA -->|승인| Done([완료])

    style PM fill:#8B5CF6,color:#fff
    style FE fill:#0070f3,color:#fff
    style BE fill:#009688,color:#fff
    style Infra fill:#F59E0B,color:#fff
    style QA fill:#EF4444,color:#fff
```

| 에이전트 | 역할 |
|----------|------|
| **PM 에이전트** | 요구사항 분석, API 계약 정의, 우선순위별 태스크 분해 |
| **도메인 에이전트** | 프론트엔드, 백엔드, 모바일, 인프라 에이전트가 우선순위별 병렬 실행 |
| **QA 에이전트** | 보안(OWASP), 성능, 접근성(WCAG 2.1 AA) 검토 |

> 전체 오케스트레이션 워크플로우는 [`../.agents/workflows/work.md`](../.agents/workflows/work.md)를 참조하세요.

## 빠른 시작

이 템플릿으로 시작하는 방법 중 하나를 선택하세요:

```bash
# CLI로 생성하기
bun create fullstack-starter my-app
# 또는
npm create fullstack-starter my-app
```

또는 GitHub에서:

1. **[Use this template](https://github.com/first-fluke/fullstack-starter/generate)**을 클릭하여 새 레포지토리 생성
2. 또는 이 레포지토리를 **[Fork](https://github.com/first-fluke/fullstack-starter/fork)**

### 사전 요구사항

**모든 플랫폼 필수:**
- [mise](https://mise.jdx.dev/) - 런타임 버전 관리자
- [Docker](https://www.docker.com/) 또는 [Podman Desktop](https://podman-desktop.io/downloads) - 로컬 인프라 구동

**모바일 개발용 (iOS/Android):**
- [Xcode](https://apps.apple.com/app/xcode/id497799835) - iOS Simulator 포함 (macOS만 해당)
- [Android Studio](https://developer.android.com/studio) - Android SDK 및 에뮬레이터 포함

**선택 사항:**
- [Terraform](https://www.terraform.io/) - 클라우드 인프라

### 1. 런타임 설치

```bash
# mise 설치 (미설치 시)
curl https://mise.run | sh

# 프로젝트 설정 신뢰 (최초 클론 시 필요)
mise trust

# 모든 런타임 일괄 설치 (Node 26, Python 3.15, Flutter 3, bun, uv, Terraform)
mise install
```

`mise install`은 `hk.pkl`의 Git 훅도 설치합니다. 기존 클론에서는 다시 실행하면 훅이 복구됩니다. 2.54보다 낮은 Git은 `core.hooksPath`가 설정되어 있으면 이 훅을 건너뛰므로 설정을 해제하세요.

### 2. 의존성 설치

```bash
# 모든 의존성 일괄 설치
mise run install
```

### 3. 로컬 인프라 실행

```bash
mise infra:up
```

실행되는 서비스:
- PostgreSQL (5432)
- Redis (6379)
- MinIO (9000, 9001)

### 4. 데이터베이스 마이그레이션

```bash
mise db:migrate
```

### 5. 개발 서버 실행

```bash
# API와 웹 서버 실행 (웹 개발 시 권장)
mise dev:web

# API와 모바일 서버 실행 (모바일 개발 시 권장)
mise dev:mobile

# 또는 모든 서비스 실행
mise dev
```

## 프로젝트 구조

```
fullstack-starter/
├── package.json       # bun workspace (apps/web, packages/*)
├── pyproject.toml     # uv workspace (apps/api, apps/worker, packages/core)
├── apps/
│   ├── api/           # Litestar 백엔드
│   ├── web/           # Next.js 프론트엔드
│   ├── worker/        # 백그라운드 워커
│   ├── mobile/        # Flutter 모바일 앱
│   └── infra/         # Terraform 인프라
├── packages/
│   ├── core/          # 공용 Python 코드 (API, 워커)
│   ├── design-tokens/ # 공용 디자인 토큰 (Source of Truth)
│   └── i18n/          # 공용 다국어 패키지 (Source of Truth)
├── .agents/rules/      # AI 에이전트 가이드라인
├── .serena/           # Serena MCP 설정
└── .github/workflows/ # CI/CD
```

## 주요 명령어

### mise 모노레포 태스크

`//path:task` 문법으로 모노레포 내 특정 태스크를 실행할 수 있습니다.

```bash
# 전체 태스크 목록 확인
mise tasks --all
```

| 명령어 | 설명 |
|--------|------|
| `mise db:migrate` | 데이터베이스 마이그레이션 실행 |
| `mise dev` | 모든 서비스 시작 |
| `mise dev:web` | API와 웹 서비스 시작 |
| `mise dev:mobile` | API와 모바일 서비스 시작 |
| `mise format` | 전체 앱 코드 포맷팅 |
| `mise gen:api` | OpenAPI 스키마 및 클라이언트 생성 |
| `mise i18n:build` | 다국어 파일 빌드 |
| `mise infra:down` | 로컬 인프라 중지 |
| `mise infra:up` | 로컬 인프라 시작 |
| `mise lint` | 전체 앱 린트 검사 |
| `mise run install` | 모든 의존성 설치 |
| `mise test` | 전체 앱 테스트 실행 |
| `mise tokens:build` | 디자인 토큰 빌드 |
| `mise typecheck` | 타입 체크 |

### 앱별 태스크

<details>
<summary>API (apps/api)</summary>

| 명령어 | 설명 |
|--------|------|
| `mise //apps/api:install` | 의존성 설치 |
| `mise //apps/api:dev` | 개발 서버 시작 |
| `mise //apps/api:test` | 테스트 실행 |
| `mise //apps/api:lint` | 린터 실행 |
| `mise //apps/api:format` | 코드 포맷팅 |
| `mise //apps/api:typecheck` | 타입 체크 |
| `mise //apps/api:migrate` | 마이그레이션 적용 |
| `mise //apps/api:migrate:create` | 새 마이그레이션 생성 |
| `mise //apps/api:gen:openapi` | OpenAPI 스키마 생성 |
| `mise //apps/api:infra:up` | 로컬 인프라 시작 |
| `mise //apps/api:infra:down` | 로컬 인프라 중지 |

</details>

<details>
<summary>Web (apps/web)</summary>

| 명령어 | 설명 |
|--------|------|
| `mise //apps/web:install` | 의존성 설치 |
| `mise //apps/web:dev` | 개발 서버 시작 |
| `mise //apps/web:build` | 프로덕션 빌드 |
| `mise //apps/web:test` | 테스트 실행 |
| `mise //apps/web:lint` | 린터 실행 |
| `mise //apps/web:format` | 코드 포맷팅 |
| `mise //apps/web:typecheck` | 타입 체크 |
| `mise //apps/web:gen:api` | API 클라이언트 생성 |

</details>

<details>
<summary>Mobile (apps/mobile)</summary>

| 명령어 | 설명 |
|--------|------|
| `mise //apps/mobile:install` | 의존성 설치 |
| `mise //apps/mobile:dev` | 디바이스/시뮬레이터 실행 |
| `mise //apps/mobile:build` | 앱 빌드 |
| `mise //apps/mobile:test` | 테스트 실행 |
| `mise //apps/mobile:lint` | 분석기(Analyzer) 실행 |
| `mise //apps/mobile:format` | 코드 포맷팅 |
| `mise //apps/mobile:gen:l10n` | 다국어 파일 생성 |
| `mise //apps/mobile:gen:api` | API 클라이언트 생성 |

</details>

<details>
<summary>Worker (apps/worker)</summary>

| 명령어 | 설명 |
|--------|------|
| `mise //apps/worker:install` | 의존성 설치 |
| `mise //apps/worker:dev` | 워커 시작 |
| `mise //apps/worker:test` | 테스트 실행 |
| `mise //apps/worker:lint` | 린터 실행 |
| `mise //apps/worker:format` | 코드 포맷팅 |
| `mise //apps/worker:typecheck` | 타입 체크 |

</details>

<details>
<summary>Infrastructure (apps/infra/gcp, apps/infra/aws, apps/infra/vm, ...)</summary>

| 명령어 | 설명 |
|--------|------|
| `mise //apps/infra:tf gcp init` | Terraform 초기화 |
| `mise //apps/infra:tf gcp plan` | 변경사항 미리보기 |
| `mise //apps/infra:tf gcp apply` | 변경사항 적용 |
| `mise //apps/infra:tf gcp plan --prod` | 프로덕션 미리보기 |
| `mise //apps/infra:tf gcp apply --prod` | 프로덕션 적용 |
| `mise //apps/infra:tf vm apply --prod` | 단일 Compute Engine VM 프로비저닝 (Terraform) |
| `mise //apps/infra:vm:deploy` | VM 구성 및 이미지 배포 (Ansible) |

전체 스택(GCP, AWS, Azure, OCI, freemium, 단일 VM)은 [`apps/infra/README.md`](../apps/infra/README.md)를 참고하세요.

</details>

<details>
<summary>i18n (packages/i18n)</summary>

| 명령어 | 설명 |
|--------|------|
| `mise //packages/i18n:install` | 의존성 설치 |
| `mise //packages/i18n:build` | 웹/모바일용 다국어 파일 빌드 |

</details>

<details>
<summary>디자인 토큰 (packages/design-tokens)</summary>

| 명령어 | 설명 |
|--------|------|
| `mise //packages/design-tokens:install` | 의존성 설치 |
| `mise //packages/design-tokens:build` | 웹/모바일용 토큰 생성 |
| `mise //packages/design-tokens:dev` | 개발용 워치 모드 |
| `mise //packages/design-tokens:test` | 테스트 실행 |

</details>

## 다국어 (i18n) 관리

`packages/i18n`이 다국어 리소스의 단일 기준점(SSOT)입니다.

```bash
# 다국어 파일 편집
packages/i18n/src/en.arb  # 영어 (기본)
packages/i18n/src/ko.arb  # 한국어
packages/i18n/src/ja.arb  # 일본어

# 빌드 및 배포
mise i18n:build
# 생성 파일:
# - apps/web/src/config/messages/*.json (Nested JSON)
# - apps/mobile/lib/i18n/generated/*.dart (Flutter, packages/i18n/src/*.arb에서 바로 생성)
```

## 디자인 토큰 (Design Tokens)

`packages/design-tokens`는 디자인 토큰(색상, 모서리 반경 등)의 단일 기준점(SSOT)입니다.

```bash
# 토큰 편집
packages/design-tokens/src/tokens.ts

# 빌드 및 배포
mise tokens:build
# 생성 파일:
# - apps/web/src/app/[locale]/tokens.css (CSS 변수)
# - apps/mobile/lib/core/theme/generated_theme.dart (Flutter 테마)
```

## 환경 설정

### 환경 변수

각 앱의 `.env.schema`에서 변수와 기본값을 확인하고, 로컬 값은 앱의 `.env.local`에 저장합니다. 시크릿은 배포 시크릿 저장소에 설정합니다. 자세한 내용은 [환경 변수 목록](environment.md)을 참고하세요.

```bash
bun run env:check

# Infra
cp apps/infra/gcp/terraform.tfvars.example apps/infra/gcp/terraform.tfvars
```

### GitHub Actions 시크릿

리포지토리에 다음 변수(Variables)와 시크릿(Secrets)을 등록해야 합니다.

| 이름 | GitHub 설정 | 설명 |
|------|------|------|
| `GCP_PROJECT_ID` | 변수 | GCP 프로젝트 ID |
| `GCP_REGION` | 변수 | GCP 리전 (예: `asia-northeast3`) |
| `GCP_ENVIRONMENT` | 변수 | 배포할 Terraform 스택의 `environment` 값 (기본값: `dev`) |
| `WORKLOAD_IDENTITY_PROVIDER` | 변수 | Terraform Output 값 |
| `GCP_SERVICE_ACCOUNT` | 변수 | Terraform Output 값 |
| `API_URL` | 변수 | 웹 이미지 빌드에 넣는 API 주소 |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | 시크릿 | 모바일 배포용 Firebase 서비스 계정 JSON |
| `FIREBASE_ANDROID_APP_ID` | 시크릿 | Firebase Android 앱 ID |
| `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` | 시크릿 | Firebase 배포용 [Android 릴리스 서명](../apps/mobile/README.md#android-release-signing) |

### Firebase (모바일)

1. FlutterFire CLI 설치:

```bash
dart pub global activate flutterfire_cli
```

2. Firebase 설정:

```bash
cd apps/mobile
flutterfire configure
```

`lib/firebase_options.dart` 파일이 생성됩니다.

## 배포

### GitHub Actions (권장)

`main` 브랜치 푸시 시 자동 배포가 트리거됩니다.
- `apps/api/` 변경 → API 배포
- `apps/web/` 변경 → Web 배포
- `apps/worker/` 변경 → Worker 배포
- `apps/mobile/` 변경 → Firebase App Distribution 빌드/배포

### 수동 배포

```bash
# Docker 이미지 빌드/푸시 (저장소 루트에서)
docker build -f apps/api/Dockerfile -t gcr.io/PROJECT_ID/api .
docker push gcr.io/PROJECT_ID/api

# Cloud Run 배포
gcloud run deploy api --image gcr.io/PROJECT_ID/api --region REGION
```

### 모바일 (Fastlane)

Fastlane을 통해 빌드 및 배포를 자동화합니다.

```bash
cd apps/mobile

# Ruby 의존성 설치
bundle install

# 주요 Lane
bundle exec fastlane android build       # APK 빌드
bundle exec fastlane android firebase    # Firebase App Distribution 배포
bundle exec fastlane android internal    # Play Store 내부 테스트 배포
bundle exec fastlane ios build           # iOS 빌드 (서명 제외)
bundle exec fastlane ios testflight_deploy  # TestFlight 배포
```

## AI 에이전트 지원

이 템플릿은 Gemini, Claude 등 AI 코딩 에이전트와의 협업을 고려해 설계되었습니다.

- `.agents/rules/`: AI 에이전트용 가이드라인
- `.serena/`: Serena MCP 설정

> [oh-my-agent](https://github.com/first-fluke/oh-my-agent)를 사용하면 AI 코딩 에이전트의 생산성을 극대화할 수 있습니다.

## 문서

- [빌드 가이드](../.agents/rules/build-guide.md)
- [린트 & 포맷 가이드](../.agents/rules/lint-format-guide.md)
- [테스트 가이드](../.agents/rules/test-guide.md)

## 라이선스

MIT + NO CLAUDE License (MITNC-1.0). See [LICENSE](../LICENSE).

Versions and contributions before 2026-12-20 were released under the MIT License. This historical notice is not a license for the current code.

## 스폰서

이 프로젝트가 도움이 되셨다면 커피 한 잔 부탁드립니다!

<a href="https://www.buymeacoffee.com/firstfluke" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" ></a>

또는 스타(Star)를 눌러주세요:

```bash
gh api --method PUT /user/starred/first-fluke/fullstack-starter
```

## 스타 히스토리

[![Star History Chart](https://api.star-history.com/svg?repos=first-fluke/fullstack-starter&type=date&legend=bottom-right)](https://www.star-history.com/#first-fluke/fullstack-starter&type=date&legend=bottom-right)
