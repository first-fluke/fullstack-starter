#!/bin/sh
__oma_bin=""
if [ -n "${OMA_BIN:-}" ] && [ -x "${OMA_BIN}" ]; then
  __oma_bin="${OMA_BIN}"
elif command -v oma >/dev/null 2>&1; then
  # On Windows each "$( )" starts one more process. Bash 4 can do without.
  [ "${BASH_VERSINFO:-0}" -ge 4 ] && hash oma && eval '__oma_bin="${BASH_CMDS[oma]:-}"'
  [ -n "$__oma_bin" ] || __oma_bin="$(command -v oma)"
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
  # npm on Windows writes oma as a shell script that starts more processes
  # before Node. Start Node with the file itself only when $__oma_bin is that
  # oma npm shim and cli.js lies beside it. OMA_BIN may hold a Windows or mixed
  # path, so split on the last '/' or backslash.
  __oma_dir=""
  __oma_base=""
  __oma_cli=""
  case "$__oma_bin" in
    *[/\\]*)
      __oma_dir=${__oma_bin%[/\\]*}
      __oma_base=${__oma_bin##*[/\\]}
      ;;
  esac
  __oma_node=""
  case "$__oma_base" in
    oma|oh-my-agent)
      if [ -f "$__oma_bin" ] && [ ! -L "$__oma_bin" ]; then
        __oma_cli="$__oma_dir/node_modules/oh-my-agent/bin/cli.js"
        if [ -f "$__oma_cli" ]; then
          __oma_shim_basedir=0
          __oma_shim_target=0
          __oma_lines=0
          while IFS= read -r __oma_line; do
            __oma_lines=$((__oma_lines + 1))
            [ "$__oma_lines" -gt 32 ] && break
            case "$__oma_lines $__oma_line" in
              '1 #!/bin/sh'*) ;;
              '1 '*)
                break
                ;;
              *' basedir=$(dirname '*)
                __oma_shim_basedir=1
                ;;
              *' "$basedir/node_modules/oh-my-agent/bin/cli.js"'*)
                __oma_shim_target=1
                ;;
            esac
          done < "$__oma_bin"
          if [ "$__oma_shim_basedir" = 1 ] && [ "$__oma_shim_target" = 1 ]; then
            if [ -x "$__oma_dir/node.exe" ]; then
              __oma_node="$__oma_dir/node.exe"
            elif command -v node >/dev/null 2>&1; then
              __oma_node="node"
            fi
          fi
        fi
      fi
      ;;
  esac
  # Run oma hook; swallow a non-zero exit so the wrapper is always fail-open.
  if [ -n "$__oma_node" ]; then
    "$__oma_node" "$__oma_cli" hook run "$@" || true
  else
    "$__oma_bin" hook run "$@" || true
  fi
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
