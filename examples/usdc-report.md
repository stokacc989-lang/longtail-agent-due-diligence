# Due-Diligence Memo — USDC (USDC)

**Risk score: 18.2 / 100 — LOW RISK** (signal coverage 85.0%). Structure looks sound; residual risk is mostly market risk.

Generated 2026-12-06T00:56:44Z · Data mode: DEMO MODE — CoinGecko public endpoints + GeckoTerminal onchain data (no API key) · Mint: `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` · CoinGecko ID: `usd-coin`

## Snapshot

- Price: $0.999522 (-0.01148% 24h)
- Market cap: $68.83B (rank #4)
- FDV: $68.83B · 24h volume: $27.79B
- Categories: Stablecoins, USD Stablecoin, Solana Ecosystem, Avalanche Ecosystem, Polygon Ecosystem, Near Protocol Ecosystem, …and 37 more
- Token program: `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA`
- Deepest pool: MONERO / USDC — reserve $8.06B, created 2026-12-01T16:07:24Z

## Risk signals

| Signal | Verdict | Points | Key figures |
|---|---|---|---|
| Mint authority | ACTIVE | 8/15 | mint authority: BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG [E5] |
| Freeze authority | ACTIVE | 5/10 | freeze authority: 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar [E5] |
| Holder concentration | UNAVAILABLE | — |  |
| Liquidity depth | DEEP | 0/15 | total pool reserve usd: $53.72B [E4]; pool count: 20 [E4] |
| Liquidity vs market cap | HEALTHY | 0/10 | reserve to mcap pct: 78.05% [E4, E2]; market cap usd: $68.83B [E4, E2] |
| 24h volume health | HOT | 3/10 | volume 24h usd: $27.79B [E2, E2]; volume to mcap pct: 40.38% [E2, E2] |
| 30d volatility | CALM | 0/10 | daily volatility pct: 0.01% [E3]; history points: 721 [E3]; history period hours: 24.0 [E3] |
| Drawdown from ATH | NEAR ATH | 0/5 | ath usd: $1.04 [E2]; ath date: 2018-11-14T16:00:00.000Z [E2]; drawdown from ath pct: 4.17% [E2] |
| FDV overhang | FULLY DILUTED | 0/5 | fdv usd: $68.83B [E2]; fdv to mcap: 1.00x [E2] |
| Market age | SEASONED | 0/5 | oldest pool created at: 2026-05-01T00:00:06Z [E4]; market age days: 219 [E4] |

- **Mint authority — ACTIVE.** Mint authority is live. Expected for a centrally issued stablecoin, but supply can still be expanded by the issuer.
- **Freeze authority — ACTIVE.** Freeze authority is live. Standard for regulated stablecoins (sanctions compliance), but holders can be frozen.
- **Holder concentration — UNAVAILABLE.** Largest-accounts or supply data unavailable.
- **Liquidity depth — DEEP.** Aggregate DEX pool reserve is $53,720,871,758 across 20 pool(s). Reserve is what actually pays sellers; below ~$250k even modest exits move price hard.
- **Liquidity vs market cap — HEALTHY.** Pool reserve equals 78.05% of market cap. A low ratio means the quoted market cap is mostly notional — it cannot be realized by sellers.
- **24h volume health — HOT.** 24h volume is 30-100% of market cap — speculative churn; entries chase momentum.
- **30d volatility — CALM.** Daily-equivalent log-return volatility over the fetched window (daily closes) is 0.0%. Long-tail tokens above ~10%/day routinely halve or double within a week.
- **Drawdown from ATH — NEAR ATH.** Price is 4.2% below its all-time high ($1.043 on 2018-11-14T16:00:00.000Z).
- **FDV overhang — FULLY DILUTED.** Fully-diluted valuation is 1.00x market cap. The gap is future supply (unlocks/emissions) that current holders will be diluted by.
- **Market age — SEASONED.** Oldest known DEX pool is 219 days old. Most long-tail rugs and abandonments happen inside the first month.

## Category comparables

Category **Stablecoins** [E13, E12]: median market cap $272.61M; this token sits at the 96.0th percentile of the fetched peer set.

| Peer | Market cap | 24h |
|---|---|---|
| USDT | $172.53B | 0.01814% |
| USDC | $68.83B | -0.01028% |
| USDS | $6.73B | -0.00705% |
| USDE | $4.81B | 0.03211% |
| DAI | $4.24B | -0.02794% |

## Evidence

| ID | Source | Endpoint | Fetched (UTC) | Status |
|---|---|---|---|---|
| E1 | coingecko | `https://api.coingecko.com/api/v3/coins/solana/contract/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` | 2026-12-06T00:55:56Z | 200 ok |
| E2 | coingecko | `https://api.coingecko.com/api/v3/coins/usd-coin` | 2026-12-06T00:55:58Z | 200 ok |
| E3 | coingecko | `https://api.coingecko.com/api/v3/coins/usd-coin/market_chart` | 2026-12-06T00:56:00Z | 200 ok |
| E4 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/pools` | 2026-12-06T00:56:05Z | 200 ok |
| E5 | solana-rpc | `https://solana-rpc.publicnode.com getAccountInfo` | 2026-12-06T00:56:09Z | 200 ok |
| E6 | solana-rpc | `https://solana-rpc.publicnode.com getTokenLargestAccounts` | 2026-12-06T00:56:16Z | 403 FAILED (HTTP 403) |
| E7 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenLargestAccounts` | 2026-12-06T00:56:22Z | 403 FAILED (HTTP 403) |
| E8 | solana-rpc | `https://solana.drpc.org getTokenLargestAccounts` | 2026-12-06T00:56:26Z | 400 FAILED (HTTP 400) |
| E9 | solana-rpc | `https://solana-rpc.publicnode.com getTokenLargestAccounts` | 2026-12-06T00:56:37Z | 403 FAILED (HTTP 403) |
| E10 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenLargestAccounts` | 2026-12-06T00:56:38Z | 403 FAILED (HTTP 403) |
| E11 | solana-rpc | `https://solana.drpc.org getTokenLargestAccounts` | 2026-12-06T00:56:40Z | 400 FAILED (HTTP 400) |
| E12 | coingecko | `https://api.coingecko.com/api/v3/coins/categories/list` | 2026-12-06T00:56:42Z | 200 ok |
| E13 | coingecko | `https://api.coingecko.com/api/v3/coins/markets` | 2026-12-06T00:56:44Z | 200 ok |

_Market data by CoinGecko (https://www.coingecko.com). Onchain pool data via CoinGecko onchain / GeckoTerminal. Solana state via public JSON-RPC._

_Automated risk screening from public data. Not financial advice. Every figure cites its source in the evidence list; verify before acting._
