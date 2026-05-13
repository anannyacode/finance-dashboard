"""Stock Screener — filter Nifty 50 / Next 50 stocks."""

import streamlit as st
import pandas as pd
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.stock_data import NIFTY_STOCKS, fetch_stock_info, render_sidebar, safe_get

st.set_page_config(page_title="Stock Screener", page_icon="🔍", layout="wide")
st.title("🔍 Stock Screener")
st.caption("Nifty 50 & Nifty Next 50 — live data from Yahoo Finance")

# ── Filters ────────────────────────────────────────────────────────
sectors = sorted({s["sector"] for s in NIFTY_STOCKS})

render_sidebar("Stock Screener", show_disclaimer=False)

with st.sidebar:
    st.header("Filters")
    sel_sectors = st.multiselect("Sector", sectors, default=sectors)
    pe_range = st.slider("P/E range", 0.0, 200.0, (0.0, 200.0), step=1.0)
    min_roe = st.number_input("Min ROE (%)", value=0.0, step=1.0)
    st.divider()
    st.markdown("_Data sourced from Yahoo Finance. For educational purposes only._")

# ── Fetch & build table ───────────────────────────────────────────
filtered = [s for s in NIFTY_STOCKS if s["sector"] in sel_sectors]

if not filtered:
    st.warning("No stocks match the selected filters.")
    st.stop()

progress = st.progress(0, text="Fetching stock data…")
rows: list[dict] = []

for i, stock in enumerate(filtered):
    info = fetch_stock_info(stock["ticker"])
    progress.progress((i + 1) / len(filtered), text=f"Fetching {stock['name']}…")
    if not info:
        continue

    pe = safe_get(info, "trailingPE")
    roe_val = safe_get(info, "returnOnEquity")
    roe_pct = round(roe_val * 100, 2) if roe_val is not None else None

    # Apply filters
    if pe is not None and not (pe_range[0] <= pe <= pe_range[1]):
        continue
    if roe_pct is not None and roe_pct < min_roe:
        continue

    rows.append({
        "Ticker": stock["ticker"],
        "Name": stock["name"],
        "Sector": stock["sector"],
        "Price (₹)": safe_get(info, "currentPrice") or safe_get(info, "regularMarketPrice"),
        "P/E": round(pe, 2) if pe else None,
        "P/B": round(safe_get(info, "priceToBook", 0), 2) or None,
        "Market Cap (Cr)": round(safe_get(info, "marketCap", 0) / 1e7, 0) if safe_get(info, "marketCap") else None,
        "52W High": safe_get(info, "fiftyTwoWeekHigh"),
        "52W Low": safe_get(info, "fiftyTwoWeekLow"),
        "ROE %": roe_pct,
    })

progress.empty()

if rows:
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.info(f"Showing {len(df)} of {len(filtered)} stocks after filters.")
else:
    st.warning("No stocks returned data matching the current filters.")
