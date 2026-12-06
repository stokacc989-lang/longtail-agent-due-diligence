"""CLI entry point.

Usage:
  python -m longtail analyze <mint|coingecko-id|symbol> [--format term|md|json] [--out FILE]
  python -m longtail analyze <token> --attest --keypair PATH [--cluster devnet|mainnet]
  python -m longtail watch --watchlist FILE [--once] [--interval SECONDS] [--state FILE]
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from .agent import DueDiligenceAgent
from .attest import attest_report
from .config import Config
from .evidence import report_hash
from .report import render_markdown, render_terminal
from .watch import load_watchlist, watch_loop, watch_once


def _cmd_analyze(args: argparse.Namespace) -> int:
    cfg = Config()
    agent = DueDiligenceAgent(cfg)
    report = agent.analyze(args.token)

    if args.attest:
        if not args.keypair:
            print("--attest requires --keypair PATH", file=sys.stderr)
            return 2
        rpc = cfg.solana_devnet_rpc if args.cluster == "devnet" else cfg.solana_rpc_urls[0]
        digest = report_hash(report)
        attestation = attest_report(cfg, report, digest, args.keypair, rpc)
        report["attestation"] = attestation
        print(f"Attested on Solana ({args.cluster}): {attestation['tx_signature']}")
        print(f"Explorer: {attestation['explorer_url']}")
        print(f"Confirmation: {attestation['confirmation']}  Error: {attestation['error']}")

    if args.format == "json":
        text = json.dumps(report, indent=2)
    elif args.format == "md":
        text = render_markdown(report)
    else:
        text = render_terminal(report)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Wrote {args.out}")
        if args.format == "term":
            print(text)
    else:
        print(text)
    return 0


def _cmd_watch(args: argparse.Namespace) -> int:
    tokens = load_watchlist(args.watchlist)
    if not tokens:
        print(f"No tokens in {args.watchlist}", file=sys.stderr)
        return 2
    cfg = Config()
    if args.once:
        alerts = watch_once(tokens, args.state, cfg, args.delta)
        for alert in alerts:
            print(json.dumps(alert, indent=2))
        print(f"Pass complete: {len(tokens)} token(s), {len(alerts)} alert(s). State: {args.state}")
        return 0
    watch_loop(tokens, args.state, args.interval, cfg, args.delta)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="longtail",
        description="LongTail Agent Due-Diligence — grounded risk memos for Solana long-tail tokens.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_an = sub.add_parser("analyze", help="Produce a due-diligence report for one token")
    p_an.add_argument("token", help="Solana mint address, CoinGecko id, or symbol")
    p_an.add_argument("--format", choices=["term", "md", "json"], default="term")
    p_an.add_argument("--out", help="Write output to this file")
    p_an.add_argument("--attest", action="store_true", help="Anchor the report hash on Solana (Memo tx)")
    p_an.add_argument("--keypair", help="Solana keypair JSON path (for --attest)")
    p_an.add_argument("--cluster", choices=["devnet", "mainnet"], default="devnet")
    p_an.set_defaults(func=_cmd_analyze)

    p_w = sub.add_parser("watch", help="Monitor a watchlist and alert on risk changes")
    p_w.add_argument("--watchlist", required=True, help="File with one token per line")
    p_w.add_argument("--state", default="watch-state.json", help="State file path")
    p_w.add_argument("--once", action="store_true", help="Run a single pass and exit")
    p_w.add_argument("--interval", type=int, default=3600, help="Seconds between passes")
    p_w.add_argument("--delta", type=float, default=10.0, help="Score-move alert threshold")
    p_w.set_defaults(func=_cmd_watch)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
