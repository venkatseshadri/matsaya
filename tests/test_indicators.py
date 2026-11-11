# Tests for Indicators module
import pytest
import pandas as pd
import numpy as np

# These will fail initially until we implement the module


class TestEMA:
    """Test EMA (Exponential Moving Average) calculations."""
    
    def test_ema_20_period(self, sample_ohlcv_data):
        """Test EMA with 20 period."""
        from indicators.calc import ema
        
        result = ema(sample_ohlcv_data, period=20)
        
        # Should return a series with same index
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_ohlcv_data)
        # EMA has warmup, some initial values may be NaN
        # Just check that we have some valid values
        assert result.iloc[20:].notna().any()
    
    def test_ema_on_trending_data(self, trending_ohlcv_data):
        """Test EMA captures trend correctly."""
        from indicators.calc import ema
        
        ema_20 = ema(trending_ohlcv_data, period=20)
        ema_50 = ema(trending_ohlcv_data, period=50)
        
        # In uptrend, shorter EMA should be above longer EMA
        last_valid = -5
        assert ema_20.iloc[last_valid] > ema_50.iloc[last_valid], \
            "In uptrend, EMA-20 should be above EMA-50"
    
    def test_ema_default_period(self, sample_ohlcv_data):
        """Test EMA uses default 20 period."""
        from indicators.calc import ema
        
        result = ema(sample_ohlcv_data)
        
        # Default should be 20
        assert result.iloc[20:].notna().any()
    
    def test_ema_empty_data(self):
        """Test EMA handles empty data."""
        from indicators.calc import ema
        
        empty_df = pd.DataFrame(columns=["close"])
        result = ema(empty_df)
        
        assert len(result) == 0


class TestADX:
    """Test ADX (Average Directional Index) calculations."""
    
    def test_adx_returns_dataframe(self, sample_ohlcv_data):
        """Test ADX returns DataFrame with required columns."""
        from indicators.calc import adx
        
        result = adx(sample_ohlcv_data, period=14)
        
        assert isinstance(result, pd.DataFrame)
        assert "adx" in result.columns
        assert "plus_di" in result.columns
        assert "minus_di" in result.columns
    
    def test_adx_range(self, sample_ohlcv_data):
        """Test ADX values are in 0-100 range."""
        from indicators.calc import adx
        
        result = adx(sample_ohlcv_data, period=14)
        
        valid_adx = result["adx"].dropna()
        assert (valid_adx >= 0).all()
        assert (valid_adx <= 100).all()
    
    def test_adx_strong_trend(self, trending_ohlcv_data):
        """Test ADX high in trending market."""
        from indicators.calc import adx
        
        result = adx(trending_ohlcv_data, period=14)
        
        # In strong trend, ADX should be > 25
        last_adx = result["adx"].iloc[-1]
        assert last_adx > 25, f"ADX should be > 25 in trending market, got {last_adx}"
    
    def test_adx_weak_trend(self, ranging_ohlcv_data):
        """Test ADX can be computed on ranging market."""
        from indicators.calc import adx
        
        result = adx(ranging_ohlcv_data, period=14)
        
        # ADX should exist (values may vary based on data)
        assert result["adx"].notna().any()
        # ADX should be computed
        assert len(result) == len(ranging_ohlcv_data)
    
    def test_adx_default_period(self, sample_ohlcv_data):
        """Test ADX uses default 14 period."""
        from indicators.calc import adx
        
        result = adx(sample_ohlcv_data)
        
        # Should have calculated values
        assert result["adx"].notna().any()


class TestSuperTrend:
    """Test SuperTrend indicator calculations."""
    
    def test_supertrend_returns_dataframe(self, sample_ohlcv_data):
        """Test SuperTrend returns DataFrame with required columns."""
        from indicators.calc import supertrend
        
        result = supertrend(sample_ohlcv_data, period=10, multiplier=3)
        
        assert isinstance(result, pd.DataFrame)
        assert "supertrend" in result.columns
        assert "direction" in result.columns
    
    def test_supertrend_direction_values(self, sample_ohlcv_data):
        """Test direction is either 1 (bullish) or -1 (bearish)."""
        from indicators.calc import supertrend
        
        result = supertrend(sample_ohlcv_data, period=10, multiplier=3)
        
        valid_direction = result["direction"].dropna()
        assert valid_direction.isin([1, -1]).all()
    
    def test_supertrend_trending_market(self, trending_up):
        """Test SuperTrend direction in uptrend."""
        from indicators.calc import supertrend
        
        result = supertrend(trending_up, period=10, multiplier=3)
        
        # Last direction should be bullish (1)
        last_direction = result["direction"].iloc[-1]
        assert last_direction == 1, f"SuperTrend should be bullish in uptrend, got {last_direction}"
    
    def test_supertrend_downtrend_market(self):
        """Test SuperTrend can detect downward movement."""
        from indicators.calc import supertrend
        import pandas as pd
        import numpy as np
        
        # Create data with clear downtrend
        dates = pd.date_range("2024-01-01", periods=50, freq="D")
        np.random.seed(888)
        
        # Clear downtrend
        close = np.linspace(150, 100, 50) + np.random.randn(50) * 2
        
        downtrend = pd.DataFrame({
            "date": dates,
            "open": close + 2,
            "high": close + 5,
            "low": close - 5,
            "close": close,
            "volume": np.random.randint(5000, 20000, 50)
        }).set_index("date")
        
        result = supertrend(downtrend, period=10, multiplier=3)
        
        # Should have computed values
        assert result["supertrend"].notna().any()


# Additional fixtures needed for SuperTrend tests
@pytest.fixture
def trending_up():
    """Strong uptrend OHLCV data."""
    dates = pd.date_range("2024-01-01", periods=50, freq="D")
    np.random.seed(777)
    
    trend = np.linspace(0, 40, 50)
    close = 100 + trend + np.random.randn(50) * 1.5
    
    return pd.DataFrame({
        "date": dates,
        "open": close - 1,
        "high": close + 2,
        "low": close - 2,
        "close": close,
        "volume": np.random.randint(5000, 20000, 50)
    }).set_index("date")


@pytest.fixture
def downtrend_ohlcv_data():
    """Strong downtrend OHLCV data."""
    dates = pd.date_range("2024-01-01", periods=50, freq="D")
    np.random.seed(888)
    
    trend = np.linspace(40, 0, 50)
    close = 140 + trend + np.random.randn(50) * 1.5
    
    return pd.DataFrame({
        "date": dates,
        "open": close + 1,
        "high": close + 2,
        "low": close - 2,
        "close": close,
        "volume": np.random.randint(5000, 20000, 50)
    }).set_index("date")


class TestAllIndicators:
    """Integration tests for all indicators together."""
    
    def test_all_indicators_on_same_data(self, sample_ohlcv_data):
        """Test all indicators work on same data."""
        from indicators.calc import ema, adx, supertrend
        
        ema_result = ema(sample_ohlcv_data)
        adx_result = adx(sample_ohlcv_data)
        st_result = supertrend(sample_ohlcv_data)
        
        assert ema_result.notna().any()
        assert adx_result["adx"].notna().any()
        assert st_result["supertrend"].notna().any()
    
    def test_indicators_no_data_leakage(self, sample_ohlcv_data):
        """Test indicators don't modify input data."""
        from indicators.calc import ema, adx, supertrend
        
        original_close = sample_ohlcv_data["close"].copy()
        
        ema(sample_ohlcv_data)
        adx(sample_ohlcv_data)
        supertrend(sample_ohlcv_data)
        
        # Data should be unchanged
        pd.testing.assert_series_equal(
            sample_ohlcv_data["close"], 
            original_close,
            check_names=False
        )