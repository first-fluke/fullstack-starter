#!/usr/bin/env bash
# Regenerates the API client in lib/core/network/api from ../api/openapi.json.
# Run it through `mise //apps/mobile:gen:api`.
#
# 1. tool/normalize_openapi.dart writes .dart_tool/swagger_parser/openapi.json,
#    the copy of the OpenAPI document that swagger_parser.yaml reads. It
#    rewrites two Litestar schema shapes into equivalent ones swagger_parser
#    maps cleanly; see the tool for details.
# 2. The output directory is removed first. It holds only generated files, so
#    this also drops clients and models that no longer exist, together with
#    their build_runner parts.
# 3. swagger_parser writes the Retrofit clients and Freezed models, and
#    build_runner writes their .g.dart and .freezed.dart parts.
# 4. tool/fix_generated_api.dart runs dart fix and rewrites what dart fix
#    leaves, until the output meets analysis_options.yaml with no findings.
#    swagger_parser does not follow very_good_analysis, and no ignore comment
#    or exclude may hide that.
# 5. build_runner runs again so the parts match the fixed sources.
# 6. The output is formatted and must analyze clean with no ignore comments.
set -euo pipefail
cd "$(dirname "$0")/.."

api=lib/core/network/api

dart run tool/normalize_openapi.dart ../api/openapi.json .dart_tool/swagger_parser/openapi.json
rm -rf "$api"
dart run swagger_parser
dart run build_runner clean
dart run build_runner build
dart run tool/fix_generated_api.dart "$api"
dart run build_runner build
dart format "$api"
dart analyze --fatal-infos --fatal-warnings "$api"
if grep -rn -E '//[[:space:]]*ignore(_for_file)?:' "$api" --include='*.dart' \
  --exclude='*.g.dart' --exclude='*.freezed.dart'; then
  echo "gen-api: generated sources must not contain ignore comments" >&2
  exit 1
fi
