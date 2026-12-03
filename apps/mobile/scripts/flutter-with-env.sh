#!/bin/sh
set -eu

exec flutter "$@" \
  "--dart-define=APP_ENV=${APP_ENV:-dev}" \
  "--dart-define=APP_BASE_URL=${APP_BASE_URL:-}"
