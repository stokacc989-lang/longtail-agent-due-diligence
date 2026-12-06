# Due-Diligence Memo — Pump Quantum Fepe (FEPE)

**Risk score: 50.0 / 100 — MODERATE RISK** (signal coverage 90.0%). Tradable with care; named weaknesses deserve position-size respect.

Generated 2026-12-06T03:30:21Z · Data mode: CoinGecko Analyst API (hackathon key) · Mint: `5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` · CoinGecko ID: `None`

## Snapshot

- Price: $0.000171
- Market cap: $171,137 (FDV proxy — no CoinGecko listing)
- FDV: $171,137 · 24h volume: $449,606
- Categories: n/a
- Token program: `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb` (Token-2022)
- Deepest pool: FEPE / SOL — reserve $27,237, created 2026-12-04T17:17:35Z

## Risk signals

| Signal | Verdict | Points | Key figures |
|---|---|---|---|
| Mint authority | REVOKED | 0/15 | mint authority: revoked (None) [E7] |
| Freeze authority | REVOKED | 0/10 | freeze authority: revoked (None) [E7] |
| Holder concentration | CONCENTRATED | 9/15 | top1 holder share pct: 16.11% [E8, E7]; top10 holder share pct: 46.05% [E8, E7]; supply ui: 941,550,883.104318 [E8, E7] |
| Liquidity depth | CRITICAL | 15/15 | total pool reserve usd: $27,237 [E4]; pool count: 2 [E4] |
| Liquidity vs market cap | HEALTHY | 0/10 | reserve to mcap pct: 15.91% [E4, E3]; market cap usd: $171,137 [E4, E3] |
| 24h volume health | EXTREME CHURN | 6/10 | volume 24h usd: $449,606 [E4, E3]; volume to mcap pct: 262.72% [E4, E3] |
| 30d volatility | EXTREME | 10/10 | daily volatility pct: 114.49% [E6]; history points: 35 [E6]; history period hours: 1.0 [E6] |
| Drawdown from ATH | UNAVAILABLE | — |  |
| FDV overhang | UNAVAILABLE | — |  |
| Market age | NEWBORN | 5/5 | oldest pool created at: 2026-12-04T14:32:44Z [E4]; market age days: 1 [E4] |

- **Mint authority — REVOKED.** Supply is fixed; nobody can mint new tokens.
- **Freeze authority — REVOKED.** No account can be frozen by an authority.
- **Holder concentration — CONCENTRATED.** Top 10 accounts hold 46.0% of supply (largest single account 16.1%). Note: DEX pool vaults appear in this list and inflate the figure for pool-heavy tokens; read it together with the liquidity signals.
- **Liquidity depth — CRITICAL.** Aggregate DEX pool reserve is $27,237 across 2 pool(s). Reserve is what actually pays sellers; below ~$250k even modest exits move price hard.
- **Liquidity vs market cap — HEALTHY.** Pool reserve equals 15.92% of market cap. A low ratio means the quoted market cap is mostly notional — it cannot be realized by sellers.
- **24h volume health — EXTREME CHURN.** 24h volume exceeds market cap — classic wash-trading / bot-churn signature.
- **30d volatility — EXTREME.** Daily-equivalent log-return volatility over the fetched window (1h closes scaled to daily) is 114.5%. Long-tail tokens above ~10%/day routinely halve or double within a week.
- **Drawdown from ATH — UNAVAILABLE.** ATH data unavailable.
- **FDV overhang — UNAVAILABLE.** FDV or market-cap data unavailable.
- **Market age — NEWBORN.** Oldest known DEX pool is 1 days old. Most long-tail rugs and abandonments happen inside the first month.

## Evidence

| ID | Source | Endpoint | Fetched (UTC) | Status |
|---|---|---|---|---|
| E1 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/solana/contract/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` | 2026-12-06T03:30:04Z | 404 FAILED (HTTP 404) |
| E2 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` | 2026-12-06T03:30:07Z | 200 ok |
| E3 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump` | 2026-12-06T03:30:09Z | 200 ok |
| E4 | coingecko | `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump/pools` | 2026-12-06T03:30:11Z | 200 ok |
| E5 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/pools/2kL8RRToQjbs1n4oWzELA7G359Fmq4ADiMBrnzA8v8vj/ohlcv/day` | 2026-12-06T03:30:14Z | 200 ok |
| E6 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/pools/2kL8RRToQjbs1n4oWzELA7G359Fmq4ADiMBrnzA8v8vj/ohlcv/hour` | 2026-12-06T03:30:16Z | 200 ok |
| E7 | solana-rpc | `https://solana-rpc.publicnode.com getAccountInfo` | 2026-12-06T03:30:18Z | 200 ok |
| E8 | coingecko | `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/5pw5jABqGauY2eM34yij1UxvX2r1HGtkqyWRuZF9pump/top_holders` | 2026-12-06T03:30:21Z | 200 ok |

_Market data by CoinGecko (https://www.coingecko.com). Onchain pool data via CoinGecko onchain / GeckoTerminal. Solana state via public JSON-RPC._

_Automated risk screening from public data. Not financial advice. Every figure cites its source in the evidence list; verify before acting._
