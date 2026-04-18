# Matsaya 🦞

**Autonomous Options Trading System for Indian Markets**

> Mission: Build/optimize a trading system which would be run autonomously with minimal input from V, and ensure maximum profitability with as less risk as possible. The primary goal is to preserve capital.

## Overview

Matsaya is an AI-powered automated trading system designed for Indian stock markets (NSE/BSE). It executes credit spread strategies on Nifty, Sensex, and MCX commodities using technical indicators (ADX, EMA, SuperTrend).

## 🎯 Purpose

- **Capital Preservation**: Never risk what you can't afford to lose
- **Autonomy**: System runs with minimal human intervention
- **Profitability**: Generate 3-5% monthly returns
- **Risk Management**: Minimize drawdowns, protect equity

## Strategy Codes

| Code | Market | Type | Description |
|------|--------|------|-------------|
| **N1** | Nifty Stocks | Trend | Stock credit spreads (ADX > 25) |
| **N2** | Nifty Weekly | Theta | Expiry day short straddle |
| **S1** | Sensex Stocks | Trend | Stock credit spreads |
| **S2** | Sensex Weekly | Theta | Expiry day short straddle |
| **M1** | MCX | Trend | Commodity futures trend follow |

## Technical Indicators

- **ADX**: Trend strength (Entry: >25, Exit: <20)
- **EMA**: Exponential moving average
- **SuperTrend**: Trend direction & stops

## Trading Rules (Locked)

| Rule | Value | Action |
|------------------|--------------------------------|-------|
| Max Daily Loss | ₹5,000 (1%) | STOP all trading |
| Warning | at -₹4,000 | Alert user |
| Profit Lock | If up ₹5,000 | Only risk ₹2,500 |
| Per Trade SL | ₹2,500 max | Auto-close |
| Cooling Off | 30 min after loss | No new trades |
| Spread Width | ATM ± 2 strikes | Reduced from 4 |

## Structure

```
matsaya/
├── main.py           # Entry point
├── config.json      # Configuration
├── broker/          # Broker API (Shoonya/Flattrade)
├── data/            # Market data fetching
├── indicators/     # Technical indicators (ADX, EMA, SuperTrend)
├── signals/         # Signal generation
├── trades/          # Trade execution
└── logs/            # Execution logs
```

## Usage

```bash
# Run a strategy
python3 main.py --strategy N1

# With specific caller
python3 main.py --strategy N1 --caller=bot
```

## Capital Setup

- **Initial Capital**: ₹1 lakh (₹100,000)
- **Pledged Stocks**: ₹2-3 lakhs (collateral)
- **Target Returns**: 3-5% monthly
- **Leverage**: None

## Configuration

Edit `config.json` to customize:
- Broker credentials
- Strategy parameters
- Risk limits
- Indicator weights

## Requirements

- Python 3.8+
- NorenRestApiPy
- pandas, numpy
- selenium (for OAuth)

## License

MIT

## Author

Venkat (V) - R&D Director, Manhattan Associates India

---

*Built with 🦞 Kubera (AI Assistant)*