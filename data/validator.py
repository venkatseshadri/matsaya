"""
Data Validator - Validate OHLCV data integrity
"""
import pandas as pd
import numpy as np
import warnings


def validate_ohlcv(df: pd.DataFrame, strict: bool = False) -> bool:
    """
    Validate OHLCV data.
    
    Args:
        df: DataFrame with open, high, low, close, volume columns
        strict: If True, raise exception on issues; if False, just warn
    
    Returns:
        True if valid
    
    Raises:
        ValueError if validation fails (in strict mode)
    """
    required_cols = ["open", "high", "low", "close", "volume"]
    
    # Check columns exist
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        msg = f"Missing required columns: {missing}"
        if strict:
            raise ValueError(msg)
        else:
            warnings.warn(msg)
            return False
    
    # Check high >= low
    invalid_hl = (df["high"] < df["low"]).sum()
    if invalid_hl > 0:
        msg = f"Found {invalid_hl} rows where high < low"
        if strict:
            raise ValueError(msg)
        else:
            warnings.warn(msg)
    
    # Check close within high-low
    invalid_close = ((df["close"] > df["high"]) | (df["close"] < df["low"])).sum()
    if invalid_close > 0:
        msg = f"Found {invalid_close} rows where close outside high-low range"
        if strict:
            raise ValueError(msg)
        else:
            warnings.warn(msg)
    
    # Check open within high-low
    invalid_open = ((df["open"] > df["high"]) | (df["open"] < df["low"])).sum()
    if invalid_open > 0:
        msg = f"Found {invalid_open} rows where open outside high-low range"
        if strict:
            raise ValueError(msg)
        else:
            warnings.warn(msg)
    
    # Check for negative prices
    price_cols = ["open", "high", "low", "close"]
    for col in price_cols:
        neg_count = (df[col] <= 0).sum()
        if neg_count > 0:
            msg = f"Found {neg_count} non-positive values in {col}"
            if strict:
                raise ValueError(msg)
            else:
                warnings.warn(msg)
    
    # Warn about zero volume (but don't fail)
    zero_vol = (df["volume"] == 0).sum()
    if zero_vol > 0:
        warnings.warn(f"Found {zero_vol} rows with zero volume")
    
    return True


def validate_dataframe(df: pd.DataFrame, min_rows: int = 10) -> bool:
    """Validate DataFrame has sufficient data."""
    if df is None or df.empty:
        raise ValueError("DataFrame is empty")
    if len(df) < min_rows:
        raise ValueError(f"DataFrame has only {len(df)} rows, need at least {min_rows}")
    return True


def sanitize_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    """Clean up problematic OHLCV data."""
    df = df.copy()
    
    # Remove rows where high < low
    df = df[df["high"] >= df["low"]]
    
    # Cap close within high-low range
    df["close"] = df["close"].clip(df["low"], df["high"])
    
    # Cap open within high-low range
    df["open"] = df["open"].clip(df["low"], df["high"])
    
    # Remove zero/negative prices
    for col in ["open", "high", "low", "close"]:
        df = df[df[col] > 0]
    
    # Remove zero volume
    df = df[df["volume"] > 0]
    
    return df