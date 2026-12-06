# Demo video script — LongTail Agent Due-Diligence (≤3 minutes)

Format: screen recording, terminal + one browser tab (Solana Explorer).
Voiceover or captions. Target runtime 2:30–2:50.

## 0:00–0:20 — The problem
**On screen:** GeckoTerminal Solana trending pools, a newborn token's page.
**Say:** "Solana launches thousands of long-tail tokens a day. Checking one
properly means price history, liquidity, holder concentration, mint and
freeze authorities, comparables — six tabs, twenty minutes, and numbers you
can't verify later. This agent does it in one command, and every figure
links to the data behind it."

## 0:20–0:55 — One command, full memo
**On screen:** terminal.
```
python -m longtail analyze POPCAT
```
**Say:** "One command. It resolves the token, pulls CoinGecko market and
category data, onchain pool data, and live Solana mint and holder state,
then scores ten structural risk signals."
**On screen:** terminal summary appears; point at the risk score line and
the signal table.

## 0:55–1:35 — Grounded, not generated
**On screen:** open the Markdown memo (`--format md`), scroll the signals
table, then the Evidence table at the bottom.
**Say:** "This is the part that matters: every number cites its evidence —
E7 is the exact CoinGecko call, with a timestamp. If a data source fails,
the signal is marked unavailable and the score discloses its coverage.
The agent never invents a number to fill a gap."
**On screen:** highlight one figure with its `[E#]` citation, then the
matching evidence row.

## 1:35–2:05 — The contrast: safe vs newborn
**On screen:** run the newborn token (FEPE or the current trending
newborn); show its score next to USDC's.
**Say:** "Same agent, a token whose pool is a day old: thin liquidity,
concentrated holders, newborn age — the score says so, signal by signal.
And here's the control case, USDC, where the agent knows mint and freeze
authorities are expected for a regulated stablecoin and scores them with
that context."

## 2:05–2:35 — It acts on its own, and proves it onchain
**On screen:** `watch --once` pass; then the attestation command and the
Solana Explorer transaction page showing the memo.
**Say:** "It doesn't stop at one memo. Watch mode re-scores your watchlist
on a schedule and alerts when a risk band changes. And every report can
be anchored on Solana: the memo transaction carries the report's SHA-256,
so anyone can prove the memo is unaltered and timestamped."

## 2:35–2:50 — Close
**On screen:** README quick-start.
**Say:** "One dependency, runs from the README in two minutes, keyless demo
mode included. CoinGecko data at the core, Solana state underneath,
evidence behind every number. That's LongTail Agent Due-Diligence."

## Recording checklist
- [ ] Terminal font ≥16pt, dark theme, window maximized
- [ ] Pre-run each command once so caches/DNS are warm (keep output honest — re-run live on camera)
- [ ] Have `examples/` reports open in a tab as backup
- [ ] Explorer tab on the attestation tx (devnet)
- [ ] Upload unlisted/public to YouTube or Loom; paste link into the submission
