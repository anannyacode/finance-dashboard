"""Sector Heatmap — colour-coded sector index returns."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.stock_data import SECTOR_INDICES, fetch_history, render_sidebar

st.set_page_config(page_title="Sector Heatmap", page_icon="🗺️", layout="wide")
render_sidebar("Sector Heatmap")
st.title("🗺️ Sector Heatmap")

# ── Period selector ────────────────────────────────────────────────
PERIOD_MAP = {"1 Day": "5d", "1 Week": "1mo", "1 Month": "3mo", "3 Months": "6mo"}
# We fetch a slightly longer window so we can compute the return over the
# exact calendar period even when markets are closed.

period_label = st.radio("Period", list(PERIOD_MAP.keys()), horizontal=True)
fetch_period = PERIOD_MAP[period_label]

TRADING_DAYS = {"1 Day": 1, "1 Week": 5, "1 Month": 21, "3 Months": 63}

# ── Fetch returns ──────────────────────────────────────────────────
results: dict[str, float] = {}

with st.spinner("Fetching sector index data…"):
    for name, yf_ticker in SECTOR_INDICES.items():
        hist = fetch_history(yf_ticker, period=fetch_period)
        if hist.empty or len(hist) < 2:
            results[name] = np.nan
            continue
        n = min(TRADING_DAYS[period_label], len(hist) - 1)
        start_price = hist["Close"].iloc[-(n + 1)]
        end_price = hist["Close"].iloc[-1]
        results[name] = ((end_price - start_price) / start_price) * 100

# ── Build heatmap ──────────────────────────────────────────────────
names = list(results.keys())
returns = [round(v, 2) if not np.isnan(v) else None for v in results.values()]

# Arrange into a grid (3 columns)
ncols = 3
nrows = -(-len(names) // ncols)  # ceil division

z, text, hover = [], [], []
for r in range(nrows):
    z_row, t_row, h_row = [], [], []
    for c in range(ncols):
        idx = r * ncols + c
        if idx < len(names):
            val = returns[idx]
            z_row.append(val if val is not None else 0)
            t_row.append(f"{names[idx]}<br>{val:+.2f}%" if val is not None else f"{names[idx]}<br>N/A")
            h_row.append(names[idx])
        else:
            z_row.append(None)
            t_row.append("")
            h_row.append("")
    z.append(z_row)
    text.append(t_row)
    hover.append(h_row)

# Symmetric colour range
max_abs = max((abs(v) for v in results.values() if not np.isnan(v)), default=5)

fig = go.Figure(data=go.Heatmap(
    z=z,
    text=text,
    texttemplate="%{text}",
    textfont={"size": 14},
    colorscale=[[0, "#ef4444"], [0.5, "#334155"], [1, "#22c55e"]],
    zmid=0,
    zmin=-max_abs,
    zmax=max_abs,
    showscale=True,
    colorbar=dict(title="Return %"),
))

fig.update_layout(
    height=350,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#e2e8f0",
    xaxis=dict(visible=False),
    yaxis=dict(visible=False, autorange="reversed"),
    margin=dict(l=10, r=10, t=10, b=10),
)

st.plotly_chart(fig, use_container_width=True)

# ── Table fallback ─────────────────────────────────────────────────
st.subheader("Detailed Returns")
ret_df = pd.DataFrame({"Sector": names, f"Return % ({period_label})": returns})
st.dataframe(ret_df, use_container_width=True, hide_index=True)

st.divider()
st.caption(
    "Sector indices mapped to Yahoo Finance tickers (^NSEBANK, ^CNXIT, etc.). "
    "Data sourced from Yahoo Finance. For educational purposes only."
)
