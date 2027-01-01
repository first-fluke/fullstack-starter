import hashlib
import json
from typing import Any, cast

import pytest
from httpx import ASGITransport, AsyncClient
from litestar import Litestar
from structlog.testing import capture_logs

from src.lib.config import Settings
from src.lib.honeypot import Honeypot, install_honeypot
from src.lib.honeypot.decoys import MAX_BODY, PREFIX, Reply
from src.lib.honeypot.freight import DESKS, sealed_export
from src.lib.honeypot.handover import KINDS, worksheet
from src.lib.honeypot.visitors import Visitors
from src.lib.honeypot.world import RelayWorld, Visit

SIGNING_KEY = bytes(range(32))


@pytest.fixture
def reset_database() -> None:
    """Override the API suite's SQLite fixture for these pure unit tests."""


@pytest.fixture
def reset_rate_limits() -> None:
    """No application stores are required."""


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def test_dispatch_sheets_have_reproducible_public_checks_and_exact_answers() -> None:
    ref = "BL-CF7251-179"
    chain = f"{ref}/00000001"
    for _ in range(8):
        chain = _digest(chain)
    examples = [
        ("00000001", chain),
        ("1798761600001", _digest(f"1798761600001|{ref}")),
        ("0000-0001", _digest(f"{ref}:{_digest('0000')}:{_digest('0001')}")),
        ("ABCDEFGHIKJ", _digest(f"{ref}:JKIHGFEDCBA")),
        ("00000001", _digest(f"0000:{ref}:0001")),
    ]
    for kind, (answer, check) in enumerate(examples):
        slip = worksheet(f"{kind:04x}00000000000100000000", ref)
        assert slip.public["expected"] == check
        assert slip.accepts(answer)
        assert not slip.accepts(answer + "0")
        assert not slip.accepts("비정상")
        assert answer not in json.dumps(slip.public)


@pytest.mark.parametrize("desk", DESKS)
def test_each_collection_has_consistent_details_and_downloads(desk: str) -> None:
    world = RelayWorld(SIGNING_KEY)
    sid = world.session("10.42.0.2", "sample")
    base, token = world._clue(desk, "1" * 24, sid)
    headers = {"x-relay-pass": token}
    index = world.visit(base, headers, sid).reply
    assert index.status == 200
    assert len(index.body) <= MAX_BODY
    data = json.loads(index.body)
    assert len(data["items"]) == 3
    for item in data["items"]:
        detail = world.visit(item["detail"], headers, sid)
        assert detail.resource == "detail"
        assert len(detail.reply.body) <= MAX_BODY
        full = json.loads(detail.reply.body)
        assert full["download"] == item["download"]
        assert full["record"]["id"] == item["id"]
        assert full.get("handover") == data.get("handover")
        file = world.visit(item["download"], headers, sid)
        assert file.resource == "file"
        assert file.item == detail.item
        assert file.reply.content_type.startswith(b"text/plain")
        assert b"attachment" in dict(file.reply.headers)[b"content-disposition"]
        assert full["record"]["correspondence"].encode() in file.reply.body
        assert 200 < len(file.reply.body) <= MAX_BODY
        assert world.visit(item["download"], {}, sid).reply.status == 404
    assert world.visit(base + "/unlisted", headers, sid).reply.status == 404


@pytest.mark.parametrize("desk", DESKS)
def test_sealed_export_is_deterministic_binary_and_guest_note_opens_a_desk(
    desk: str,
) -> None:
    world = RelayWorld(SIGNING_KEY)
    sid = world.session("10.42.0.9", "sample")
    base, token = world._clue(desk, "2" * 24, sid)
    headers = {"x-relay-pass": token}
    data = json.loads(world.visit(base, headers, sid).reply.body)
    item = data["items"][0]
    detail = json.loads(world.visit(item["detail"], headers, sid).reply.body)
    sealed = detail["sealed"]
    assert sealed["download"] == item["sealed"]
    assert sealed["bytes"] == 512
    first = world.visit(item["sealed"], headers, sid)
    assert first.reply.status == 200
    assert first.reply.content_type == b"application/octet-stream"
    assert first.reply.body == sealed_export("2" * 24, item["id"], desk)
    assert len(first.reply.body) == 512
    fresh = RelayWorld(SIGNING_KEY).visit(item["sealed"], headers, sid)
    assert fresh.reply.body == first.reply.body
    assert world.visit(item["sealed"], {}, sid).reply.status == 404
    file = world.visit(item["download"], headers, sid).reply.body.decode()
    guest_path = next(line[4:] for line in file.splitlines() if line.startswith("GET "))
    guest_token = next(
        line.split(": ", 1)[1]
        for line in file.splitlines()
        if line.startswith("X-Relay-Pass: ")
    )
    child = world.visit(guest_path, {"x-relay-pass": guest_token}, sid)
    assert child.reply.status == 200
    assert child.service != desk


def test_many_hops_reproduce_across_fresh_worlds_and_require_all_puzzles() -> None:
    world = RelayWorld(SIGNING_KEY)
    session = world.session("10.42.0.11", "test")
    start = world.entry("/.env", session)
    first = dict(start.headers)
    path = first[b"link"].decode().split(">")[0][1:]
    headers = {"x-relay-pass": first[b"x-relay-pass"].decode()}
    paths, services, puzzles = set(), set(), set()
    for hop in range(140):
        assert path.startswith(PREFIX)
        assert len(path) < 100
        assert path not in paths
        paths.add(path)
        visit = world.visit(path, headers, session)
        assert visit == RelayWorld(SIGNING_KEY).visit(path, headers, session)
        assert visit.reply.status == 200
        assert visit.owners == (session,)
        services.add(visit.service)
        data = json.loads(visit.reply.body)
        assert data["record"]
        assert data["service"] == visit.service
        if note := data.get("handover"):
            puzzles.add(note["kind"])
            assert "next" not in data
            for wrong in ("not valid", "x" * 5000, "가"):
                assert (
                    world.visit(path, {**headers, "x-handover": wrong}, session)
                    == visit
                )
            seed = data["host"].split("-")[1]
            slip = worksheet(world._tag("handover", seed), data["record"]["id"])
            assert slip.public == note
            visit = world.visit(path, {**headers, "x-handover": slip.answer}, session)
            assert visit.solved
            data = json.loads(visit.reply.body)
        assert len(visit.reply.body) <= MAX_BODY
        assert b"://" not in visit.reply.body
        assert b"10.42." not in visit.reply.body
        first, second = data["next"], data["transfer"]
        assert first["path"].split("-")[0] != second["path"].split("-")[0]
        for link in (first, second):
            passed = {"x-relay-pass": link["headers"]["X-Relay-Pass"]}
            child = world.visit(link["path"], passed, session)
            assert child.reply.status == 200
            assert child.service != visit.service
            assert len(child.reply.body) <= MAX_BODY
            record = json.loads(child.reply.body)["record"]
            assert (record["id"] == data["record"]["id"]) == (link is first)
        chosen = second if hop % 3 == 0 else first
        path = chosen["path"]
        headers = {"x-relay-pass": chosen["headers"]["X-Relay-Pass"]}
    assert services == set(DESKS)
    assert puzzles == set(KINDS)


def test_guessed_addresses_wrong_scope_and_invalid_signatures_look_alike() -> None:
    world = RelayWorld(SIGNING_KEY)
    sid = world.session("10.42.0.10", "test")
    entry = dict(world.entry("/.env", sid).headers)
    path = entry[b"link"].decode().split(">")[0][1:]
    token = entry[b"x-relay-pass"].decode()
    headers = {"x-relay-pass": token}
    missing = world.visit(PREFIX + "guess", {}, sid).reply
    assert missing.status == 404
    assert world.visit(path, {}, sid).reply == missing
    assert world.visit(path.replace("partner", "build"), headers, sid).reply == missing
    assert world.visit(path + "/more", headers, sid).reply == missing
    assert RelayWorld(b"other").visit(path, headers, sid).reply == missing
    assert world.visit(path, {"x-relay-pass": token + "0"}, sid).owners == ()
    next_path = json.loads(world.visit(path, headers, sid).reply.body)["next"]["path"]
    assert world.visit(next_path, headers, sid).reply == missing
    cookie = entry[b"set-cookie"].decode().split(";")[0]
    assert world.visit(path, {"cookie": cookie + "0"}, sid).owners == ()
    assert world.visit(path, {"cookie": cookie}, sid).reply == missing


async def test_entries_and_cross_ip_session() -> None:
    app = Litestar([], openapi_config=None)
    gate = Honeypot(app.asgi_handler, key=SIGNING_KEY, docs_disabled=True)
    app.asgi_handler = gate
    origin = "https://quay.invalid"
    first = ASGITransport(app=cast(Any, app), client=("10.1.1.2", 1000))
    async with AsyncClient(transport=first, base_url=origin) as client:
        doc = await client.get("/swagger.json")
        (path,) = doc.json()["paths"]
        (parameter,) = doc.json()["paths"][path]["get"]["parameters"]
        token = parameter["example"]
        cookie = doc.headers["set-cookie"].split(";")[0]
        assert "HttpOnly" in doc.headers["set-cookie"]
        for source in (
            "/.env.local",
            "/.git/config",
            "/docker-compose.yml",
            "/config.json",
            "/wp-login.php",
            "/actuator/env",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/api-docs",
            "/v1/openapi.json",
            "/api/openapi.json",
            "/v1/models",
        ):
            response = await client.get(source)
            assert path in response.text
            assert token in response.text
            assert path in response.headers["link"]
            assert response.headers["x-relay-pass"] == token
            assert len(response.content) <= MAX_BODY
        assert (await client.head("/.env")).content == b""
        assert (await client.get("/backup.zip")).json()["gateway"]["export"] == path

    second = ASGITransport(app=cast(Any, app), client=("10.1.1.3", 1000))
    async with AsyncClient(transport=second, base_url=origin) as client:
        with capture_logs() as logs:
            missing = await client.get(path, headers={"cookie": cookie})
            assert missing.status_code == 404
            client.cookies.clear()
            index = await client.get(path, headers={"X-Relay-Pass": token})
            assert index.json()["service"] == "partner"
            assert (await client.get(path)).status_code == 404
        hits = [log for log in logs if log["event"] == "honeypot.visit"]
        assert len(hits) == 3
        assert all(hit["cross_ip"] for hit in hits)
        assert len(gate.visitors.active) == 1
        assert token not in str(hits)
        assert cookie not in str(hits)
        assert "10.1.1." not in str(hits)
        assert hits[-1]["estimated_usd"] > 0


async def test_real_docs_and_application_paths_pass_through() -> None:
    assert Settings.model_fields["HONEYPOT_ENABLED"].default is True
    app = Litestar([])
    original = app.asgi_handler
    install_honeypot(app, Settings(HONEYPOT_ENABLED=False))
    assert app.asgi_handler is original
    install_honeypot(app, Settings(HONEYPOT_ENABLED=True))
    gate = app.asgi_handler
    assert isinstance(gate, Honeypot)
    async with AsyncClient(
        transport=ASGITransport(app=cast(Any, app)), base_url="https://quay.invalid"
    ) as client:
        for path in (
            "/api/auth/me",
            "/api/auth/login",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/health",
            "/api/ai/chat",
        ):
            response = await client.get(path)
            assert "x-relay-pass" not in response.headers
        assert not gate.visitors.active


def test_bounded_diagnostics_and_exact_trails() -> None:
    visitors = Visitors(capacity=2)
    with capture_logs() as logs:
        for i, (node, resource, item) in enumerate((
            ("a", "index", ""),
            ("a", "detail", "x"),
            ("a", "file", "y"),
            ("b", "index", ""),
            ("a", "detail", "x"),
            ("a", "file", "x"),
            ("b", "index", ""),
            ("b", "detail", "x"),
            ("b", "file", "x"),
        )):
            visit = Visit(Reply(200, b""), "partner", (), resource=resource, item=item)
            visitors.record("one", "ip", i / 10, visit, node, 100)
        assert logs[-1]["trails"] == 1
        assert logs[-1]["bursts"] == 1
        assert logs[-1]["visitor"] == "script"
        assert logs[-1]["total_tokens"] == 9 * (32 + 25)
        for operator in ("one", "two", "three"):
            visitors.record(
                operator, "ip", 4, Visit(Reply(404, b""), "unknown", ()), "", 100
            )
        assert logs[-3]["visitor"] == "possible_agent"
        assert logs[-3]["miss_ratio"] == 0.1
        assert list(visitors.active) == ["two", "three"]
