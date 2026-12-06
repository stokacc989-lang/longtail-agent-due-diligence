# Due-Diligence Memo — Popcat (POPCAT)

**Risk score: 20.0 / 100 — LOW RISK** (signal coverage 100.0%). Structure looks sound; residual risk is mostly market risk.

Generated 2026-12-06T03:29:36Z · Data mode: CoinGecko Analyst API (hackathon key) · Mint: `7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr` · CoinGecko ID: `popcat`

## Snapshot

- Price: $0.022940 (-0.86843% 24h)
- Market cap: $22.48M (rank #626)
- FDV: $22.48M · 24h volume: $6.84M
- Categories: Solana Ecosystem, Meme, Solana Meme, Cat-Themed, Murad Picks, Binance Alpha Spotlight
- Token program: `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA`
- Deepest pool: POPCAT / SOL — reserve $1.91M, created 2023-12-12T22:00:11Z

## Risk signals

| Signal | Verdict | Points | Key figures |
|---|---|---|---|
| Mint authority | REVOKED | 0/15 | mint authority: revoked (None) [E5] |
| Freeze authority | REVOKED | 0/10 | freeze authority: revoked (None) [E5] |
| Holder concentration | CONCENTRATED | 9/15 | top1 holder share pct: 16.78% [E6, E5]; top10 holder share pct: 41.47% [E6, E5]; supply ui: 979,930,459.3339965 [E6, E5] |
| Liquidity depth | ADEQUATE | 3/15 | total pool reserve usd: $2.42M [E4]; pool count: 20 [E4] |
| Liquidity vs market cap | HEALTHY | 0/10 | reserve to mcap pct: 10.77% [E4, E2]; market cap usd: $22.48M [E4, E2] |
| 24h volume health | HOT | 3/10 | volume 24h usd: $6.84M [E2, E2]; volume to mcap pct: 30.43% [E2, E2] |
| 30d volatility | CALM | 0/10 | daily volatility pct: 1.25% [E3]; history points: 721 [E3]; history period hours: 24.0 [E3] |
| Drawdown from ATH | CATASTROPHIC | 5/5 | ath usd: $2.05 [E2]; ath date: 2024-11-17T07:50:59.000Z [E2]; drawdown from ath pct: 98.88% [E2] |
| FDV overhang | FULLY DILUTED | 0/5 | fdv usd: $22.48M [E2]; fdv to mcap: 1.00x [E2] |
| Market age | SEASONED | 0/5 | oldest pool created at: 2023-12-12T22:00:11Z [E4]; market age days: 1,089 [E4] |

- **Mint authority — REVOKED.** Supply is fixed; nobody can mint new tokens.
- **Freeze authority — REVOKED.** No account can be frozen by an authority.
- **Holder concentration — CONCENTRATED.** Top 10 accounts hold 41.5% of supply (largest single account 16.8%). Note: DEX pool vaults appear in this list and inflate the figure for pool-heavy tokens; read it together with the liquidity signals.
- **Liquidity depth — ADEQUATE.** Aggregate DEX pool reserve is $2,420,577 across 20 pool(s). Reserve is what actually pays sellers; below ~$250k even modest exits move price hard.
- **Liquidity vs market cap — HEALTHY.** Pool reserve equals 10.77% of market cap. A low ratio means the quoted market cap is mostly notional — it cannot be realized by sellers.
- **24h volume health — HOT.** 24h volume is 30-100% of market cap — speculative churn; entries chase momentum.
- **30d volatility — CALM.** Daily-equivalent log-return volatility over the fetched window (daily closes) is 1.3%. Long-tail tokens above ~10%/day routinely halve or double within a week.
- **Drawdown from ATH — CATASTROPHIC.** Price is 98.9% below its all-time high ($2.05 on 2024-11-17T07:50:59.000Z).
- **FDV overhang — FULLY DILUTED.** Fully-diluted valuation is 1.00x market cap. The gap is future supply (unlocks/emissions) that current holders will be diluted by.
- **Market age — SEASONED.** Oldest known DEX pool is 1089 days old. Most long-tail rugs and abandonments happen inside the first month.

## Category comparables

Category **Meme** [E8, E7]: median market cap $40.68M; this token sits at the 2.0th percentile of the fetched peer set.

| Peer | Market cap | 24h |
|---|---|---|
| DOGE | $7.18B | -0.5602% |
| SHIB | $1.80B | 3.11164% |
| PEPE | $1.29B | 10.80385% |
| M | $1.16B | 5.04639% |
| 币安人生 | $473.62M | 14.77854% |

## Evidence

| ID | Source | Endpoint | Fetched (UTC) | Status |
|---|---|---|---|---|
| E1 | coingecko | `https://pro-api.coingecko.com/api/v3/search` | 2026-12-06T03:29:19Z | 200 ok |
| E2 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/popcat` | 2026-12-06T03:29:21Z | 200 ok |
| E3 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/popcat/market_chart` | 2026-12-06T03:29:23Z | 200 ok |
| E4 | coingecko | `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr/pools` | 2026-12-06T03:29:26Z | 200 ok |
| E5 | solana-rpc | `https://solana-rpc.publicnode.com getAccountInfo` | 2026-12-06T03:29:28Z | 200 ok |
| E6 | coingecko | `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr/top_holders` | 2026-12-06T03:29:31Z | 200 ok |
| E7 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/categories/list` | 2026-12-06T03:29:33Z | 200 ok |
| E8 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/markets` | 2026-12-06T03:29:36Z | 200 ok |

_Market data by CoinGecko (https://www.coingecko.com). Onchain pool data via CoinGecko onchain / GeckoTerminal. Solana state via public JSON-RPC._

_Automated risk screening from public data. Not financial advice. Every figure cites its source in the evidence list; verify before acting._
