# Fullstack Starter

[![GitHub Repo stars](https://img.shields.io/github/stars/first-fluke/fullstack-starter?logo=githubsponsors)](https://github.com/first-fluke/fullstack-starter/stargazers)
[![Last Commit](https://img.shields.io/github/last-commit/first-fluke/fullstack-starter/main?label=last%20updated&logo=github&logoColor=white)](https://github.com/first-fluke/fullstack-starter)
[![Version](https://img.shields.io/github/v/release/first-fluke/fullstack-starter?label=version)](https://github.com/first-fluke/fullstack-starter/releases)
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/first-fluke/fullstack-starter)
[![License: MITNC-1.0](https://img.shields.io/badge/license-MITNC--1.0-blue)](./LICENSE)

English | [한국어](./docs/README.ko.md) | [简体中文](./docs/README.cn.md) | [日本語](./docs/README.jp.md) | [Português](./docs/README.pt.md)

> Template versioning via [Release Please](https://github.com/googleapis/release-please) — see [CHANGELOG.md](./CHANGELOG.md) for release history.

Production-ready fullstack monorepo template with Next.js 16, Litestar, Flutter, and GCP infrastructure.

### 3-Tier Architecture

```mermaid
graph TB
    subgraph Client
        Web[Next.js 16<br/>React 19]
        Mobile[Flutter 3.50.3<br/>Riverpod]
    end

    subgraph GCP["GCP Cloud Run"]
        API[Litestar<br/>Python 3.15]
        Worker[Worker<br/>CloudTasks]
    end

    subgraph Data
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

## Key Features

- **Modern Stack**: Next.js 16 + React 19, Litestar, Flutter 3.50.3, TailwindCSS v4
- **Type Safety**: Full type support with TypeScript, msgspec, and Dart
- **Authentication**: Email/password, OAuth Authorization Code (Google/GitHub PKCE, Facebook), and WebAuthn passkeys
- **Internationalization**: next-intl (web), Flutter ARB (mobile), shared i18n package
- **Auto-generated API Clients**: Orval (web), swagger_parser (mobile)
- **Infrastructure as Code**: Terraform + GCP (Cloud Run, Cloud SQL, Cloud Storage)
- **CI/CD**: GitHub Actions + Workload Identity Federation (keyless deployment)
- **AI Agent Support**: Guidelines for AI coding agents (Gemini, Claude, etc.)
- **mise Monorepo**: mise-based task management and unified tool versions

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | Next.js 16, React 19, TailwindCSS v4, shadcn/ui, TanStack Query, TanStack Form, TanStack AI, Jotai |
| **Backend** | Litestar, msgspec, SQLAlchemy (async), PostgreSQL 16, Redis 7 |
| **Mobile** | Flutter 3.50.3, Riverpod 3, go_router 17, Firebase Crashlytics, Fastlane |
| **Worker** | Litestar + CloudTasks/PubSub |
| **Infrastructure** | Terraform, GCP (Cloud Run, Cloud SQL, Cloud Storage, CDN) |
| **CI/CD** | GitHub Actions, Workload Identity Federation |
| **Tool Management** | mise (unified Node, Python, Flutter, Terraform versions) |

API health/auth routes and worker health/task routes use Litestar Controllers. Routers group paths and dependencies. Worker health reads its scheduler from the application state, keeping each application's runtime separate. The task controller's OIDC guard uses that application's settings and verifies each token and its calling service account once before background work runs, including when the controller is registered directly.

> **[Why this tech stack?](./docs/WHY.md)** — Detailed reasoning behind each technology choice.

![Fullstack](./docs/fullstack.jpg)

## AI Agent Orchestration

This template includes a multi-agent coordination workflow for complex cross-domain tasks.

```mermaid
graph TB
    subgraph Coordination["Coordination Layer"]
        User([User Request])
        PM[PM Agent<br/>Task Decomposition]
    end

    subgraph Execution["Parallel Execution"]
        FE[Frontend Agent<br/>Next.js/Flutter]
        BE[Backend Agent<br/>Litestar]
        Infra[Infra Agent<br/>Terraform]
    end

    subgraph Review["Quality Assurance"]
        QA[QA Agent<br/>Security/A11y/Perf]
    end

    User --> PM
    PM --> FE & BE & Infra
    FE & BE & Infra --> QA
    QA -->|Issues Found| FE & BE & Infra
    QA -->|Approved| Done([Complete])

    style PM fill:#8B5CF6,color:#fff
    style FE fill:#0070f3,color:#fff
    style BE fill:#009688,color:#fff
    style Infra fill:#F59E0B,color:#fff
    style QA fill:#EF4444,color:#fff
```

| Agent | Role |
|-------|------|
| **PM Agent** | Analyzes requirements, defines API contracts, creates prioritized task breakdown |
| **Domain Agents** | Frontend, Backend, Mobile, Infra agents execute tasks in parallel by priority |
| **QA Agent** | Reviews security (OWASP), performance, accessibility (WCAG 2.1 AA) |

> See [`.agents/workflows/work.md`](.agents/workflows/work.md) for the full orchestration workflow.

## Quick Start

Choose one of the following methods to start with this template:

```bash
# Create from CLI
bun create fullstack-starter my-app
# or
npm create fullstack-starter my-app
```

Or use GitHub:

1. Click **[Use this template](https://github.com/first-fluke/fullstack-starter/generate)** to create a new repository
2. Or **[Fork](https://github.com/first-fluke/fullstack-starter/fork)** this repository

### Prerequisites

**Required for all platforms:**
- [mise](https://mise.jdx.dev/) - Runtime version manager
- [Docker](https://www.docker.com/), [OrbStack](https://orbstack.dev/) (macOS), or [Podman Desktop](https://podman-desktop.io/downloads) - Local infrastructure

**For mobile development (iOS/Android):**
- [Xcode](https://apps.apple.com/app/xcode/id497799835) - Includes iOS Simulator (macOS only)
- [Android Studio](https://developer.android.com/studio) - Includes Android SDK and emulator

**Optional:**
- [Terraform](https://www.terraform.io/) - Cloud infrastructure

### 1. Install Runtimes

```bash
# Install mise (if not installed)
curl https://mise.run | sh

# Trust project config (required on first clone)
mise trust

# Install all runtimes (Node 26, Python 3.15, Flutter 3, bun, uv, Terraform)
mise install
```

`mise install` also installs the Git hooks in `hk.pkl`. Run it again in an existing clone to repair them. Git older than 2.54 skips these hooks while `core.hooksPath` is set, so unset it there.

### 2. Install Dependencies

```bash
# Install all dependencies at once
mise run install
```

### 3. Start Local Infrastructure

```bash
mise infra:up
```

This starts:
- PostgreSQL (5432)
- Redis (6379)
- MinIO (9000, 9001)

### 4. Run Database Migrations

```bash
mise db:migrate
```

### 5. Start Development Servers

```bash
# Start API and Web services (recommended for web development)
mise dev:web

# Start API and Mobile services (recommended for mobile development)
mise dev:mobile

# Or start all services
mise dev
```

## Project Structure

```
fullstack-starter/
├── package.json       # bun workspace (apps/web, packages/*)
├── pyproject.toml     # uv workspace (apps/api, apps/worker, packages/core)
├── apps/
│   ├── api/           # Litestar backend
│   ├── web/           # Next.js frontend
│   ├── worker/        # Background worker
│   ├── mobile/        # Flutter mobile app
│   └── infra/         # Terraform infrastructure
├── packages/
│   ├── core/          # Shared Python code (API, worker)
│   ├── design-tokens/ # Shared design tokens (Source of Truth)
│   └── i18n/          # Shared i18n package (Source of Truth)
├── .agents/rules/      # AI agent guidelines
├── .serena/           # Serena MCP config
└── .github/workflows/ # CI/CD
```

## Commands

### mise Monorepo Tasks

This project uses mise monorepo mode with `//path:task` syntax.

```bash
# List all available tasks
mise tasks --all
```

| Command | Description |
|---------|-------------|
| `mise db:migrate` | Run database migrations |
| `mise dev` | Start all services |
| `mise dev:web` | Start API and Web services |
| `mise dev:mobile` | Start API and Mobile services |
| `mise format` | Format all apps |
| `mise gen:api` | Generate OpenAPI schema and API clients |
| `mise i18n:build` | Build i18n files |
| `mise infra:down` | Stop local infrastructure |
| `mise infra:up` | Start local infrastructure |
| `mise lint` | Lint all apps |
| `mise run install` | Install all dependencies |
| `mise test` | Test all apps |
| `mise tokens:build` | Build design tokens |
| `mise typecheck` | Type check |

### App-specific Tasks

<details>
<summary>API (apps/api)</summary>

| Command | Description |
|---------|-------------|
| `mise //apps/api:install` | Install dependencies |
| `mise //apps/api:dev` | Start development server |
| `mise //apps/api:test` | Run tests |
| `mise //apps/api:lint` | Run linter |
| `mise //apps/api:format` | Format code |
| `mise //apps/api:typecheck` | Type check |
| `mise //apps/api:migrate` | Run migrations |
| `mise //apps/api:migrate:create` | Create new migration |
| `mise //apps/api:gen:openapi` | Generate OpenAPI schema |
| `mise //apps/api:infra:up` | Start local infrastructure |
| `mise //apps/api:infra:down` | Stop local infrastructure |

</details>

<details>
<summary>Web (apps/web)</summary>

| Command | Description |
|---------|-------------|
| `mise //apps/web:install` | Install dependencies |
| `mise //apps/web:dev` | Start development server |
| `mise //apps/web:build` | Production build |
| `mise //apps/web:test` | Run tests |
| `mise //apps/web:lint` | Run linter |
| `mise //apps/web:format` | Format code |
| `mise //apps/web:typecheck` | Type check |
| `mise //apps/web:gen:api` | Generate API client |

</details>

<details>
<summary>Mobile (apps/mobile)</summary>

| Command | Description |
|---------|-------------|
| `mise //apps/mobile:install` | Install dependencies |
| `mise //apps/mobile:dev` | Run on device/simulator |
| `mise //apps/mobile:build` | Build |
| `mise //apps/mobile:test` | Run tests |
| `mise //apps/mobile:lint` | Run analyzer |
| `mise //apps/mobile:format` | Format code |
| `mise //apps/mobile:gen:l10n` | Generate localizations |
| `mise //apps/mobile:gen:api` | Generate API client |

</details>

<details>
<summary>Worker (apps/worker)</summary>

| Command | Description |
|---------|-------------|
| `mise //apps/worker:install` | Install dependencies |
| `mise //apps/worker:dev` | Start worker |
| `mise //apps/worker:test` | Run tests |
| `mise //apps/worker:lint` | Run linter |
| `mise //apps/worker:format` | Format code |
| `mise //apps/worker:typecheck` | Type check |

</details>

<details>
<summary>Infrastructure (apps/infra/gcp, apps/infra/aws, apps/infra/vm, ...)</summary>

| Command | Description |
|---------|-------------|
| `mise //apps/infra:tf gcp init` | Initialize Terraform |
| `mise //apps/infra:tf gcp plan` | Preview changes |
| `mise //apps/infra:tf gcp apply` | Apply changes |
| `mise //apps/infra:tf gcp plan --prod` | Preview production |
| `mise //apps/infra:tf gcp apply --prod` | Apply production |
| `mise //apps/infra:tf vm apply --prod` | Provision a single Compute Engine VM (Terraform) |
| `mise //apps/infra:vm:deploy` | Configure the VM and deploy images (Ansible) |

See [`apps/infra/README.md`](./apps/infra/README.md) for all stacks (GCP, AWS, Azure, OCI, freemium, single VM).

</details>

<details>
<summary>i18n (packages/i18n)</summary>

| Command | Description |
|---------|-------------|
| `mise //packages/i18n:install` | Install dependencies |
| `mise //packages/i18n:build` | Build i18n files for web and mobile |

</details>

<details>
<summary>Design Tokens (packages/design-tokens)</summary>

| Command | Description |
|---------|-------------|
| `mise //packages/design-tokens:install` | Install dependencies |
| `mise //packages/design-tokens:build` | Build tokens for web and mobile |
| `mise //packages/design-tokens:dev` | Watch mode for development |
| `mise //packages/design-tokens:test` | Run tests |

</details>

## Internationalization (i18n)

`packages/i18n` is the Single Source of Truth for i18n resources.

```bash
# Edit i18n files
packages/i18n/src/en.arb  # English (default)
packages/i18n/src/ko.arb  # Korean
packages/i18n/src/ja.arb  # Japanese

# Build and deploy to each app
mise i18n:build
# Generated files:
# - apps/web/src/config/messages/*.json (Nested JSON)
# - apps/mobile/lib/i18n/generated/*.dart (Flutter, generated from packages/i18n/src/*.arb)
```

## Design Tokens

`packages/design-tokens` is the Single Source of Truth for design tokens (colors, radius, etc.).

```bash
# Edit tokens
packages/design-tokens/src/tokens.ts

# Build and distribute
mise tokens:build
# Generated files:
# - apps/web/src/app/[locale]/tokens.css (CSS variables)
# - apps/mobile/lib/core/theme/generated_theme.dart (Flutter Theme)
```

## Configuration

### Environment Variables

Each app has an `.env.schema` with its keys, defaults, and validation. After `mise install`, put local overrides in that app’s ignored `.env.local`. Existing `.env` files are still read. Process environment variables override files, so the existing deployment secret settings also work.

```bash
bun run env:check                          # Validate all schemas with sensitive values redacted
bun run env:types                          # Refresh generated TypeScript declarations
bun x varlock load --path ./apps/api/       # Validate one app
cp apps/infra/gcp/terraform.tfvars.example apps/infra/gcp/terraform.tfvars
```

To add a variable, declare it in the schema next to its consumer. Add a description, an `@type`, and `@required` if the app needs it. Mark credentials `@sensitive` and leave their values blank in the schema. Add the value in `.env.local`, the deployment secret store, or CI secrets as appropriate. Regenerate the TypeScript declarations after changing a TypeScript consumer’s schema. See the [environment inventory](docs/environment.md) for the app and deployment entry points.

### GitHub Actions configuration

| Name | GitHub setting | Used by |
|------|----------------|---------|
| `GCP_PROJECT_ID`, `GCP_REGION` | Variables | Cloud Run and Artifact Registry deployment workflows |
| `GCP_ENVIRONMENT` | Variable | The `environment` value of the Terraform stack to deploy to, defaults to `dev`. Services and images are named `fullstack-starter-<environment>-…` |
| `WORKLOAD_IDENTITY_PROVIDER`, `GCP_SERVICE_ACCOUNT` | Variables | Google Cloud OIDC authentication. Use the Terraform outputs |
| `API_URL` | Variable | Web image build input for `NEXT_PUBLIC_API_URL` |
| `FIREBASE_SERVICE_ACCOUNT_JSON`, `FIREBASE_ANDROID_APP_ID` | Secrets | Firebase App Distribution |
| `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` | Secrets | [Android release signing](./apps/mobile/README.md#android-release-signing) for Firebase App Distribution |
| `FIREBASE_TESTERS_GROUP` | Variable | Firebase distribution group, defaults to `testers` |

### Firebase (Mobile)

1. Install FlutterFire CLI:

```bash
dart pub global activate flutterfire_cli
```

2. Configure Firebase for your project:

```bash
cd apps/mobile
flutterfire configure
```

This generates `lib/firebase_options.dart` with your Firebase configuration.

## Deployment

### GitHub Actions (Recommended)

Push to `main` branch triggers automatic deployment:
- `apps/api/` changes → Deploy API
- `apps/web/` changes → Deploy Web
- `apps/worker/` changes → Deploy Worker
- `apps/mobile/` changes → Build & Deploy to Firebase App Distribution

### Manual Deployment

```bash
# Build and push Docker images from the repository root
docker build -f apps/api/Dockerfile -t gcr.io/PROJECT_ID/api .
docker push gcr.io/PROJECT_ID/api

# Deploy to Cloud Run
gcloud run deploy api --image gcr.io/PROJECT_ID/api --region REGION
```

### Mobile (Fastlane)

The mobile app uses Fastlane for build automation and deployment.

```bash
cd apps/mobile

# Install Ruby dependencies
bundle install

# Available lanes
bundle exec fastlane android build       # Build APK
bundle exec fastlane android firebase    # Deploy to Firebase App Distribution
bundle exec fastlane android internal    # Deploy to Play Store (internal)
bundle exec fastlane ios build           # Build iOS (no codesign)
bundle exec fastlane ios testflight_deploy  # Deploy to TestFlight
```

## AI Agent Support

This template is designed to work with AI coding agents (Gemini, Claude, etc.).

- `.agents/rules/` - Guidelines for AI agents
- `.serena/` - Serena MCP configuration

> Try [oh-my-agent](https://github.com/first-fluke/oh-my-agent) to maximize productivity with AI coding agents.

## Documentation

- [Build Guide](.agents/rules/build-guide.md)
- [Lint & Format Guide](.agents/rules/lint-format-guide.md)
- [Test Guide](.agents/rules/test-guide.md)

## License

MIT + NO CLAUDE License (MITNC-1.0). See [LICENSE](./LICENSE).

Versions and contributions before 2026-12-20 were released under the MIT License. This historical notice is not a license for the current code.

## Sponsors

If this project helped you, please consider buying me a coffee!

<a href="https://www.buymeacoffee.com/firstfluke" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" ></a>

Or leave a star:

```bash
gh api --method PUT /user/starred/first-fluke/fullstack-starter
```

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=first-fluke/fullstack-starter&type=date&legend=bottom-right)](https://www.star-history.com/#first-fluke/fullstack-starter&type=date&legend=bottom-right)
