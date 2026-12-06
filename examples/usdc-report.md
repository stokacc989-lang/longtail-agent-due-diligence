# Due-Diligence Memo — USDC (USDC)

**Risk score: 20.5 / 100 — LOW RISK** (signal coverage 100.0%). Structure looks sound; residual risk is mostly market risk.

Generated 2026-12-06T03:28:40Z · Data mode: CoinGecko Analyst API (hackathon key) · Mint: `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` · CoinGecko ID: `usd-coin`

## Snapshot

- Price: $0.999565 (0.02583% 24h)
- Market cap: $68.79B (rank #4)
- FDV: $68.80B · 24h volume: $25.25B
- Categories: Stablecoins, USD Stablecoin, Solana Ecosystem, Avalanche Ecosystem, Polygon Ecosystem, Near Protocol Ecosystem, …and 37 more
- Token program: `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA`
- Deepest pool: MONERO / USDC — reserve $8.10B, created 2026-12-01T16:07:24Z

## Risk signals

| Signal | Verdict | Points | Key figures |
|---|---|---|---|
| Mint authority | ACTIVE | 8/15 | mint authority: BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG [E5] |
| Freeze authority | ACTIVE | 5/10 | freeze authority: 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar [E5] |
| Holder concentration | MODERATE | 5/15 | top1 holder share pct: 23.13% [E6, E5]; top10 holder share pct: 38.91% [E6, E5]; supply ui: 8,203,277,407.351376 [E6, E5] |
| Liquidity depth | DEEP | 0/15 | total pool reserve usd: $50.96B [E4]; pool count: 20 [E4] |
| Liquidity vs market cap | HEALTHY | 0/10 | reserve to mcap pct: 74.09% [E4, E2]; market cap usd: $68.79B [E4, E2] |
| 24h volume health | HOT | 3/10 | volume 24h usd: $25.25B [E2, E2]; volume to mcap pct: 36.71% [E2, E2] |
| 30d volatility | CALM | 0/10 | daily volatility pct: 0.01% [E3]; history points: 721 [E3]; history period hours: 24.0 [E3] |
| Drawdown from ATH | NEAR ATH | 0/5 | ath usd: $1.04 [E2]; ath date: 2018-11-14T16:00:00.000Z [E2]; drawdown from ath pct: 4.16% [E2] |
| FDV overhang | FULLY DILUTED | 0/5 | fdv usd: $68.80B [E2]; fdv to mcap: 1.00x [E2] |
| Market age | SEASONED | 0/5 | oldest pool created at: 2026-05-01T00:00:06Z [E4]; market age days: 219 [E4] |

- **Mint authority — ACTIVE.** Mint authority is live. Expected for a centrally issued stablecoin, but supply can still be expanded by the issuer.
- **Freeze authority — ACTIVE.** Freeze authority is live. Standard for regulated stablecoins (sanctions compliance), but holders can be frozen.
- **Holder concentration — MODERATE.** Top 10 accounts hold 38.9% of supply (largest single account 23.1%). Note: DEX pool vaults appear in this list and inflate the figure for pool-heavy tokens; read it together with the liquidity signals.
- **Liquidity depth — DEEP.** Aggregate DEX pool reserve is $50,963,899,606 across 20 pool(s). Reserve is what actually pays sellers; below ~$250k even modest exits move price hard.
- **Liquidity vs market cap — HEALTHY.** Pool reserve equals 74.09% of market cap. A low ratio means the quoted market cap is mostly notional — it cannot be realized by sellers.
- **24h volume health — HOT.** 24h volume is 30-100% of market cap — speculative churn; entries chase momentum.
- **30d volatility — CALM.** Daily-equivalent log-return volatility over the fetched window (daily closes) is 0.0%. Long-tail tokens above ~10%/day routinely halve or double within a week.
- **Drawdown from ATH — NEAR ATH.** Price is 4.2% below its all-time high ($1.043 on 2018-11-14T16:00:00.000Z).
- **FDV overhang — FULLY DILUTED.** Fully-diluted valuation is 1.00x market cap. The gap is future supply (unlocks/emissions) that current holders will be diluted by.
- **Market age — SEASONED.** Oldest known DEX pool is 219 days old. Most long-tail rugs and abandonments happen inside the first month.

## Category comparables

Category **Stablecoins** [E8, E7]: median market cap $272.87M; this token sits at the 96.0th percentile of the fetched peer set.

| Peer | Market cap | 24h |
|---|---|---|
| USDT | $172.53B | 0.04351% |
| USDC | $68.79B | 0.02967% |
| USDS | $6.73B | -0.00169% |
| USDE | $4.81B | 0.06025% |
| DAI | $4.23B | 0.01929% |

## Evidence

| ID | Source | Endpoint | Fetched (UTC) | Status |
|---|---|---|---|---|
| E1 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/solana/contract/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` | 2026-12-06T03:27:56Z | 200 ok |
| E2 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/usd-coin` | 2026-12-06T03:28:00Z | 200 ok |
| E3 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/usd-coin/market_chart` | 2026-12-06T03:28:08Z | 200 ok |
| E4 | coingecko | `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/pools` | 2026-12-06T03:28:13Z | 200 ok |
| E5 | solana-rpc | `https://solana-rpc.publicnode.com getAccountInfo` | 2026-12-06T03:28:17Z | 200 ok |
| E6 | coingecko | `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/top_holders` | 2026-12-06T03:28:20Z | 200 ok |
| E7 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/categories/list` | 2026-12-06T03:28:31Z | 200 ok |
| E8 | coingecko | `https://pro-api.coingecko.com/api/v3/coins/markets` | 2026-12-06T03:28:40Z | 200 ok |

_Market data by CoinGecko (https://www.coingecko.com). Onchain pool data via CoinGecko onchain / GeckoTerminal. Solana state via public JSON-RPC._

_Automated risk screening from public data. Not financial advice. Every figure cites its source in the evidence list; verify before acting._
