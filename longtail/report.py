"""Human-readable report rendering (Markdown + terminal summary).

Every figure is printed with its evidence citation, e.g.
``Top-10 holder share: 42.31% [E7]`` — the evidence table at the end
of the report maps each ID to the exact endpoint and fetch time.
"""

from __future__ import annotations


def _fmt_usd(v) -> str:
    if v is None:
        return "n/a"
    v = float(v)
    if abs(v) >= 1_000_000_000:
        return f"${v / 1e9:,.2f}B"
    if abs(v) >= 1_000_000:
        return f"${v / 1e6:,.2f}M"
    if abs(v) >= 1_000:
        return f"${v:,.0f}"
    if abs(v) >= 1:
        return f"${v:,.2f}"
    return f"${v:.6f}"


def _fmt_value(fig: dict) -> str:
    v = fig.get("value")
    if v is None:
        return "n/a"
    unit = fig.get("unit") or ""
    if unit == "USD":
        text = _fmt_usd(v)
    elif unit == "%" or unit == "%/day":
        text = f"{float(v):,.2f}%"
    elif unit == "x":
        text = f"{float(v):,.2f}x"
    elif isinstance(v, (int, float)):
        text = f"{v:,}"
    else:
        text = str(v)
    ev = fig.get("evidence") or []
    cite = f" [{', '.join(ev)}]" if ev else ""
    return text + cite


def render_markdown(report: dict) -> str:
    token = report.get("token") or {}
    scoring = report.get("scoring") or {}
    pools = report.get("pools") or {}
    comp = report.get("comparables") or {}
    name = token.get("name") or token.get("query")
    symbol = token.get("symbol") or ""
    score = scoring.get("risk_score")

    lines: list[str] = []
    lines.append(f"# Due-Diligence Memo — {name} ({symbol})")
    lines.append("")
    lines.append(
        f"**Risk score: {score if score is not None else 'n/a'} / 100 — {scoring.get('band')}** "
        f"(signal coverage {scoring.get('coverage_pct')}%). {scoring.get('band_note')}"
    )
    lines.append("")
    lines.append(
        f"Generated {report.get('generated_at')} · Data mode: {report.get('data_mode_label')} · "
        f"Mint: `{token.get('mint')}` · CoinGecko ID: `{token.get('coingecko_id')}`"
    )
    lines.append("")
    lines.append("## Snapshot")
    lines.append("")
    change = token.get("price_change_24h_pct")
    change_text = f" ({change}% 24h)" if change is not None else ""
    lines.append(f"- Price: {_fmt_usd(token.get('price_usd'))}{change_text}")
    rank = token.get("market_cap_rank")
    rank_text = f" (rank #{rank})" if rank else ""
    if token.get("market_cap_usd"):
        lines.append(f"- Market cap: {_fmt_usd(token.get('market_cap_usd'))}{rank_text}")
    elif token.get("market_cap_proxy_usd"):
        lines.append(
            f"- Market cap: {_fmt_usd(token.get('market_cap_proxy_usd'))} "
            f"(FDV proxy — no CoinGecko listing)"
        )
    else:
        lines.append("- Market cap: n/a")
    lines.append(f"- FDV: {_fmt_usd(token.get('fdv_usd'))} · 24h volume: {_fmt_usd(token.get('volume_24h_usd'))}")
    if scoring.get("coverage_pct") is not None and scoring["coverage_pct"] < 60:
        lines.append(
            f"- ⚠ Signal coverage is {scoring['coverage_pct']}% — treat the band as "
            "provisional until the unavailable signals can be fetched."
        )
    cats = token.get("categories") or []
    if cats:
        shown = ", ".join(cats[:6])
        if len(cats) > 6:
            shown += f", …and {len(cats) - 6} more"
        lines.append(f"- Categories: {shown}")
    else:
        lines.append("- Categories: n/a")
    lines.append(f"- Token program: `{token.get('token_program')}`"
                 + (" (Token-2022)" if token.get("is_token_2022") else ""))
    if pools.get("top_pool"):
        tp = pools["top_pool"]
        lines.append(
            f"- Deepest pool: {tp.get('name')} — reserve {_fmt_usd(tp.get('reserve_in_usd'))}, "
            f"created {tp.get('pool_created_at')}"
        )
    lines.append("")
    lines.append("## Risk signals")
    lines.append("")
    lines.append("| Signal | Verdict | Points | Key figures |")
    lines.append("|---|---|---|---|")
    for s in report.get("signals") or []:
        points = "—" if s.get("points") is None else f"{s['points']:.0f}/{s['weight']:.0f}"
        figs = "; ".join(
            f"{f['label'].replace('_', ' ')}: {_fmt_value(f)}" for f in s.get("figures") or []
        )
        lines.append(f"| {s.get('title')} | {s.get('verdict')} | {points} | {figs} |")
    lines.append("")
    for s in report.get("signals") or []:
        lines.append(f"- **{s.get('title')} — {s.get('verdict')}.** {s.get('detail')}")
    lines.append("")

    if comp.get("category"):
        lines.append("## Category comparables")
        lines.append("")
        lines.append(
            f"Category **{comp['category']}** [{', '.join(comp.get('evidence') or [])}]: "
            f"median market cap {_fmt_usd(comp.get('median_mcap_usd'))}; this token sits at the "
            f"{comp.get('mcap_percentile')}th percentile of the fetched peer set."
        )
        lines.append("")
        lines.append("| Peer | Market cap | 24h |")
        lines.append("|---|---|---|")
        for p in comp.get("peers") or []:
            lines.append(
                f"| {p.get('symbol')} | {_fmt_usd(p.get('market_cap_usd'))} | "
                f"{p.get('price_change_24h_pct')}% |"
            )
        lines.append("")

    lines.append("## Evidence")
    lines.append("")
    lines.append("| ID | Source | Endpoint | Fetched (UTC) | Status |")
    lines.append("|---|---|---|---|---|")
    for e in report.get("evidence") or []:
        status = e.get("http_status") if e.get("http_status") is not None else "—"
        ok = "ok" if e.get("ok") else f"FAILED ({e.get('note')})"
        lines.append(
            f"| {e.get('id')} | {e.get('source')} | `{e.get('endpoint')}` | "
            f"{e.get('fetched_at')} | {status} {ok} |"
        )
    lines.append("")
    lines.append(f"_{report.get('attribution')}_")
    lines.append("")
    lines.append(f"_{report.get('disclaimer')}_")
    lines.append("")
    return "\n".join(lines)


def render_terminal(report: dict) -> str:
    token = report.get("token") or {}
    scoring = report.get("scoring") or {}
    mcap_text = _fmt_usd(token.get("market_cap_usd"))
    if token.get("market_cap_usd") is None and token.get("market_cap_proxy_usd"):
        mcap_text = _fmt_usd(token.get("market_cap_proxy_usd")) + " (FDV proxy)"
    lines = [
        f"=== {token.get('name')} ({token.get('symbol')}) — due diligence ===",
        f"Mint: {token.get('mint')}   CoinGecko: {token.get('coingecko_id')}",
        f"Price {_fmt_usd(token.get('price_usd'))} | MCap {mcap_text} | "
        f"24h vol {_fmt_usd(token.get('volume_24h_usd'))}",
        f"RISK SCORE: {scoring.get('risk_score')}/100 — {scoring.get('band')} "
        f"(coverage {scoring.get('coverage_pct')}%)",
        f"Mode: {report.get('data_mode_label')}",
        "",
    ]
    for s in report.get("signals") or []:
        points = "  — " if s.get("points") is None else f"{s['points']:4.0f}/{s['weight']:.0f}"
        lines.append(f"  [{points}] {s.get('title'):<28} {s.get('verdict')}")
    lines.append("")
    lines.append("Full memo with per-figure citations: use --format md or --out <file>.")
    return "\n".join(lines)
