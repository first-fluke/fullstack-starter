"""Process-local estimates only. No raw addresses, credentials or payloads."""

from collections import OrderedDict
from dataclasses import dataclass

from opentelemetry import metrics
from structlog.stdlib import get_logger

from src.lib.honeypot.world import Visit

logger = get_logger(__name__)
_meter = metrics.get_meter(__name__)
_hits = _meter.create_counter("honeypot.requests")
_bytes = _meter.create_counter("honeypot.response.bytes", unit="By")
_tokens = _meter.create_counter("honeypot.estimated.tokens")
_cost = _meter.create_counter("honeypot.estimated.cost", unit="USD")
# Illustrative input price per million tokens.
_USD_PER_MILLION = 3


@dataclass(slots=True)
class Activity:
    address: str
    last: float
    requests: int = 0
    streak: int = 0
    bursts: int = 0
    pauses: int = 0
    clues: int = 0
    misses: int = 0
    trails: int = 0
    tokens: int = 0
    index: str = ""
    detail: str = ""

    def observe(self, now: float, visit: Visit, node: str) -> int:
        gap = round((now - self.last) * 1000)
        self.last = now
        self.streak = self.streak + 1 if self.requests and gap < 500 else 0
        self.bursts += self.streak == 3
        self.pauses += gap >= 2000
        self.requests += 1
        self.misses += visit.reply.status == 404
        self.clues += bool(node)
        if node and self.index == node and visit.resource == "detail":
            self.detail = visit.item
        else:
            self.trails += (
                bool(node)
                and self.index == node
                and visit.resource == "file"
                and visit.item == self.detail
            )
            self.detail = ""
            self.index = node if visit.resource == "index" else ""
        return gap

    def estimate(self) -> str:
        if self.bursts and self.misses * 2 >= self.requests:
            return "scanner"
        if self.clues * 2 >= self.requests:
            if self.pauses and self.bursts:
                return "possible_agent"
            if self.trails or self.bursts:
                return "script"
            if self.pauses:
                return "interactive"
        return "unknown"


class Visitors:
    def __init__(self, capacity: int = 4096) -> None:
        self.capacity = capacity
        self.active: OrderedDict[str, Activity] = OrderedDict()

    def record(
        self,
        operator: str,
        address: str,
        now: float,
        visit: Visit,
        node: str,
        size: int,
    ) -> None:
        activity = self.active.pop(operator, None) or Activity(address, now)
        self.active[operator] = activity
        if len(self.active) > self.capacity:
            self.active.popitem(last=False)
        gap = activity.observe(now, visit, node)
        tokens = 32 + (size + 3) // 4
        activity.tokens += tokens
        labels = {"service": visit.service, "status": visit.reply.status}
        _hits.add(1, labels)
        _bytes.add(size, labels)
        _tokens.add(tokens, labels)
        _cost.add(tokens * _USD_PER_MILLION / 1_000_000, labels)
        logger.info(
            "honeypot.visit",
            **labels,
            operator_id=operator,
            cross_ip=activity.address != address,
            visitor=activity.estimate(),
            requests=activity.requests,
            gap_ms=gap,
            bursts=activity.bursts,
            clues=activity.clues,
            miss_ratio=activity.misses / activity.requests,
            trails=activity.trails,
            resource=visit.resource,
            solved=visit.solved,
            response_bytes=size,
            estimated_tokens=tokens,
            total_tokens=activity.tokens,
            estimated_usd=activity.tokens * _USD_PER_MILLION / 1_000_000,
        )
