#!/usr/bin/env bash
# Run one pre-push gate from hk.pkl and cache a clean pass by the git tree of
# the paths that gate reads.
#
#   scripts/pre-push.sh "apps/api" mise //apps/api:test
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

cache="$(cd "$(git rev-parse --git-common-dir)" && pwd)/pre-push-cache"
mkdir -p "$cache"
find "$cache" -type f -mtime +14 -delete 2>/dev/null || true

read -ra deps <<< "mise.toml hk.pkl scripts/pre-push.sh $1"
shift
trees() {
  echo "$*"
  for path in "${deps[@]}"; do
    git rev-parse --verify -q "HEAD:$path" || echo "absent $path"
  done
}
marker="$cache/$(trees "$@" | git hash-object --stdin)"
if [ -f "$marker" ]; then
  echo "[pre-push] unchanged since it last passed, skipping: $*"
  exit
fi
"$@"
if [ -z "$(git status --porcelain -- "${deps[@]}")" ]; then
  : > "$marker"
else
  echo "[pre-push] passed but not cached (uncommitted changes present): $*"
fi
