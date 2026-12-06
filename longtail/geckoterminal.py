"""GeckoTerminal client — CoinGecko's onchain data product.

Used in keyless demo mode for DEX pool/liquidity data (the same data
family the CoinGecko ``/onchain`` endpoints serve with an API key).
With an Analyst key configured, pool data comes from CoinGecko
directly and this client is only a fallback.
"""

from __future__ import annotations

from .config import Config
from .evidence import EvidenceLog
from .httpclient import FetchResult, fetch_json

GT_BASE = "https://api.geckoterminal.com/api/v2"


class GeckoTerminalClient:
    def __init__(self, cfg: Config, log: EvidenceLog):
        self.cfg = cfg
        self.log = log

    def _get(self, path: str, params: dict | None = None) -> FetchResult:
        return fetch_json(self.cfg, self.log, "geckoterminal", f"{GT_BASE}{path}", params=params)

    def token(self, address: str) -> FetchResult:
        return self._get(f"/networks/solana/tokens/{address}")

    def token_pools(self, address: str) -> FetchResult:
        return self._get(f"/networks/solana/tokens/{address}/pools")

    def pool_ohlcv(self, pool_address: str, timeframe: str = "day", limit: int = 30) -> FetchResult:
        return self._get(
            f"/networks/solana/pools/{pool_address}/ohlcv/{timeframe}",
            {"limit": str(limit)},
        )

    def search_pools(self, query: str) -> FetchResult:
        return self._get("/search/pools", {"query": query, "network": "solana"})
