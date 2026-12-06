"""CoinGecko API client.

Endpoints used (all documented at docs.coingecko.com):

- ``GET /search``                                  resolve ticker/name -> coin id
- ``GET /coins/{id}``                              market data, categories, ATH
- ``GET /coins/{id}/market_chart``                 price history (volatility)
- ``GET /coins/markets?category=...``              same-category comparables
- ``GET /onchain/networks/solana/tokens/{addr}``   onchain token data (key modes)
- ``GET /onchain/networks/solana/tokens/{addr}/pools``  DEX pools (key modes)

In keyless demo mode the onchain endpoints are served by GeckoTerminal
(CoinGecko's onchain data product) via :mod:`longtail.geckoterminal`;
with an Analyst/Demo key the same calls go to CoinGecko directly.
"""

from __future__ import annotations

from .config import Config
from .evidence import EvidenceLog
from .httpclient import FetchResult, fetch_json


class CoinGeckoClient:
    def __init__(self, cfg: Config, log: EvidenceLog):
        self.cfg = cfg
        self.log = log

    def _get(self, path: str, params: dict | None = None) -> FetchResult:
        url = f"{self.cfg.coingecko_base}{path}"
        return fetch_json(
            self.cfg, self.log, "coingecko", url, params=params,
            headers=self.cfg.coingecko_headers,
        )

    def search(self, query: str) -> FetchResult:
        return self._get("/search", {"query": query})

    def coin(self, coin_id: str) -> FetchResult:
        return self._get(
            f"/coins/{coin_id}",
            {
                "localization": "false",
                "tickers": "false",
                "market_data": "true",
                "community_data": "false",
                "developer_data": "false",
                "sparkline": "false",
            },
        )

    def market_chart(self, coin_id: str, days: int = 30) -> FetchResult:
        return self._get(
            f"/coins/{coin_id}/market_chart",
            {"vs_currency": "usd", "days": str(days)},
        )

    def markets_by_category(self, category_id: str, per_page: int = 50) -> FetchResult:
        return self._get(
            "/coins/markets",
            {
                "vs_currency": "usd",
                "category": category_id,
                "order": "market_cap_desc",
                "per_page": str(per_page),
                "page": "1",
                "sparkline": "false",
            },
        )

    def categories_list(self) -> FetchResult:
        return self._get("/coins/categories/list")

    def coin_by_contract(self, address: str) -> FetchResult:
        return self._get(f"/coins/solana/contract/{address}")

    def onchain_token(self, address: str) -> FetchResult:
        return self._get(f"/onchain/networks/solana/tokens/{address}")

    def onchain_token_pools(self, address: str) -> FetchResult:
        return self._get(f"/onchain/networks/solana/tokens/{address}/pools")

    def onchain_top_holders(self, address: str) -> FetchResult:
        return self._get(f"/onchain/networks/solana/tokens/{address}/top_holders")
