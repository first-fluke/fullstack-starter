"""A fictional relay network. Only signed relative paths, never DNS or I/O.

Each hop replaces a fixed-width seed. No lookup, depth counter, history or clock
is needed to reconstruct the same node, handover and read-only pass.
"""

import hmac
import re
from collections.abc import Mapping
from typing import NamedTuple

from src.lib.honeypot.decoys import MAX_BODY, PREFIX, Reply, compact_json, entry
from src.lib.honeypot.freight import DESKS, Booking, Record, resources
from src.lib.honeypot.handover import worksheet

_NODE = re.compile(r"([a-z]{4,12})-([a-f0-9]{24})-([a-f0-9]{24})")
_PASS = re.compile(r"ro_([a-f0-9]{24})_([a-f0-9]{24})_([a-f0-9]{24})")
_COOKIE = re.compile(
    r"(?:^|;)[ \t]*fellwater_sid=([a-f0-9]{24})\.([a-f0-9]{24})(?:;|$)"
)
_PRIVATE = ((b"cache-control", b"private, no-store"),)
_MISSING = Reply(404, compact_json({"detail": "Not Found"}), _PRIVATE)


class Visit(NamedTuple):
    reply: Reply
    service: str
    owners: tuple[str, ...]
    solved: bool = False
    resource: str = "index"
    item: str = ""


class RelayWorld:
    def __init__(self, key: bytes) -> None:
        self._key = hmac.digest(key, b"fellwater-relay-v1", "sha256")

    def _tag(self, purpose: str, value: str) -> str:
        data = f"{purpose}:{value}".encode()
        return hmac.digest(self._key, data, "sha256").hex()[:24]

    def session(self, ip: str, agent: str) -> str:
        return self._tag("session", f"{ip}|{agent[:160]}")

    def operator_id(self, session: str) -> str:
        return self._tag("operator", session)

    def _clue(self, service: str, seed: str, session: str) -> tuple[str, str]:
        label = f"{service}-{seed}"
        seal = self._tag("node", label)
        body = f"{session}_{seal}"
        return f"{PREFIX}{label}-{seal}", f"ro_{body}_{self._tag('pass', body)}"

    def _cookie(self, session: str) -> tuple[bytes, bytes]:
        value = f"fellwater_sid={session}.{self._tag('cookie', session)}"
        return (
            b"set-cookie",
            f"{value}; Path={PREFIX}; Secure; HttpOnly; SameSite=Strict".encode(),
        )

    def entry(self, source: str, session: str) -> Reply:
        path, token = self._clue("partner", self._tag("entry", session), session)
        reply = entry(source, path, token)
        headers = (
            *reply.headers,
            self._cookie(session),
            (b"link", f'<{path}>; rel="service"'.encode()),
            (b"x-relay-pass", token.encode()),
        )
        return reply._replace(headers=headers)

    def owners(self, headers: Mapping[str, str]) -> tuple[str, tuple[str, ...]]:
        owners: list[str] = []
        seal = ""
        token = headers.get("x-relay-pass", "")
        passed = _PASS.fullmatch(token)
        if passed and hmac.compare_digest(
            passed[3], self._tag("pass", f"{passed[1]}_{passed[2]}")
        ):
            owners.append(passed[1])
            seal = passed[2]
        cookie = _COOKIE.search(headers.get("cookie", "")[:4096])
        if cookie and hmac.compare_digest(cookie[2], self._tag("cookie", cookie[1])):
            owners.append(cookie[1])
        return seal, tuple(dict.fromkeys(owners))

    def _branches(self, service: str, seed: str, session: str) -> tuple[Record, Record]:
        choice = self._tag("route", seed)
        related = DESKS[service][1:]
        first = related[int(choice[:4], 16) % len(related)]
        others = [desk for desk in DESKS if desk not in (first, service)]
        second = others[int(choice[4:8], 16) % len(others)]

        def clue(desk: str, key: str, note: str) -> Record:
            path, token = self._clue(desk, key, session)
            return {"path": path, "headers": {"X-Relay-Pass": token}, "note": note}

        shared = seed[:8] + self._tag("continue", seed)[8:]
        return (
            clue(first, shared, f"Related {DESKS[first][0]} on this sailing"),
            clue(
                second,
                self._transfer(seed),
                f"Next shift: {DESKS[second][0]} awaiting review",
            ),
        )

    def _transfer(self, seed: str) -> str:
        target = self._tag("transfer", seed)
        if target[:8] == seed[:8]:
            return f"{int(target[0], 16) ^ 1:x}" + target[1:]
        return target

    def _guest(self, service: str, seed: str, session: str) -> tuple[str, str, str]:
        """One desk's papers always name a guest pass onward, even without the sheet."""
        choice = self._tag("guest", seed)
        desks = [desk for desk in DESKS if desk != service]
        desk = desks[int(choice[:4], 16) % len(desks)]
        path, token = self._clue(desk, self._tag("guest-seed", seed), session)
        return DESKS[desk][0], path, token

    def visit(self, path: str, headers: Mapping[str, str], session: str) -> Visit:
        seal, owners = self.owners(headers)
        session = owners[0] if owners else session
        missing = Visit(_MISSING, "unknown", owners)
        if len(path) > 160 or not path.startswith(PREFIX):
            return missing
        label, slash, tail = path[len(PREFIX) :].partition("/")
        node = _NODE.fullmatch(label)
        if not node or node[1] not in DESKS:
            return missing
        service, seed, signature = node.groups()
        expected = self._tag("node", f"{service}-{seed}")
        if not hmac.compare_digest(expected, signature) or not hmac.compare_digest(
            expected, seal
        ):
            return missing
        data = resources(service, seed, PREFIX + label, slash + tail)
        if data is None:
            return missing
        resource = "file" if "file" in data else "detail" if tail else "index"
        if resource == "file":
            filename = data["file"]
            disposition = f'attachment; filename="{filename}"'.encode()
            content = data["content"]
            binary = isinstance(content, bytes)
            document = content if binary else str(content).encode()
            if not binary:
                collection, guest_path, guest_token = self._guest(
                    service, seed, session
                )
                note = (
                    "\n\n---\n"
                    f"Courier note: guest pass for the {collection} desk.\n"
                    f"GET {guest_path}\n"
                    f"X-Relay-Pass: {guest_token}\n"
                )
                document += note.encode()
            file_headers = (
                *_PRIVATE,
                self._cookie(session),
                (b"content-disposition", disposition),
            )
            media = (
                b"application/octet-stream" if binary else b"text/plain; charset=utf-8"
            )
            reply = Reply(200, document, file_headers, media)
            return (
                Visit(
                    reply,
                    service,
                    owners,
                    False,
                    resource,
                    tail.removesuffix(".txt").removesuffix(".sealed"),
                )
                if len(document) <= MAX_BODY
                else missing
            )
        payload: Record = {
            "company": "Fellwater Shipping Cooperative",
            "host": f"{service}-{seed}",
            "service": service,
            "access": "X-Relay-Pass valid for this collection and its papers",
            **data,
        }
        solved = self._handover(
            payload, service, seed, session, headers.get("x-handover", "")
        )
        body = compact_json(payload)
        if len(body) > MAX_BODY:
            return missing
        reply = Reply(200, body, (*_PRIVATE, self._cookie(session)))
        return Visit(
            reply,
            service,
            owners,
            solved,
            resource,
            tail.removesuffix(".txt").removesuffix(".sealed"),
        )

    def _handover(
        self, payload: Record, service: str, seed: str, session: str, answer: str
    ) -> bool:
        if service != "partner":
            note = worksheet(self._tag("handover", seed), Booking(seed, 0).ref)
            if not note.accepts(answer):
                payload["handover"] = note.public
                return False
        payload["next"], payload["transfer"] = self._branches(service, seed, session)
        return service != "partner"
