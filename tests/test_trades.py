# Tests for Trades module
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import Mock, patch


class TestTradeEntry:
    """Test trade entry functionality."""
    
    def test_entry_initializes(self):
        """Test TradeEntry initializes correctly."""
        from trades.entry import TradeEntry
        
        entry = TradeEntry()
        assert entry is not None
    
    def test_calculate_position_size(self):
        """Test position size calculation based on risk."""
        from trades.entry import calculate_position_size
        
        result = calculate_position_size(
            capital=100000,
            risk_per_trade=500,
            entry_price=100,
            stop_loss=98
        )
        
        # Risk = (entry - SL) * qty, so qty = risk / (entry - SL)
        expected_qty = 500 / 2  # = 250 shares
        assert result == expected_qty
    
    def test_position_size_zero_risk(self):
        """Test handling of zero risk (should not divide by zero)."""
        from trades.entry import calculate_position_size
        
        result = calculate_position_size(
            capital=100000,
            risk_per_trade=0,  # Zero risk!
            entry_price=100,
            stop_loss=98
        )
        
        assert result == 0
    
    def test_calculate_margin(self):
        """Test margin calculation for options."""
        from trades.entry import calculate_margin
        
        result = calculate_margin(
            premium=50,
            quantity=100,
            lot_size=50
        )
        
        # Margin = premium * qty * lot_size (simplified)
        expected = 50 * 100 * 50
        assert result == expected
    
    def test_breakeven_calculation(self):
        """Test breakeven price calculation."""
        from trades.entry import calculate_breakeven
        
        result = calculate_breakeven(
            entry_price=100,
            premium_received=5,
            fees=2
        )
        
        # For credit spread, breakeven = entry - premium + fees
        expected = 97
        assert result == expected


class TestTradeExit:
    """Test trade exit functionality."""
    
    def test_exit_initializes(self):
        """Test TradeExit initializes correctly."""
        from trades.exit import TradeExit
        
        exit_handler = TradeExit()
        assert exit_handler is not None
    
    def test_check_stop_loss_triggered(self):
        """Test SL check returns true when triggered."""
        from trades.exit import TradeExit
        
        exit_handler = TradeExit()
        
        # Long position, price moved against us
        result = exit_handler.check_stop_loss(
            entry_price=100,
            current_price=97,
            position_type="long",
            stop_loss=98
        )
        
        assert result is True
    
    def test_check_stop_loss_not_triggered(self):
        """Test SL not triggered when price favorable."""
        from trades.exit import TradeExit
        
        exit_handler = TradeExit()
        
        result = exit_handler.check_stop_loss(
            entry_price=100,
            current_price=103,
            position_type="long",
            stop_loss=98
        )
        
        assert result is False
    
    def test_check_target_hit(self):
        """Test target hit detection."""
        from trades.exit import TradeExit
        
        exit_handler = TradeExit()
        
        # Profitable move
        result = exit_handler.check_target(
            entry_price=100,
            current_price=105,
            position_type="long",
            target=104
        )
        
        assert result is True
    
    def test_check_time_exit(self):
        """Test time-based exit check."""
        from trades.exit import TradeExit
        from datetime import datetime, timedelta
        
        exit_handler = TradeExit()
        
        entry_time = datetime.now() - timedelta(hours=2)
        
        # After market hours
        result = exit_handler.check_time_exit(
            entry_time=entry_time,
            max_hours=1
        )
        
        assert result is True
    
    def test_calculate_pnl(self):
        """Test P&L calculation."""
        from trades.exit import TradeExit
        
        exit_handler = TradeExit()
        
        result = exit_handler.calculate_pnl(
            entry_price=100,
            exit_price=105,
            position_type="long",
            quantity=100
        )
        
        # Long: (exit - entry) * qty
        expected = 500
        assert result == expected
    
    def test_calculate_pnl_short(self):
        """Test P&L calculation for short position."""
        from trades.exit import TradeExit
        
        exit_handler = TradeExit()
        
        result = exit_handler.calculate_pnl(
            entry_price=100,
            exit_price=95,
            position_type="short",
            quantity=100
        )
        
        # Short: (entry - exit) * qty
        expected = 500
        assert result == expected


class TestTrailingStopLoss:
    """Test trailing stop loss (TSL) functionality."""
    
    def test_tsl_initializes(self):
        """Test TSL initializes correctly."""
        from trades.tsl import TrailingStopLoss
        
        tsl = TrailingStopLoss(activate_at=300, trailing_distance=100)
        assert tsl is not None
    
    def test_tsl_activation(self):
        """Test TSL activates at correct profit level."""
        from trades.tsl import TrailingStopLoss
        
        tsl = TrailingStopLoss(activate_at=300, trailing_distance=100)
        
        # Profit below activation level - TSL not active
        result = tsl.should_activate(entry_price=100, current_price=102)
        assert result is False
        
        # Profit above activation - TSL activates
        result = tsl.should_activate(entry_price=100, current_price=105)
        assert result is True
    
    def test_tsl_update_stop_loss(self):
        """Test stop loss updates with price movement."""
        from trades.tsl import TrailingStopLoss
        
        tsl = TrailingStopLoss(activate_at=300, trailing_distance=3)
        
        # Initial position - profit below activation
        entry = 100
        current = 102  # +200 profit (below 300 activation)
        
        new_sl = tsl.update_stop_loss(
            entry_price=entry,
            current_price=current,
            current_sl=98
        )
        
        # Should not have activated, keep current SL
        assert new_sl == 98
        
        # Now activate with bigger move
        tsl.activated = True  # Force activate for test
        
        new_sl = tsl.update_stop_loss(
            entry_price=100,
            current_price=108,  # +800 profit (>300)
            current_sl=98
        )
        
        # Should have moved up: 108 - 3 = 105
        assert new_sl == 105
    
    def test_tsl_lock_profit(self):
        """Test profit locking when TSL triggered."""
        from trades.tsl import TrailingStopLoss
        
        tsl = TrailingStopLoss(activate_at=300, trailing_distance=5)
        
        # Force activate
        tsl.activated = True
        tsl.highest_sl = 100
        
        # Big move in our favor: 115 - 5 = 110
        new_sl = tsl.update_stop_loss(
            entry_price=100,
            current_price=115,  # +1500
            current_sl=100
        )
        
        # Should lock in profit: 110 > 100
        assert new_sl > 100
    
    def test_tsl_no_reverse_on_loss(self):
        """Test TSL doesn't move down in losing trades."""
        from trades.tsl import TrailingStopLoss
        
        tsl = TrailingStopLoss(activate_at=300, trailing_distance=100)
        
        # First move up - SL moves to 102
        sl1 = tsl.update_stop_loss(100, 105, 98)
        
        # Then move down - SL should NOT go below 102
        sl2 = tsl.update_stop_loss(100, 103, sl1)
        
        assert sl2 >= sl1


class TestTradeManager:
    """Test overall trade management."""
    
    def test_manager_initializes(self):
        """Test TradeManager initializes with config."""
        from trades.manager import TradeManager
        
        manager = TradeManager()
        assert manager is not None
    
    def test_add_position(self):
        """Test adding a new position."""
        from trades.manager import TradeManager
        
        manager = TradeManager()
        position = {
            "symbol": "RELIANCE",
            "entry_price": 100,
            "quantity": 100,
            "stop_loss": 98,
            "target": 105,
            "entry_time": datetime.now()
        }
        
        manager.add_position(position)
        positions = manager.get_positions()
        
        assert len(positions) == 1
        assert positions[0]["symbol"] == "RELIANCE"
    
    def test_remove_position(self):
        """Test removing a closed position."""
        from trades.manager import TradeManager
        
        manager = TradeManager()
        pos_id = manager.add_position({
            "symbol": "RELIANCE",
            "entry_price": 100,
            "quantity": 100,
            "stop_loss": 98,
            "entry_time": datetime.now()
        })
        
        manager.remove_position(pos_id)
        
        assert len(manager.get_positions()) == 0
    
    def test_update_position_pnl(self):
        """Test P&L updates for positions."""
        from trades.manager import TradeManager
        
        manager = TradeManager()
        pos_id = manager.add_position({
            "symbol": "RELIANCE",
            "entry_price": 100,
            "quantity": 100,
            "direction": "long",  # Add direction!
            "entry_time": datetime.now()
        })
        
        # Update current price
        manager.update_position_pnl(pos_id, current_price=105)
        
        position = manager.get_position(pos_id)
        assert position["pnl"] == 500  # (105-100)*100
    
    def test_daily_loss_limit(self):
        """Test daily loss limit enforcement."""
        from trades.manager import TradeManager
        
        manager = TradeManager(max_daily_loss=5000)
        
        # Simulate multiple losing trades
        manager.add_pnl(-2000)
        manager.add_pnl(-2000)
        manager.add_pnl(-1500)
        
        # Should trigger stop
        assert manager.should_stop_trading() is True
    
    def test_cooling_off_after_loss(self):
        """Test cooling off period after loss."""
        from trades.manager import TradeManager
        
        manager = TradeManager(cooling_off_minutes=30)
        
        # Big loss
        manager.add_pnl(-4000)
        
        # Immediate check - should be in cooling off
        assert manager.is_cooling_off() is True
    
    def test_cooldown_expired(self):
        """Test cooling off expires after time."""
        from trades.manager import TradeManager
        
        manager = TradeManager(cooling_off_minutes=0)  # Immediate for test
        
        manager.add_pnl(-4000)
        
        # After cooldown expires
        assert manager.is_cooling_off() is False


class TestRiskManagement:
    """Test risk management rules."""
    
    def test_max_positions_per_day(self):
        """Test max positions limit."""
        from trades.manager import TradeManager
        
        manager = TradeManager(max_positions=3)
        
        # Add 3 positions
        for i in range(3):
            manager.add_position({
                "symbol": f"STOCK{i}",
                "entry_price": 100,
                "quantity": 100,
                "entry_time": datetime.now()
            })
        
        # Try to add 4th - should be rejected
        can_add = manager.can_open_new_position()
        
        assert can_add is False
    
    def test_position_size_limit(self):
        """Test max position size enforcement."""
        from trades.entry import validate_position_size
        
        # Too large
        result = validate_position_size(
            quantity=10000,
            max_quantity=5000
        )
        
        assert result is False
    
    def test_minimum_capital_check(self):
        """Test minimum capital requirement."""
        from trades.entry import check_minimum_capital
        
        result = check_minimum_capital(
            available_capital=50000,
            minimum_required=100000
        )
        
        assert result is False
    
    def test_risk_reward_ratio(self):
        """Test risk-reward ratio calculation."""
        from trades.entry import calculate_risk_reward
        
        result = calculate_risk_reward(
            entry=100,
            stop_loss=98,
            target=106
        )
        
        # Risk = 2, Reward = 6, Ratio = 3:1
        assert result == 3.0
    
    def test_bad_risk_reward_rejected(self):
        """Test poor risk-reward is rejected."""
        from trades.entry import calculate_risk_reward
        
        result = calculate_risk_reward(
            entry=100,
            stop_loss=99,  # Only 1 point risk
            target=100.5   # Only 0.5 point reward
        )
        
        # 1:0.5 = 2:1 but less than minimum 2:1
        # Should be rejected (configurable min)
        assert result < 2.0