# Due-Diligence Memo — Popcat (POPCAT)

**Risk score: 12.9 / 100 — LOW RISK** (signal coverage 85.0%). Structure looks sound; residual risk is mostly market risk.

Generated 2026-12-06T00:58:02Z · Data mode: DEMO MODE — CoinGecko public endpoints + GeckoTerminal onchain data (no API key) · Mint: `7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr` · CoinGecko ID: `popcat`

## Snapshot

- Price: $0.021523 (-1.74717% 24h)
- Market cap: $21.08M (rank #650)
- FDV: $21.08M · 24h volume: $7.00M
- Categories: Solana Ecosystem, Meme, Solana Meme, Cat-Themed, Murad Picks, Binance Alpha Spotlight
- Token program: `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA`
- Deepest pool: POPCAT / SOL — reserve $1.82M, created 2023-12-12T22:00:11Z

## Risk signals

| Signal | Verdict | Points | Key figures |
|---|---|---|---|
| Mint authority | REVOKED | 0/15 | mint authority: revoked (None) [E5] |
| Freeze authority | REVOKED | 0/10 | freeze authority: revoked (None) [E5] |
| Holder concentration | UNAVAILABLE | — |  |
| Liquidity depth | ADEQUATE | 3/15 | total pool reserve usd: $2.32M [E4]; pool count: 20 [E4] |
| Liquidity vs market cap | HEALTHY | 0/10 | reserve to mcap pct: 10.98% [E4, E2]; market cap usd: $21.08M [E4, E2] |
| 24h volume health | HOT | 3/10 | volume 24h usd: $7.00M [E2, E2]; volume to mcap pct: 33.22% [E2, E2] |
| 30d volatility | CALM | 0/10 | daily volatility pct: 1.24% [E3]; history points: 721 [E3]; history period hours: 24.0 [E3] |
| Drawdown from ATH | CATASTROPHIC | 5/5 | ath usd: $2.05 [E2]; ath date: 2024-11-17T07:50:59.000Z [E2]; drawdown from ath pct: 98.95% [E2] |
| FDV overhang | FULLY DILUTED | 0/5 | fdv usd: $21.08M [E2]; fdv to mcap: 1.00x [E2] |
| Market age | SEASONED | 0/5 | oldest pool created at: 2023-12-12T22:00:11Z [E4]; market age days: 1,089 [E4] |

- **Mint authority — REVOKED.** Supply is fixed; nobody can mint new tokens.
- **Freeze authority — REVOKED.** No account can be frozen by an authority.
- **Holder concentration — UNAVAILABLE.** Largest-accounts or supply data unavailable.
- **Liquidity depth — ADEQUATE.** Aggregate DEX pool reserve is $2,315,197 across 20 pool(s). Reserve is what actually pays sellers; below ~$250k even modest exits move price hard.
- **Liquidity vs market cap — HEALTHY.** Pool reserve equals 10.98% of market cap. A low ratio means the quoted market cap is mostly notional — it cannot be realized by sellers.
- **24h volume health — HOT.** 24h volume is 30-100% of market cap — speculative churn; entries chase momentum.
- **30d volatility — CALM.** Daily-equivalent log-return volatility over the fetched window (daily closes) is 1.2%. Long-tail tokens above ~10%/day routinely halve or double within a week.
- **Drawdown from ATH — CATASTROPHIC.** Price is 99.0% below its all-time high ($2.05 on 2024-11-17T07:50:59.000Z).
- **FDV overhang — FULLY DILUTED.** Fully-diluted valuation is 1.00x market cap. The gap is future supply (unlocks/emissions) that current holders will be diluted by.
- **Market age — SEASONED.** Oldest known DEX pool is 1089 days old. Most long-tail rugs and abandonments happen inside the first month.

## Category comparables

Category **Solana Meme** [E14, E12]: median market cap $9.91M; this token sits at the 68.0th percentile of the fetched peer set.

| Peer | Market cap | 24h |
|---|---|---|
| TRUMP | $219.65M | 10.03156% |
| PENGU | $212.76M | 3.413% |
| BONK | $154.46M | 4.02009% |
| WIF | $120.64M | 8.1755% |
| USELESS | $73.10M | 11.62244% |

## Evidence

| ID | Source | Endpoint | Fetched (UTC) | Status |
|---|---|---|---|---|
| E1 | coingecko | `https://api.coingecko.com/api/v3/search` | 2026-12-06T00:57:31Z | 200 ok |
| E2 | coingecko | `https://api.coingecko.com/api/v3/coins/popcat` | 2026-12-06T00:57:33Z | 200 ok |
| E3 | coingecko | `https://api.coingecko.com/api/v3/coins/popcat/market_chart` | 2026-12-06T00:57:35Z | 200 ok |
| E4 | geckoterminal | `https://api.geckoterminal.com/api/v2/networks/solana/tokens/7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr/pools` | 2026-12-06T00:57:37Z | 200 ok |
| E5 | solana-rpc | `https://solana-rpc.publicnode.com getAccountInfo` | 2026-12-06T00:57:38Z | 200 ok |
| E6 | solana-rpc | `https://solana-rpc.publicnode.com getTokenLargestAccounts` | 2026-12-06T00:57:44Z | 403 FAILED (HTTP 403) |
| E7 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenLargestAccounts` | 2026-12-06T00:57:46Z | 403 FAILED (HTTP 403) |
| E8 | solana-rpc | `https://solana.drpc.org getTokenLargestAccounts` | 2026-12-06T00:57:47Z | 400 FAILED (HTTP 400) |
| E9 | solana-rpc | `https://solana-rpc.publicnode.com getTokenLargestAccounts` | 2026-12-06T00:57:50Z | 403 FAILED (HTTP 403) |
| E10 | solana-rpc | `https://api.mainnet-beta.solana.com getTokenLargestAccounts` | 2026-12-06T00:57:51Z | 403 FAILED (HTTP 403) |
| E11 | solana-rpc | `https://solana.drpc.org getTokenLargestAccounts` | 2026-12-06T00:57:53Z | 400 FAILED (HTTP 400) |
| E12 | coingecko | `https://api.coingecko.com/api/v3/coins/categories/list` | 2026-12-06T00:57:55Z | 200 ok |
| E13 | coingecko | `https://api.coingecko.com/api/v3/coins/markets` | 2026-12-06T00:57:57Z | 200 ok |
| E14 | coingecko | `https://api.coingecko.com/api/v3/coins/markets` | 2026-12-06T00:58:02Z | 200 ok |

_Market data by CoinGecko (https://www.coingecko.com). Onchain pool data via CoinGecko onchain / GeckoTerminal. Solana state via public JSON-RPC._

_Automated risk screening from public data. Not financial advice. Every figure cites its source in the evidence list; verify before acting._
