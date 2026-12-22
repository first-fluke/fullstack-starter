#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

varlock=./node_modules/.bin/varlock
schemas=(./ ./apps/api/ ./apps/worker/ ./apps/web/ ./apps/mobile/ ./apps/infra/ ./apps/infra/freemium/)

case "${1:-}" in
  check)
    for schema in "${schemas[@]}"; do
      echo "Validating $schema"
      "$varlock" load --path "$schema"
    done
    # Every key needs a description comment and a @type= annotation above it.
    awk '
      FNR == 1 { text = type = 0 }
      /^#[ \t]*---/ || !/^#/ && !/^[A-Z][A-Z0-9_]*=/ { text = type = 0; next }
      /@type=/ { type = 1 }
      /^#+[ \t]*[^@# \t]/ { text = 1 }
      /^[A-Z]/ {
        key = $0; sub(/=.*/, "", key)
        if (!text) { print FILENAME ":" FNR ": missing description: " key; bad = 1 }
        if (!type) { print FILENAME ":" FNR ": missing @type=: " key; bad = 1 }
        text = type = 0
      }
      END { exit bad }
    ' "${schemas[@]/%/.env.schema}"
    ;;
  scan)
    # Varlock 1.25 selects staged paths but reads their working-tree contents.
    # Materialize the index versions so partially staged files are checked too.
    snapshot=$(mktemp -d "${TMPDIR:-/tmp}/varlock-index.XXXXXX")
    trap 'rm -rf -- "$snapshot"' EXIT
    git diff --cached --name-only --diff-filter=ACMR --ignore-submodules=all -z > "$snapshot/paths"
    mkdir "$snapshot/files"
    while IFS= read -r -d '' file; do
      mkdir -p "$snapshot/files/$(dirname "$file")"
      git show ":$file" > "$snapshot/files/$file"
    done < "$snapshot/paths"

    for schema in "${schemas[@]}"; do
      "$varlock" scan --path "$schema" "$snapshot/files"
    done
    ;;
  types)
    "$varlock" codegen --path ./apps/web/
    "$varlock" codegen --path ./apps/infra/freemium/
    ;;
  *)
    echo "Usage: $0 {check|scan|types}" >&2
    exit 2
    ;;
esac
