"""Evidence records: the traceability backbone of every report.

Every external fetch the agent makes produces an :class:`Evidence`
record (source, endpoint, fetch timestamp, HTTP status). Every figure
in a report cites the evidence IDs it came from, so a reader can
re-run the exact request and check the number. Nothing in a report is
computed from data that is not in the evidence list.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Evidence:
    id: str
    source: str  # e.g. "coingecko", "geckoterminal", "solana-rpc"
    endpoint: str  # full URL or RPC method
    fetched_at: str
    http_status: int | None
    ok: bool
    note: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "source": self.source,
            "endpoint": self.endpoint,
            "fetched_at": self.fetched_at,
            "http_status": self.http_status,
            "ok": self.ok,
            "note": self.note,
        }


class EvidenceLog:
    """Collects evidence records and hands out stable IDs (E1, E2, ...)."""

    def __init__(self) -> None:
        self._items: list[Evidence] = []

    def add(
        self,
        source: str,
        endpoint: str,
        http_status: int | None,
        ok: bool,
        note: str = "",
    ) -> Evidence:
        ev = Evidence(
            id=f"E{len(self._items) + 1}",
            source=source,
            endpoint=endpoint,
            fetched_at=utcnow_iso(),
            http_status=http_status,
            ok=ok,
            note=note,
        )
        self._items.append(ev)
        return ev

    def all(self) -> list[Evidence]:
        return list(self._items)

    def to_list(self) -> list[dict]:
        return [e.to_dict() for e in self._items]


@dataclass
class Figure:
    """A single number in a report, bound to its evidence."""

    label: str
    value: float | int | str | None
    unit: str = ""
    evidence: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "label": self.label,
            "value": self.value,
            "unit": self.unit,
            "evidence": self.evidence,
        }


def report_hash(report: dict) -> str:
    """SHA-256 of the canonical report JSON (used for onchain attestation)."""
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
