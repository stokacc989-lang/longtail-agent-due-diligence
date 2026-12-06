"""Risk signals: pure functions over fetched payloads.

Each signal returns points toward a 0-100 risk score (higher =
riskier), the figures behind the judgement, and the evidence IDs
those figures came from. A signal whose inputs are missing returns
``available=False`` — the score is then computed over the available
signals only and the coverage percentage is disclosed in the report.
The agent never invents a number to fill a gap.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .evidence import Figure


@dataclass
class Signal:
    name: str
    title: str
    weight: float
    points: float | None  # None when unavailable
    verdict: str  # short human judgement
    detail: str
    figures: list[Figure] = field(default_factory=list)

    @property
    def available(self) -> bool:
        return self.points is not None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "title": self.title,
            "weight": self.weight,
            "points": self.points,
            "available": self.available,
            "verdict": self.verdict,
            "detail": self.detail,
            "figures": [f.to_dict() for f in self.figures],
        }


def _unavailable(name: str, title: str, weight: float, reason: str) -> Signal:
    return Signal(name, title, weight, None, "UNAVAILABLE", reason)


# ---------------------------------------------------------------- authorities

def sig_mint_authority(mint: dict | None, is_stablecoin: bool, ev: list[str]) -> Signal:
    if mint is None:
        return _unavailable("mint_authority", "Mint authority", 15, "Mint account could not be read.")
    auth = mint.get("mint_authority")
    figs = [Figure("mint_authority", auth or "revoked (None)", "", ev)]
    if auth is None:
        return Signal("mint_authority", "Mint authority", 15, 0.0,
                      "REVOKED", "Supply is fixed; nobody can mint new tokens.", figs)
    points = 7.5 if is_stablecoin else 15.0
    note = (
        "Mint authority is live. Expected for a centrally issued stablecoin, "
        "but supply can still be expanded by the issuer."
        if is_stablecoin else
        "Mint authority is live: the holder can inflate supply at will. "
        "This is the single most common long-tail rug vector."
    )
    return Signal("mint_authority", "Mint authority", 15, points, "ACTIVE", note, figs)


def sig_freeze_authority(mint: dict | None, is_stablecoin: bool, ev: list[str]) -> Signal:
    if mint is None:
        return _unavailable("freeze_authority", "Freeze authority", 10, "Mint account could not be read.")
    auth = mint.get("freeze_authority")
    figs = [Figure("freeze_authority", auth or "revoked (None)", "", ev)]
    if auth is None:
        return Signal("freeze_authority", "Freeze authority", 10, 0.0,
                      "REVOKED", "No account can be frozen by an authority.", figs)
    points = 5.0 if is_stablecoin else 10.0
    note = (
        "Freeze authority is live. Standard for regulated stablecoins "
        "(sanctions compliance), but holders can be frozen."
        if is_stablecoin else
        "Freeze authority is live: the holder can freeze any token account, "
        "including yours, making the token unsellable."
    )
    return Signal("freeze_authority", "Freeze authority", 10, points, "ACTIVE", note, figs)


# ------------------------------------------------------------------- holders

def sig_holder_concentration(
    largest: list | None, supply_ui: float | None, ev: list[str]
) -> Signal:
    if not largest or not supply_ui:
        return _unavailable(
            "holder_concentration", "Holder concentration", 15,
            "Largest-accounts or supply data unavailable.",
        )
    amounts = []
    for acct in largest:
        ui = acct.get("uiAmount")
        if ui is None and acct.get("uiAmountString") is not None:
            ui = float(acct["uiAmountString"])
        if ui is not None:
            amounts.append(float(ui))
    if not amounts:
        return _unavailable(
            "holder_concentration", "Holder concentration", 15,
            "Largest-accounts payload carried no amounts.",
        )
    amounts.sort(reverse=True)
    top1 = amounts[0] / supply_ui * 100
    top10 = sum(amounts[:10]) / supply_ui * 100
    if top10 < 20:
        points, verdict = 0.0, "DISTRIBUTED"
    elif top10 < 40:
        points, verdict = 5.0, "MODERATE"
    elif top10 < 60:
        points, verdict = 9.0, "CONCENTRATED"
    elif top10 < 80:
        points, verdict = 12.0, "HIGHLY CONCENTRATED"
    else:
        points, verdict = 15.0, "EXTREME"
    figs = [
        Figure("top1_holder_share_pct", round(top1, 2), "%", ev),
        Figure("top10_holder_share_pct", round(top10, 2), "%", ev),
        Figure("supply_ui", supply_ui, "tokens", ev),
    ]
    detail = (
        f"Top 10 accounts hold {top10:.1f}% of supply (largest single account {top1:.1f}%). "
        "Note: DEX pool vaults appear in this list and inflate the figure for "
        "pool-heavy tokens; read it together with the liquidity signals."
    )
    return Signal("holder_concentration", "Holder concentration", 15, points, verdict, detail, figs)


# ----------------------------------------------------------------- liquidity

def sig_liquidity_depth(
    total_reserve_usd: float | None,
    pool_count: int | None,
    ev: list[str],
    market_cap: float | None = None,
) -> Signal:
    if total_reserve_usd is None:
        return _unavailable("liquidity_depth", "Liquidity depth", 15, "Pool reserve data unavailable.")
    r = total_reserve_usd
    if r >= 5_000_000:
        points, verdict = 0.0, "DEEP"
    elif r >= 1_000_000:
        points, verdict = 3.0, "ADEQUATE"
    elif r >= 250_000:
        points, verdict = 6.0, "THIN"
    elif r >= 50_000:
        points, verdict = 10.0, "VERY THIN"
    else:
        points, verdict = 15.0, "CRITICAL"
    figs = [
        Figure("total_pool_reserve_usd", round(r, 2), "USD", ev),
        Figure("pool_count", pool_count, "pools", ev),
    ]
    detail = (
        f"Aggregate DEX pool reserve is ${r:,.0f} across {pool_count} pool(s). "
        "Reserve is what actually pays sellers; below ~$250k even modest exits move price hard."
    )
    if market_cap and r > market_cap:
        detail += (
            " Caution: source-reported reserve exceeds the token's market cap, "
            "which suggests spoofed or mispriced pools in the source data — "
            "the depth verdict should be read with that in mind."
        )
    return Signal("liquidity_depth", "Liquidity depth", 15, points, verdict, detail, figs)


def sig_liquidity_ratio(total_reserve_usd: float | None, market_cap: float | None, ev: list[str]) -> Signal:
    if not total_reserve_usd or not market_cap:
        return _unavailable("liquidity_ratio", "Liquidity vs market cap", 10,
                            "Reserve or market-cap data unavailable.")
    ratio = total_reserve_usd / market_cap * 100
    if ratio >= 10:
        points, verdict = 0.0, "HEALTHY"
    elif ratio >= 5:
        points, verdict = 3.0, "OK"
    elif ratio >= 2:
        points, verdict = 6.0, "THIN"
    elif ratio >= 1:
        points, verdict = 8.0, "VERY THIN"
    else:
        points, verdict = 10.0, "CRITICAL"
    figs = [
        Figure("reserve_to_mcap_pct", round(ratio, 3), "%", ev),
        Figure("market_cap_usd", round(market_cap, 2), "USD", ev),
    ]
    detail = (
        f"Pool reserve equals {ratio:.2f}% of market cap. A low ratio means the "
        "quoted market cap is mostly notional — it cannot be realized by sellers."
    )
    return Signal("liquidity_ratio", "Liquidity vs market cap", 10, points, verdict, detail, figs)


# -------------------------------------------------------------- market health

def sig_volume_health(volume_24h: float | None, market_cap: float | None, ev: list[str]) -> Signal:
    if volume_24h is None or not market_cap:
        return _unavailable("volume_health", "24h volume health", 10,
                            "Volume or market-cap data unavailable.")
    ratio = volume_24h / market_cap * 100
    if ratio < 0.3:
        points, verdict = 8.0, "DEAD"
        detail = "24h volume is under 0.3% of market cap — effectively no trading interest."
    elif ratio < 1:
        points, verdict = 4.0, "QUIET"
        detail = "24h volume is 0.3-1% of market cap — thin but present trading."
    elif ratio <= 30:
        points, verdict = 0.0, "HEALTHY"
        detail = "24h volume sits in the healthy 1-30% of market cap band."
    elif ratio <= 100:
        points, verdict = 3.0, "HOT"
        detail = "24h volume is 30-100% of market cap — speculative churn; entries chase momentum."
    else:
        points, verdict = 6.0, "EXTREME CHURN"
        detail = "24h volume exceeds market cap — classic wash-trading / bot-churn signature."
    figs = [
        Figure("volume_24h_usd", round(volume_24h, 2), "USD", ev),
        Figure("volume_to_mcap_pct", round(ratio, 3), "%", ev),
    ]
    return Signal("volume_health", "24h volume health", 10, points, verdict, detail, figs)


def sig_volatility(
    prices: list[tuple[int, float]] | None, ev: list[str], period_hours: float = 24.0
) -> Signal:
    if not prices or len(prices) < 8:
        return _unavailable("volatility_30d", "30d volatility", 10,
                            "Price history too short to measure volatility.")
    closes = [p for _, p in sorted(prices)]
    returns = [
        math.log(closes[i] / closes[i - 1])
        for i in range(1, len(closes))
        if closes[i] > 0 and closes[i - 1] > 0
    ]
    if len(returns) < 7:
        return _unavailable("volatility_30d", "30d volatility", 10,
                            "Price history too short to measure volatility.")
    # scale the per-period stdev to a daily equivalent
    daily_vol = statistics.pstdev(returns) * math.sqrt(24.0 / period_hours) * 100
    if daily_vol < 3:
        points, verdict = 0.0, "CALM"
    elif daily_vol < 6:
        points, verdict = 3.0, "MODERATE"
    elif daily_vol < 10:
        points, verdict = 6.0, "WILD"
    else:
        points, verdict = 10.0, "EXTREME"
    figs = [
        Figure("daily_volatility_pct", round(daily_vol, 2), "%/day", ev),
        Figure("history_points", len(closes), "points", ev),
        Figure("history_period_hours", period_hours, "hours", ev),
    ]
    basis = "daily closes" if period_hours == 24 else f"{period_hours:.0f}h closes scaled to daily"
    detail = (
        f"Daily-equivalent log-return volatility over the fetched window ({basis}) "
        f"is {daily_vol:.1f}%. Long-tail tokens above ~10%/day routinely halve "
        "or double within a week."
    )
    return Signal("volatility_30d", "30d volatility", 10, points, verdict, detail, figs)


def sig_ath_drawdown(price: float | None, ath: float | None, ath_date: str | None, ev: list[str]) -> Signal:
    if not price or not ath:
        return _unavailable("ath_drawdown", "Drawdown from ATH", 5, "ATH data unavailable.")
    dd = (1 - price / ath) * 100
    if dd < 30:
        points, verdict = 0.0, "NEAR ATH"
    elif dd < 60:
        points, verdict = 2.0, "CORRECTED"
    elif dd < 85:
        points, verdict = 4.0, "DEEP DRAWDOWN"
    else:
        points, verdict = 5.0, "CATASTROPHIC"
    figs = [
        Figure("ath_usd", ath, "USD", ev),
        Figure("ath_date", ath_date, "", ev),
        Figure("drawdown_from_ath_pct", round(dd, 2), "%", ev),
    ]
    detail = f"Price is {dd:.1f}% below its all-time high (${ath} on {ath_date})."
    return Signal("ath_drawdown", "Drawdown from ATH", 5, points, verdict, detail, figs)


def sig_fdv_overhang(fdv: float | None, market_cap: float | None, ev: list[str]) -> Signal:
    if not fdv or not market_cap:
        return _unavailable("fdv_overhang", "FDV overhang", 5, "FDV or market-cap data unavailable.")
    ratio = fdv / market_cap
    if ratio < 1.2:
        points, verdict = 0.0, "FULLY DILUTED"
    elif ratio < 2:
        points, verdict = 2.0, "MILD"
    elif ratio < 5:
        points, verdict = 4.0, "HEAVY"
    else:
        points, verdict = 5.0, "EXTREME"
    figs = [
        Figure("fdv_usd", round(fdv, 2), "USD", ev),
        Figure("fdv_to_mcap", round(ratio, 3), "x", ev),
    ]
    detail = (
        f"Fully-diluted valuation is {ratio:.2f}x market cap. The gap is future "
        "supply (unlocks/emissions) that current holders will be diluted by."
    )
    return Signal("fdv_overhang", "FDV overhang", 5, points, verdict, detail, figs)


def sig_age(oldest_pool_created_at: str | None, ev: list[str]) -> Signal:
    if not oldest_pool_created_at:
        return _unavailable("age", "Market age", 5, "Pool creation time unavailable.")
    try:
        created = datetime.fromisoformat(oldest_pool_created_at.replace("Z", "+00:00"))
    except ValueError:
        return _unavailable("age", "Market age", 5, "Pool creation time unparsable.")
    age_days = (datetime.now(timezone.utc) - created).days
    if age_days >= 180:
        points, verdict = 0.0, "SEASONED"
    elif age_days >= 90:
        points, verdict = 1.0, "ESTABLISHED"
    elif age_days >= 30:
        points, verdict = 3.0, "YOUNG"
    else:
        points, verdict = 5.0, "NEWBORN"
    figs = [
        Figure("oldest_pool_created_at", oldest_pool_created_at, "", ev),
        Figure("market_age_days", age_days, "days", ev),
    ]
    detail = (
        f"Oldest known DEX pool is {age_days} days old. Most long-tail rugs and "
        "abandonments happen inside the first month."
    )
    return Signal("age", "Market age", 5, points, verdict, detail, figs)
