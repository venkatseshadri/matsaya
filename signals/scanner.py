"""
Signals Module - Signal detection and generation
"""
import pandas as pd
import numpy as np
from typing import Optional


def detect_crossover(
    data: pd.DataFrame,
    fast_col: str,
    slow_col: str
) -> Optional[int]:
    """
    Detect crossover between two lines.
    
    Args:
        data: DataFrame with fast and slow columns
        fast_col: Name of fast moving line
        slow_col: Name of slow moving line
    
    Returns:
        Index of crossover or None
    """
    fast = data[fast_col].values
    slow = data[slow_col].values
    
    for i in range(1, len(fast)):
        # Bullish: fast crossed above slow
        if fast[i-1] <= slow[i-1] and fast[i] > slow[i]:
            return i
        # Bearish: fast crossed below slow
        elif fast[i-1] >= slow[i-1] and fast[i] < slow[i]:
            return i
    
    return None


def calculate_strength(
    adx: float,
    ema_trend: int,
    supertrend_direction: int,
    volume: float,
    avg_volume: float
) -> float:
    """
    Calculate signal strength (0-1).
    
    Args:
        adx: ADX value (0-100)
        ema_trend: 1 (bullish), -1 (bearish), 0 (neutral)
        supertrend_direction: 1 (bullish), -1 (bearish)
        volume: Current volume
        avg_volume: Average volume
    
    Returns:
        Strength score 0-1
    """
    score = 0.0
    
    # ADX contribution (0-0.4)
    if adx >= 25:
        adx_score = min(adx / 100, 0.4)
    else:
        adx_score = adx / 100 * 0.2
    score += adx_score
    
    # EMA direction contribution (0-0.3)
    if ema_trend != 0:
        score += 0.3
    
    # SuperTrend contribution (0-0.2)
    if supertrend_direction != 0:
        score += 0.2
    
    # Volume contribution (0-0.1)
    if volume > avg_volume:
        score += 0.1
    
    return min(score, 1.0)


def filter_signals_by_time(
    signals: list[dict],
    start_time: str = "09:30",
    end_time: str = "10:30"
) -> list[dict]:
    """Filter signals by time window."""
    from datetime import time
    
    start = time.fromisoformat(start_time)
    end = time.fromisoformat(end_time)
    
    filtered = []
    for sig in signals:
        if "time" in sig:
            sig_time = sig["time"].time()
            if start <= sig_time <= end:
                filtered.append(sig)
    
    return filtered


def filter_signals_by_day(signals: list[dict], days: list[int]) -> list[dict]:
    """Filter signals by day of week (0=Monday)."""
    filtered = []
    for sig in signals:
        if "time" in sig:
            if sig["time"].weekday() in days:
                filtered.append(sig)
    return filtered


class SignalScanner:
    """Scan for trading signals."""
    
    def __init__(self, min_adx: float = 25, min_strength: float = 0.5):
        self.min_adx = min_adx
        self.min_strength = min_strength
    
    def scan(self, data: pd.DataFrame) -> list[dict]:
        """
        Scan for trading signals.
        
        Args:
            data: DataFrame with indicators computed
        
        Returns:
            List of signal dictionaries
        """
        signals = []
        
        if "adx" not in data.columns or "direction" not in data.columns:
            return signals
        
        # Get latest values
        last = len(data) - 1
        
        # Check ADX for trend strength
        adx = data["adx"].iloc[last]
        
        if adx >= self.min_adx:
            direction = data["direction"].iloc[last]
            
            if direction == 1:
                signals.append({
                    "type": "buy",
                    "direction": "long",
                    "adx": adx,
                    "strength": min(adx / 100, 1.0)
                })
            elif direction == -1:
                signals.append({
                    "type": "sell",
                    "direction": "short",
                    "adx": adx,
                    "strength": min(adx / 100, 1.0)
                })
        
        return signals
    
    def scan_ema_crossover(self, data: pd.DataFrame) -> Optional[dict]:
        """Scan for EMA crossover signals."""
        if "ema_20" not in data.columns or "ema_50" not in data.columns:
            return None
        
        last = len(data) - 1
        
        # Bullish crossover
        if data["ema_20"].iloc[last] > data["ema_50"].iloc[last]:
            if data["ema_20"].iloc[last-1] <= data["ema_50"].iloc[last-1]:
                return {
                    "type": "buy",
                    "direction": "long",
                    "reason": "ema_bullish_cross"
                }
        
        # Bearish crossover
        if data["ema_20"].iloc[last] < data["ema_50"].iloc[last]:
            if data["ema_20"].iloc[last-1] >= data["ema_50"].iloc[last-1]:
                return {
                    "type": "sell",
                    "direction": "short",
                    "reason": "ema_bearish_cross"
                }
        
        return None


def generate_signals(data: pd.DataFrame) -> list[dict]:
    """
    Generate all trading signals from indicator data.
    
    Args:
        data: DataFrame with OHLCV and indicators
    
    Returns:
        List of signal dictionaries
    """
    signals = []
    
    if len(data) < 50:
        return signals
    
    last = len(data) - 1
    
    # Get indicator values
    adx = data["adx"].iloc[last] if "adx" in data.columns else 0
    direction = data["direction"].iloc[last] if "direction" in data.columns else 0
    ema_20 = data["ema_20"].iloc[last] if "ema_20" in data.columns else 0
    ema_50 = data["ema_50"].iloc[last] if "ema_50" in data.columns else 0
    close = data["close"].iloc[last]
    
    # SuperTrend signal
    if "supertrend" in data.columns and adx >= 25:
        if direction == 1:
            signals.append({
                "type": "buy",
                "reason": "supertrend_bullish",
                "adx": adx,
                "entry_price": close
            })
        elif direction == -1:
            signals.append({
                "type": "sell",
                "reason": "supertrend_bearish",
                "adx": adx,
                "entry_price": close
            })
    
    # EMA crossover signal
    if "ema_20" in data.columns and "ema_50" in data.columns:
        if ema_20 > ema_50:
            signals.append({
                "type": "buy",
                "reason": "ema_bullish",
                "adx": adx,
                "entry_price": close
            })
        elif ema_20 < ema_50:
            signals.append({
                "type": "sell",
                "reason": "ema_bearish",
                "adx": adx,
                "entry_price": close
            })
    
    # Filter by ADX threshold
    signals = [s for s in signals if s.get("adx", 0) >= 25]
    
    return signals