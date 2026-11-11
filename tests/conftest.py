# Test configuration and shared fixtures
import pytest
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def project_root():
    """Project root directory."""
    return PROJECT_ROOT


@pytest.fixture
def sample_ohlcv_data():
    """Sample OHLCV data for testing."""
    import pandas as pd
    dates = pd.date_range("2024-01-01", periods=30, freq="D")
    
    # Create realistic price data with a clear trend
    import numpy as np
    np.random.seed(42)
    
    prices = 100 + np.cumsum(np.random.randn(30) * 2)
    volumes = np.random.randint(1000, 10000, 30)
    
    return pd.DataFrame({
        "date": dates,
        "open": prices - np.random.uniform(0.5, 2, 30),
        "high": prices + np.random.uniform(0.5, 2, 30),
        "low": prices - np.random.uniform(0.5, 2, 30),
        "close": prices,
        "volume": volumes
    }).set_index("date")


@pytest.fixture
def trending_ohlcv_data():
    """OHLCV data in a strong uptrend for testing."""
    import pandas as pd
    import numpy as np
    
    dates = pd.date_range("2024-01-01", periods=50, freq="D")
    np.random.seed(123)
    
    # Strong uptrend
    trend = np.linspace(0, 30, 50)
    noise = np.random.randn(50) * 2
    
    close = 100 + trend + noise
    close = np.maximum(close, 80)  # Floor
    
    return pd.DataFrame({
        "date": dates,
        "open": close - np.random.uniform(0.5, 2, 50),
        "high": close + np.random.uniform(1, 3, 50),
        "low": close - np.random.uniform(1, 3, 50),
        "close": close,
        "volume": np.random.randint(5000, 20000, 50)
    }).set_index("date")


@pytest.fixture
def ranging_ohlcv_data():
    """OHLCV data in a ranging market."""
    import pandas as pd
    import numpy as np
    
    dates = pd.date_range("2024-01-01", periods=50, freq="D")
    np.random.seed(456)
    
    # Sideways/ranging
    close = 100 + np.sin(np.linspace(0, 4 * np.pi, 50)) * 5 + np.random.randn(50)
    
    return pd.DataFrame({
        "date": dates,
        "open": close - np.random.uniform(0.5, 1.5, 50),
        "high": close + np.random.uniform(1, 3, 50),
        "low": close - np.random.uniform(1, 3, 50),
        "close": close,
        "volume": np.random.randint(3000, 8000, 50)
    }).set_index("date")