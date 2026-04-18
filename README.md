# Matsaya 🐟

**Simple. Consistent. Automated.**

A small-fish trading system — catch many small wins, build slow, never lose big.

## Philosophy

> "Not chasing big fish, but catching more small fish."

- ₹500-₹1000 per trade target
- Fixed SL + TSL (trailing stop loss)
- Small position sizing
- Systematic, automated, consistent

## Rules

| Rule | Value |
|------|-------|
| Max positions/day | 3-5 |
| Max daily loss | ₹2,500 |
| Position size | Small (1 lot max) |
| SL | Fixed per trade |
| TSL | Move to breakeven at +₹300 |
| Hold time | Intraday only |

## Architecture

```
matsaya/
├── config.json      # Settings
├── main.py          # Orchestrator
├── data/            # yfinance feed
├── indicators/      # EMA (simple)
├── signals/        # Crossover scanner
├── trades/         # Entry, TSL, Exit
├── broker/         # Shoonya API
└── logs/           # Trade logs
```

## Status

🚀 Starting fresh — building modular system step by step.

---
Built by V | Automated with AI