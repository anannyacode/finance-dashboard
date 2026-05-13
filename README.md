# Financial Analytics Dashboard — Anannya Patra Sil

A multi-page **Streamlit** dashboard for financial analysis, built as a
PGDM Finance & Analytics portfolio project. It includes a hardcoded
100-stock Nifty 50 + Nifty Next 50 universe for screening workflows.

## Pages

| Page | What it does |
|------|--------------|
| **Stock Screener** | Filter Nifty 50 / Next 50 stocks by P/E, ROE, sector |
| **Ratio Analyzer** | Deep-dive profitability, liquidity, leverage & valuation ratios |
| **Portfolio Tracker** | Track a virtual portfolio with real-time P&L and charts |
| **Sector Heatmap** | Colour-coded sector index returns across time periods |

## Quick Start

```bash
# 1. Create a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip3 install -r requirements.txt

# 3. Run the dashboard
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Project Structure

```
dashboard/
├── app.py                    # Landing page & sidebar branding
├── pages/
│   ├── 1_Stock_Screener.py
│   ├── 2_Ratio_Analyzer.py
│   ├── 3_Portfolio_Tracker.py
│   └── 4_Sector_Heatmap.py
├── utils/
│   ├── __init__.py
│   ├── stock_data.py         # yfinance helpers, ticker lists, caching
│   └── calculations.py       # Financial ratio calculations
├── .streamlit/
│   └── config.toml           # Dark theme configuration
├── requirements.txt
└── README.md
```

## Data Sources

All market data is fetched live from **Yahoo Finance** via the
[yfinance](https://github.com/ranaroussi/yfinance) library.

> **Disclaimer:** Data is for educational purposes only and should not be
> used as investment advice.

## Tech Stack

- Python 3.11+
- Streamlit ≥ 1.30
- yfinance ≥ 0.2.30
- Plotly ≥ 5.18
- Pandas / NumPy
