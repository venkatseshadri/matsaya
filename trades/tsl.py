"""
Trades Module - Trailing Stop Loss (TSL)
"""
from typing import Optional


class TrailingStopLoss:
    """Trailing stop loss implementation."""
    
    def __init__(self, activate_at: float = 300, trailing_distance: float = 100):
        """
        Args:
            activate_at: Profit amount to activate TSL (₹)
            trailing_distance: Distance to trail behind (₹)
        """
        self.activate_at = activate_at
        self.trailing_distance = trailing_distance
        self.activated = False
        self.highest_sl = None
    
    def should_activate(self, entry_price: float, current_price: float) -> bool:
        """Check if TSL should activate based on profit."""
        profit = (current_price - entry_price) * 100  # Assuming 100 qty
        
        if profit >= self.activate_at:
            self.activated = True
            return True
        return False
    
    def update_stop_loss(
        self,
        entry_price: float,
        current_price: float,
        current_sl: float
    ) -> float:
        """
        Update trailing stop loss.
        
        Args:
            entry_price: Original entry price
            current_price: Current market price
            current_sl: Current stop loss level
        
        Returns:
            New stop loss level
        """
        profit = (current_price - entry_price) * 100  # Assuming 100 qty
        
        # Activate if needed
        if not self.activated and profit >= self.activate_at:
            self.activated = True
        
        if not self.activated:
            return current_sl
        
        # Calculate new stop loss
        # For long: new_sl = current_price - trailing_distance
        new_sl = current_price - self.trailing_distance
        
        # Only move up, never down
        if self.highest_sl is None:
            self.highest_sl = new_sl
        else:
            self.highest_sl = max(self.highest_sl, new_sl)
        
        return self.highest_sl
    
    def reset(self):
        """Reset TSL state."""
        self.activated = False
        self.highest_sl = None


class TSLManager:
    """Manage multiple TSL instances."""
    
    def __init__(self):
        self._tsl_by_position = {}
    
    def create_tsl(
        self,
        position_id: str,
        activate_at: float = 300,
        trailing_distance: float = 100
    ) -> TrailingStopLoss:
        """Create a new TSL for a position."""
        tsl = TrailingStopLoss(activate_at, trailing_distance)
        self._tsl_by_position[position_id] = tsl
        return tsl
    
    def get_tsl(self, position_id: str) -> Optional[TrailingStopLoss]:
        """Get TSL for a position."""
        return self._tsl_by_position.get(position_id)
    
    def remove_tsl(self, position_id: str):
        """Remove TSL for a closed position."""
        if position_id in self._tsl_by_position:
            del self._tsl_by_position[position_id]
    
    def update_all(self, positions: list[dict]) -> dict[str, float]:
        """Update all TSLs and return new stop losses."""
        results = {}
        
        for pos in positions:
            pos_id = pos.get("id")
            if pos_id not in self._tsl_by_position:
                continue
            
            tsl = self._tsl_by_position[pos_id]
            new_sl = tsl.update_stop_loss(
                pos["entry_price"],
                pos["current_price"],
                pos.get("stop_loss", 0)
            )
            results[pos_id] = new_sl
        
        return results