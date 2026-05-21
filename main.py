#!/usr/bin/env python3
"""
Matsaya 🐟
Simple, consistent, automated trading system.
Fresh build from scratch - TDD approach.
"""
import sys
import json
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def load_config():
    """Load configuration."""
    with open(PROJECT_ROOT / "config.json") as f:
        return json.load(f)


def run_indicators_demo():
    """Demo: Run indicators on sample data."""
    from data.fetcher import YFinanceFetcher
    from indicators.calc import ema, adx, supertrend
    import pandas as pd
    
    print("\n📊 Fetching Nifty data...")
    fetcher = YFinanceFetcher()
    data = fetcher.fetch_historical("^NSEI", days=60)
    
    print(f"   Loaded {len(data)} days of data")
    
    # Calculate indicators
    print("\n🔢 Calculating indicators...")
    data["ema_20"] = ema(data, period=20)
    data["ema_50"] = ema(data, period=50)
    
    adx_result = adx(data, period=14)
    data["adx"] = adx_result["adx"]
    data["plus_di"] = adx_result["plus_di"]
    data["minus_di"] = adx_result["minus_di"]
    
    st_result = supertrend(data, period=10, multiplier=3)
    data["supertrend"] = st_result["supertrend"]
    data["direction"] = st_result["direction"]
    
    # Latest values
    last = data.iloc[-1]
    print(f"\n📈 Latest Indicators:")
    print(f"   Close: ₹{last['close']:.2f}")
    print(f"   EMA 20: ₹{last['ema_20']:.2f}")
    print(f"   EMA 50: ₹{last['ema_50']:.2f}")
    print(f"   ADX: {last['adx']:.2f}")
    print(f"   +DI: {last['plus_di']:.2f}")
    print(f"   -DI: {last['minus_di']:.2f}")
    print(f"   SuperTrend: ₹{last['supertrend']:.2f}")
    print(f"   Direction: {'🟢 BULLISH' if last['direction'] == 1 else '🔴 BEARISH'}")
    
    # Signal
    from signals.scanner import SignalScanner
    scanner = SignalScanner(min_adx=25)
    signals = scanner.scan(data)
    
    if signals:
        print(f"\n🎯 SIGNAL: {signals[0]['type'].upper()} - {signals[0]['direction']}")
    else:
        print(f"\n🎯 No signal (ADX < 25 or ranging market)")
    
    return data


def run_trade_demo():
    """Demo: Run trade management."""
    from trades.manager import TradeManager
    from trades.entry import calculate_position_size
    from trades.exit import TradeExit
    from datetime import datetime
    
    print("\n💼 Trade Manager Demo...")
    
    # Create manager
    manager = TradeManager(
        max_daily_loss=5000,
        max_positions=3,
        cooling_off_minutes=30
    )
    
    # Add a position
    pos_id = manager.add_position({
        "symbol": "RELIANCE",
        "entry_price": 2950,
        "quantity": 100,
        "direction": "long",
        "stop_loss": 2920,
        "target": 3000
    })
    
    print(f"   Opened position {pos_id}: RELIANCE @ ₹2950")
    
    # Update P&L
    manager.update_position_pnl(pos_id, 2970)
    print(f"   Current P&L: ₹{manager.get_position(pos_id)['pnl']}")
    
    # Test exit
    exit_handler = TradeExit()
    pos = manager.get_position(pos_id)
    
    should_exit, reason = exit_handler.should_exit(
        entry_price=pos["entry_price"],
        current_price=2910,
        position_type=pos["direction"],
        stop_loss=pos["stop_loss"],
        target=pos["target"]
    )
    
    if should_exit:
        print(f"   Exit triggered: {reason}")
        pnl = manager.close_position(pos_id, 2910)
        print(f"   Closed @ ₹2910, P&L: ₹{pnl}")
    
    # Daily summary
    print(f"\n📋 Daily Summary:")
    summary = manager.get_summary()
    for k, v in summary.items():
        print(f"   {k}: {v}")
    
    return manager


def run_signal_demo():
    """Demo: Generate signals from data."""
    from data.fetcher import YFinanceFetcher
    from indicators.calc import ema, adx, supertrend
    from signals.scanner import generate_signals
    
    print("\n📡 Signal Generation Demo...")
    
    # Fetch data
    fetcher = YFinanceFetcher()
    data = fetcher.fetch_historical("^NSEI", days=60)
    
    # Add indicators
    data["ema_20"] = ema(data, period=20)
    data["ema_50"] = ema(data, period=50)
    
    adx_val = adx(data, period=14)
    data["adx"] = adx_val["adx"]
    
    st_val = supertrend(data, period=10, multiplier=3)
    data["supertrend"] = st_val["supertrend"]
    data["direction"] = st_val["direction"]
    
    # Generate signals
    signals = generate_signals(data)
    
    print(f"   Found {len(signals)} signals:")
    for sig in signals:
        print(f"   - {sig['type']}: {sig['reason']} (ADX: {sig.get('adx', 'N/A'):.1f})")
    
    return signals


def main():
    """Main entry point."""
    config = load_config()
    print(f"🐟 Matsaya v{config['version']} initialized")
    print(f"   Target: ₹{config['trading']['target_per_trade']}/trade")
    print(f"   Max daily loss: ₹{config['trading']['max_daily_loss']}")
    
    # Run demos based on arguments
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "indicators":
            run_indicators_demo()
        elif command == "trades":
            run_trade_demo()
        elif command == "signals":
            run_signal_demo()
        elif command == "all":
            run_indicators_demo()
            run_trade_demo()
            run_signal_demo()
        else:
            print(f"Unknown command: {command}")
            print("Available: indicators, trades, signals, all")
    else:
        # Default: run all demos
        print("\n" + "="*50)
        print("Running all demos...")
        print("="*50)
        
        data = run_indicators_demo()
        manager = run_trade_demo()
        signals = run_signal_demo()
        
        print("\n" + "="*50)
        print("✅ Matsaya demo complete!")
        print("="*50)


if __name__ == "__main__":
    main()