"""
Module: domain.models
Purpose: Core domain models and DTOs for the trading simulator.
Dependencies: numpy, dataclasses
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import numpy as np

class TradeSide(Enum):
    """Enumeration for trade directions."""
    BUY = "BUY"
    SELL = "SELL"

@dataclass(frozen=True)
class CandleRow:
    """
    Represents a single OHLC candle with validation logic.
    
    INVARIANTS:
    - High must be the maximum price in the set.
    - Low must be the minimum price in the set.
    """
    timestamp: datetime
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: float
    n_trades: int

    def __post_init__(self):
        """Validates OHLC relationship consistency."""
        if not (self.low_price <= self.open_price <= self.high_price):
            raise ValueError(f"Open price {self.open_price} outside High-Low range")
        if not (self.low_price <= self.close_price <= self.high_price):
            raise ValueError(f"Close price {self.close_price} outside High-Low range")

@dataclass(frozen=True)
class MarketData:
    """
    Fast, memory-resident storage for historical price data.
    Uses NumPy arrays for vectorized performance.
    """
    ticker: str
    timestamps: np.ndarray  # datetime64[ns]
    opens: np.ndarray       # float64
    highs: np.ndarray
    lows: np.ndarray
    closes: np.ndarray
    volumes: np.ndarray

@dataclass(frozen=True)
class TradeEvent:
    """
    Immutable record of a completed trade transaction.
    """
    event_id: str
    session_id: str
    timestamp: datetime
    ticker: str
    side: TradeSide
    price: float
    quantity: int
    commission: float

@dataclass(frozen=True)
class Position:
    """
    Represents a current holding in the portfolio.
    
    INVARIANTS:
    - quantity must be non-negative.
    """
    ticker: str
    quantity: int
    average_entry_price: float

    def __post_init__(self):
        if self.quantity < 0:
            raise ValueError("Position quantity cannot be negative")

    def calculate_unrealized_pnl(self, current_price: float) -> float:
        """Calculates profit or loss based on a new price point."""
        price_diff = current_price - self.average_entry_price
        return price_diff * self.quantity