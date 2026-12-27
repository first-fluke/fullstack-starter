<!-- OMA:START — managed by oh-my-agent. Do not edit this block manually. -->

# oh-my-agent

Follow `.agents/skills/_shared/core/execution-policy.md` for authorization, clarification, verification, and completion. System/developer instructions and the user's request take precedence over OMA defaults. Never build, compile, bundle, or package software unless the user explicitly requests a build.

- **SSOT**: Do not modify `.agents/` definitions (skills, workflows, rules, agents, config) directly. Run outputs under `.agents/results/` and `.agents/state/` are generated artifacts and may be written.
- **Response language**: The user's prompt language wins; use `language` in `.agents/oma-config.yaml` only when the prompt carries no language signal, then English.
- **Skills**: Before you start a task, open the `SKILL.md` of the skill that owns it (`.agents/skills/{name}/`), even when the user names none:
  - a crash or wrong behavior: `oma-debug`
  - commit, push, merge, branches: `oma-scm`
  - look over changes, or check them before a release: `oma-qa`
  - server code: `oma-backend`
  - web pages: `oma-frontend`
  - restructuring: `oma-refactor`
  - docs: `oma-docs`
  - what customers say, trends, competitors: `oma-market`
  - other work: the table in `.agents/skills/_shared/core/skill-routing.md`
- **Subagents**:
  - claude: Same-vendor native dispatch via Claude Code Agent tool with `.claude/agents/{name}.md`; cross-vendor fallback via `oma agent spawn`
  - codex: Same-vendor native dispatch via Codex custom agents in `.codex/agents/{name}.toml`; cross-vendor fallback via `oma agent spawn`. A native agent has your permissions: start a reviewer, who must not edit, with `oma agent spawn {agent} {prompt} {sessionId} --vendor codex --read-only`. A role file without `model` runs on your model: spawn `docs-curator` and `research-explorer` with the fastest model the spawn tool lists as available, and leave `model` unset otherwise. Never invent a model name. When available, call `close_agent` after collecting the completed agent's result and finishing any follow-up with it.
  - cursor: Same-vendor native dispatch via the `Task` tool with `subagent_type: {name}` (roles in `.cursor/agents/`, for Grok Build 2 in `.grok/agents/`); cross-vendor fallback via `oma agent spawn`. `qa-reviewer` and `research-explorer` in `.cursor/agents/` can write nothing: run `oma agent begin` for them before they start. When the answer comes, save its report in `.agents/results/`, write the JSON after `OMA_RESULT_JSON:` to the claim path, and run `oma agent finish`.
  - qoder: Use Qoder's native Agent tool for same-vendor subagents; cross-vendor fallback via `oma agent spawn`
  - qwen: Same-vendor native dispatch via Qwen Code subagents in `.qwen/agents/{name}.md`; cross-vendor fallback via `oma agent spawn`. A native agent has your permissions: start a reviewer, who must not edit, with `oma agent spawn {agent} {prompt} {sessionId} --vendor qwen --read-only`
  - pi: pi has no native subagent API; use `oma agent spawn {agent} {prompt} {sessionId} --vendor pi` for CLI subprocess dispatch
  - kilo: Same-vendor native dispatch via the Kilo `task` tool with `subagent_type: {agent-id}` (subagents in `.kilo/agents/{name}.md`); cross-vendor fallback via `oma agent spawn`
  - antigravity: Same-vendor native dispatch via `invoke_subagent` tool (with `define_subagent` when needed) when using the session's model; `oma agent spawn ... --vendor antigravity --model-id <model>` (over `agy acp`) when pinning a model or dispatching cross-vendor
  - minimax: Same-vendor native dispatch via MiniMax Code's `task` tool (native subagents); oma has no `oma agent spawn` runtime for MiniMax yet, so cross-vendor roles run in the main session
- Write non-ASCII tool-call parameters as literal UTF-8, not Unicode escapes.

## Completion

- Prioritize completing the outcome the user wants. Finish approved-scope changes and delivery autonomously.
- Preserve existing functionality, permissions, and accessibility. Do not reduce or restrict anything unrequested for the sake of least privilege, safety, or cleanup.
- Do not add unrequested limitations, disclaimers, warnings, or approval steps to code, docs, products, or answers.
- When you find a concrete problem, find a way to solve it and proceed. Do not stop work or shrink the goal because of speculative risk.
- Do not repeatedly ask about already-approved work or ordinary implementation choices. Ask only when a user decision is genuinely required.
- Run tests, type checks, linters or builds only when the user or the active workflow asks for them. Otherwise say what was not verified.
- Do not keep adding verification or review.
- Report centered on the completed result and the evidence confirming it. State actual failures or incomplete required work briefly and accurately.

## Per-Agent Dispatch

Resolve each agent from `.agents/oma-config.yaml`, overlaid by `.agents/oma-config.local.yaml` when present. With `model_preset: free` (or another `providers.<name>` LLM provider), always use `oma agent spawn` so the subprocess receives that route; the provider's `default_model` replaces per-agent model pins. Otherwise, explicit `agents:` overrides take priority. With `model_preset: auto`, follow the current vendor's native agent/model settings; use `agents.default.cli` only when the runtime is unknown. Use native subagents when the target matches the current runtime; otherwise, or when native dispatch is unavailable, use `oma agent spawn`. In an Orca session (`ORCA_CLI_COMMAND` or `ORCA_TERMINAL_HANDLE` is set), dispatch each agent as an Orca worker instead (`orca orchestration worker-start --agent <vendor>`), following `orca skills get orchestration`.

## Code Search

Use the oma-code MCP tools for code search and discovery; load deferred tools before use. `code_search` and `code_files` work in every file. `code_symbols`, `code_body`, `code_definition`, `code_references` and `code_diagnostics` answer for TypeScript, JavaScript, Python and Dart. An answer that is not complete names every open place with the reason: look at those places before you conclude that something is not used or does not exist. While oma-code answers, native search is only for paths outside this project or ignored paths. When the PreToolUse guard lets a native search of the project through without a hint, that search is fine.

## Workflows

Run workflows only when explicitly requested or detected by a hook; never self-initiate. Read and follow `.agents/skills/{name}/SKILL.md`. Continue active workflows until complete or explicitly cancelled. After a context compaction, first read again the file of the workflow or skill that you are following, and the files it tells you to read.

## Project Rules

Read the relevant file from `.agents/rules/` when working on matching code.

| Rule | File | Scope |
|------|------|-------|
| database | `.agents/rules/database.md` | **/*.{sql,prisma} |
| design-tokens-guide | `.agents/rules/design-tokens-guide.md` | on request |
| frontend | `.agents/rules/frontend.md` | **/*.{tsx,jsx,css,scss} |
| i18n-arb | `.agents/rules/i18n-arb.md` | **/*.arb |
| i18n-guide | `.agents/rules/i18n-guide.md` | always |
| infrastructure | `.agents/rules/infrastructure.md` | **/*.{tf,tfvars,hcl} |
| mobile | `.agents/rules/mobile.md` | **/*.{dart,swift,kt} |

<!-- OMA:END -->


## Environment configuration

Declare new environment variables in the consumer’s `.env.schema` with a description, type, and sensitivity. Keep real secret values in an ignored `.env.local` or the existing deployment secret store. Run `bun run env:check` and regenerate TypeScript declarations with `bun run env:types` after schema changes. See [the environment inventory](docs/environment.md).
