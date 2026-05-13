"""Ratio Analyzer — deep-dive financial ratios for any NSE stock."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.stock_data import fetch_stock_info, fetch_financials, render_sidebar, safe_get
from utils.calculations import (
    gross_margin, ebitda_margin, net_profit_margin, roe, roce,
    current_ratio, quick_ratio, debt_to_equity, interest_coverage,
    metric_color,
)

st.set_page_config(page_title="Ratio Analyzer", page_icon="📈", layout="wide")
render_sidebar("Ratio Analyzer")
st.title("📈 Ratio Analyzer")

# ── Input ──────────────────────────────────────────────────────────
ticker = st.text_input("Enter NSE ticker (e.g. RELIANCE.NS)", value="RELIANCE.NS").strip().upper()
if not ticker:
    st.stop()

with st.spinner("Fetching data…"):
    info = fetch_stock_info(ticker)
    fins = fetch_financials(ticker)

income = fins.get("income_stmt", pd.DataFrame())
balance = fins.get("balance_sheet", pd.DataFrame())

if income.empty and balance.empty:
    st.error(f"Could not retrieve financial statements for **{ticker}**. Check the ticker and try again.")
    st.stop()

st.subheader(safe_get(info, "longName", ticker))

# ── Helpers ────────────────────────────────────────────────────────
num_periods = min(5, income.shape[1] if not income.empty else 0,
                  balance.shape[1] if not balance.empty else 0)
if num_periods == 0:
    st.warning("Insufficient annual data to compute ratios.")
    st.stop()

col_positions = list(range(num_periods - 1, -1, -1))
years = [
    str(income.columns[i].year) if hasattr(income.columns[i], "year") else str(i)
    for i in col_positions
]


def _build_series(fn, *dfs):
    vals = []
    for col_idx in col_positions:
        try:
            vals.append(round(fn(*dfs, col=col_idx), 2))
        except Exception:
            vals.append(np.nan)
    return vals


# ── Compute ratios ─────────────────────────────────────────────────
profitability = {
    "Gross Margin %": _build_series(gross_margin, income),
    "EBITDA Margin %": _build_series(ebitda_margin, income),
    "Net Profit Margin %": _build_series(net_profit_margin, income),
    "ROE %": _build_series(roe, income, balance),
    "ROCE %": _build_series(roce, income, balance),
}

liquidity = {
    "Current Ratio": _build_series(current_ratio, balance),
    "Quick Ratio": _build_series(quick_ratio, balance),
}

leverage = {
    "Debt/Equity": _build_series(debt_to_equity, balance),
    "Interest Coverage": _build_series(interest_coverage, income),
}

# Valuation from info (single point)
valuation = {
    "P/E": safe_get(info, "trailingPE"),
    "P/B": safe_get(info, "priceToBook"),
    "EV/EBITDA": safe_get(info, "enterpriseToEbitda"),
}


# ── Display helpers ────────────────────────────────────────────────
def _color_badge(name: str, val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    c = metric_color(name, val)
    emoji = {"green": "🟢", "orange": "🟡", "red": "🔴"}.get(c, "⚪")
    return f"{emoji} {val:.2f}"


def _trend_chart(title: str, data: dict[str, list[float]]):
    fig = go.Figure()
    for label, vals in data.items():
        fig.add_trace(
            go.Scatter(
                name=label,
                x=years,
                y=vals,
                mode="lines+markers",
                line={"width": 3},
            )
        )
    fig.update_layout(
        title=title,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0",
        height=350,
        legend_orientation="h",
    )
    st.plotly_chart(fig, use_container_width=True)


def _comparison_chart(title: str, data: dict[str, list[float]]):
    latest = {label: vals[-1] if vals else np.nan for label, vals in data.items()}
    fig = go.Figure(
        go.Bar(
            x=list(latest.keys()),
            y=list(latest.values()),
            marker_color="#14b8a6",
            text=["N/A" if np.isnan(v) else f"{v:.2f}" for v in latest.values()],
            textposition="outside",
        )
    )
    fig.update_layout(
        title=title,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e2e8f0",
        height=350,
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)


# ── Profitability ──────────────────────────────────────────────────
st.markdown("### Profitability")
cols = st.columns(len(profitability))
for col, (name, vals) in zip(cols, profitability.items()):
    col.metric(name, _color_badge(name, vals[-1] if vals else np.nan))

trend_col, compare_col = st.columns(2)
with trend_col:
    _trend_chart("Profitability Trends", profitability)
with compare_col:
    _comparison_chart("Latest Profitability Snapshot", profitability)

# ── Liquidity ──────────────────────────────────────────────────────
st.markdown("### Liquidity")
cols = st.columns(len(liquidity))
for col, (name, vals) in zip(cols, liquidity.items()):
    col.metric(name, _color_badge(name, vals[-1] if vals else np.nan))

trend_col, compare_col = st.columns(2)
with trend_col:
    _trend_chart("Liquidity Trends", liquidity)
with compare_col:
    _comparison_chart("Latest Liquidity Snapshot", liquidity)

# ── Leverage ───────────────────────────────────────────────────────
st.markdown("### Leverage")
cols = st.columns(len(leverage))
for col, (name, vals) in zip(cols, leverage.items()):
    col.metric(name, _color_badge(name, vals[-1] if vals else np.nan))

trend_col, compare_col = st.columns(2)
with trend_col:
    _trend_chart("Leverage Trends", leverage)
with compare_col:
    _comparison_chart("Latest Leverage Snapshot", leverage)

# ── Valuation snapshot ─────────────────────────────────────────────
st.markdown("### Valuation (Current)")
cols = st.columns(3)
for col, (name, val) in zip(cols, valuation.items()):
    display = f"{val:.2f}" if val is not None else "N/A"
    col.metric(name, display)

st.divider()
st.caption("Data sourced from Yahoo Finance. For educational purposes only.")
