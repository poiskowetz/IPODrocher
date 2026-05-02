"""
Module: ui.app
Purpose: Professional trading interface with dynamic Start/Stop button and NYC timing.
Dependencies: streamlit>=1.34.0, pandas, domain, config, adapters
"""

# Standard library
import time
import logging
from datetime import datetime, timedelta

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

# === CONFIGURATION & CONSTANTS ===
logging.basicConfig(level=logging.INFO)
NYC_OFFSET = -4  # Eastern Daylight Time (Fixed offset for NYC)

# === CUSTOM STYLING ===
def apply_custom_styles():
    """Apply custom CSS for green/red trading buttons and clock alignment."""
    st.markdown("""
        <style>
        /* Green Start Button */
        div.stButton > button:first-child[kind="primary"] {
            background-color: #28a745;
            border-color: #28a745;
            color: white;
        }
        /* Red Stop Button */
        div.stButton > button:first-child[kind="secondary"] {
            background-color: #dc3545;
            border-color: #dc3545;
            color: white;
        }
        .nyc-clock {
            text-align: right;
            font-family: 'Courier New', Courier, monospace;
            font-size: 1.1rem;
            font-weight: bold;
        }
        </style>
    """, unsafe_allow_html=True)

# === DIALOGS ===

@st.dialog("Trade Confirmation")
def show_trade_dialog(side: TradeSide):
    """
    Execution dialog with live cost calculation and auto-resume.
    Enforces integer quantities and liquidity checks.
    """
    sim = st.session_state.simulator
    bid, ask = sim.get_current_quotes()
    price = ask if side == TradeSide.BUY else bid
    
    st.write(f"**Action:** :blue[{side.value}] at `${price:.2f}`")
    
    # Validation: Integer, min=1
    qty = st.number_input(
        "Shares to Trade", 
        min_value=1, 
        value=100, 
        step=1, 
        format="%d"
    )
    
    total_val = qty * price
    remaining = sim.account.cash - total_val if side == TradeSide.BUY else sim.account.cash + total_val
    
    col1, col2 = st.columns(2)
    col1.metric("Transaction Total", f"${total_val:,.2f}")
    col2.metric("Projected Balance", f"${remaining:,.2f}")
    
    st.divider()
    
    if st.button("CONFIRM TRADE", use_container_width=True, type="primary"):
        try:
            event = sim.execute_market_order(side, qty)
            # Log transaction in history
            nyc_ts = event.timestamp + timedelta(hours=NYC_OFFSET)
            st.session_state.history.append({
                "NYC Time": nyc_ts.strftime("%Y-%m-%d %H:%M:%S"),
                "Side": event.side.value,
                "Price": f"${event.price:.2f}",
                "Qty": event.quantity,
                "Total": f"${(event.price * event.quantity):,.2f}"
            })
            # AUTO RESUME execution
            sim.clock.resume()
            st.rerun()
        except ValueError as e:
            st.error(f"Execution Error: {e}")

@st.dialog("Session Summary")
def show_summary_dialog():
    """Summary displayed upon stopping the session."""
    sim = st.session_state.simulator
    bid, _ = sim.get_current_quotes()
    equity = sim.account.get_equity(bid)
    
    initial = st.session_state.start_capital
    pnl = equity - initial
    pnl_pct = (pnl / initial) * 100
    
    st.header("Performance Results")
    st.write(f"Trader: **{st.session_state.nickname}**")
    
    c1, c2 = st.columns(2)
    c1.metric("Final Equity", f"${equity:,.2f}")
    c2.metric("Net Profit/Loss", f"${pnl:,.2f}", f"{pnl_pct:.2f}%")
    
    st.divider()
    if st.button("Continue Current Session", use_container_width=True):
        st.rerun()
    
    if st.button("Try Another Asset (Exit)", use_container_width=True, type="secondary"):
        st.session_state.is_running = False
        st.session_state.simulator = None
        st.rerun()

# === HELPERS ===

def initialize_simulator(ticker, deposit, nick):
    """Factory to setup session state and logic objects."""
    storage = FileStorageAdapter(config.DATA_DIR)
    loader = CsvDataLoader(storage.get_file_path_for_ticker(ticker))
    market_data = loader.load(ticker)
    
    sim = TradingSimulator(
        market_data=market_data,
        initial_deposit=deposit,
        quotes_provider=FixedSpreadModel(config.DEFAULT_SPREAD_RATE),
        session_id=str(int(time.time()))
    )
    
    st.session_state.simulator = sim
    st.session_state.nickname = nick
    st.session_state.start_capital = deposit
    st.session_state.history = []
    st.session_state.is_running = True
    sim.clock.resume()

# === MAIN INTERFACE ===

def main():
    st.set_page_config(page_title="IPO Drocher Terminal", layout="wide")
    apply_custom_styles()

    # Session State Management
    if "is_running" not in st.session_state:
        st.session_state.is_running = False
        st.session_state.simulator = None
        st.session_state.nickname = "Trader"

    # 1. HEADER (Trader Info & NYC Clock)
    head_left, head_right = st.columns([1, 1])
    head_left.markdown(f"👤 **Trader:** `{st.session_state.nickname}`")

    # 2. SIDEBAR (One-button Control)
    with st.sidebar:
        st.header("Terminal Setup")
        
        if not st.session_state.is_running:
            # Config mode
            nick = st.text_input("Trader Nickname", value=st.session_state.nickname)
            storage = FileStorageAdapter(config.DATA_DIR)
            tickers = storage.get_available_tickers()
            selected = st.selectbox("IPO Asset", options=tickers)
            deposit = st.number_input("Starting Balance", value=10000.0, step=500.0)
            
            st.divider()
            if st.button("🚀 START TRADING", type="primary", use_container_width=True):
                initialize_simulator(selected, deposit, nick)
                st.rerun()
        else:
            # Active mode
            st.info(f"Asset: {st.session_state.simulator._data.ticker}")
            if st.button("🛑 STOP TRADING", type="secondary", use_container_width=True):
                st.session_state.simulator.clock.pause()
                show_summary_dialog()

    # 3. TRADING DASHBOARD
    if st.session_state.is_running and st.session_state.simulator:
        sim = st.session_state.simulator
        
        # NYC Time: UTC - 4 hours
        raw_ts = sim._data.timestamps[sim.clock.current_index]
        nyc_dt = pd.to_datetime(raw_ts) + timedelta(hours=NYC_OFFSET)
        head_right.markdown(
            f"<div class='nyc-clock'>NYC: {nyc_dt.strftime('%Y-%m-%d %H:%M:%S')}</div>", 
            unsafe_allow_html=True
        )

        # Financial Metrics
        bid, ask = sim.get_current_quotes()
        equity = sim.account.get_equity(bid)
        
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        m_col1.metric("BID", f"${bid:.2f}")
        m_col2.metric("ASK", f"${ask:.2f}")
        m_col3.metric("CASH", f"${sim.account.cash:,.2f}")
        m_col4.metric("EQUITY", f"${equity:,.2f}")

        # Position Dashboard
        st.divider()
        p1, p2, p3 = st.columns(3)
        p1.metric("POSITION (SHARES)", f"{sim.account.shares}")
        p2.metric("AVG ENTRY PRICE", f"${sim.account.avg_price:.2f}")
        p3.metric("TIME UNTIL END", sim.clock.get_time_remaining(sim._data.timestamps))

        # Trading Controls
        st.markdown("---")
        b_buy, b_sell, b_pause = st.columns([1, 1, 1])
        
        if b_buy.button("BUY", type="primary", use_container_width=True):
            sim.clock.pause()
            show_trade_dialog(TradeSide.BUY)
            
        if b_sell.button("SELL", use_container_width=True):
            sim.clock.pause()
            show_trade_dialog(TradeSide.SELL)
            
        # Pause/Resume Toggle
        label = "RESUME ▶️" if sim.clock.is_paused else "PAUSE ⏸️"
        if b_pause.button(label, use_container_width=True):
            if sim.clock.is_paused: sim.clock.resume()
            else: sim.clock.pause()
            st.rerun()

        # Transaction Log
        st.subheader("📜 Transaction Log (NYC Time)")
        if st.session_state.history:
            st.table(pd.DataFrame(st.session_state.history).tail(5))
        else:
            st.info("No trades executed yet.")

        # Real-time Tick Loop
        if not sim.clock.is_paused:
            time.sleep(0.1) # Frequency of UI updates
            if sim.clock.tick():
                st.rerun()
            else:
                st.warning("Grade Period Ended.")
                sim.clock.pause()
                st.rerun()
    else:
        st.info("Configure your session in the sidebar and click 'START TRADING'.")

if __name__ == "__main__":
    main()