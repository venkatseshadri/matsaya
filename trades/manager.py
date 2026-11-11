"""
Trades Module - Trade Manager
"""
from datetime import datetime
from typing import Optional
import uuid


class TradeManager:
    """Manage open positions and trading rules."""
    
    def __init__(
        self,
        max_daily_loss: float = 5000,
        max_positions: int = 5,
        cooling_off_minutes: int = 30
    ):
        self.max_daily_loss = max_daily_loss
        self.max_positions = max_positions
        self.cooling_off_minutes = cooling_off_minutes
        
        self._positions = {}
        self._daily_pnl = 0.0
        self._last_loss_time = None
        self._trade_count = 0
    
    def add_position(
        self,
        position: dict
    ) -> str:
        """Add a new position."""
        if not self.can_open_new_position():
            raise ValueError("Cannot open new position - limits reached")
        
        position_id = str(uuid.uuid4())[:8]
        position["id"] = position_id
        position["entry_time"] = datetime.now()
        position["pnl"] = 0.0
        position["status"] = "open"
        
        self._positions[position_id] = position
        self._trade_count += 1
        
        return position_id
    
    def remove_position(self, position_id: str) -> Optional[dict]:
        """Remove a closed position."""
        if position_id in self._positions:
            pos = self._positions.pop(position_id)
            return pos
        return None
    
    def get_positions(self) -> list[dict]:
        """Get all open positions."""
        return list(self._positions.values())
    
    def get_position(self, position_id: str) -> Optional[dict]:
        """Get a specific position."""
        return self._positions.get(position_id)
    
    def update_position_pnl(self, position_id: str, current_price: float):
        """Update P&L for a position."""
        pos = self._positions.get(position_id)
        if not pos:
            return
        
        entry_price = pos["entry_price"]
        quantity = pos.get("quantity", 1)
        
        if pos.get("direction") == "long":
            pnl = (current_price - entry_price) * quantity
        else:  # short
            pnl = (entry_price - current_price) * quantity
        
        pos["pnl"] = pnl
        pos["current_price"] = current_price
    
    def add_pnl(self, pnl: float):
        """Add P&L to daily total."""
        self._daily_pnl += pnl
        
        if pnl < 0:
            self._last_loss_time = datetime.now()
    
    def get_daily_pnl(self) -> float:
        """Get current daily P&L."""
        return self._daily_pnl
    
    def should_stop_trading(self) -> bool:
        """Check if trading should stop due to daily loss limit."""
        return self._daily_pnl <= -self.max_daily_loss
    
    def can_open_new_position(self) -> bool:
        """Check if new position can be opened."""
        # Check daily loss limit
        if self.should_stop_trading():
            return False
        
        # Check max positions
        if len(self._positions) >= self.max_positions:
            return False
        
        # Check cooling off
        if self.is_cooling_off():
            return False
        
        return True
    
    def is_cooling_off(self) -> bool:
        """Check if in cooling off period."""
        if self._last_loss_time is None:
            return False
        
        elapsed = datetime.now() - self._last_loss_time
        minutes = elapsed.total_seconds() / 60
        
        return minutes < self.cooling_off_minutes
    
    def get_cooling_off_remaining(self) -> float:
        """Get remaining cooling off time in minutes."""
        if self._last_loss_time is None:
            return 0
        
        elapsed = datetime.now() - self._last_loss_time
        remaining = self.cooling_off_minutes - (elapsed.total_seconds() / 60)
        
        return max(0, remaining)
    
    def reset_daily(self):
        """Reset daily tracking (call at start of day)."""
        self._daily_pnl = 0.0
        self._last_loss_time = None
    
    def close_position(
        self,
        position_id: str,
        exit_price: float
    ) -> Optional[float]:
        """Close a position and return P&L."""
        pos = self._positions.get(position_id)
        if not pos:
            return None
        
        entry_price = pos["entry_price"]
        quantity = pos.get("quantity", 1)
        
        if pos.get("direction") == "long":
            pnl = (exit_price - entry_price) * quantity
        else:
            pnl = (entry_price - exit_price) * quantity
        
        pos["status"] = "closed"
        pos["exit_price"] = exit_price
        pos["exit_time"] = datetime.now()
        
        self.add_pnl(pnl)
        
        return pnl
    
    def get_summary(self) -> dict:
        """Get trading summary."""
        return {
            "open_positions": len(self._positions),
            "daily_pnl": self._daily_pnl,
            "trade_count": self._trade_count,
            "should_stop": self.should_stop_trading(),
            "cooling_off": self.is_cooling_off(),
            "cooling_off_remaining": self.get_cooling_off_remaining()
        }