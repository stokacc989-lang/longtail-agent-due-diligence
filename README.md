# LongTail Agent Due-Diligence

An autonomous agent that writes **grounded risk memos for Solana long-tail tokens**.
Give it a mint address, a CoinGecko id, or a symbol. It gathers market data,
liquidity, holder concentration, mint/freeze authorities, volatility and
same-category comparables — then scores the token 0–100 for structural risk.
**Every figure in the memo cites the exact API call behind it**, and the
finished report can be anchored on Solana with a Memo transaction so anyone
can verify the memo existed in exactly this form.

Built for the Superteam *Long Tail: AI Agents with Coingecko Data* track
(Idea #1: token due-diligence agent), during the hackathon window
(December 2026). Everything in this repository was built from 1 Dec 2026
onwards.

![Terminal demo](docs/demo-terminal.png)

![Due-diligence memo](docs/demo-memo.png)

![Evidence trail — every figure cites its fetch](docs/demo-evidence.png)

## Quick start

```bash
git clone https://github.com/stokacc989-lang/longtail-agent-due-diligence.git
cd longtail-agent-due-diligence
pip install -r requirements.txt          # only `requests`
cp .env.example .env                     # optional: add your CoinGecko key
python -m longtail analyze EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
python -m longtail analyze POPCAT --format md --out popcat.md
python -m longtail analyze <mint> --format json --out report.json
```

No API key? It still runs. Without a key the agent uses CoinGecko's public
endpoints plus GeckoTerminal (CoinGecko's onchain data product) and labels
every output **DEMO MODE**. Drop a key into `.env` and the same code path
switches to the Analyst plan — no other change.

### Watch mode (the agent keeps memos current on its own)

```bash
echo "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v" > watchlist.txt
python -m longtail watch --watchlist watchlist.txt --once     # single pass
python -m longtail watch --watchlist watchlist.txt            # loop hourly
```

The watcher re-scores each token, persists state, and alerts when a risk
band changes or the score moves ≥10 points.

### Onchain attestation

```bash
python -m longtail analyze <mint> --attest --keypair ~/.config/solana/id.json --cluster devnet
```

This posts the report's SHA-256 (plus token, score, band, timestamp) to the
Solana Memo program. Recompute the hash from the report JSON and compare —
the memo proves the report is unaltered and timestamped onchain. The signer
is a dependency-free pure-Python Ed25519 + legacy-transaction serializer
(`longtail/attest.py`), verified against the RFC 8032 test vectors.

## How Coingecko API is used

CoinGecko data is the market brain of the agent:

| Endpoint | What it drives |
|---|---|
| `GET /search` | Resolves symbols/names to coin ids |
| `GET /coins/solana/contract/{address}` | Resolves a mint to its CoinGecko id |
| `GET /coins/{id}` | Price, market cap, FDV, 24h volume, ATH + date, categories → FDV-overhang, volume-health and drawdown signals; categories also select comparables |
| `GET /coins/{id}/market_chart` | 30-day price history → volatility signal |
| `GET /coins/markets?category=...` | Same-category peers → median market cap + percentile context |
| `GET /onchain/networks/solana/tokens/{address}/pools` | DEX pool reserves, pool ages, volumes → liquidity-depth, liquidity-ratio and age signals (Analyst/Demo key modes) |
| `GET /onchain/networks/solana/tokens/{address}/top_holders` | Top-holder amounts/percentages → holder-concentration signal (Analyst/Demo key modes; Solana RPC `getTokenLargestAccounts` is the keyless fallback) |

In keyless demo mode the onchain pool calls are served by GeckoTerminal,
CoinGecko's onchain data product, through the same normalizer — the report
records which source produced each figure.

**Traceability is the product.** Every fetch becomes an evidence record
(source, endpoint, UTC timestamp, HTTP status). Every number in the memo
carries its evidence IDs (e.g. `Top-10 holder share: 42.31% [E7]`), and the
memo ends with the full evidence table. A signal whose inputs could not be
fetched is marked UNAVAILABLE and excluded from the score; the report
discloses the resulting coverage percentage instead of guessing.

## How Solana is used

- **Mint account parsing** (`getAccountInfo`, base64): mint authority and
  freeze authority (the two classic long-tail rug vectors), supply,
  decimals, Token vs Token-2022 program detection.
- **Holder concentration** (`getTokenLargestAccounts` + `getTokenSupply`):
  top-1 / top-10 share of supply.
- **Report attestation** (write path): Memo-program transaction anchoring
  the report hash onchain, signed by a local keypair — a real Solana
  transaction with a user-connected wallet, not a read-only viewer.
- **Autonomous monitoring**: watch mode keeps re-scoring tokens against
  live Solana state and alerts on structural changes (e.g. an authority
  that was revoked yesterday is live today — that shows up as a band change).

## The risk model

Ten signals, weights summing to 100. Higher score = riskier.
Bands: 0–25 Low · 26–50 Moderate · 51–75 High · 76–100 Critical.

| Signal | Weight | What it catches |
|---|---|---|
| Mint authority | 15 | Live mint authority = unlimited inflation |
| Freeze authority | 10 | Live freeze authority = your account can be frozen |
| Holder concentration | 15 | Top-10 share of supply |
| Liquidity depth | 15 | Aggregate DEX reserve in USD |
| Liquidity vs market cap | 10 | Notional market caps that sellers can't realize |
| 24h volume health | 10 | Dead markets and wash-churn signatures |
| 30d volatility | 10 | Daily log-return stdev |
| Drawdown from ATH | 5 | How much of the story already collapsed |
| FDV overhang | 5 | Future dilution vs today's market cap |
| Market age | 5 | Newborn pools rug/abandon most |

Stablecoins get context, not a free pass: mint/freeze authorities are
expected for regulated issuers, so those signals score half — and the memo
says so explicitly.

## Example output

Real reports generated by this code live in [`examples/`](examples/).
The committed examples were generated in **Analyst mode** (CoinGecko
Analyst API, 6 Dec 2026) — onchain pools and top holders come from
CoinGecko's `/onchain` endpoints, so holder concentration is populated
instead of UNAVAILABLE:

| Example | Risk score | Coverage | Holder concentration |
|---|---|---|---|
| `usdc-report.md` — control case (regulated stablecoin) | 20.5 LOW | 100% | MODERATE — top-10 38.91% |
| `popcat-report.md` — established memecoin | 20.0 LOW | 100% | CONCENTRATED — top-10 41.47% |
| `fepe-report.md` — newborn long-tail token (pool < 48h old at first analysis) | 50.0 MODERATE | 90% | CONCENTRATED — top-10 46.05% |

In keyless demo mode the same three tokens score 18.2 / 12.9 / 48.0 at
85% / 85% / 75% coverage — the Analyst holder data is exactly what
closes the coverage gap, and the memos disclose the mode either way.

## Tests

```bash
python -m unittest discover tests -v
```

25 tests: SPL mint parsing, signal bands, scoring/coverage math,
RFC 8032 Ed25519 vectors, Memo transaction serialization, pool and
top-holder payload normalization (including the live Analyst
`top_holders` response shape), report rendering and hash stability.

## Configuration

See [`.env.example`](.env.example). Keys are read from the environment only
and are never printed, logged, or committed.

## Attribution & disclaimer

Market data by [CoinGecko](https://www.coingecko.com); onchain pool data via
CoinGecko onchain / GeckoTerminal; Solana state via public JSON-RPC.
This tool is automated risk screening from public data — not financial
advice. Verify the cited evidence before acting on any memo.
