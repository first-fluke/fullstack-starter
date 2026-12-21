#!/usr/bin/env bash
# Regenerates the API client in lib/core/network/api from ../api/openapi.json.
# Run it through `mise //apps/mobile:gen:api`.
#
# 1. tool/normalize_openapi.dart writes .dart_tool/swagger_parser/openapi.json,
#    the copy of the OpenAPI document that swagger_parser.yaml reads. It drops
#    one schema construct swagger_parser cannot map; see the tool for details.
# 2. The output directory is removed first. It holds only generated files, so
#    this also drops clients and models that no longer exist, together with
#    their build_runner parts.
# 3. swagger_parser writes the Retrofit clients and Freezed models.
# 4. build_runner writes their .g.dart and .freezed.dart parts.
set -euo pipefail
cd "$(dirname "$0")/.."

dart run tool/normalize_openapi.dart ../api/openapi.json .dart_tool/swagger_parser/openapi.json
rm -rf lib/core/network/api
dart run swagger_parser
dart run build_runner clean
dart run build_runner build --delete-conflicting-outputs
