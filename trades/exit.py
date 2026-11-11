"""
Trades Module - Trade exit management
"""
from datetime import datetime
from typing import Optional


class TradeExit:
    """Handle trade exits."""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.max_hours = self.config.get("max_hours", 3.0)
    
    def check_stop_loss(
        self,
        entry_price: float,
        current_price: float,
        position_type: str,
        stop_loss: float
    ) -> bool:
        """Check if stop loss is triggered."""
        if position_type == "long":
            return current_price <= stop_loss
        else:  # short
            return current_price >= stop_loss
    
    def check_target(
        self,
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
    
    def check_time_exit(self, entry_time: datetime, max_hours: Optional[float] = None) -> bool:
        """Check if max holding time exceeded."""
        max_hours = max_hours or self.max_hours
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
        entry_time: Optional[datetime] = None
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
        if entry_time and self.check_time_exit(entry_time):
            return True, "time_exit"
        
        return False, ""
    
    def calculate_exit_prices(
        self,
        entry_price: float,
        position_type: str,
        stop_loss_pct: float = 0.02,
        target_pct: float = 0.04
    ) -> dict:
        """Calculate stop loss and target prices."""
        if position_type == "long":
            stop_loss = entry_price * (1 - stop_loss_pct)
            target = entry_price * (1 + target_pct)
        else:
            stop_loss = entry_price * (1 + stop_loss_pct)
            target = entry_price * (1 - target_pct)
        
        return {
            "stop_loss": stop_loss,
            "target": target
        }