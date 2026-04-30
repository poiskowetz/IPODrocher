"""
Module: domain.spread_model
Purpose: Logic for calculating Bid/Ask quotes from market prices
Dependencies: typing_extensions
"""

from typing import Protocol, Tuple

class QuotesProvider(Protocol):
    """
    Interface contract for quote calculation.
    Implementations determine the spread strategy.
    """
    def get_quotes(self, mid_price: float) -> Tuple[float, float]:
        """Returns (bid, ask) tuple"""
        ...

class FixedSpreadModel:
    """
    Simple spread model using a fixed percentage of the mid price.
    
    INVARIANTS:
    - spread_rate > 0
    """
    def __init__(self, spread_rate: float):
        if spread_rate < 0:
            raise ValueError("Spread rate must be positive")
        self._spread_rate = spread_rate

    def get_quotes(self, mid_price: float) -> Tuple[float, float]:
        """
        Calculate Bid and Ask.
        
        Args:
            mid_price: The reference market price (usually Close)
            
        Returns:
            (bid, ask) where bid < mid < ask
        """
        half_spread = mid_price * (self._spread_rate / 2)
        bid = mid_price - half_spread
        ask = mid_price + half_spread
        return (bid, ask)