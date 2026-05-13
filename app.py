"""
Financial Analytics Dashboard — Anannya Patra Sil
Landing page & sidebar branding.
"""

import streamlit as st

from utils.stock_data import render_sidebar

st.set_page_config(
    page_title="Financial Analytics Dashboard — Anannya Patra Sil",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar branding ───────────────────────────────────────────────
render_sidebar("Dashboard Home")

# ── Main content ───────────────────────────────────────────────────
st.title("📊 Financial Analytics Dashboard")
st.subheader("Anannya Patra Sil — PGDM Finance & Analytics")

st.markdown(
    """
    Welcome! This dashboard showcases applied financial analytics skills
    using live market data.

    **Pages included:**

    | Page | Description |
    |------|-------------|
    | 🔍 **Stock Screener** | Filter Nifty 50/Next 50 stocks by valuation & profitability metrics |
    | 📈 **Ratio Analyzer** | Deep-dive into a company's financial ratios over time |
    | 💼 **Portfolio Tracker** | Build a virtual portfolio and track real-time P&L |
    | 🗺️ **Sector Heatmap** | Visualise sector-level index returns at a glance |

    Use the **sidebar** to navigate between pages.

    ---
    _Data sourced from Yahoo Finance. For educational purposes only._
    """
)
