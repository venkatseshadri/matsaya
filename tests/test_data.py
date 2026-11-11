# Tests for Data module
import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta


class TestDataFetcher:
    """Test data fetching functionality."""
    
    def test_yfinance_fetcher_initializes(self):
        """Test YFinanceFetcher initializes correctly."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        assert fetcher is not None
    
    def test_fetch_historical_returns_dataframe(self):
        """Test fetch_historical returns DataFrame."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        result = fetcher.fetch_historical("RELIANCE.NS", days=30)
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0
    
    def test_fetch_historical_has_required_columns(self):
        """Test fetched data has required OHLCV columns."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        result = fetcher.fetch_historical("RELIANCE.NS", days=30)
        
        required = ["open", "high", "low", "close", "volume"]
        for col in required:
            assert col in result.columns, f"Missing column: {col}"
    
    def test_fetch_historical_date_index(self):
        """Test data is indexed by date."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        result = fetcher.fetch_historical("RELIANCE.NS", days=30)
        
        assert isinstance(result.index, pd.DatetimeIndex)
    
    def test_fetch_with_custom_period(self):
        """Test fetching with custom start/end dates."""
        from data.fetcher import YFinanceFetcher
        from datetime import datetime, timedelta, timezone
        
        fetcher = YFinanceFetcher()
        
        # Use timezone-aware dates
        end = datetime.now(timezone.utc)
        start = end - timedelta(days=30)
        
        result = fetcher.fetch_historical("RELIANCE.NS", start=start.replace(tzinfo=None), end=end.replace(tzinfo=None))
        
        assert len(result) > 0
    
    def test_fetch_nifty_index(self):
        """Test fetching Nifty index."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        result = fetcher.fetch_historical("^NSEI", days=30)
        
        assert len(result) > 0
        # Nifty should be around 20000 range (or higher)
        assert result["close"].iloc[-1] > 1000
    
    def test_fetch_multiple_symbols(self):
        """Test fetching multiple symbols."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
        
        results = {}
        for symbol in symbols:
            results[symbol] = fetcher.fetch_historical(symbol, days=10)
            assert len(results[symbol]) > 0
    
    def test_cache_functionality(self):
        """Test that caching works."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        
        # First call
        result1 = fetcher.fetch_historical("RELIANCE.NS", days=30)
        
        # Second call should use cache (faster)
        result2 = fetcher.fetch_historical("RELIANCE.NS", days=30)
        
        # Same data
        pd.testing.assert_frame_equal(result1, result2)
    
    def test_invalid_symbol_handling(self):
        """Test handling of invalid symbol."""
        from data.fetcher import YFinanceFetcher
        
        fetcher = YFinanceFetcher()
        
        # Should raise or return empty
        with pytest.raises(Exception):
            fetcher.fetch_historical("INVALID_SYMBOL_XYZ", days=30)


class TestDataCache:
    """Test data caching functionality."""
    
    def test_cache_initialization(self):
        """Test cache initializes empty."""
        from data.fetcher import DataCache
        
        cache = DataCache()
        assert cache.size() == 0
    
    def test_cache_set_and_get(self):
        """Test cache stores and retrieves data."""
        from data.fetcher import DataCache
        
        cache = DataCache()
        df = pd.DataFrame({"close": [100, 101, 102]})
        
        cache.set("TEST", "1d", df)
        result = cache.get("TEST", "1d")
        
        pd.testing.assert_frame_equal(df, result)
    
    def test_cache_miss_returns_none(self):
        """Test cache returns None for missing key."""
        from data.fetcher import DataCache
        
        cache = DataCache()
        result = cache.get("NONEXISTENT", "1d")
        
        assert result is None
    
    def test_cache_clear(self):
        """Test cache can be cleared."""
        from data.fetcher import DataCache
        
        cache = DataCache()
        df = pd.DataFrame({"close": [100]})
        cache.set("TEST", "1d", df)
        
        cache.clear()
        assert cache.size() == 0
    
    def test_cache_expiry(self):
        """Test cache respects TTL."""
        from data.fetcher import DataCache
        
        # Create cache with short TTL
        cache = DataCache(ttl_seconds=0)
        df = pd.DataFrame({"close": [100]})
        cache.set("TEST", "1d", df)
        
        # Should expire immediately
        result = cache.get("TEST", "1d")
        assert result is None


class TestDataValidator:
    """Test data validation."""
    
    def test_validate_ohlcv_complete(self):
        """Test validation passes for complete data."""
        from data.validator import validate_ohlcv
        
        df = pd.DataFrame({
            "open": [100, 101, 102],
            "high": [105, 106, 107],
            "low": [99, 100, 101],
            "close": [102, 103, 104],
            "volume": [1000, 1100, 1200]
        })
        
        # Should not raise
        validate_ohlcv(df)
    
    def test_validate_ohlcv_missing_column(self):
        """Test validation fails for missing column."""
        from data.validator import validate_ohlcv
        
        df = pd.DataFrame({
            "open": [100, 101, 102],
            "close": [102, 103, 104],
            # Missing high, low, volume
        })
        
        # Should warn in non-strict mode
        result = validate_ohlcv(df, strict=False)
        assert result is False  # Returns False when missing columns
    
    def test_validate_high_low_inversion(self):
        """Test validation catches high < low."""
        from data.validator import validate_ohlcv
        import warnings
        
        df = pd.DataFrame({
            "open": [100],
            "high": [90],  # Lower than low!
            "low": [110],  # Higher than high!
            "close": [95],
            "volume": [1000]
        })
        
        # Should warn in non-strict mode (not raise)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            result = validate_ohlcv(df, strict=False)
            assert len(w) > 0  # Got warning
    
    def test_validate_close_outside_high_low(self):
        """Test validation catches close outside high-low."""
        from data.validator import validate_ohlcv
        import warnings
        
        df = pd.DataFrame({
            "open": [100],
            "high": [105],
            "low": [95],
            "close": [200],  # Way outside!
            "volume": [1000]
        })
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            result = validate_ohlcv(df, strict=False)
            assert len(w) > 0
    
    def test_validate_negative_prices(self):
        """Test validation catches negative prices."""
        from data.validator import validate_ohlcv
        import warnings
        
        df = pd.DataFrame({
            "open": [-100],
            "high": [105],
            "low": [95],
            "close": [100],
            "volume": [1000]
        })
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            result = validate_ohlcv(df, strict=False)
            assert len(w) > 0
    
    def test_validate_zero_volume(self):
        """Test validation warns for zero volume."""
        from data.validator import validate_ohlcv
        
        df = pd.DataFrame({
            "open": [100],
            "high": [105],
            "low": [95],
            "close": [102],
            "volume": [0]  # Zero volume
        })
        
        # Should warn but not raise
        with pytest.warns():
            validate_ohlcv(df)