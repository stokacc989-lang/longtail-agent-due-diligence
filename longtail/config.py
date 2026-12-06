"""Configuration and API-key abstraction.

The agent runs in one of three data modes, chosen purely by which
environment variables are set — no code change is needed to move from
demo to the hackathon Analyst key:

- ``analyst``  : COINGECKO_API_KEY set  -> pro-api.coingecko.com,
                 header ``x-cg-pro-api-key`` (hackathon Analyst plan).
- ``demo-key`` : COINGECKO_DEMO_KEY set -> api.coingecko.com,
                 header ``x-cg-demo-api-key`` (free Demo plan).
- ``demo``     : no key                 -> api.coingecko.com keyless
                 public endpoints + GeckoTerminal (CoinGecko's onchain
                 data product) for pool/liquidity data.

Every report records the active mode so a reader always knows exactly
which data tier produced the numbers.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field


def _load_dotenv(path: str = ".env") -> None:
    """Minimal .env loader (no external dependency)."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()


@dataclass
class Config:
    coingecko_api_key: str | None = field(
        default_factory=lambda: os.environ.get("COINGECKO_API_KEY") or None
    )
    coingecko_demo_key: str | None = field(
        default_factory=lambda: os.environ.get("COINGECKO_DEMO_KEY") or None
    )
    solana_rpc_urls: list[str] = field(
        default_factory=lambda: [
            u.strip()
            for u in os.environ.get(
                "SOLANA_RPC_URLS",
                "https://solana-rpc.publicnode.com,"
                "https://api.mainnet-beta.solana.com,"
                "https://solana.drpc.org",
            ).split(",")
            if u.strip()
        ]
    )
    solana_devnet_rpc: str = field(
        default_factory=lambda: os.environ.get(
            "SOLANA_DEVNET_RPC", "https://api.devnet.solana.com"
        )
    )
    http_timeout: float = 20.0
    http_retries: int = 3

    @property
    def mode(self) -> str:
        if self.coingecko_api_key:
            return "analyst"
        if self.coingecko_demo_key:
            return "demo-key"
        return "demo"

    @property
    def coingecko_base(self) -> str:
        if self.mode == "analyst":
            return "https://pro-api.coingecko.com/api/v3"
        return "https://api.coingecko.com/api/v3"

    @property
    def coingecko_headers(self) -> dict[str, str]:
        if self.mode == "analyst":
            return {"x-cg-pro-api-key": self.coingecko_api_key or ""}
        if self.mode == "demo-key":
            return {"x-cg-demo-api-key": self.coingecko_demo_key or ""}
        return {}

    @property
    def mode_label(self) -> str:
        return {
            "analyst": "CoinGecko Analyst API (hackathon key)",
            "demo-key": "CoinGecko Demo API key",
            "demo": "DEMO MODE — CoinGecko public endpoints + GeckoTerminal onchain data (no API key)",
        }[self.mode]
