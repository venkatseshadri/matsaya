"""
Trades Module - Trade entry, exit, and management
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional
import uuid


def calculate_position_size(
    capital: float,
    risk_per_trade: float,
    entry_price: float,
    stop_loss: float
) -> int:
    """
    Calculate position size based on risk.
    
    Args:
        capital: Total capital
        risk_per_trade: Max risk in ₹
        entry_price: Entry price
        stop_loss: Stop loss price
    
    Returns:
        Number of shares/lots
    """
    if entry_price <= stop_loss:
        return 0
    
    risk_per_share = entry_price - stop_loss
    if risk_per_share <= 0:
        return 0
    
    return int(risk_per_trade / risk_per_share)


def calculate_margin(
    premium: float,
    quantity: int,
    lot_size: int = 50
) -> float:
    """Calculate margin required for options."""
    return premium * quantity * lot_size


def calculate_breakeven(
    entry_price: float,
    premium_received: float,
    fees: float = 0
) -> float:
    """Calculate breakeven for credit spread."""
    return entry_price - premium_received + fees


def check_minimum_capital(
    available_capital: float,
    minimum_required: float
) -> bool:
    """Check if sufficient capital available."""
    return available_capital >= minimum_required


def validate_position_size(quantity: int, max_quantity: int = 5000) -> bool:
    """Check if position size is within limits."""
    return 0 < quantity <= max_quantity


def calculate_risk_reward(
    entry: float,
    stop_loss: float,
    target: float
) -> float:
    """Calculate risk-reward ratio."""
    risk = abs(entry - stop_loss)
    reward = abs(target - entry)
    
    if risk == 0:
        return 0
    
    return reward / risk


def check_minimum_capital(
    available_capital: float,
    minimum_required: float
) -> bool:
    """Check if sufficient capital available."""
    return available_capital >= minimum_required


class TradeEntry:
    """Handle trade entries."""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
    
    def prepare_order(
        self,
        symbol: str,
        direction: str,  # "long" or "short"
        entry_price: float,
        quantity: int,
        stop_loss: float,
        target: Optional[float] = None
    ) -> dict:
        """Prepare order parameters."""
        return {
            "symbol": symbol,
            "direction": direction,
            "entry_price": entry_price,
            "quantity": quantity,
            "stop_loss": stop_loss,
            "target": target,
            "order_time": datetime.now(),
            "status": "pending"
        }
    
    def can_entry(
        self,
        current_price: float,
        entry_price: float,
        direction: str
    ) -> bool:
        """Check if entry conditions are met."""
        if direction == "long":
            return current_price <= entry_price
        else:  # short
            return current_price >= entry_price


class TradeExit:
    """Handle trade exits."""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
    
    @staticmethod
    def check_stop_loss(
        entry_price: float,
        current_price: float,
        position_type: str,  # "long" or "short"
        stop_loss: float
    ) -> bool:
        """Check if stop loss is triggered."""
        if position_type == "long":
            return current_price <= stop_loss
        else:  # short
            return current_price >= stop_loss
    
    @staticmethod
    def check_target(
        entry_price: float,
        current_price: float,
        position_type: str,
        target: float
    ) -> bool:
        """Check if target is hit."""
        if position_type == "long":
            return current_price >= target
        else:
            return current_price <= target
    
    @staticmethod
    def check_time_exit(entry_time: datetime, max_hours: float) -> bool:
        """Check if max holding time exceeded."""
        elapsed = datetime.now() - entry_time
        return elapsed.total_seconds() / 3600 >= max_hours
    
    @staticmethod
    def calculate_pnl(
        entry_price: float,
        exit_price: float,
        position_type: str,
        quantity: int
    ) -> float:
        """Calculate P&L for the trade."""
        if position_type == "long":
            return (exit_price - entry_price) * quantity
        else:  # short
            return (entry_price - exit_price) * quantity
    
    def should_exit(
        self,
        entry_price: float,
        current_price: float,
        position_type: str,
        stop_loss: float,
        target: Optional[float] = None,
        max_hours: float = 3.0
    ) -> tuple[bool, str]:
        """
        Determine if trade should exit.
        
        Returns:
            (should_exit, reason)
        """
        # Check stop loss
        if self.check_stop_loss(entry_price, current_price, position_type, stop_loss):
            return True, "stop_loss"
        
        # Check target
        if target and self.check_target(entry_price, current_price, position_type, target):
            return True, "target"
        
        # Check time exit
        # Note: Need to pass entry_time for this check
        
        return False, ""