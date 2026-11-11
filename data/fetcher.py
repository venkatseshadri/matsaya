"""
Data Module - Market data fetching and management
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional
import yfinance as yf
import hashlib
import time


class DataCache:
    """Simple in-memory cache for market data."""
    
    def __init__(self, ttl_seconds: int = 300):
        self._cache = {}
        self._timestamps = {}
        self._ttl = ttl_seconds
    
    def _key(self, symbol: str, period: str) -> str:
        return hashlib.md5(f"{symbol}:{period}".encode()).hexdigest()
    
    def get(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        key = self._key(symbol, period)
        if key in self._cache:
            if time.time() - self._timestamps[key] < self._ttl:
                return self._cache[key].copy()
            else:
                del self._cache[key]
                del self._timestamps[key]
        return None
    
    def set(self, symbol: str, period: str, data: pd.DataFrame):
        key = self._key(symbol, period)
        self._cache[key] = data.copy()
        self._timestamps[key] = time.time()
    
    def clear(self):
        self._cache.clear()
        self._timestamps.clear()
    
    def size(self) -> int:
        return len(self._cache)


# Global cache instance
_cache = DataCache()


class YFinanceFetcher:
    """Fetch market data using yfinance."""
    
    def __init__(self, use_cache: bool = True):
        self._use_cache = use_cache
    
    def fetch_historical(
        self,
        symbol: str,
        days: int = 30,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        interval: str = "1d"
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.NS', '^NSEI')
            days: Number of days to fetch
            start: Start date
            end: End date
            interval: Data interval (1d, 1h, 5m, etc.)
        
        Returns:
            DataFrame with OHLCV columns
        """
        period = f"{days}d:{interval}"
        
        # Check cache
        if self._use_cache:
            cached = _cache.get(symbol, period)
            if cached is not None:
                return cached
        
        # Calculate dates
        if end is None:
            end = datetime.now()
        if start is None:
            start = end - timedelta(days=days + 30)  # Extra buffer for weekends
        
        # Fetch from yfinance
        ticker = yf.Ticker(symbol)
        df = ticker.history(start=start, end=end, interval=interval)
        
        if df.empty:
            raise ValueError(f"No data found for symbol: {symbol}")
        
        # Clean up
        df = df.dropna()
        df = df[df["Close"] > 0]
        
        # Normalize column names to lowercase
        df.columns = df.columns.str.lower()
        
        # Cache result
        if self._use_cache:
            _cache.set(symbol, period, df)
        
        return df
    
    def fetch_intraday(self, symbol: str, days: int = 5, interval: str = "5m") -> pd.DataFrame:
        """Fetch intraday data."""
        return self.fetch_historical(symbol, days=days, interval=interval)
    
    def fetch_index(self, symbol: str = "^NSEI", days: int = 30) -> pd.DataFrame:
        """Fetch index data."""
        return self.fetch_historical(symbol, days=days)
    
    def fetch_multiple(self, symbols: list[str], days: int = 30) -> dict[str, pd.DataFrame]:
        """Fetch multiple symbols."""
        results = {}
        for symbol in symbols:
            try:
                results[symbol] = self.fetch_historical(symbol, days=days)
            except Exception as e:
                print(f"Error fetching {symbol}: {e}")
        return results


# Convenience function
def fetch_data(symbol: str, days: int = 30) -> pd.DataFrame:
    """Fetch data for a symbol."""
    fetcher = YFinanceFetcher()
    return fetcher.fetch_historical(symbol, days=days)