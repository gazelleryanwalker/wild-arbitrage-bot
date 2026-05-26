# 🐺 Wild Arbitrage Bot

> **Autonomous prediction market arbitrage engine** — Built by AI, Agentically.

## What It Does

Wild Arbitrage Bot hunts inefficiencies between prediction market exchanges
(Kalshi ↔ Polymarket) using a composite intelligence stack:

- **Oracle** — Alternative data ingestion (sentiment, sports feeds, macro signals)
- **Engine** — Real-time conviction scoring + opportunity queue
- **Executioner** — Depth-aware order placement with TWAP fills, traps, and HITL gating
- **HITL** — Telegram-based human-in-the-loop for 99th-percentile edge ops

## Edge Vectors

1. **Information Asymmetry** — ingest Twitter/X, Reddit, live sports feeds, macro data
2. **Structural Efficiency** — hunt true cost of liquidity via order-book depth analysis
3. **Game Theory** — bait noise orders, trap competitor algos, harvest slippage
4. **Composite Intelligence** — auto-execute high-confidence; human-approve low-volume, high-conviction

## Quick Start

```bash
git clone https://github.com/gazelleryanwalker/wild-arbitrage-bot.git
cd wild-arbitrage-bot
cp .env.example .env
# fill in credentials
make install
make run
```

## Architecture

```
src/
├── oracle/                 # Signal ingestion
├── engine/                 # Conviction scoring + opportunity queue
├── executioner/            # Order placement, TWAP, traps
├── hitl/                   # Telegram gating
├── brain/ingestor/         # Data pipeline
├── bot/                    # Review bot (paper/live trade log)
├── market_discovery.py     # Kalshi ↔ Polymarket market matching
├── arb_detector.py         # Opportunity detection
├── detector_loop.py        # Event loop
├── execution_engine.py     # Trade execution
├── position_manager.py     # Portfolio tracking
├── kalshi_client.py        # Kalshi REST + WS
├── polymarket_client.py    # Polymarket CLOB
├── telegram_notifier.py    # Telegram alerts
├── reporting.py            # Daily P&L
├── main.py                 # Entry point
```

## Agent Zero Plugin & BMAD Skill

This repo also ships:

- `plugins/wild_arb/` — Agent Zero plugin exposing a `wild_arb_trade` tool
- `skills/wild-arbitrage-brain/` — BMAD skill for brainstorming new edge strategies

## License

MIT
