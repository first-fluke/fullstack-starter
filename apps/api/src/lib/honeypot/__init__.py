"""Decoy-only ASGI interception ahead of Litestar route resolution."""

import secrets
from time import monotonic

from litestar import Litestar
from litestar.types import ASGIApp, Receive, Scope, Send

from src.lib.config import Settings
from src.lib.honeypot.decoys import PREFIX, matches
from src.lib.honeypot.visitors import Visitors
from src.lib.honeypot.world import RelayWorld, Visit

_LIMITS = {b"user-agent": 160, b"cookie": 4096, b"x-relay-pass": 80, b"x-handover": 32}


class Honeypot:
    def __init__(self, app: ASGIApp, *, key: bytes, docs_disabled: bool) -> None:
        self.app = app
        self.world = RelayWorld(key)
        self.docs_disabled = docs_disabled
        self.visitors = Visitors()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not matches(
            scope["path"], docs_disabled=self.docs_disabled
        ):
            await self.app(scope, receive, send)
            return

        path = scope["path"]
        headers = {
            name.decode(): value[: limit + 1].decode("latin1")
            for name, value in scope["headers"]
            if (limit := _LIMITS.get(name))
        }
        ip = scope["client"][0] if scope["client"] else ""
        session = self.world.session(ip, headers.get("user-agent", ""))
        node = ""
        if path.startswith(PREFIX):
            visit = self.world.visit(path, headers, session)
            if visit.owners:
                session = visit.owners[0]
            if visit.reply.status == 200:
                node = path[len(PREFIX) :].partition("/")[0]
        else:
            _, owners = self.world.owners(headers)
            session = owners[0] if owners else session
            visit = Visit(
                self.world.entry(path.rstrip("/"), session),
                "entry",
                owners,
                resource="entry",
            )

        reply = visit.reply
        fields = [
            *reply.headers,
            (b"content-type", reply.content_type),
            (b"content-length", str(len(reply.body)).encode()),
            (b"x-content-type-options", b"nosniff"),
        ]
        body = b"" if scope["method"] == "HEAD" else reply.body
        size = len(body) + 2 + sum(len(k) + len(v) + 4 for k, v in fields)
        self.visitors.record(
            self.world.operator_id(session),
            self.world.session(ip, ""),
            monotonic(),
            visit,
            node,
            size,
        )
        await send({
            "type": "http.response.start",
            "status": reply.status,
            "headers": fields,
        })
        await send({"type": "http.response.body", "body": body, "more_body": False})


def install_honeypot(app: Litestar, settings: Settings) -> None:
    # Route middleware only sees matched handlers. Keep decoys outside the
    # router to avoid publishing routes or resolving application dependencies.
    if not settings.HONEYPOT_ENABLED:
        return
    secret = settings.JWE_SECRET_KEY
    if not secret or secret == Settings.model_fields["JWE_SECRET_KEY"].default:
        # The development placeholder is public. Use a process-local secret.
        key = secrets.token_bytes(32)
    else:
        key = secret.encode()
    app.asgi_handler = Honeypot(
        app.asgi_handler, key=key, docs_disabled=app.openapi_config is None
    )
