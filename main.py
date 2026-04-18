#!/usr/bin/env python3
"""
Matsaya 🐟
Simple, consistent, automated trading system.
"""

import sys
import json
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent


def load_config():
    """Load configuration."""
    with open(PROJECT_ROOT / "config.json") as f:
        return json.load(f)


def main():
    """Main entry point."""
    config = load_config()
    print(f"🐟 Matsaya v{config['version']} initialized")
    print(f"   Target: ₹{config['trading']['target_per_trade']}/trade")
    print(f"   Max daily loss: ₹{config['trading']['max_daily_loss']}")
    
    # TODO: Build modules
    # - data/fetcher.py: yfinance data
    # - indicators/calc.py: EMA
    # - signals/scanner.py: crossover
    # - trades/entry.py, tsl.py, exit.py
    # - broker/shoony.py: Shoonya API
    
    print("\n📦 Modules to build:")
    print("   • data/fetcher.py")
    print("   • indicators/calc.py")
    print("   • signals/scanner.py")
    print("   • trades/ (entry, tsl, exit)")
    print("   • broker/shoonya.py")


if __name__ == "__main__":
    main()