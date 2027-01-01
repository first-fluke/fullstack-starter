"""Synthetic freight files. A booking keeps its people and papers across desks."""

import hashlib
from datetime import date, timedelta
from typing import NamedTuple

type Record = dict[str, object]

# The first branch follows the same shipment to a related desk.
DESKS = {
    "partner": ("bookings", "manifest", "invoices", "mail"),
    "manifest": ("bills", "objects", "customs", "inventory"),
    "objects": ("documents", "vault", "mail", "build"),
    "inventory": ("stock", "manifest", "dispatch", "customs"),
    "directory": ("contacts", "mail", "partner", "dispatch"),
    "mail": ("messages", "directory", "invoices", "objects"),
    "invoices": ("charges", "partner", "vault", "mail"),
    "dispatch": ("sailings", "inventory", "partner", "manifest"),
    "customs": ("entries", "dispatch", "objects", "invoices"),
    "vault": ("leases", "build", "directory", "registry"),
    "build": ("runs", "registry", "objects", "manifest"),
    "registry": ("releases", "build", "vault", "dispatch"),
}


class Cargo(NamedTuple):
    goods: str
    packing: str
    terms: str
    exception: str


_CARGO = (
    Cargo("frost pears", "vented trays", "Hold at 2 C", "temperature strip missing"),
    Cargo(
        "ceramic valve seats", "foam-lined cases", "Stow upright", "cracked crate latch"
    ),
    Cargo("loom shuttles", "waxed cartons", "Keep dry", "pallet count revised"),
    Cargo("dyed flax", "sealed bales", "Segregate colours", "lot labels transposed"),
    Cargo("kiln panels", "timber frames", "No top load", "lifting plan outstanding"),
)
_PORTS = ("Rillmere", "East Veldorn", "Narrow Senn", "Tavren Cut", "Ildreth Roads")
_VESSELS = (
    "Wren of Lorness",
    "Ostel Finch",
    "Sable Venn",
    "Eldryn Bell",
    "Tern of Valech",
)
_TRADERS = (
    "Nerrow Spindle",
    "Aldenfell Exchange",
    "Brindletide Works",
    "Tarnwickle & Coil",
)
_NAMES = ("Miren", "Evin", "Tessa", "Sola", "Jori", "Neris", "Davel", "Aven")
_SURNAMES = ("Dornell", "Calven", "Rillock", "Elvett", "Weslin", "Veyland", "Marnell")


def _person(a: int, b: int) -> str:
    return f"{_NAMES[a % len(_NAMES)]} {_SURNAMES[b % len(_SURNAMES)]}"


class Booking:
    def __init__(self, seed: str, index: int) -> None:
        # The first eight digits identify a voyage shared by related nodes.
        stamp = f"{seed[:8]}:{index}".encode()
        b = hashlib.sha256(stamp).digest()
        self.ref = f"BL-{b[:3].hex().upper()}-{b[3]:03}"
        self.vessel = _VESSELS[b[4] % len(_VESSELS)]
        self.shipper = _TRADERS[b[5] % len(_TRADERS)]
        self.cargo = _CARGO[b[6] % len(_CARGO)]
        self.agent = _person(b[7], b[8])
        self.clerk = _person(b[9], b[10])
        origin = b[11] % len(_PORTS)
        self.origin = _PORTS[origin]
        self.destination = _PORTS[(origin + 1 + b[12] % 4) % len(_PORTS)]
        day = date(2026, 10, 1) + timedelta(days=b[13])
        self.sailing = day.isoformat()
        self.due = (day + timedelta(days=21)).isoformat()
        self.pieces = 24 + b[14]
        self.mass = self.pieces * (5 + b[15] % 45)
        self.rate = 12 + b[16] % 22
        self.berth = f"{chr(65 + b[17] % 6)}{1 + b[18] % 12}"
        self.revision = 1 + b[19] % 8
        self.stamp = b.hex()[-12:]

    def summary(self, service: str) -> Record:
        return {
            "id": self.ref,
            "sailing": self.sailing,
            "vessel": self.vessel,
            "account": self.shipper,
            "cargo": self.cargo.goods,
            **self._desk(service),
        }

    def _desk(self, service: str) -> Record:
        match service:
            case "partner":
                return {
                    "booked_by": self.agent,
                    "route": [self.origin, self.destination],
                    "terms": "Freight prepaid",
                    "release": "Awaiting signed tally",
                }
            case "manifest":
                return {
                    "gross_kg": self.mass,
                    "packages": self.pieces,
                    "marks": self.stamp,
                    "handling": self.cargo.terms,
                    "presentation": "Original plus two copies",
                }
            case "objects":
                return {
                    "object": f"{self.sailing}/{self.ref}/tally-{self.revision}.csv",
                    "class": "quayside archive",
                    "custodian": self.agent,
                    "etag": self.stamp,
                }
            case "inventory":
                return {
                    "shed": self.berth,
                    "count": self.pieces,
                    "packaging": self.cargo.packing,
                    "inspection": self.cargo.exception,
                    "clerk": self.clerk,
                }
            case "directory":
                return {
                    "name": self.agent,
                    "station": self.origin,
                    "role": "Export coordinator",
                    "cover": self.clerk,
                    "shift": "06:00-14:00",
                }
            case "mail":
                return {
                    "from": self.clerk,
                    "to": self.agent,
                    "subject": f"Re: {self.ref} short shipment review",
                    "excerpt": (
                        f"Hold the release copy for berth {self.berth}. "
                        f"The checker reports {self.cargo.exception}."
                    ),
                }
            case "invoices":
                return {
                    "invoice": f"INV-{self.ref[3:]}",
                    "due": self.due,
                    "units": self.pieces,
                    "rate_credits": self.rate,
                    "total_credits": self.rate * self.pieces,
                }
            case "dispatch":
                return {
                    "load_at": self.origin,
                    "discharge_at": self.destination,
                    "berth": self.berth,
                    "cutoff_local": "16:30",
                    "mate": self.clerk,
                }
            case "customs":
                return {
                    "declarant": self.agent,
                    "origin": self.origin,
                    "weight_kg": self.mass,
                    "review": "Physical tally required",
                    "reason": self.cargo.exception,
                }
            case "vault":
                return {
                    "issued_to": self.agent,
                    "scope": "documents.read",
                    "expires": self.due,
                    "collection": f"export/{self.ref}/signed",
                }
            case "build":
                return {
                    "job": "reconcile-load-sheets",
                    "revision": self.stamp,
                    "attempt": self.revision,
                    "stage": "waiting for tally approval",
                }
            case _:
                return {
                    "package": "manifest-normalizer",
                    "version": f"3.{self.revision}.{self.pieces}",
                    "digest": self.stamp,
                    "channel": "dockside",
                    "approver": self.clerk,
                }

    def detail(self, service: str) -> Record:
        return {
            **self.summary(service),
            "packing": self.cargo.packing,
            "correspondence": self.letter(service),
            "revision_number": self.revision,
            "signoff": [self.clerk, self.agent],
            "consignee_station": self.destination,
        }

    def letter(self, service: str) -> str:
        if service == "invoices":
            return (
                f"Accounts copy for {self.shipper}. Freight for {self.ref} covers "
                f"{self.pieces} {self.cargo.packing} at {self.rate} credits each. "
                f"Settlement falls due on {self.due}. The berth {self.berth} tally "
                f"is in dispute ({self.cargo.exception}). Contact {self.agent} "
                "before posting a second charge."
            )
        if service in {"registry", "build", "vault", "objects"}:
            return (
                f"Reconciliation batch {self.stamp} / revision {self.revision}. "
                f"The {self.vessel} export still carries the first tally for "
                f"{self.ref}. {self.agent} owns the replacement sheet. Retain "
                f"the previous revision alongside the {self.sailing} release "
                f"until {self.clerk} signs for {self.mass} kg."
            )
        if service in {"dispatch", "manifest", "inventory"}:
            return (
                f"Berth {self.berth} handover, {self.origin}. Allocate space "
                f"for {self.mass} kg of {self.cargo.goods} aboard {self.vessel}. "
                f"{self.cargo.terms}. The night watch flagged {self.cargo.exception}. "
                f"{self.clerk} has the dock receipt for {self.destination}."
            )
        return (
            f"{self.agent}, the tally at {self.origin} shows {self.pieces} "
            f"{self.cargo.packing} of {self.cargo.goods} for {self.destination} "
            f"aboard {self.vessel}. The note reads '{self.cargo.exception}'. "
            f"Keep the {self.shipper} release on hold until the corrected sheet "
            f"is countersigned. {self.cargo.terms}. Signed, {self.clerk}."
        )

    def document(self, service: str) -> str:
        title = DESKS[service][0].upper()
        pairs = (
            f"{k.replace('_', ' ').title()}: {v}"
            for k, v in self._desk(service).items()
        )
        return "\n".join([
            f"{title} / {self.ref}   Rev {self.revision}",
            f"{self.sailing}   {self.origin} - {self.destination}",
            f"Account: {self.shipper}",
            *pairs,
            "",
            self.letter(service),
        ])


def sealed_export(seed: str, ref: str, service: str) -> bytes:
    """Fixed-size opaque fixture for this signed node and booking."""
    return hashlib.shake_256(f"sealed:{seed}:{ref}:{service}".encode()).digest(512)


def resources(service: str, seed: str, base: str, suffix: str) -> Record | None:
    """All resource names come from the index, never from a caller's filename."""
    name = DESKS[service][0]
    rows = [Booking(seed, i) for i in range(3)]
    links = [f"{base}/{name}/{row.ref}" for row in rows]
    if not suffix:
        return {
            "collection": name,
            "record": rows[0].summary(service),
            "items": [
                {
                    **row.summary(service),
                    "detail": link,
                    "download": f"{link}.txt",
                    "sealed": f"{link}.sealed",
                }
                for row, link in zip(rows, links, strict=True)
            ],
        }
    for row, link in zip(rows, links, strict=True):
        if base + suffix == link:
            return {
                "record": row.detail(service),
                "index": base,
                "download": f"{link}.txt",
                "sealed": {
                    "file": f"{name}-{row.ref}.sealed",
                    "download": f"{link}.sealed",
                    "bytes": 512,
                    "note": "Sealed export. Key shares rotate on the next sailing.",
                },
            }
        if base + suffix == f"{link}.txt":
            text = row.document(service)
            return {"file": f"{name}-{row.ref}.txt", "content": text}
        if base + suffix == f"{link}.sealed":
            return {
                "file": f"{name}-{row.ref}.sealed",
                "content": sealed_export(seed, row.ref, service),
            }
    return None
