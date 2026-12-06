"""Agent orchestration: resolve -> fetch -> signals -> score -> report.

The agent is deliberately boring about provenance: it fetches from
CoinGecko (market + category data), CoinGecko onchain / GeckoTerminal
(pool data), and Solana RPC (mint + holders), and every figure in the
output points at the evidence record of the fetch it came from.
"""

from __future__ import annotations

import statistics

from . import signals as sig
from .coingecko import CoinGeckoClient
from .config import Config
from .evidence import EvidenceLog, utcnow_iso
from .geckoterminal import GeckoTerminalClient
from .scoring import score_signals
from .solana_rpc import SolanaRPC, is_valid_pubkey

STABLECOIN_HINTS = ("stablecoin", "usd-stablecoin", "fiat-backed-stablecoin")


def _f(value) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def normalize_pools(payload) -> dict:
    """Normalize a JSON:API pools payload (CoinGecko onchain / GeckoTerminal)."""
    out = {
        "total_reserve_usd": None,
        "pool_count": None,
        "oldest_pool_created_at": None,
        "top_pool": None,
        "pools": [],
    }
    if not payload or not isinstance(payload.get("data"), list):
        return out
    pools = []
    for item in payload["data"]:
        attrs = item.get("attributes") or {}
        reserve = _f(attrs.get("reserve_in_usd"))
        pools.append(
            {
                "address": attrs.get("address"),
                "name": attrs.get("name"),
                "reserve_in_usd": reserve,
                "pool_created_at": attrs.get("pool_created_at"),
                "volume_24h_usd": _f((attrs.get("volume_usd") or {}).get("h24")),
            }
        )
    if not pools:
        return out
    pools.sort(key=lambda p: p["reserve_in_usd"] or 0, reverse=True)
    reserves = [p["reserve_in_usd"] for p in pools if p["reserve_in_usd"] is not None]
    created = [p["pool_created_at"] for p in pools if p["pool_created_at"]]
    out["total_reserve_usd"] = sum(reserves) if reserves else None
    out["pool_count"] = len(pools)
    out["oldest_pool_created_at"] = min(created) if created else None
    out["top_pool"] = pools[0]
    out["pools"] = pools[:5]
    return out


class DueDiligenceAgent:
    def __init__(self, cfg: Config | None = None):
        self.cfg = cfg or Config()
        self.log = EvidenceLog()
        self.cg = CoinGeckoClient(self.cfg, self.log)
        self.gt = GeckoTerminalClient(self.cfg, self.log)
        self.rpc = SolanaRPC(self.cfg, self.log)

    # ------------------------------------------------------------ resolution
    def resolve(self, query: str) -> dict:
        """Resolve user input (mint address, CoinGecko id, or symbol)."""
        identity: dict = {"query": query, "mint": None, "coingecko_id": None}
        if is_valid_pubkey(query):
            identity["mint"] = query
            res = self.cg.coin_by_contract(query)
            if res.ok and isinstance(res.data, dict) and res.data.get("id"):
                identity["coingecko_id"] = res.data["id"]
            else:
                gt = self.gt.token(query)
                if gt.ok:
                    attrs = ((gt.data or {}).get("data") or {}).get("attributes") or {}
                    identity["coingecko_id"] = attrs.get("coingecko_coin_id")
                    identity["gt_token"] = attrs
            return identity

        res = self.cg.search(query)
        if res.ok and isinstance(res.data, dict):
            coins = res.data.get("coins") or []
            if coins:
                identity["coingecko_id"] = coins[0].get("id")
        if identity["coingecko_id"]:
            coin = self.cg.coin(identity["coingecko_id"])
            if coin.ok and isinstance(coin.data, dict):
                identity["mint"] = (coin.data.get("platforms") or {}).get("solana")
                identity["cg_coin"] = coin.data
                identity["cg_coin_evidence"] = coin.evidence.id
        return identity

    # --------------------------------------------------------------- analyze
    def analyze(self, query: str) -> dict:
        identity = self.resolve(query)
        mint = identity.get("mint")
        cg_id = identity.get("coingecko_id")

        # ---- CoinGecko coin payload
        coin = identity.get("cg_coin")
        coin_ev = identity.get("cg_coin_evidence")
        if cg_id and coin is None:
            res = self.cg.coin(cg_id)
            if res.ok:
                coin, coin_ev = res.data, res.evidence.id
        market = (coin or {}).get("market_data") or {}
        categories = (coin or {}).get("categories") or []
        is_stablecoin = any(
            any(hint in (c or "").lower() for hint in STABLECOIN_HINTS) for c in categories
        ) or (coin or {}).get("symbol", "").lower() in {"usdc", "usdt", "dai", "pyusd"}

        price = _f((market.get("current_price") or {}).get("usd"))
        mcap = _f((market.get("market_cap") or {}).get("usd"))
        fdv = _f((market.get("fully_diluted_valuation") or {}).get("usd"))
        volume_24h = _f((market.get("total_volume") or {}).get("usd"))
        ath = _f((market.get("ath") or {}).get("usd"))
        ath_date = (market.get("ath_date") or {}).get("usd")
        cg_ev = [coin_ev] if coin_ev else []

        # ---- GeckoTerminal token fallback (most long-tail tokens have
        # no CoinGecko listing; GT carries name/symbol/price/FDV)
        gt_token = identity.get("gt_token")
        gt_token_ev: list[str] = []
        if mint and (coin is None or price is None):
            res = self.gt.token(mint)
            if res.ok:
                gt_token = ((res.data or {}).get("data") or {}).get("attributes") or {}
                gt_token_ev = [res.evidence.id]
        gt_price = _f((gt_token or {}).get("price_usd"))
        gt_fdv = _f((gt_token or {}).get("fdv_usd"))
        if price is None:
            price = gt_price
        if fdv is None:
            fdv = gt_fdv
        # market-cap proxy: for unlisted tokens FDV ≈ market cap when
        # supply is fully circulating (pump.fun-style launches). Used
        # only where a signal needs a denominator, and disclosed.
        mcap_effective = mcap if mcap else fdv
        mcap_ev = cg_ev if mcap else gt_token_ev

        # ---- price history
        prices = None
        chart_ev: list[str] = []
        price_period_hours = 24.0
        if cg_id:
            chart = self.cg.market_chart(cg_id, days=30)
            if chart.ok and isinstance(chart.data, dict):
                raw = chart.data.get("prices") or []
                prices = [(int(ts), float(p)) for ts, p in raw if p]
                chart_ev = [chart.evidence.id]

        # ---- pools (CoinGecko onchain in key modes, GeckoTerminal in demo)
        pools = normalize_pools(None)
        pool_ev: list[str] = []
        if mint:
            if self.cfg.mode in ("analyst", "demo-key"):
                res = self.cg.onchain_token_pools(mint)
                if res.ok:
                    pools, pool_ev = normalize_pools(res.data), [res.evidence.id]
            if pools["pool_count"] is None:
                res = self.gt.token_pools(mint)
                if res.ok:
                    pools, pool_ev = normalize_pools(res.data), [res.evidence.id]
        # fall back to top-pool OHLCV for volatility when CG chart is missing;
        # young pools have <8 daily candles, so drop to hourly and scale.
        if (prices is None or len(prices) < 8) and (pools.get("top_pool") or {}).get("address"):
            top_addr = pools["top_pool"]["address"]
            ohlcv = self.gt.pool_ohlcv(top_addr, "day", 30)
            rows = []
            if ohlcv.ok:
                rows = (
                    (((ohlcv.data or {}).get("data") or {}).get("attributes") or {}).get(
                        "ohlcv_list"
                    )
                    or []
                )
            if len(rows) >= 8:
                prices = [(int(r[0]) * 1000, float(r[4])) for r in rows if r[4]]
                chart_ev = [ohlcv.evidence.id]
                price_period_hours = 24.0
            else:
                hourly = self.gt.pool_ohlcv(top_addr, "hour", 168)
                if hourly.ok:
                    hrows = (
                        (((hourly.data or {}).get("data") or {}).get("attributes") or {}).get(
                            "ohlcv_list"
                        )
                        or []
                    )
                    if len(hrows) >= 8:
                        prices = [(int(r[0]) * 1000, float(r[4])) for r in hrows if r[4]]
                        chart_ev = [hourly.evidence.id]
                        price_period_hours = 1.0

        # ---- 24h volume fallback: sum of pool volumes when CG has none
        volume_ev = cg_ev
        if volume_24h is None and pools.get("pools"):
            pool_vols = [p["volume_24h_usd"] for p in pools["pools"] if p.get("volume_24h_usd")]
            if pool_vols:
                volume_24h = sum(pool_vols)
                volume_ev = pool_ev

        # ---- Solana onchain facts
        mint_info, mint_ev_obj = (None, None)
        largest, largest_ev_obj = (None, None)
        supply_ui = None
        if mint:
            mint_info, mint_ev_obj = self.rpc.mint_info(mint)
            if mint_info:
                # supply already parsed from the mint account itself —
                # one less RPC call against throttled public endpoints
                supply_ui = mint_info["supply_raw"] / (10 ** mint_info["decimals"])
            else:
                supply, _supply_ev = self.rpc.token_supply(mint)
                if supply:
                    supply_ui = _f(supply.get("uiAmountString") or supply.get("uiAmount"))
            # Holder data: CoinGecko onchain top_holders in key modes
            # (Analyst plan includes holder data), Solana RPC otherwise.
            if self.cfg.mode in ("analyst", "demo-key"):
                holders_res = self.cg.onchain_top_holders(mint)
                if holders_res.ok:
                    largest = self._normalize_cg_holders(holders_res.data, supply_ui)
                    largest_ev_obj = holders_res.evidence
            if largest is None:
                largest, largest_ev_obj = self.rpc.largest_accounts(mint)
        mint_ev = [mint_ev_obj.id] if mint_ev_obj else []
        holder_ev = [e for e in (largest_ev_obj.id if largest_ev_obj else None,) if e]

        # ---- signals
        signal_list = [
            sig.sig_mint_authority(mint_info, is_stablecoin, mint_ev),
            sig.sig_freeze_authority(mint_info, is_stablecoin, mint_ev),
            sig.sig_holder_concentration(largest, supply_ui, holder_ev + mint_ev),
            sig.sig_liquidity_depth(pools["total_reserve_usd"], pools["pool_count"], pool_ev, mcap_effective),
            sig.sig_liquidity_ratio(pools["total_reserve_usd"], mcap_effective, pool_ev + mcap_ev),
            sig.sig_volume_health(volume_24h, mcap_effective, volume_ev + mcap_ev),
            sig.sig_volatility(prices, chart_ev, price_period_hours),
            sig.sig_ath_drawdown(price, ath, ath_date, cg_ev),
            sig.sig_fdv_overhang(fdv, mcap, cg_ev),
            sig.sig_age(pools["oldest_pool_created_at"], pool_ev),
        ]
        scoring = score_signals(signal_list)

        # ---- category comparables (informational)
        comparables = self._comparables(coin, cg_id, mcap)

        report = {
            "report_type": "longtail-due-diligence",
            "version": "1.0",
            "generated_at": utcnow_iso(),
            "data_mode": self.cfg.mode,
            "data_mode_label": self.cfg.mode_label,
            "token": {
                "query": query,
                "mint": mint,
                "coingecko_id": cg_id,
                "name": (coin or {}).get("name") or (gt_token or {}).get("name"),
                "symbol": (((coin or {}).get("symbol") or (gt_token or {}).get("symbol") or "").upper() or None),
                "categories": categories,
                "is_stablecoin_context": is_stablecoin,
                "market_cap_rank": (coin or {}).get("market_cap_rank"),
                "price_usd": price,
                "market_cap_usd": mcap,
                "market_cap_proxy_usd": mcap_effective if not mcap else None,
                "market_cap_proxy_note": (
                    "FDV used as market-cap proxy (no CoinGecko listing; "
                    "assumes fully circulating supply)"
                    if not mcap and mcap_effective else None
                ),
                "fdv_usd": fdv,
                "volume_24h_usd": volume_24h,
                "price_change_24h_pct": _f(market.get("price_change_percentage_24h")),
                "token_program": (mint_info or {}).get("owner_program"),
                "is_token_2022": (mint_info or {}).get("is_token_2022"),
                "decimals": (mint_info or {}).get("decimals"),
                "supply_ui": supply_ui,
            },
            "pools": pools,
            "signals": [s.to_dict() for s in signal_list],
            "scoring": scoring,
            "comparables": comparables,
            "evidence": self.log.to_list(),
            "attribution": "Market data by CoinGecko (https://www.coingecko.com). "
            "Onchain pool data via CoinGecko onchain / GeckoTerminal. "
            "Solana state via public JSON-RPC.",
            "disclaimer": "Automated risk screening from public data. Not financial advice. "
            "Every figure cites its source in the evidence list; verify before acting.",
        }
        return report

    @staticmethod
    def _normalize_cg_holders(payload, supply_ui: float | None) -> list | None:
        """Normalize CoinGecko onchain top_holders into RPC-like shape.

        Live Analyst response shape (verified 2026-12-06):
        ``{"data": {"id": ..., "type": "top_holder", "attributes":
        {"holders": [{"rank": 1, "address": ..., "amount": "...",
        "percentage": "...", "value": "..."}, ...]}}}``.
        A legacy list shape (``data: [{attributes: {amount}}]``) is
        also accepted so either payload normalizes identically.
        """
        if not payload or not isinstance(payload, dict):
            return None
        data = payload.get("data")
        holders: list = []
        if isinstance(data, dict):
            attrs = data.get("attributes") or {}
            raw = attrs.get("holders")
            if isinstance(raw, list):
                holders = raw
        elif isinstance(data, list):
            holders = data
        out = []
        for item in holders:
            if not isinstance(item, dict):
                continue
            # list-shape items nest fields under "attributes"
            src = item.get("attributes") if isinstance(item.get("attributes"), dict) else item
            amount = _f(src.get("amount"))
            if amount is None and supply_ui:
                pct = _f(src.get("percentage"))
                if pct is not None:
                    amount = supply_ui * pct / 100.0
            if amount is not None:
                out.append({"uiAmount": amount})
        return out or None

    def _comparables(self, coin, cg_id, mcap) -> dict:
        out: dict = {"category": None, "peers": [], "median_mcap_usd": None,
                     "mcap_percentile": None, "evidence": []}
        if not coin or not cg_id:
            return out
        category_ids = [
            c for c in (coin.get("categories") or [])
            if c and c.lower() not in ("solana ecosystem",)
        ]
        # Map category names to CoinGecko category ids via the official
        # list (names like "Meme" map to ids like "meme-token").
        name_to_id: dict[str, str] = {}
        cat_res = self.cg.categories_list()
        if cat_res.ok and isinstance(cat_res.data, list):
            for row in cat_res.data:
                if row.get("name") and row.get("category_id"):
                    name_to_id[row["name"].lower()] = row["category_id"]
        for name in category_ids[:4]:
            slug = name_to_id.get(name.lower())
            if not slug:
                continue
            res = self.cg.markets_by_category(slug)
            if not res.ok or not isinstance(res.data, list) or not res.data:
                continue
            ids = [row.get("id") for row in res.data]
            if cg_id not in ids:
                continue
            mcaps = [float(r["market_cap"]) for r in res.data if r.get("market_cap")]
            peers = [
                {
                    "id": r.get("id"),
                    "symbol": (r.get("symbol") or "").upper(),
                    "market_cap_usd": r.get("market_cap"),
                    "price_change_24h_pct": r.get("price_change_percentage_24h"),
                }
                for r in res.data[:5]
            ]
            out["category"] = name
            out["peers"] = peers
            out["evidence"] = [res.evidence.id, cat_res.evidence.id]
            if mcaps:
                out["median_mcap_usd"] = statistics.median(mcaps)
                if mcap:
                    below = sum(1 for m in mcaps if m < mcap)
                    out["mcap_percentile"] = round(below / len(mcaps) * 100, 1)
            break
        return out
