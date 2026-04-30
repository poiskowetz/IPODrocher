"""
Module: ui.app
Purpose: Final assembly of the IPO Drocher simulator with real-time game loop.
Dependencies: streamlit, pandas, time, domain, adapters, config
"""

# Standard library
import time
import logging
from datetime import datetime

# Third party
import streamlit as st
import pandas as pd

# Local
from config.config import config
from adapters.file_storage_adapter import FileStorageAdapter
from adapters.data_loader import CsvDataLoader
from domain.trading_engine import TradingSimulator
from domain.spread_model import FixedSpreadModel
from domain.models import TradeSide

# === LOGGING SETUP ===
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# === HELPER FUNCTIONS ===
def initialize_new_session(ticker: str, deposit: float) -> TradingSimulator:
    """
    Creates a fresh simulator instance with all dependencies.
    """
    storage = FileStorageAdapter(config.DATA_DIR)
    file_path = storage.get_file_path_for_ticker(ticker)
    
    loader = CsvDataLoader(file_path)
    market_data = loader.load(ticker)
    
    # Use config-based spread rate
    spread_model = FixedSpreadModel(config.DEFAULT_SPREAD_RATE)
    
    session_id = f"session_{int(time.time())}"
    
    return TradingSimulator(
        market_data=market_data,
        initial_deposit=deposit,
        quotes_provider=spread_model,
        session_id=session_id
    )

# === UI COMPONENTS ===
def render_header():
    """Renders the top branding area."""
    st.title("🚀 IPO Drocher: Trading Simulator")
    st.markdown("---")

def render_metrics(sim: TradingSimulator):
    """Displays current financial status."""
    bid, ask = sim.get_current_quotes()
    equity = sim.account.get_equity(bid)
    pnl = equity - config.DEFAULT_DEPOSIT # Simplified PnL
    
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    
    m_col1.metric("BID", f"${bid:.2f}")
    m_col2.metric("ASK", f"${ask:.2f}")
    m_col3.metric("CASH", f"${sim.account.cash:,.2f}")
    m_col4.metric("EQUITY", f"${equity:,.2f}", delta=f"{pnl:.2f}")
    
    st.divider()
    
    p_col1, p_col2, p_col3 = st.columns(3)
    p_col1.metric("SHARES HELD", f"{sim.account.shares}")
    p_col2.metric("AVG ENTRY", f"${sim.account.avg_price:.2f}")
    
    # Calculate unrealized PnL %
    if sim.account.shares > 0:
        upnl = (bid - sim.account.avg_price) / sim.account.avg_price * 100
        p_col3.metric("UNREALIZED PnL", f"{upnl:.2f}%")
    else:
        p_col3.metric("UNREALIZED PnL", "0.00%")

# === MAIN APPLICATION LOGIC ===
def main():
    render_header()
    
    # 1. State Initialization
    if "simulator" not in st.session_state:
        st.session_state.simulator = None
        st.session_state.is_running = False

    # 2. Sidebar: Configuration & Controls
    with st.sidebar:
        st.header("Session Setup")
        
        # Scanner for available files
        storage = FileStorageAdapter(config.DATA_DIR)
        tickers = storage.get_available_tickers()
        
        selected_ticker = st.selectbox("Asset", options=tickers)
        deposit = st.number_input("Starting Capital", value=config.DEFAULT_DEPOSIT)
        
        if st.button("Initialize Simulator", use_container_width=True):
            st.session_state.simulator = initialize_new_session(selected_ticker, deposit)
            st.session_state.is_running = True
            st.rerun()

        if st.session_state.simulator:
            st.markdown("---")
            st.header("Controls")
            
            # Pause/Resume Toggle
            clock = st.session_state.simulator.clock
            label = "RESUME ⏩" if clock.is_paused else "PAUSE ⏸️"
            if st.button(label, use_container_width=True):
                if clock.is_paused:
                    clock.resume()
                else:
                    clock.pause()
                st.rerun()

    # 3. Game Area
    if st.session_state.simulator:
        sim = st.session_state.simulator
        
        render_metrics(sim)
        
        # Order Execution Buttons
        o_col1, o_col2 = st.columns(2)
        
        with o_col1:
            if st.button("BUY 100 SHARES", type="primary", use_container_width=True):
                sim.execute_market_order(TradeSide.BUY, 100)
                st.toast("Order Executed: BUY 100", icon="🛒")
                
        with o_col2:
            if st.button("SELL 100 SHARES", type="secondary", use_container_width=True):
                try:
                    sim.execute_market_order(TradeSide.SELL, 100)
                    st.toast("Order Executed: SELL 100", icon="💰")
                except ValueError as e:
                    st.error(f"Execution Error: {e}")

        # Visualization Placeholder
        st.info(f"Simulation Index: {sim.clock.current_index} / {len(sim._data.timestamps)}")
        
        # 4. Simulation Loop (The Tick Engine)
        if not sim.clock.is_paused:
            # Acceleration control
            # 1 real second = config.TIME_ACCELERATION simulated seconds (minutes)
            # For 60x acceleration, we sleep 1 second per 60 ticks? No, usually per 1 tick.
            # Simplified: 1 tick per 0.1 seconds for smooth UI
            time.sleep(0.1) 
            
            if sim.clock.tick():
                st.rerun()
            else:
                st.success("Simulation Complete: Market data exhausted.")
                sim.clock.pause()
    else:
        st.warning("Please configure your session in the sidebar and click 'Initialize'.")

if __name__ == "__main__":
    main()