# Superteam submission draft — Long Tail: AI Agents with Coingecko Data

Listing: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data
Deadline: 16 Dec 2026, 06:59 WIB (15 Dec 23:59 UTC)

## Title
LongTail Agent Due-Diligence

## One-liner
An autonomous agent that writes grounded risk memos for Solana long-tail
tokens — every figure cites the exact CoinGecko/onchain call behind it,
and each memo can be anchored on Solana.

## Description (≤1500 chars)

Solana launches thousands of long-tail tokens a day; checking one properly
means six tabs and numbers nobody can verify later. LongTail Agent
Due-Diligence does it in one command. Given a mint, CoinGecko id, or
symbol, the agent pulls CoinGecko market data (price, market cap, FDV,
volume, ATH, categories), 30-day price history, same-category comparables
and onchain pool data, then reads live Solana state: mint/freeze
authorities from the mint account and holder concentration from
getTokenLargestAccounts. Ten weighted signals — authorities, holder
concentration, liquidity depth and ratio, volume health, volatility, ATH
drawdown, FDV overhang, market age — produce a 0–100 risk score with a
band verdict. Traceability is the product: every fetch becomes an evidence
record (endpoint + UTC timestamp), every figure cites its evidence IDs,
missing data is marked UNAVAILABLE with score coverage disclosed instead
of guessed, and stablecoins are scored with issuer context. The agent
keeps memos current on its own in watch mode, alerting on risk-band
changes, and can anchor each report's SHA-256 on Solana via a Memo
transaction so anyone can prove the memo is unaltered. One dependency
(requests), runs from the README in two minutes, keyless demo mode
included; the Analyst key drops in via .env with zero code changes.

## Category
AI Agents (research / due-diligence agent)

## Links
- Repo: https://github.com/stokacc989-lang/longtail-agent-due-diligence
- Live demo: repo (CLI agent, no UI) + `examples/` real reports
- Demo video: <add YouTube/Loom link after recording>

## Pre-submit checklist
- [ ] Analyst key wired via .env; re-run examples in analyst mode
- [ ] 2–4 screenshots/GIFs in README (terminal run, memo, evidence table, explorer tx)
- [ ] Demo video ≤3 min recorded + link public
- [ ] README setup verified from a clean clone
- [ ] No keys anywhere in repo history (`git log -p | grep -i key` sanity)
- [ ] Submit before 16 Dec 06:59 WIB
