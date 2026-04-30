"""
Module: domain.account
Purpose: Financial accounting, balance tracking, and position management.
Dependencies: domain.models, logging
"""

import logging
from domain.models import TradeSide

logger = logging.getLogger(__name__)

class Account:
    """
    Handles financial logic including cash balance and asset holdings.
    
    INVARIANTS:
    - cash >= 0
    - shares >= 0
    """
    
    def __init__(self, initial_cash: float):
        """
        Initialize account with a starting deposit.
        
        Args:
            initial_cash: Starting USD amount.
        """
        self._cash: float = initial_cash
        self._shares: int = 0
        self._avg_price: float = 0.0
        logger.info(f"Account: Initialized with ${initial_cash:,.2f}")

    @property
    def cash(self) -> float:
        return self._cash

    @property
    def shares(self) -> int:
        return self._shares

    @property
    def avg_price(self) -> float:
        return self._avg_price

    def get_equity(self, current_price: float) -> float:
        """Calculates total value: cash + (shares * current_price)."""
        return self._cash + (self._shares * current_price)

    def apply_trade(self, side: TradeSide, quantity: int, price: float) -> None:
        """
        Updates account state based on execution price and quantity.
        
        Args:
            side: BUY or SELL.
            quantity: Number of units.
            price: Execution price.
        """
        if side == TradeSide.BUY:
            total_cost = quantity * price
            if self._cash < total_cost:
                logger.error(f"Account: BUY FAILED. Need ${total_cost:.2f}, have ${self._cash:.2f}")
                raise ValueError("Insufficient funds")
            
            # Calculate new average entry price
            total_shares = self._shares + quantity
            self._avg_price = ((self._shares * self._avg_price) + total_cost) / total_shares
            self._shares = total_shares
            self._cash -= total_cost
            
        elif side == TradeSide.SELL:
            if self._shares < quantity:
                logger.error(f"Account: SELL FAILED. Need {quantity} shares, have {self._shares}")
                raise ValueError("Insufficient shares")
            
            proceeds = quantity * price
            self._shares -= quantity
            self._cash += proceeds
            
            if self._shares == 0:
                self._avg_price = 0.0

        logger.info(
            f"Account: {side.value} {quantity} units @ ${price:.2f}. "
            f"Balance: ${self._cash:,.2f}, Shares: {self._shares}"
        )