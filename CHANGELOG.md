# Changelog

## [2.32.0](https://github.com/first-fluke/fullstack-starter/compare/v2.31.0...v2.32.0) (2027-01-01)


### Features

* **api:** add signed freight relay honeypot ([e5e82ae](https://github.com/first-fluke/fullstack-starter/commit/e5e82ae524ccb2582d257aaf2ec618dd2fbd0761))
* **api:** add signed freight relay honeypot ([f72c214](https://github.com/first-fluke/fullstack-starter/commit/f72c214824c7d7404e26e8f7641b9e784fa99239))


### Bug Fixes

* **root:** install flutter from the official archive on windows ([#154](https://github.com/first-fluke/fullstack-starter/issues/154)) ([4af4b8a](https://github.com/first-fluke/fullstack-starter/commit/4af4b8a02618daa35203eadc79d2d9feae84be4c))
* **root:** install flutter from the official archives on macos and linux ([#159](https://github.com/first-fluke/fullstack-starter/issues/159)) ([6138323](https://github.com/first-fluke/fullstack-starter/commit/6138323710aa24cdfb615370a7d300a36e11f233))
* **root:** lock the pinned node version so mise install leaves a clean tree ([#148](https://github.com/first-fluke/fullstack-starter/issues/148)) ([63b199d](https://github.com/first-fluke/fullstack-starter/commit/63b199dc5c76510ff60d202d6eea57b46893583a))
* **root:** lock windows downloads so mise install leaves a clean tree ([#156](https://github.com/first-fluke/fullstack-starter/issues/156)) ([808226a](https://github.com/first-fluke/fullstack-starter/commit/808226a6388caf4966dd3d5722c2e3852cb43092))
* **root:** match web tokens.css in the design-tokens hook step ([#155](https://github.com/first-fluke/fullstack-starter/issues/155)) ([07f45cd](https://github.com/first-fluke/fullstack-starter/commit/07f45cdc694ed83b513370acc2f9220f86adb570))
* **root:** run the hk git hooks on windows ([#153](https://github.com/first-fluke/fullstack-starter/issues/153)) ([bc2553d](https://github.com/first-fluke/fullstack-starter/commit/bc2553d857574838e78644e5dc699aa81c20c07c))

## [2.31.0](https://github.com/first-fluke/fullstack-starter/compare/v2.30.1...v2.31.0) (2026-12-22)


### Features

* **web,api:** adopt tanstack ai with litestar ag-ui streaming ([#112](https://github.com/first-fluke/fullstack-starter/issues/112)) ([29a30a8](https://github.com/first-fluke/fullstack-starter/commit/29a30a8db10452a8628fda48c029f591efbc9f52))


### Bug Fixes

* **api:** hide ai provider errors and limit the chat model ([#122](https://github.com/first-fluke/fullstack-starter/issues/122)) ([67a8e1f](https://github.com/first-fluke/fullstack-starter/commit/67a8e1f9d71cdabee570af58e967aa5dbb8f29df))
* **api:** hide connection errors in health and name every failed request ([#140](https://github.com/first-fluke/fullstack-starter/issues/140)) ([6513f7a](https://github.com/first-fluke/fullstack-starter/commit/6513f7a40b8283d53a0e37f7278cbe34a7927268))
* **api:** make the minio, s3 and gcs storage backends work ([#139](https://github.com/first-fluke/fullstack-starter/issues/139)) ([07676a8](https://github.com/first-fluke/fullstack-starter/commit/07676a82e6bd3bdbd70665023b63c503e078e6bd))
* **api:** reject expired refresh tokens and repair first-run auth ([#120](https://github.com/first-fluke/fullstack-starter/issues/120)) ([c47d791](https://github.com/first-fluke/fullstack-starter/commit/c47d79128512ab0704c43048ef711c4084c9767b))
* **infra:** let the first gcp apply run before any image is pushed ([#147](https://github.com/first-fluke/fullstack-starter/issues/147)) ([8d19cf4](https://github.com/first-fluke/fullstack-starter/commit/8d19cf4f54935fd4f212ce49ac76541bacedaed7))
* **infra:** make the aws, azure, oci and freemium stacks run the apps ([#129](https://github.com/first-fluke/fullstack-starter/issues/129)) ([db11826](https://github.com/first-fluke/fullstack-starter/commit/db118260ca51cdde8bff5ff3a93a3b9be20a7f86))
* **infra:** pass the settings the apps read in the gcp stack ([#119](https://github.com/first-fluke/fullstack-starter/issues/119)) ([64e8b71](https://github.com/first-fluke/fullstack-starter/commit/64e8b71759b95dc534bca9bea6a0c2a18ea77d2c))
* **mobile:** lint-clean generated dart without ignore_for_file ([#111](https://github.com/first-fluke/fullstack-starter/issues/111)) ([a033c8b](https://github.com/first-fluke/fullstack-starter/commit/a033c8bbd2c7bfd5264182d179f743255bd6f2c4))
* **mobile:** sign the firebase release with a key from secrets ([#146](https://github.com/first-fluke/fullstack-starter/issues/146)) ([17074c9](https://github.com/first-fluke/fullstack-starter/commit/17074c9f5a0156f9682367cd3440f3bcae2c35b4))
* **mobile:** surface a refused oauth sign-in and stop debug-signing releases ([#130](https://github.com/first-fluke/fullstack-starter/issues/130)) ([79b61f6](https://github.com/first-fluke/fullstack-starter/commit/79b61f62ce64971d43d3c7baa29c2cd8e753ec7f))
* **mobile:** upgrade android gradle plugin to 9.3.3 ([#118](https://github.com/first-fluke/fullstack-starter/issues/118)) ([2553489](https://github.com/first-fluke/fullstack-starter/commit/255348968338bb59f3971345d5b03240508027c7))
* **root:** install the git hooks through hk so they run in every clone ([#137](https://github.com/first-fluke/fullstack-starter/issues/137)) ([d771297](https://github.com/first-fluke/fullstack-starter/commit/d771297e718bec7c41d7d110913a429b192875cd))
* **web:** stop endless token refresh and the image build failure ([#125](https://github.com/first-fluke/fullstack-starter/issues/125)) ([329c896](https://github.com/first-fluke/fullstack-starter/commit/329c896d9ed3a618639fb75e450bf58cf5a364a9))
* **worker:** accept oidc tokens only from allowed service accounts ([#138](https://github.com/first-fluke/fullstack-starter/issues/138)) ([ce4ff40](https://github.com/first-fluke/fullstack-starter/commit/ce4ff4002c409b35bfab881694c1ea97ce4aa0fa))

## [2.30.1](https://github.com/first-fluke/fullstack-starter/compare/v2.30.0...v2.30.1) (2026-12-20)


### Bug Fixes

* change the license to MITNC-1.0 ([3d2ade5](https://github.com/first-fluke/fullstack-starter/commit/3d2ade5ef4441f34fa6e67976fd591f3dce8a8da))

## [2.30.0](https://github.com/first-fluke/fullstack-starter/compare/v2.29.0...v2.30.0) (2026-12-14)


### Features

* **worker:** require internal key for task callers ([#92](https://github.com/first-fluke/fullstack-starter/issues/92)) ([4a48957](https://github.com/first-fluke/fullstack-starter/commit/4a48957eebba6ab34ec3e4fcdb1f073077f8b41c))


### Bug Fixes

* **api:** validate sign-up emails and stop trusting forwarded client IPs ([#90](https://github.com/first-fluke/fullstack-starter/issues/90)) ([7c0140b](https://github.com/first-fluke/fullstack-starter/commit/7c0140b4572db97048e85f5898ba12487418be28))

## [2.29.0](https://github.com/first-fluke/fullstack-starter/compare/v2.28.0...v2.29.0) (2026-12-09)


### Features

* **api,worker:** migrate from fastapi to litestar and msgspec ([be7c9e4](https://github.com/first-fluke/fullstack-starter/commit/be7c9e408fdd7160ac1c4330356b7b9ba8c9ffce))
* **root:** adopt varlock for environment configuration ([#74](https://github.com/first-fluke/fullstack-starter/issues/74)) ([8461018](https://github.com/first-fluke/fullstack-starter/commit/846101861bfe7d99138b9a40d85f64dbc91fd564))


### Bug Fixes

* **worker:** bind health checks to a litestar controller ([ccfd3db](https://github.com/first-fluke/fullstack-starter/commit/ccfd3dbcedb5e2a446e046a88038fbe81051c246))
* **worker:** isolate oidc settings and avoid duplicate checks ([ade79e7](https://github.com/first-fluke/fullstack-starter/commit/ade79e7eabe875479c38eacc28ea0f0f242fd90d))

## [2.28.0](https://github.com/first-fluke/fullstack-starter/compare/v2.27.1...v2.28.0) (2026-10-25)


### Features

* **infra:** add single-vm stack with terraform and ansible ([70aa7af](https://github.com/first-fluke/fullstack-starter/commit/70aa7afe376fcd47dd6b90d5727ac0551d2be188))
* **worker:** add opt-in in-process cron scheduler ([73d9fed](https://github.com/first-fluke/fullstack-starter/commit/73d9fedaf5dd911b1e9a0fe51d6c1ab40920a615))


### Bug Fixes

* **web:** reduce build memory usage and update OMA ([12d8578](https://github.com/first-fluke/fullstack-starter/commit/12d857830c945794b20ae9a072489f699466aa55))
* **web:** reduce next build memory usage ([2d7d467](https://github.com/first-fluke/fullstack-starter/commit/2d7d467f7136d25a8e437eaf054d5b6e22999d99))

## [2.27.1](https://github.com/first-fluke/fullstack-starter/compare/v2.27.0...v2.27.1) (2026-09-23)


### Bug Fixes

* **api:** narrow azure storage return types for mypy ([4b0ef3b](https://github.com/first-fluke/fullstack-starter/commit/4b0ef3b4373ba4ccce2e0b341c7327ae23edcb07))

## [2.27.0](https://github.com/first-fluke/fullstack-starter/compare/v2.26.2...v2.27.0) (2026-09-04)


### Features

* **root:** replace better auth with pkce flows ([5b208f3](https://github.com/first-fluke/fullstack-starter/commit/5b208f3bc93c18e435b7a355f9f864b6d220f88c))

## [2.26.2](https://github.com/first-fluke/fullstack-starter/compare/v2.26.1...v2.26.2) (2026-08-06)


### Bug Fixes

* **infra:** set container termination grace period to 120s ([a5dd18e](https://github.com/first-fluke/fullstack-starter/commit/a5dd18eae18cb1003505d6ce64fb73da358fdb83))

## [2.26.1](https://github.com/first-fluke/fullstack-starter/compare/v2.26.0...v2.26.1) (2026-08-01)


### Bug Fixes

* **web:** declare serwist dependencies and precache offline only ([d874a44](https://github.com/first-fluke/fullstack-starter/commit/d874a44802f8e16e43c5a4feedbaad36ea75c447))

## [2.26.0](https://github.com/first-fluke/fullstack-starter/compare/v2.25.0...v2.26.0) (2026-07-25)


### Features

* oma 11 ([642d73f](https://github.com/first-fluke/fullstack-starter/commit/642d73fb1e946da5b9da102b97e7b73bdb66313a))

## [2.25.0](https://github.com/first-fluke/fullstack-starter/compare/v2.24.1...v2.25.0) (2026-07-23)


### Features

* **web:** replace lucide-react with phosphor icons ([edab4b7](https://github.com/first-fluke/fullstack-starter/commit/edab4b7ac3087d417ade66d0c9fdf3d13af61550))

## [2.24.1](https://github.com/first-fluke/fullstack-starter/compare/v2.24.0...v2.24.1) (2026-07-08)


### Bug Fixes

* **root:** clear leaked git hook env for flutter in worktrees ([d282ac7](https://github.com/first-fluke/fullstack-starter/commit/d282ac742a9ac2282eca8347100620a20256af11))

## [2.24.0](https://github.com/first-fluke/fullstack-starter/compare/v2.23.0...v2.24.0) (2026-06-29)


### Features

* **api:** add azure blob storage adapter and provider factory ([4499bfb](https://github.com/first-fluke/fullstack-starter/commit/4499bfbd1027fede69226c631d7aa871c956b569))

## [2.23.0](https://github.com/first-fluke/fullstack-starter/compare/v2.22.0...v2.23.0) (2026-06-24)


### Features

* **api:** pre-wire otel genai instrumentation ([9b668a4](https://github.com/first-fluke/fullstack-starter/commit/9b668a4f8e2cf5de80e289c794839a93942f6866))


### Bug Fixes

* **api:** resolve mypy strict errors in rate limiter and health check ([7ee8dc9](https://github.com/first-fluke/fullstack-starter/commit/7ee8dc99c0e399be40ffa902b7d0811044882f66))

## [2.22.0](https://github.com/first-fluke/fullstack-starter/compare/v2.21.0...v2.22.0) (2026-06-19)


### Features

* **web:** init shadcn base ui (base-vega) with core components ([db4d281](https://github.com/first-fluke/fullstack-starter/commit/db4d2812ee603d7b52b50d73004cc026c01246ac))

## [2.21.0](https://github.com/first-fluke/fullstack-starter/compare/v2.20.0...v2.21.0) (2026-06-11)


### Features

* **api:** add auth rate limiting, token revocation, and refresh rotation ([6fd4e46](https://github.com/first-fluke/fullstack-starter/commit/6fd4e46eb9a5c0b439d21d35ed37422dbf2c4ba5))
* **mobile:** add auth skeleton with secure storage and env config ([0d90c20](https://github.com/first-fluke/fullstack-starter/commit/0d90c20545fd70b7d1d299ad8a9f40a7b76a7bb6))
* **worker:** add oidc verification, structured logging, and typed tasks ([35ac3dd](https://github.com/first-fluke/fullstack-starter/commit/35ac3dd8a51ee9ec9653a68f08b90c6d7b3aff07))


### Bug Fixes

* **mobile:** generate forui theme with valid fthemedata api ([47a4505](https://github.com/first-fluke/fullstack-starter/commit/47a4505017416c82e380ab4589e3a648b6d8c7f7))

## [2.20.0](https://github.com/first-fluke/fullstack-starter/compare/v2.19.0...v2.20.0) (2026-06-10)


### Features

* **infra:** add oracle cloud terraform stack ([e5d7cc1](https://github.com/first-fluke/fullstack-starter/commit/e5d7cc1a3530d525c9c990c08fe6cb2966f778e7))

## [2.19.0](https://github.com/first-fluke/fullstack-starter/compare/v2.18.0...v2.19.0) (2026-06-10)


### Features

* **api:** enforce request body size limit ([d2d8c21](https://github.com/first-fluke/fullstack-starter/commit/d2d8c21b167b722d6bf2e339e7b6332ad68b862d))
* **infra:** add aws terraform stack ([5c0a79f](https://github.com/first-fluke/fullstack-starter/commit/5c0a79fa55fd9a18a6f13877ce5ef294bce151c6))
* **infra:** add azure terraform stack ([de80f9a](https://github.com/first-fluke/fullstack-starter/commit/de80f9ad7a9dcc6a2d8402ad2a93649d0478d55f))

## [2.18.0](https://github.com/first-fluke/fullstack-starter/compare/v2.17.1...v2.18.0) (2026-04-16)


### Features

* **root:** implement per-agent vendor dispatch and add new agents ([06ac5e1](https://github.com/first-fluke/fullstack-starter/commit/06ac5e12a9bb0b7931813db57369dd6402f1facb))

## [2.17.1](https://github.com/first-fluke/fullstack-starter/compare/v2.17.0...v2.17.1) (2026-04-07)


### Bug Fixes

* **infra:** resolve file system race condition in env-sync ([d279992](https://github.com/first-fluke/fullstack-starter/commit/d2799923fe411440337723f943361d070714d303))
* **infra:** sanitize network data before writing weaviate state ([e759f0f](https://github.com/first-fluke/fullstack-starter/commit/e759f0f4b6c51e3b87b0548d29ea16399c20f156))
* **infra:** validate file-sourced data before outbound network requests ([d4c4f4c](https://github.com/first-fluke/fullstack-starter/commit/d4c4f4caeaa13fb2a72d1ae8e9770578275f13f0))
* **root:** enable autofix and strict warnings for biome and ruff lint ([90cae36](https://github.com/first-fluke/fullstack-starter/commit/90cae36894859e87381c766e773296bc30d0a666))

## [2.17.0](https://github.com/first-fluke/fullstack-starter/compare/v2.16.2...v2.17.0) (2026-04-07)


### Features

* **infra:** add hackathon infrastructure provisioning ([de295ed](https://github.com/first-fluke/fullstack-starter/commit/de295edf75161b34c508bde7d8036b415ce95762))

## [2.16.2](https://github.com/first-fluke/fullstack-starter/compare/v2.16.1...v2.16.2) (2026-04-06)


### Bug Fixes

* **root:** upgrade outdated dependencies across api and mobile ([81ef50d](https://github.com/first-fluke/fullstack-starter/commit/81ef50deb29ace9ed0c6fe30d09b0f94f2e624ac))

## [2.16.1](https://github.com/first-fluke/fullstack-starter/compare/v2.16.0...v2.16.1) (2026-04-05)


### Bug Fixes

* **web:** configure serwist turbopack with native esbuild ([018a5ad](https://github.com/first-fluke/fullstack-starter/commit/018a5add5315db36f27f56aed34555cdb536fc96))

## [2.16.0](https://github.com/first-fluke/fullstack-starter/compare/v2.15.1...v2.16.0) (2026-04-04)


### Features

* **root:** move email auth flow into api ([74c8dc4](https://github.com/first-fluke/fullstack-starter/commit/74c8dc42c8f519fb8a11c6891f96f82db3f4428d))


### Bug Fixes

* **root:** dispose api test engine after pytest session ([49b0bfc](https://github.com/first-fluke/fullstack-starter/commit/49b0bfca19e59fd6b8aa8df88ed9064c0d467a01))
* **root:** isolate api test sqlite database per process ([cf28862](https://github.com/first-fluke/fullstack-starter/commit/cf28862ab1c29a396953a3b764f4e39d2a22b9b7))

## [2.15.1](https://github.com/first-fluke/fullstack-starter/compare/v2.15.0...v2.15.1) (2026-04-02)


### Bug Fixes

* **root:** rewrite i18n guide as response language rules and bump version to 4.20.0 ([a5cd68d](https://github.com/first-fluke/fullstack-starter/commit/a5cd68d76b574254c620401432235b973dbabcba))
* **root:** translate i18n guide to english and bump version to 4.20.1 ([21b0d63](https://github.com/first-fluke/fullstack-starter/commit/21b0d63b64edb71e6259683324ef0342f3beea44))

## [2.15.0](https://github.com/first-fluke/fullstack-starter/compare/v2.14.0...v2.15.0) (2026-04-01)


### Features

* **root:** add create-fullstack-starter cli package ([f1664d5](https://github.com/first-fluke/fullstack-starter/commit/f1664d52b7c87d9051a3a8b3cd7690f6925d509a))

## [2.14.0](https://github.com/first-fluke/fullstack-starter/compare/v2.13.2...v2.14.0) (2026-04-01)


### Features

* **web:** add email/password auth with resend and session exchange ([fc929d6](https://github.com/first-fluke/fullstack-starter/commit/fc929d684a2f7191f2fcf8f7c3f746eeba9f14cc))

## [2.13.2](https://github.com/first-fluke/fullstack-starter/compare/v2.13.1...v2.13.2) (2026-03-26)


### Bug Fixes

* **deps:** fix tsconfig and import path for typescript 6 compat ([99dcd84](https://github.com/first-fluke/fullstack-starter/commit/99dcd84f454d151fc0abf723538a515068c25dab))
* **root:** use first-fluke/oma-update-action for workflow ([df3e006](https://github.com/first-fluke/fullstack-starter/commit/df3e006987b51788d1d139d97708d0612b335772))

## [2.13.1](https://github.com/first-fluke/fullstack-starter/compare/v2.13.0...v2.13.1) (2026-03-23)


### Bug Fixes

* **root:** use oma-update-action marketplace action ([a0998f4](https://github.com/first-fluke/fullstack-starter/commit/a0998f4ffa93fcf5c64f31b89e592c5db41f04d5))

## [2.13.0](https://github.com/first-fluke/fullstack-starter/compare/v2.12.1...v2.13.0) (2026-03-19)


### Features

* **root:** add translator skill and refresh agent guides ([53a3f46](https://github.com/first-fluke/fullstack-starter/commit/53a3f46c1ff8b41e6b51b6dc7b7326ccc40e1c01))

## [2.12.1](https://github.com/first-fluke/fullstack-starter/compare/v2.12.0...v2.12.1) (2026-03-15)


### Bug Fixes

* **docs:** correct coordinate.md path from .agent to .agents ([1aa463d](https://github.com/first-fluke/fullstack-starter/commit/1aa463d3529b2ed2c882a9b6e26644b8b616eb64))
* **mobile:** update flutter sdk version to 3.41.2 ([d164309](https://github.com/first-fluke/fullstack-starter/commit/d164309c0effb51b240a1ab2532c317619134839))

## [2.12.0](https://github.com/first-fluke/fullstack-starter/compare/v2.11.0...v2.12.0) (2026-03-15)


### Features

* add skill directories ([eac7aa1](https://github.com/first-fluke/fullstack-starter/commit/eac7aa1ff76b3a366ab87b2d8f22ac5e651bf379))


### Bug Fixes

* correct commit message for skill directories ([1d1b794](https://github.com/first-fluke/fullstack-starter/commit/1d1b794dd514ec387e592a672994af621bfc9fcc))

## [2.11.0](https://github.com/first-fluke/fullstack-starter/compare/v2.10.0...v2.11.0) (2026-02-21)


### Features

* introduce new skills and resources for developer workflow ([1265067](https://github.com/first-fluke/fullstack-starter/commit/12650670256e9f9b1501247b831afc2074e3bf1f))

## [2.10.0](https://github.com/first-fluke/fullstack-starter/compare/v2.9.0...v2.10.0) (2026-02-13)


### Features

* enhance agent orchestration with clarification ([eda86ac](https://github.com/first-fluke/fullstack-starter/commit/eda86ac71bd04d4ec1069ddd454de501844dc45a))

## [2.9.0](https://github.com/first-fluke/fullstack-starter/compare/v2.8.0...v2.9.0) (2026-02-12)


### Features

* **web:** add kebab-case naming convention to orval config ([0ad5e9c](https://github.com/first-fluke/fullstack-starter/commit/0ad5e9c3b65e9e55f41ae8ec69f9b3f7c070832a))

## [2.8.0](https://github.com/first-fluke/fullstack-starter/compare/v2.7.1...v2.8.0) (2026-02-07)


### Features

* remove dashboard web server and related scripts ([cb7d818](https://github.com/first-fluke/fullstack-starter/commit/cb7d8181e4923bd010d79dad4ff4ad2ba2801391))

## [2.7.1](https://github.com/first-fluke/fullstack-starter/compare/v2.7.0...v2.7.1) (2026-01-29)


### Bug Fixes

* prevent path traversal vulnerability in dashboard server ([22fed9d](https://github.com/first-fluke/fullstack-starter/commit/22fed9d80012ed18a64c262a2597284146177511))

## [2.7.0](https://github.com/first-fluke/fullstack-starter/compare/v2.6.0...v2.7.0) (2026-01-29)


### Features

* add multi-agent orchestration skills from subagent-orchestrator ([cdfa245](https://github.com/first-fluke/fullstack-starter/commit/cdfa245bc74db313ebe17d79212f1135c55b084b))

## [2.6.0](https://github.com/first-fluke/fullstack-starter/compare/v2.5.0...v2.6.0) (2026-01-27)


### Features

* add new agent skills and their associated reference documentation ([afc2363](https://github.com/first-fluke/fullstack-starter/commit/afc2363722e02699f6c8e19aa58872fae85d1f90))

## [2.5.0](https://github.com/first-fluke/fullstack-starter/compare/v2.4.0...v2.5.0) (2026-01-23)


### Features

* **root:** add postgres best practices skill ([99c6f25](https://github.com/first-fluke/fullstack-starter/commit/99c6f2567a2a53abd7692a3f51ec39eb495ae450))

## [2.4.0](https://github.com/first-fluke/fullstack-starter/compare/v2.3.0...v2.4.0) (2026-01-19)


### Features

* Add comprehensive AI agent skills library ([615ed8f](https://github.com/first-fluke/fullstack-starter/commit/615ed8f0256c4b890568321abfa31064ed2d08fe))
* Add comprehensive AI agent skills library ([4d6d56d](https://github.com/first-fluke/fullstack-starter/commit/4d6d56d14d048b37ec5c9196144cacded528bdf6))

## [2.3.0](https://github.com/first-fluke/fullstack-starter/compare/v2.2.2...v2.3.0) (2026-01-19)


### Features

* **infra:** add Firestore and Vertex AI resources ([95fe4aa](https://github.com/first-fluke/fullstack-starter/commit/95fe4aa620ad2e27dc4ce255e96c4047f759a74b))
* **infra:** add Firestore and Vertex AI resources ([d9e3b70](https://github.com/first-fluke/fullstack-starter/commit/d9e3b705f2c4e207cde89b54da633e735bb7d3ea))

## [2.2.2](https://github.com/first-fluke/fullstack-starter/compare/v2.2.1...v2.2.2) (2026-01-18)


### Bug Fixes

* **web:** resolve typescript errors in auth-client and custom instance ([4350494](https://github.com/first-fluke/fullstack-starter/commit/4350494f79e36de675354ba2495701759492874d))

## [2.2.1](https://github.com/first-fluke/fullstack-starter/compare/v2.2.0...v2.2.1) (2026-01-17)


### Bug Fixes

* **mobile:** update swagger_parser config to latest format ([a517317](https://github.com/first-fluke/fullstack-starter/commit/a5173179062cd55cbf706f094f22a4f8e084a0a8))

## [2.2.0](https://github.com/first-fluke/fullstack-starter/compare/v2.1.0...v2.2.0) (2026-01-17)


### Features

* add gcp-migration skill and fix reviewdog ci errors ([a27edfa](https://github.com/first-fluke/fullstack-starter/commit/a27edfacb1383c9b112edf82d985e9ddb33d93c2))
* add gcp-migration skill and fix reviewdog ci errors ([8918f17](https://github.com/first-fluke/fullstack-starter/commit/8918f17896be9c3255afa16869e6bbae0432e42b))
* GCP 마이그레이션 스킬 및 가이드 문서 추가 ([f0731c9](https://github.com/first-fluke/fullstack-starter/commit/f0731c9774d1264295cd443b3f5f2a7d90c4ac00))


### Bug Fixes

* **ci:** reviewdog biome/ruff 포맷 지원 문제 수정 ([0a1ff7b](https://github.com/first-fluke/fullstack-starter/commit/0a1ff7b0e74aca4950b00aa55419789ed86ef9fa))

## [2.1.0](https://github.com/first-fluke/fullstack-starter/compare/v2.0.0...v2.1.0) (2026-01-16)


### Features

* add db:migrate task and sort tasks alphabetically ([e66a494](https://github.com/first-fluke/fullstack-starter/commit/e66a494fbcca1a5e09cd1f523ea86e1c7cee679d))

## [2.0.0](https://github.com/first-fluke/fullstack-starter/compare/v1.3.0...v2.0.0) (2026-01-16)


### ⚠ BREAKING CHANGES

* **api:** existing tokens are incompatible, users need to re-login

### Features

* add react best practices skill and update biome config ([c5de500](https://github.com/first-fluke/fullstack-starter/commit/c5de50092ff7eb1d12f58aa3ad192daa416607a2))
* recommend `@reactuses/core` for advanced event handlers, global event listeners, and client-side storage patterns ([710350f](https://github.com/first-fluke/fullstack-starter/commit/710350f9a9dbfe1d792dd9ce09ca95fd21bb0848))


### Bug Fixes

* **api:** resolve ruff lint errors ([c49492a](https://github.com/first-fluke/fullstack-starter/commit/c49492a58e533b92cfce2de05bf07f753ccc001d))


### Code Refactoring

* **api:** migrate from python-jose to jwcrypto for JWE ([5d42928](https://github.com/first-fluke/fullstack-starter/commit/5d4292877ef065fa277a84a175f5cd863f5d3cd4))

## [1.3.0](https://github.com/first-fluke/fullstack-starter/compare/v1.2.0...v1.3.0) (2026-01-15)


### Features

* implement stateless JWE authentication and add documentation ([edf6c40](https://github.com/first-fluke/fullstack-starter/commit/edf6c40439b5f7b7baf808aec32a2b2c138eb7ca))

## [1.2.0](https://github.com/first-fluke/fullstack-starter/compare/v1.1.0...v1.2.0) (2026-01-14)


### Features

* **web:** add T3 Env schema ([78adbfe](https://github.com/first-fluke/fullstack-starter/commit/78adbfef969cb2daae5af1f74de804645b9ef0bf))


### Bug Fixes

* **web:** handle optional params in not-found page ([4839c21](https://github.com/first-fluke/fullstack-starter/commit/4839c21e2d916c210741b402d54ec5491dee97df))
* **web:** migrate client env variables to T3 Env ([b740527](https://github.com/first-fluke/fullstack-starter/commit/b7405270a0fefe95b94acaf5555758eab96b7bd6))
* **web:** migrate server env variables to T3 Env ([43960cb](https://github.com/first-fluke/fullstack-starter/commit/43960cb284777f7e5ca69f941c2778896c17fb52))

## [1.1.0](https://github.com/first-fluke/fullstack-starter/compare/v1.0.1...v1.1.0) (2026-01-13)


### Features

* **web:** add @reactuses/core and reorganize atoms ([cf5e4cb](https://github.com/first-fluke/fullstack-starter/commit/cf5e4cb8726213259b3ed2244f622d532819801f))

## [1.0.1](https://github.com/first-fluke/fullstack-starter/compare/v1.0.0...v1.0.1) (2026-01-12)


### Bug Fixes

* **api:** resolve ruff lint errors ([f28a4c8](https://github.com/first-fluke/fullstack-starter/commit/f28a4c81a18423c84ad65b98122fdf6f3c15c284))
* **ci:** replace pyright with mypy in pipelines ([6ee1db3](https://github.com/first-fluke/fullstack-starter/commit/6ee1db338bc40ad125273ef8af8cfec2d94f13c6))
* **mobile:** resolve lint errors and comply with very_good_analysis ([0b3c8c4](https://github.com/first-fluke/fullstack-starter/commit/0b3c8c48cf13c28fa93d279409da68d47ff116d4))
* standardize Python version to 3.12 across all configurations ([3893d15](https://github.com/first-fluke/fullstack-starter/commit/3893d151d23afe7a7b6b2b9f2cf9b8ba3ba6eb58))
* **worker:** allow empty test suite to pass in pre-push hook ([11ef628](https://github.com/first-fluke/fullstack-starter/commit/11ef628c9d94e9938cbfb654c273feeb3d016faa))

## 1.0.0 (2026-01-12)


### Features

* add CodeQL SAST, rate limiting, pagination, and architecture diagram ([7b37139](https://github.com/first-fluke/fullstack-starter/commit/7b371391f14cce3406886913a3764dea6a6c17ab))
* add production hardening with Fastlane, Firebase Crashlytics, OpenTelemetry ([420cea6](https://github.com/first-fluke/fullstack-starter/commit/420cea6ed80ac3b8ec73d8d6844645425b91f00e))
* add release-please for template versioning ([b8c815b](https://github.com/first-fluke/fullstack-starter/commit/b8c815be4617323184743cd73ff5e511cf6bae49))
* add root-level infra:up/down tasks and GitHub stars badge ([8dd9af9](https://github.com/first-fluke/fullstack-starter/commit/8dd9af9e8caf4eab986f8afdeade0c788850d6a7))
* **i18n:** add shared i18n package as single source of truth ([9b93d27](https://github.com/first-fluke/fullstack-starter/commit/9b93d2707f170303d99e18cddedb877e2c753a14))
* initial fullstack starter template ([46f9f26](https://github.com/first-fluke/fullstack-starter/commit/46f9f260017515f141e9efb81580b811b49578ba))
* **mise:** add git:pre-push task for branch validation and conditional tests ([3279fd8](https://github.com/first-fluke/fullstack-starter/commit/3279fd896e42c3ed3faf980fec6629b448e93fa9))
* **mobile:** add forui UI library and upgrade Flutter to 3.38 ([00d5755](https://github.com/first-fluke/fullstack-starter/commit/00d57556fee085dc81cfea69a0200e7564e2d191))
* **web:** add production-ready Next.js config and UI registries ([fa109de](https://github.com/first-fluke/fullstack-starter/commit/fa109deeeafd48260a37756463ad1f34cf4c0b6b))
* **web:** add PWA support with Serwist and essential app files ([59f97f1](https://github.com/first-fluke/fullstack-starter/commit/59f97f1cf7fbdf0cd9b4891494f127f9881637d8))
* **web:** add security headers to Next.js config ([1c30de7](https://github.com/first-fluke/fullstack-starter/commit/1c30de78d1584d542773e05d89108575f867c17d))
* **web:** add TanStack devtools and form context setup ([b6ba47f](https://github.com/first-fluke/fullstack-starter/commit/b6ba47ff9656bacd296297f82bf91f897815b7ee))
* **web:** add useIsClient hook for SSR-safe client detection ([e1455d1](https://github.com/first-fluke/fullstack-starter/commit/e1455d1ba72a34ab4a32d37bd78a0757ceca863c))
* **web:** disable X-Powered-By header ([8d43c65](https://github.com/first-fluke/fullstack-starter/commit/8d43c65af7e37e9599797518b26cd9d1d879eb20))


### Bug Fixes

* **i18n:** move mobile arb files to lib/i18n/messages ([1ae76dd](https://github.com/first-fluke/fullstack-starter/commit/1ae76dd46771df222487f1e9744d11fe2bc749bd))
* **i18n:** move web messages to src/config/messages ([d7ee63a](https://github.com/first-fluke/fullstack-starter/commit/d7ee63af9bfb122aa242ba5b664afdb0c0d81e75))
* simplify gh api star command ([9433e28](https://github.com/first-fluke/fullstack-starter/commit/9433e280881c3a00b7467e2eff54130eb975bc99))
* use correct gh api command for starring repository ([0e40335](https://github.com/first-fluke/fullstack-starter/commit/0e403352742557cfe6224fa563ed595020e7f1ff))
* use gh-star extension for starring repository ([a9e2501](https://github.com/first-fluke/fullstack-starter/commit/a9e2501de036222f1106da271aada4e15e3c23ef))
