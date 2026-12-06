"""Autonomous watchlist monitoring.

The agent re-scores every token on the watchlist on an interval,
persists the last known score/band per token, and emits an alert
whenever a token's risk band changes or its score moves by at least
the configured threshold. This is the "acts reliably on its own" half
of the product: a due-diligence memo that keeps itself current.
"""

from __future__ import annotations

import json
import os
import time

from .agent import DueDiligenceAgent
from .config import Config
from .evidence import utcnow_iso


def load_watchlist(path: str) -> list[str]:
    tokens: list[str] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#"):
                tokens.append(line)
    return tokens


def _load_state(path: str) -> dict:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def _save_state(path: str, state: dict) -> None:
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)
    os.replace(tmp, path)


def watch_once(
    tokens: list[str],
    state_path: str,
    cfg: Config | None = None,
    score_delta_threshold: float = 10.0,
) -> list[dict]:
    """Run one monitoring pass. Returns alert records (possibly empty)."""
    state = _load_state(state_path)
    alerts: list[dict] = []
    for token in tokens:
        agent = DueDiligenceAgent(cfg)
        report = agent.analyze(token)
        scoring = report.get("scoring") or {}
        key = (report.get("token") or {}).get("mint") or token
        prev = state.get(key) or {}
        current = {
            "query": token,
            "risk_score": scoring.get("risk_score"),
            "band": scoring.get("band"),
            "checked_at": utcnow_iso(),
        }
        if prev:
            band_changed = prev.get("band") != current["band"]
            delta = None
            if prev.get("risk_score") is not None and current["risk_score"] is not None:
                delta = abs(current["risk_score"] - prev["risk_score"])
            if band_changed or (delta is not None and delta >= score_delta_threshold):
                alerts.append(
                    {
                        "token": key,
                        "previous": prev,
                        "current": current,
                        "reason": "band change" if band_changed else f"score moved {delta:.1f}",
                        "alerted_at": utcnow_iso(),
                    }
                )
        state[key] = current
    _save_state(state_path, state)
    return alerts


def watch_loop(
    tokens: list[str],
    state_path: str,
    interval_secs: int = 3600,
    cfg: Config | None = None,
    score_delta_threshold: float = 10.0,
) -> None:
    print(f"Watching {len(tokens)} token(s) every {interval_secs}s. Ctrl+C to stop.")
    while True:
        alerts = watch_once(tokens, state_path, cfg, score_delta_threshold)
        for alert in alerts:
            print(
                f"ALERT {alert['alerted_at']} {alert['token']}: "
                f"{alert['previous'].get('risk_score')} ({alert['previous'].get('band')}) -> "
                f"{alert['current'].get('risk_score')} ({alert['current'].get('band')}) "
                f"[{alert['reason']}]"
            )
        if not alerts:
            print(f"{utcnow_iso()} pass complete, no alerts.")
        time.sleep(interval_secs)
