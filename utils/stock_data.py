"""Helpers for fetching and normalising Yahoo Finance data."""

import yfinance as yf
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Nifty 50 + Nifty Next 50 stocks (NSE suffix)
# ---------------------------------------------------------------------------
NIFTY_STOCKS: list[dict] = [
    # --- Nifty 50 ---
    {"ticker": "RELIANCE.NS", "name": "Reliance Industries", "sector": "Energy"},
    {"ticker": "TCS.NS", "name": "Tata Consultancy Services", "sector": "IT"},
    {"ticker": "HDFCBANK.NS", "name": "HDFC Bank", "sector": "Banking"},
    {"ticker": "ICICIBANK.NS", "name": "ICICI Bank", "sector": "Banking"},
    {"ticker": "INFY.NS", "name": "Infosys", "sector": "IT"},
    {"ticker": "BHARTIARTL.NS", "name": "Bharti Airtel", "sector": "Telecom"},
    {"ticker": "SBIN.NS", "name": "State Bank of India", "sector": "Banking"},
    {"ticker": "LT.NS", "name": "Larsen & Toubro", "sector": "Infrastructure"},
    {"ticker": "HINDUNILVR.NS", "name": "Hindustan Unilever", "sector": "FMCG"},
    {"ticker": "ITC.NS", "name": "ITC", "sector": "FMCG"},
    {"ticker": "KOTAKBANK.NS", "name": "Kotak Mahindra Bank", "sector": "Banking"},
    {"ticker": "AXISBANK.NS", "name": "Axis Bank", "sector": "Banking"},
    {"ticker": "BAJFINANCE.NS", "name": "Bajaj Finance", "sector": "Financial Services"},
    {"ticker": "SUNPHARMA.NS", "name": "Sun Pharmaceutical", "sector": "Pharma"},
    {"ticker": "HCLTECH.NS", "name": "HCL Technologies", "sector": "IT"},
    {"ticker": "MARUTI.NS", "name": "Maruti Suzuki", "sector": "Auto"},
    {"ticker": "M&M.NS", "name": "Mahindra & Mahindra", "sector": "Auto"},
    {"ticker": "ULTRACEMCO.NS", "name": "UltraTech Cement", "sector": "Cement"},
    {"ticker": "NTPC.NS", "name": "NTPC", "sector": "Energy"},
    {"ticker": "ASIANPAINT.NS", "name": "Asian Paints", "sector": "Consumer Goods"},
    {"ticker": "TITAN.NS", "name": "Titan Company", "sector": "Consumer Goods"},
    {"ticker": "NESTLEIND.NS", "name": "Nestlé India", "sector": "FMCG"},
    {"ticker": "POWERGRID.NS", "name": "Power Grid Corp", "sector": "Energy"},
    {"ticker": "TATAMOTORS.NS", "name": "Tata Motors", "sector": "Auto"},
    {"ticker": "BAJAJFINSV.NS", "name": "Bajaj Finserv", "sector": "Financial Services"},
    {"ticker": "ONGC.NS", "name": "ONGC", "sector": "Energy"},
    {"ticker": "ADANIENT.NS", "name": "Adani Enterprises", "sector": "Conglomerate"},
    {"ticker": "WIPRO.NS", "name": "Wipro", "sector": "IT"},
    {"ticker": "TECHM.NS", "name": "Tech Mahindra", "sector": "IT"},
    {"ticker": "JSWSTEEL.NS", "name": "JSW Steel", "sector": "Metals"},
    {"ticker": "COALINDIA.NS", "name": "Coal India", "sector": "Mining"},
    {"ticker": "HINDALCO.NS", "name": "Hindalco Industries", "sector": "Metals"},
    {"ticker": "CIPLA.NS", "name": "Cipla", "sector": "Pharma"},
    {"ticker": "DRREDDY.NS", "name": "Dr. Reddy's Laboratories", "sector": "Pharma"},
    {"ticker": "GRASIM.NS", "name": "Grasim Industries", "sector": "Cement"},
    {"ticker": "HDFCLIFE.NS", "name": "HDFC Life Insurance", "sector": "Insurance"},
    {"ticker": "SBILIFE.NS", "name": "SBI Life Insurance", "sector": "Insurance"},
    {"ticker": "BRITANNIA.NS", "name": "Britannia Industries", "sector": "FMCG"},
    {"ticker": "TATASTEEL.NS", "name": "Tata Steel", "sector": "Metals"},
    {"ticker": "BPCL.NS", "name": "BPCL", "sector": "Energy"},
    {"ticker": "APOLLOHOSP.NS", "name": "Apollo Hospitals", "sector": "Healthcare"},
    {"ticker": "ADANIPORTS.NS", "name": "Adani Ports", "sector": "Infrastructure"},
    {"ticker": "EICHERMOT.NS", "name": "Eicher Motors", "sector": "Auto"},
    {"ticker": "HEROMOTOCO.NS", "name": "Hero MotoCorp", "sector": "Auto"},
    {"ticker": "SHRIRAMFIN.NS", "name": "Shriram Finance", "sector": "Financial Services"},
    {"ticker": "INDUSINDBK.NS", "name": "IndusInd Bank", "sector": "Banking"},
    {"ticker": "TATACONSUM.NS", "name": "Tata Consumer Products", "sector": "FMCG"},
    {"ticker": "BEL.NS", "name": "Bharat Electronics", "sector": "Defence"},
    {"ticker": "TRENT.NS", "name": "Trent", "sector": "Retail"},
    {"ticker": "BAJAJ-AUTO.NS", "name": "Bajaj Auto", "sector": "Auto"},
    # --- Nifty Next 50 ---
    {"ticker": "ABB.NS", "name": "ABB India", "sector": "Capital Goods"},
    {"ticker": "ADANIGREEN.NS", "name": "Adani Green Energy", "sector": "Energy"},
    {"ticker": "ADANIPOWER.NS", "name": "Adani Power", "sector": "Energy"},
    {"ticker": "AMBUJACEM.NS", "name": "Ambuja Cements", "sector": "Cement"},
    {"ticker": "BANKBARODA.NS", "name": "Bank of Baroda", "sector": "Banking"},
    {"ticker": "BOSCHLTD.NS", "name": "Bosch", "sector": "Auto Components"},
    {"ticker": "CANBK.NS", "name": "Canara Bank", "sector": "Banking"},
    {"ticker": "CGPOWER.NS", "name": "CG Power & Industrial Solutions", "sector": "Capital Goods"},
    {"ticker": "CHOLAFIN.NS", "name": "Cholamandalam Investment", "sector": "Financial Services"},
    {"ticker": "DABUR.NS", "name": "Dabur India", "sector": "FMCG"},
    {"ticker": "DIVISLAB.NS", "name": "Divi's Laboratories", "sector": "Pharma"},
    {"ticker": "DMART.NS", "name": "Avenue Supermarts", "sector": "Retail"},
    {"ticker": "DLF.NS", "name": "DLF", "sector": "Realty"},
    {"ticker": "GODREJCP.NS", "name": "Godrej Consumer Products", "sector": "FMCG"},
    {"ticker": "HAL.NS", "name": "Hindustan Aeronautics", "sector": "Defence"},
    {"ticker": "ICICIGI.NS", "name": "ICICI Lombard", "sector": "Insurance"},
    {"ticker": "ICICIPRULI.NS", "name": "ICICI Prudential Life", "sector": "Insurance"},
    {"ticker": "INDIGO.NS", "name": "InterGlobe Aviation", "sector": "Aviation"},
    {"ticker": "IOC.NS", "name": "Indian Oil Corporation", "sector": "Energy"},
    {"ticker": "IRCTC.NS", "name": "IRCTC", "sector": "Travel"},
    {"ticker": "JINDALSTEL.NS", "name": "Jindal Steel & Power", "sector": "Metals"},
    {"ticker": "JSWENERGY.NS", "name": "JSW Energy", "sector": "Energy"},
    {"ticker": "LICI.NS", "name": "Life Insurance Corporation", "sector": "Insurance"},
    {"ticker": "LODHA.NS", "name": "Macrotech Developers", "sector": "Realty"},
    {"ticker": "LTIM.NS", "name": "LTIMindtree", "sector": "IT"},
    {"ticker": "MOTHERSON.NS", "name": "Samvardhana Motherson", "sector": "Auto Components"},
    {"ticker": "NAUKRI.NS", "name": "Info Edge", "sector": "Internet"},
    {"ticker": "OFSS.NS", "name": "Oracle Financial Services", "sector": "IT"},
    {"ticker": "PEL.NS", "name": "Piramal Enterprises", "sector": "Financial Services"},
    {"ticker": "PIDILITIND.NS", "name": "Pidilite Industries", "sector": "Chemicals"},
    {"ticker": "PNB.NS", "name": "Punjab National Bank", "sector": "Banking"},
    {"ticker": "RECLTD.NS", "name": "REC Limited", "sector": "Financial Services"},
    {"ticker": "SHREECEM.NS", "name": "Shree Cement", "sector": "Cement"},
    {"ticker": "SIEMENS.NS", "name": "Siemens India", "sector": "Capital Goods"},
    {"ticker": "TVSMOTOR.NS", "name": "TVS Motor Company", "sector": "Auto"},
    {"ticker": "UNIONBANK.NS", "name": "Union Bank of India", "sector": "Banking"},
    {"ticker": "VBL.NS", "name": "Varun Beverages", "sector": "Beverages"},
    {"ticker": "TORNTPHARM.NS", "name": "Torrent Pharmaceuticals", "sector": "Pharma"},
    {"ticker": "BERGEPAINT.NS", "name": "Berger Paints", "sector": "Consumer Goods"},
    {"ticker": "BHEL.NS", "name": "BHEL", "sector": "Capital Goods"},
    {"ticker": "COLPAL.NS", "name": "Colgate-Palmolive", "sector": "FMCG"},
    {"ticker": "GAIL.NS", "name": "GAIL", "sector": "Energy"},
    {"ticker": "HAVELLS.NS", "name": "Havells India", "sector": "Consumer Durables"},
    {"ticker": "MARICO.NS", "name": "Marico", "sector": "FMCG"},
    {"ticker": "NHPC.NS", "name": "NHPC", "sector": "Energy"},
    {"ticker": "PFC.NS", "name": "Power Finance Corporation", "sector": "Financial Services"},
    {"ticker": "POLYCAB.NS", "name": "Polycab India", "sector": "Capital Goods"},
    {"ticker": "SRF.NS", "name": "SRF", "sector": "Chemicals"},
    {"ticker": "ZYDUSLIFE.NS", "name": "Zydus Lifesciences", "sector": "Pharma"},
    {"ticker": "AUROPHARMA.NS", "name": "Aurobindo Pharma", "sector": "Pharma"},
]

# Sector index proxies on Yahoo Finance (NSE indices)
SECTOR_INDICES: dict[str, str] = {
    "Nifty Bank": "^NSEBANK",
    "Nifty IT": "^CNXIT",
    "Nifty Pharma": "^CNXPHARMA",
    "Nifty Auto": "^CNXAUTO",
    "Nifty FMCG": "^CNXFMCG",
    "Nifty Metal": "^CNXMETAL",
    "Nifty Realty": "^CNXREALTY",
    "Nifty Energy": "^CNXENERGY",
    "Nifty Financial Services": "^CNXFIN",
}


def render_sidebar(page_name: str, show_disclaimer: bool = True) -> None:
    """Render shared branding and navigation in the Streamlit sidebar."""
    st.sidebar.title("📊 Finance Dashboard")
    st.sidebar.caption("By **Anannya Patra Sil**")
    st.sidebar.markdown("PGDM – Finance & Analytics")
    st.sidebar.markdown(f"**{page_name}**")
    st.sidebar.divider()
    st.sidebar.markdown("Navigate using the pages above ↑")
    if show_disclaimer:
        st.sidebar.divider()
        st.sidebar.markdown(
            "_Data sourced from Yahoo Finance. For educational purposes only._"
        )


# ---------------------------------------------------------------------------
# Cached data fetchers
# ---------------------------------------------------------------------------

@st.cache_data(ttl=300, show_spinner=False)
def fetch_stock_info(ticker: str) -> dict:
    """Return yfinance .info dict; empty dict on failure."""
    try:
        return dict(yf.Ticker(ticker).info)
    except Exception:
        return {}


@st.cache_data(ttl=600, show_spinner=False)
def fetch_financials(ticker: str) -> dict[str, pd.DataFrame]:
    """Return income_stmt, balance_sheet, cashflow as DataFrames."""
    try:
        t = yf.Ticker(ticker)
        return {
            "income_stmt": t.income_stmt,
            "balance_sheet": t.balance_sheet,
            "cashflow": t.cashflow,
        }
    except Exception:
        return {"income_stmt": pd.DataFrame(), "balance_sheet": pd.DataFrame(), "cashflow": pd.DataFrame()}


@st.cache_data(ttl=300, show_spinner=False)
def fetch_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Return OHLCV history; empty DataFrame on failure."""
    try:
        return yf.Ticker(ticker).history(period=period)
    except Exception:
        return pd.DataFrame()


def safe_get(info: dict, key: str, default=None):
    """Safely retrieve a value from info, returning default for missing/None."""
    v = info.get(key)
    return v if v is not None else default
