"""The committed OpenAPI document is the one Litestar builds, unmodified.

Web (Orval) and mobile (swagger_parser) generate their clients from
``openapi.json``. Regenerate it with ``mise //apps/api:gen:openapi`` and then
the clients with ``mise gen:api`` whenever this test fails.
"""

import json
from pathlib import Path

from src.main import app

OPENAPI_PATH = Path(__file__).parent.parent / "openapi.json"


def test_committed_openapi_matches_litestar_document() -> None:
    committed = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    built = json.loads(json.dumps(app.openapi_schema.to_schema()))
    assert committed == built


def test_operation_ids_are_handler_names() -> None:
    operation_ids = {
        operation["operationId"]
        for path_item in app.openapi_schema.to_schema()["paths"].values()
        for operation in path_item.values()
        if isinstance(operation, dict) and "operationId" in operation
    }
    assert {"login", "refresh_token", "get_me", "health_check"} <= operation_ids
