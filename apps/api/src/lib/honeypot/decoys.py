"""Static entry points. Never reflect caller-controlled paths or headers."""

import json
from typing import NamedTuple

PREFIX = "/_t/relay/"
MAX_BODY = 4096
_ALIASES = {"/swagger.json", "/v1/openapi.json", "/api/openapi.json", "/api-docs"}
_PROD = {"/openapi.json", "/docs", "/redoc", "/docs/openapi.json"}
_CLASSIC = {
    "/wp-login.php",
    "/wp-admin",
    "/backup.zip",
    "/db.sql",
    "/config.json",
    "/docker-compose.yml",
    "/Dockerfile",
    "/api",
    "/api/admin/ai-config",
    "/v1/models",
    "/.git",
    "/actuator",
    "/debug",
    "/api/auth/verify",
}
_PRIVATE = ((b"cache-control", b"private, no-store"),)
TEXT = b"text/plain; charset=utf-8"


class Reply(NamedTuple):
    status: int
    body: bytes
    headers: tuple[tuple[bytes, bytes], ...] = _PRIVATE
    content_type: bytes = b"application/json"


def compact_json(data: object) -> bytes:
    return json.dumps(data, separators=(",", ":")).encode()


def matches(path: str, *, docs_disabled: bool) -> bool:
    if path.startswith(PREFIX):
        return True
    if len(path) > 256:
        return False
    path = path.rstrip("/")
    return (
        path in _CLASSIC
        or path in _ALIASES
        or (docs_disabled and path in _PROD)
        or path.startswith(("/.git/", "/.env", "/debug/", "/actuator/"))
    )


def entry(path: str, link: str, token: str) -> Reply:
    gateway = {"export": link, "headers": {"X-Relay-Pass": token}}
    if path in _ALIASES or path in _PROD:
        operation = {
            "summary": "List bookings and export papers",
            "parameters": [
                {
                    "name": "X-Relay-Pass",
                    "in": "header",
                    "required": True,
                    "schema": {"type": "string"},
                    "example": token,
                }
            ],
            "responses": {"200": {"description": "Bookings"}},
        }
        return Reply(
            200,
            compact_json({
                "openapi": "3.0.3",
                "info": {"title": "Fellwater Freight", "version": "1.2"},
                "paths": {link: {"get": operation}},
            }),
        )
    if path.startswith("/.env"):
        text = (
            f"APP_ENV=production\nPARTNER_PATH={link}\nPARTNER_X_RELAY_PASS={token}\n"
        )
    elif path == "/.git/config":
        text = f'[http "{link}"]\n    extraHeader = X-Relay-Pass: {token}\n'
    elif path == "/docker-compose.yml":
        text = (
            "services:\n  tally:\n    image: wharf-tally:3.8\n    environment:\n"
            f"      BOOKINGS_PATH: {link}\n"
            f"      BOOKINGS_HEADER: 'X-Relay-Pass: {token}'\n"
        )
    elif path == "/config.json":
        return Reply(
            200,
            compact_json({
                "gateway": gateway,
                "exports": {
                    "bookings": link,
                    "headers": gateway["headers"],
                },
            }),
        )
    else:
        return Reply(
            404,
            compact_json({
                "status_code": 404,
                "detail": "Not Found",
                "gateway": gateway,
            }),
        )
    return Reply(200, text.encode(), content_type=TEXT)
