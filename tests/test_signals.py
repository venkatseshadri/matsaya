# Tests for Signals module
import pytest
import pandas as pd
import numpy as np


class TestCrossoverSignal:
    """Test crossover signal detection."""
    
    def test_bullish_crossover_detection(self):
        """Test detection of bullish crossover (fast crosses above slow)."""
        from signals.scanner import detect_crossover
        
        # Create data with clear bullish crossover
        data = pd.DataFrame({
            "fast": [100, 101, 102, 103, 104],
            "slow": [105, 104, 103, 102, 103]  # Cross up
        })
        
        result = detect_crossover(data, "fast", "slow")
        
        # Should detect crossover at index 3 or 4
        assert result is not None
    
    def test_bearish_crossover_detection(self):
        """Test detection of bearish crossover (fast crosses below slow)."""
        from signals.scanner import detect_crossover
        
        data = pd.DataFrame({
            "fast": [104, 103, 102, 101, 100],
            "slow": [103, 104, 105, 106, 105]  # Cross down
        })
        
        result = detect_crossover(data, "fast", "slow")
        
        assert result is not None
    
    def test_no_crossover_in_trend(self):
        """Test no crossover detected in strong trend."""
        from signals.scanner import detect_crossover
        
        # Strong uptrend - no crossover
        data = pd.DataFrame({
            "fast": [100, 102, 104, 106, 108],
            "slow": [105, 106, 107, 108, 109]
        })
        
        result = detect_crossover(data, "fast", "slow")
        
        assert result is None
    
    def test_crossover_returns_index(self):
        """Test crossover returns correct index."""
        from signals.scanner import detect_crossover
        
        data = pd.DataFrame({
            "fast": [100, 101, 102, 105, 106],
            "slow": [103, 103, 103, 104, 104]
        })
        
        result = detect_crossover(data, "fast", "slow")
        
        assert result == 3  # Cross happens at index 3


class TestSignalScanner:
    """Test signal scanning functionality."""
    
    def test_scanner_initializes(self):
        """Test scanner initializes with config."""
        from signals.scanner import SignalScanner
        
        scanner = SignalScanner()
        assert scanner is not None
    
    def test_scan_returns_list(self):
        """Test scan returns list of signals."""
        from signals.scanner import SignalScanner
        
        scanner = SignalScanner()
        
        # Need realistic data with indicators
        df = pd.DataFrame({
            "close": np.random.randn(50).cumsum() + 100,
            "ema_20": np.random.randn(50).cumsum() + 100,
            "ema_50": np.random.randn(50).cumsum() + 100,
            "adx": np.random.uniform(20, 40, 50),
            "supertrend": np.random.uniform(95, 105, 50),
            "direction": [1] * 25 + [-1] * 25
        })
        
        result = scanner.scan(df)
        
        assert isinstance(result, list)
    
    def test_filter_by_adx(self):
        """Test ADX filter works."""
        from signals.scanner import SignalScanner
        
        scanner = SignalScanner(min_adx=25)
        
        # High ADX data
        df = pd.DataFrame({
            "close": np.random.randn(50).cumsum() + 100,
            "adx": [30] * 50  # Strong trend
        })
        
        signals = scanner.scan(df)
        
        # Should find signals in strong trend
        assert isinstance(signals, list)


class TestSignalGenerator:
    """Test signal generation from indicators."""
    
    def test_generate_buy_signal(self):
        """Test buy signal generation."""
        from signals.scanner import generate_signals
        
        # Need at least 50 rows for generate_signals
        n = 55
        df = pd.DataFrame({
            "close": list(range(100, 100 + n)),
            "ema_20": list(range(95, 95 + n)),
            "adx": [30] * n,
            "supertrend": list(range(98, 98 + n)),
            "direction": [1] * n
        })
        
        signals = generate_signals(df)
        
        # Should have at least one buy signal
        buy_signals = [s for s in signals if s["type"] == "buy"]
        assert len(buy_signals) > 0
    
    def test_generate_sell_signal(self):
        """Test sell signal generation."""
        from signals.scanner import generate_signals
        
        # Need at least 50 rows
        n = 55
        df = pd.DataFrame({
            "close": list(range(100 + n, 100, -1)),
            "ema_20": list(range(100 + n, 100, -1)),
            "adx": [30] * n,
            "supertrend": list(range(100 + n, 100, -1)),
            "direction": [-1] * n
        })
        
        signals = generate_signals(df)
        
        # Should have at least one sell signal
        sell_signals = [s for s in signals if s["type"] == "sell"]
        assert len(sell_signals) > 0
    
    def test_no_signal_in_range_bound_market(self):
        """Test no signal in ranging market (low ADX)."""
        from signals.scanner import generate_signals
        
        df = pd.DataFrame({
            "close": [100, 101, 100, 101, 100],
            "ema_20": [100, 101, 100, 101, 100],
            "adx": [15, 15, 15, 15, 15],  # Weak trend
            "supertrend": [99, 101, 99, 101, 99],
            "direction": [1, -1, 1, -1, 1]
        })
        
        signals = generate_signals(df)
        
        # ADX < 25 should filter out signals
        assert len(signals) == 0


class TestSignalStrength:
    """Test signal strength calculation."""
    
    def test_strength_calculation(self):
        """Test signal strength is calculated correctly."""
        from signals.scanner import calculate_strength
        
        # Strong signal data
        result = calculate_strength(
            adx=40,
            ema_trend=1,
            supertrend_direction=1,
            volume=10000,
            avg_volume=5000
        )
        
        assert result > 0.5  # Should be strong
    
    def test_weak_signal_returns_low_strength(self):
        """Test weak signal returns low strength."""
        from signals.scanner import calculate_strength
        
        # Weak signal data
        result = calculate_strength(
            adx=15,  # Low ADX
            ema_trend=0,  # No trend
            supertrend_direction=0,  # Uncertain
            volume=1000,  # Low volume
            avg_volume=5000
        )
        
        assert result < 0.5
    
    def test_strength_in_range(self):
        """Test strength is between 0 and 1."""
        from signals.scanner import calculate_strength
        
        result = calculate_strength(
            adx=25,
            ema_trend=1,
            supertrend_direction=1,
            volume=5000,
            avg_volume=5000
        )
        
        assert 0 <= result <= 1


class TestSignalFilter:
    """Test signal filtering."""
    
    def test_filter_by_time(self):
        """Test time-based filtering."""
        from signals.scanner import filter_signals_by_time
        
        # Create signals with timestamps
        signals = [
            {"time": pd.Timestamp("2024-01-01 09:16")},
            {"time": pd.Timestamp("2024-01-01 09:30")},
            {"time": pd.Timestamp("2024-01-01 10:00")},
            {"time": pd.Timestamp("2024-01-01 10:30")},
            {"time": pd.Timestamp("2024-01-01 11:00")},
        ]
        
        # Filter for 9:30-10:30 window
        result = filter_signals_by_time(
            signals,
            start_time="09:30",
            end_time="10:30"
        )
        
        assert len(result) == 3
    
    def test_filter_by_day(self):
        """Test day-of-week filtering."""
        from signals.scanner import filter_signals_by_day
        
        signals = [
            {"time": pd.Timestamp("2024-01-01")},  # Monday
            {"time": pd.Timestamp("2024-01-02")},  # Tuesday
            {"time": pd.Timestamp("2024-01-03")},  # Wednesday
            {"time": pd.Timestamp("2024-01-04")},  # Thursday
            {"time": pd.Timestamp("2024-01-05")},  # Friday
        ]
        
        # Only Monday and Wednesday
        result = filter_signals_by_day(signals, days=[0, 2])
        
        assert len(result) == 2