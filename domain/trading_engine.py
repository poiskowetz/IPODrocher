"""
Module: domain.trading_engine
Purpose: Orchestrates the simulation by connecting data, clock, and account.
Dependencies: domain.models, domain.clock, domain.account, domain.spread_model, uuid, datetime
"""

import uuid
from datetime import datetime
import logging

# Local
from domain.models import MarketData, TradeEvent, TradeSide
from domain.clock import SimulationClock
from domain.account import Account
from domain.spread_model import QuotesProvider

logger = logging.getLogger(__name__)

class TradingSimulator:
    """
    Main entry point for the simulation logic.
    Combines time progression with financial execution.
    """
    
    def __init__(
        self, 
        market_data: MarketData, 
        initial_deposit: float, 
        quotes_provider: QuotesProvider,
        session_id: str
    ):
        """
        Compose simulation modules through dependency injection.
        """
        self._data = market_data
        self._quotes_provider = quotes_provider
        self._session_id = session_id
        
        # Internal components (Delegation)
        self.clock = SimulationClock(len(market_data.timestamps))
        self.account = Account(initial_deposit)
        
        logger.info(f"Simulator: Session {session_id} created for {market_data.ticker}")

    def get_current_quotes(self) -> tuple[float, float]:
        """Calculates current bid and ask prices from market data."""
        current_mid = self._data.closes[self.clock.current_index]
        return self._quotes_provider.get_quotes(current_mid)

    def execute_market_order(self, side: TradeSide, quantity: int) -> TradeEvent:
        """
        Handles market order logic and generates a trade record.
        
        Returns:
            TradeEvent for persistence and logging.
        """
        bid, ask = self.get_current_quotes()
        execution_price = ask if side == TradeSide.BUY else bid
        
        # Delegate state change to account
        self.account.apply_trade(side, quantity, execution_price)
        
        # Create immutable event record
        event = TradeEvent(
            event_id=str(uuid.uuid4()),
            session_id=self._session_id,
            timestamp=datetime.fromtimestamp(
                self._data.timestamps[self.clock.current_index].astype(int) / 1e9
            ),
            ticker=self._data.ticker,
            side=side,
            price=execution_price,
            quantity=quantity,
            commission=0.0
        )
        
        return event