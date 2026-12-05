#!/usr/bin/env bash
# Duplicate deliveries from a project + global double install are dropped
# inside `oma hook run` (payload hash + this wrapper's path); distinct events
# always run.
__oma_bin=""
if [ -n "${OMA_BIN:-}" ] && [ -x "${OMA_BIN}" ]; then
  __oma_bin="${OMA_BIN}"
elif command -v oma >/dev/null 2>&1; then
  __oma_bin="$(command -v oma)"
else
  # PATH is minimal under GUI-launched agents; check the usual install dirs.
  for __oma_candidate in "$HOME/.bun/bin/oma" "$HOME/.local/bin/oma" "$HOME/.local/share/mise/shims/oma" "$HOME"/.local/share/mise/installs/node/*/bin/oma "$HOME/.volta/bin/oma" "$HOME/.npm-global/bin/oma" "$HOME/AppData/Roaming/npm/oma" "$HOME/AppData/Local/mise/shims/oma" "/opt/homebrew/bin/oma" "/usr/local/bin/oma"; do
    if [ -x "$__oma_candidate" ]; then
      __oma_bin="$__oma_candidate"
      break
    fi
  done
fi
if [ -n "$__oma_bin" ]; then
  # Run oma hook; swallow a non-zero exit so the wrapper is always fail-open.
  OMA_HOOK_WRAPPER="$0" "$__oma_bin" hook run "$@" || true
else
  # No oma: every handler is skipped (fail-open), except that a declared
  # scm.merge_invariants gate must not vanish with it. Deny a merge/push shell
  # command in such a project; anything else still passes.
  __oma_event=""
  __oma_prev=""
  for __oma_arg in "$@"; do
    [ "$__oma_prev" = "--event" ] && __oma_event="$__oma_arg"
    __oma_prev="$__oma_arg"
  done
  case "$(printf '%s' "$__oma_event" | tr '[:upper:]' '[:lower:]')" in
    pretooluse|beforetoolcall)
      __oma_config=""
      for __oma_dir in "${CLAUDE_PROJECT_DIR:-}" "$(git rev-parse --show-toplevel 2>/dev/null)" "$PWD"; do
        if [ -n "$__oma_dir" ] && [ -f "$__oma_dir/.agents/oma-config.yaml" ]; then
          __oma_config="$__oma_dir/.agents/oma-config.yaml"
          break
        fi
      done
      if [ -n "$__oma_config" ] &&
        grep -Eq '^[[:space:]]+merge_invariants:[[:space:]]*($|#|\[[[:space:]]*[^][:space:]])' "$__oma_config" &&
        cat | grep -Eq '"(command|CommandLine)"[[:space:]]*:[[:space:]]*"([^"\\]|\\.)*(git([[:space:]]+[^[:space:]"\\]+)*[[:space:]]+(merge|push)|gh[[:space:]]+pr[[:space:]]+merge|gh[[:space:]]+api[[:space:]]([^"\\]|\\.)*merge)'; then
        printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"[oma hook] Blocked: this project declares scm.merge_invariants in .agents/oma-config.yaml, but the oma CLI was not found, so the merge invariant cannot run. Install oh-my-agent (npm install -g oh-my-agent) or set OMA_BIN to the oma executable, then retry."}}'
        printf '%s\n' '[oma hook] Blocked: this project declares scm.merge_invariants in .agents/oma-config.yaml, but the oma CLI was not found, so the merge invariant cannot run. Install oh-my-agent (npm install -g oh-my-agent) or set OMA_BIN to the oma executable, then retry.' >&2
        exit 2
      fi
      ;;
  esac
fi
exit 0
