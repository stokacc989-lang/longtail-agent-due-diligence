# Due-Diligence Memo — Pump Quantum Fepe (FEPE)

**Risk score: 48.0 / 100 — MODERATE RISK** (signal coverage 75.0%). Tradable with care; named weaknesses deserve position-size respect.

Generated 2026-12-06T00:33:00Z · Data mode: DEMO MODE — CoinGecko public endpoints + GeckoTerminal onchain data (no API key) · Mint: `5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` · CoinGecko ID: `None`

## Snapshot

- Price: $0.000147
- Market cap: $147,058 (FDV proxy — no CoinGecko listing)
- FDV: $147,058 · 24h volume: $422,003
- Categories: n/a
- Token program: `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb` (Token-2022)
- Deepest pool: FEPE / SOL — reserve $24,283, created 2026-12-04T17:17:35Z

## Risk signals

| Signal | Verdict | Points | Key figures |
|---|---|---|---|
| Mint authority | REVOKED | 0/15 | mint authority: revoked (None) [E7] |
| Freeze authority | REVOKED | 0/10 | freeze authority: revoked (None) [E7] |
| Holder concentration | UNAVAILABLE | — |  |
| Liquidity depth | CRITICAL | 15/15 | total pool reserve usd: $24,283 [E4]; pool count: 2 [E4] |
| Liquidity vs market cap | HEALTHY | 0/10 | reserve to mcap pct: 16.51% [E4, E3]; market cap usd: $147,058 [E4, E3] |
| 24h volume health | EXTREME CHURN | 6/10 | volume 24h usd: $422,003 [E4, E3]; volume to mcap pct: 286.96% [E4, E3] |
| 30d volatility | EXTREME | 10/10 | daily volatility pct: 118.89% [E6]; history points: 32 [E6]; history period hours: 1.0 [E6] |
| Drawdown from ATH | UNAVAILABLE | — |  |
| FDV overhang | UNAVAILABLE | — |  |
| Market age | NEWBORN | 5/5 | oldest pool created at: 2026-12-04T14:32:44Z [E4]; market age days: 1 [E4] |

- **Mint authority — REVOKED.** Supply is fixed; nobody can mint new tokens.
- **Freeze authority — REVOKED.** No account can be frozen by an authority.
- **Holder concentration — UNAVAILABLE.** Largest-accounts or supply data unavailable.
- **Liquidity depth — CRITICAL.** Aggregate DEX pool reserve is $24,283 across 2 pool(s). Reserve is what actually pays sellers; below ~$250k even modest exits move price hard.
- **Liquidity vs market cap — HEALTHY.** Pool reserve equals 16.51% of market cap. A low ratio means the quoted market cap is mostly notional — it cannot be realized by sellers.
- **24h volume health — EXTREME CHURN.** 24h volume exceeds market cap — classic wash-trading / bot-churn signature.
- **30d volatility — EXTREME.** Daily-equivalent log-return volatility over the fetched window (1h closes scaled to daily) is 118.9%. Long-tail tokens above ~10%/day routinely halve or double within a week.
- **Drawdown from ATH — UNAVAILABLE.** ATH data unavailable.
- **FDV overhang — UNAVAILABLE.** FDV or market-cap data unavailable.
- **Market age — NEWBORN.** Oldest known DEX pool is 1 days old. Most long-tail rugs and abandonments happen inside the first month.

## Evidence

| ID | Source | Endpoint | Fetched (UTC) | Status |
|---|---|---|---|---|
| E1 | coingecko | `https://api.coingecko.com/api/v3/coins/solana/contract/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` | 2026-12-06T00:29:13Z | 404 FAILED (HTTP 404) |
| E2 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` | 2026-12-06T00:29:26Z | 200 ok |
| E3 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` | 2026-12-06T00:29:35Z | 200 ok |
| E4 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump/pools` | 2026-12-06T00:29:44Z | 200 ok |
| E5 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/pools/2kL8RRToQjbs1n4oWzELA7G359Fmq4ADiMBrnzA8v8vj/ohlcv/day` | 2026-12-06T00:29:52Z | 200 ok |
| E6 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/pools/2kL8RRToQjbs1n4oWzELA7G359Fmq4ADiMBrnzA8v8vj/ohlcv/hour` | 2026-12-06T00:29:59Z | 200 ok |
| E7 | solana-rpc | `https://solana-rpc.publicnode.com getAccountInfo` | 2026-12-06T00:30:08Z | 200 ok |
| E8 | solana-rpc | `https://solana-rpc.publicnode.com getTokenLargestAccounts` | 2026-12-06T00:30:23Z | 429 FAILED (rate limited; retrying once) |
| E9 | solana-rpc | `https://solana-rpc.publicnode.com getTokenLargestAccounts` | 2026-12-06T00:30:36Z | 429 FAILED (rate limited) |
| E10 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenLargestAccounts` | 2026-12-06T00:30:43Z | 403 FAILED (HTTP 403) |
| E11 | solana-rpc | `https://solana.drpc.org getTokenLargestAccounts` | 2026-12-06T00:30:47Z | 400 FAILED (HTTP 400) |
| E12 | solana-rpc | `https://solana-rpc.publicnode.com getTokenLargestAccounts` | 2026-12-06T00:31:07Z | — FAILED (transport error: ReadTimeout) |
| E13 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenLargestAccounts` | 2026-12-06T00:31:27Z | — FAILED (transport error: ReadTimeout) |
| E14 | solana-rpc | `https://solana.drpc.org getTokenLargestAccounts` | 2026-12-06T00:31:47Z | — FAILED (transport error: ReadTimeout) |
| E15 | solana-rpc | `https://solana-rpc.publicnode.com getTokenSupply` | 2026-12-06T00:32:04Z | 403 FAILED (HTTP 403) |
| E16 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenSupply` | 2026-12-06T00:32:20Z | 403 FAILED (HTTP 403) |
| E17 | solana-rpc | `https://solana.drpc.org getTokenSupply` | 2026-12-06T00:32:31Z | 400 FAILED (HTTP 400) |
| E18 | solana-rpc | `https://solana-rpc.publicnode.com getTokenSupply` | 2026-12-06T00:32:41Z | 403 FAILED (HTTP 403) |
| E19 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenSupply` | 2026-12-06T00:32:51Z | 403 FAILED (HTTP 403) |
| E20 | solana-rpc | `https://solana.drpc.org getTokenSupply` | 2026-12-06T00:33:00Z | 400 FAILED (HTTP 400) |

_Market data by CoinGecko (https://www.coingecko.com). Onchain pool data via CoinGecko onchain / GeckoTerminal. Solana state via public JSON-RPC._

_Automated risk screening from public data. Not financial advice. Every figure cites its source in the evidence list; verify before acting._
