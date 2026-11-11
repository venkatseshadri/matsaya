"""
Indicators Module - Technical indicators for trading
"""
import pandas as pd
import numpy as np


def ema(data: pd.DataFrame, period: int = 20, column: str = "close") -> pd.Series:
    """
    Calculate Exponential Moving Average.
    
    Args:
        data: OHLCV DataFrame
        period: EMA period (default 20)
        column: Column to calculate EMA on
    
    Returns:
        Series with EMA values
    """
    if column not in data.columns:
        raise ValueError(f"Column '{column}' not found in data")
    
    return data[column].ewm(span=period, adjust=False).mean()


def adx(data: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """
    Calculate ADX (Average Directional Index) with +DI and -DI.
    
    Args:
        data: OHLCV DataFrame with high, low, close columns
        period: Lookback period (default 14)
    
    Returns:
        DataFrame with adx, plus_di, minus_di columns
    """
    high = data["high"]
    low = data["low"]
    close = data["close"]
    
    # Calculate +DM and -DM
    plus_dm = high.diff()
    minus_dm = -low.diff()
    
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    
    # True Range
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    # Smoothed TR and DM
    atr = tr.rolling(window=period).mean()
    plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
    
    # DX
    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    
    # ADX
    adx = dx.rolling(window=period).mean()
    
    return pd.DataFrame({
        "adx": adx,
        "plus_di": plus_di,
        "minus_di": minus_di
    })


def supertrend(data: pd.DataFrame, period: int = 10, multiplier: float = 3.0) -> pd.DataFrame:
    """
    Calculate SuperTrend indicator.
    
    Args:
        data: OHLCV DataFrame
        period: ATR period (default 10)
        multiplier: ATR multiplier (default 3.0)
    
    Returns:
        DataFrame with supertrend and direction columns
        direction: 1 (bullish), -1 (bearish)
    """
    high = data["high"]
    low = data["low"]
    close = data["close"]
    
    # ATR calculation
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    
    # HL Average (basic upper/lower)
    hl_avg = (high + low) / 2
    
    # Upper and Lower bands
    upper = hl_avg + (multiplier * atr)
    lower = hl_avg - (multiplier * atr)
    
    # Supertrend calculation
    direction = pd.Series(index=data.index, dtype=float)
    supertrend = pd.Series(index=data.index, dtype=float)
    
    for i in range(len(data)):
        if i == 0:
            direction.iloc[i] = 1
            supertrend.iloc[i] = lower.iloc[i]
            continue
        
        prev_st = supertrend.iloc[i - 1]
        prev_dir = direction.iloc[i - 1]
        prev_upper = upper.iloc[i - 1]
        prev_lower = lower.iloc[i - 1]
        
        if close.iloc[i] > prev_upper:
            direction.iloc[i] = 1
        elif close.iloc[i] < prev_lower:
            direction.iloc[i] = -1
        else:
            direction.iloc[i] = prev_dir
        
        if direction.iloc[i] == 1:
            supertrend.iloc[i] = max(prev_lower, lower.iloc[i])
        else:
            supertrend.iloc[i] = min(prev_upper, upper.iloc[i])
    
    return pd.DataFrame({
        "supertrend": supertrend,
        "direction": direction
    })


def rsi(data: pd.DataFrame, period: int = 14, column: str = "close") -> pd.Series:
    """
    Calculate RSI (Relative Strength Index).
    
    Args:
        data: DataFrame with price data
        period: RSI period (default 14)
        column: Column to use
    
    Returns:
        Series with RSI values (0-100)
    """
    delta = data[column].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi


def atr(data: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Calculate Average True Range.
    
    Args:
        data: OHLCV DataFrame
        period: ATR period
    
    Returns:
        Series with ATR values
    """
    high = data["high"]
    low = data["low"]
    close = data["close"]
    
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    return tr.rolling(window=period).mean()