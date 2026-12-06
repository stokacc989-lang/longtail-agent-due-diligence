"""HTTP layer shared by all data clients.

Design constraints learned from running this on a flaky-egress VM:
- browser User-Agent (several public APIs throttle default library UAs),
- bounded retries with backoff, honoring 429 as a hard stop per source,
- every attempt is recorded as evidence, success or failure.
"""

from __future__ import annotations

import time

import requests

from .config import Config
from .evidence import Evidence, EvidenceLog

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)


class FetchResult:
    def __init__(self, data, evidence: Evidence):
        self.data = data
        self.evidence = evidence

    @property
    def ok(self) -> bool:
        return self.evidence.ok and self.data is not None


def fetch_json(
    cfg: Config,
    log: EvidenceLog,
    source: str,
    url: str,
    params: dict | None = None,
    headers: dict | None = None,
) -> FetchResult:
    """GET JSON with retries. Returns (data, evidence); data is None on failure."""
    merged_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        merged_headers.update(headers)

    last_status: int | None = None
    last_note = ""
    for attempt in range(cfg.http_retries):
        try:
            resp = requests.get(
                url, params=params, headers=merged_headers, timeout=cfg.http_timeout
            )
            last_status = resp.status_code
            if resp.status_code == 429:
                ev = log.add(source, url, 429, False, "rate limited (429); hard stop for this source")
                return FetchResult(None, ev)
            if resp.status_code >= 400:
                last_note = f"HTTP {resp.status_code}"
                if resp.status_code in (401, 403, 404):
                    ev = log.add(source, url, resp.status_code, False, last_note)
                    return FetchResult(None, ev)
            else:
                try:
                    data = resp.json()
                except ValueError:
                    last_note = "non-JSON response"
                else:
                    ev = log.add(source, url, resp.status_code, True)
                    return FetchResult(data, ev)
        except requests.RequestException as exc:  # transport failure
            last_note = f"transport error: {type(exc).__name__}"
        if attempt < cfg.http_retries - 1:
            time.sleep(1.5 * (attempt + 1))

    ev = log.add(source, url, last_status, False, last_note or "fetch failed")
    return FetchResult(None, ev)
