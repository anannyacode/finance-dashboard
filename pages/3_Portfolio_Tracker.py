"""Portfolio Tracker — virtual portfolio with real-time P&L."""

import streamlit as st
import pandas as pd
import plotly.express as px
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.stock_data import fetch_stock_info, render_sidebar, safe_get

st.set_page_config(page_title="Portfolio Tracker", page_icon="💼", layout="wide")
render_sidebar("Portfolio Tracker", show_disclaimer=False)
st.title("💼 Portfolio Tracker")

# ── Session state ──────────────────────────────────────────────────
if "holdings" not in st.session_state:
    st.session_state.holdings: list[dict] = []

# ── Add holding form ───────────────────────────────────────────────
with st.sidebar:
    st.header("Add Holding")
    with st.form("add_holding", clear_on_submit=True):
        ticker = st.text_input("Ticker (e.g. TCS.NS)").strip().upper()
        qty = st.number_input("Quantity", min_value=1, value=1, step=1)
        buy_price = st.number_input("Buy Price (₹)", min_value=0.01, value=100.0, step=0.5)
        submitted = st.form_submit_button("Add to Portfolio")
        if submitted and ticker:
            st.session_state.holdings.append(
                {"ticker": ticker, "qty": int(qty), "buy_price": float(buy_price)}
            )
            st.success(f"Added {ticker}")

    st.divider()
    if st.button("Clear Portfolio"):
        st.session_state.holdings = []
        st.rerun()
    st.divider()
    st.markdown("_Data sourced from Yahoo Finance. For educational purposes only._")

holdings = st.session_state.holdings

if not holdings:
    st.info("Add stocks using the sidebar form to start tracking your portfolio.")
    st.stop()

# ── Fetch current prices ──────────────────────────────────────────
rows: list[dict] = []
errors: list[str] = []

for h in holdings:
    info = fetch_stock_info(h["ticker"])
    cmp = safe_get(info, "currentPrice") or safe_get(info, "regularMarketPrice")
    sector = safe_get(info, "sector", "Unknown")
    if cmp is None:
        errors.append(h["ticker"])
        continue

    invested = h["qty"] * h["buy_price"]
    current = h["qty"] * cmp
    pnl = current - invested
    pnl_pct = (pnl / invested) * 100 if invested else 0

    rows.append({
        "Ticker": h["ticker"],
        "Sector": sector,
        "Qty": h["qty"],
        "Buy Price": h["buy_price"],
        "CMP (₹)": round(cmp, 2),
        "Invested (₹)": round(invested, 2),
        "Current (₹)": round(current, 2),
        "P&L (₹)": round(pnl, 2),
        "P&L %": round(pnl_pct, 2),
    })

if errors:
    st.warning(f"Could not fetch price for: {', '.join(errors)}")

if not rows:
    st.error("No holdings returned valid prices.")
    st.stop()

df = pd.DataFrame(rows)

# ── Summary metrics ────────────────────────────────────────────────
total_invested = df["Invested (₹)"].sum()
total_current = df["Current (₹)"].sum()
total_pnl = total_current - total_invested
overall_ret = (total_pnl / total_invested) * 100 if total_invested else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Invested", f"₹{total_invested:,.0f}")
c2.metric("Current Value", f"₹{total_current:,.0f}")
c3.metric("Total P&L", f"₹{total_pnl:,.0f}")
c4.metric("Overall Return", f"{overall_ret:+.2f}%")

# ── Holdings table ─────────────────────────────────────────────────
st.subheader("Holdings")
st.dataframe(df, use_container_width=True, hide_index=True)

# ── Remove holding ─────────────────────────────────────────────────
if len(holdings) > 0:
    remove_idx = st.selectbox(
        "Remove a holding",
        options=range(len(holdings)),
        format_func=lambda i: f"{holdings[i]['ticker']} (qty {holdings[i]['qty']})",
    )
    if st.button("Remove Selected"):
        st.session_state.holdings.pop(remove_idx)
        st.rerun()

# ── Charts ─────────────────────────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Sector Allocation")
    sector_df = df.groupby("Sector")["Current (₹)"].sum().reset_index()
    fig_pie = px.pie(sector_df, names="Sector", values="Current (₹)",
                     hole=0.4, color_discrete_sequence=px.colors.qualitative.Set2)
    fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0")
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    st.subheader("Stock-wise P&L")
    color = ["#22c55e" if v >= 0 else "#ef4444" for v in df["P&L (₹)"]]
    fig_bar = px.bar(df, x="Ticker", y="P&L (₹)", text="P&L %",
                     color="P&L (₹)", color_continuous_scale=["#ef4444", "#22c55e"])
    fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#e2e8f0", showlegend=False)
    st.plotly_chart(fig_bar, use_container_width=True)
