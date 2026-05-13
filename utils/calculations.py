"""Financial ratio calculations with safe handling of missing data."""

import numpy as np
import pandas as pd


def _safe_div(num, den):
    """Return num/den or NaN when division is impossible."""
    try:
        if den is None or den == 0 or np.isnan(den):
            return np.nan
        if num is None or np.isnan(num):
            return np.nan
        return num / den
    except (TypeError, ValueError):
        return np.nan


def _row_val(df: pd.DataFrame, labels: list[str], col_idx: int = 0):
    """Try multiple row labels and return the first match for a given column."""
    if df.empty:
        return np.nan
    for lbl in labels:
        if lbl in df.index:
            try:
                return df.loc[lbl].iloc[col_idx]
            except (IndexError, KeyError):
                continue
    return np.nan


# ---------------------------------------------------------------------------
# Profitability
# ---------------------------------------------------------------------------

def gross_margin(income: pd.DataFrame, col: int = 0) -> float:
    revenue = _row_val(income, ["Total Revenue", "Operating Revenue"], col)
    cogs = _row_val(income, ["Cost Of Revenue", "Cost Of Goods Sold"], col)
    return _safe_div(revenue - cogs, revenue) * 100 if not (np.isnan(revenue) or np.isnan(cogs)) else np.nan


def ebitda_margin(income: pd.DataFrame, col: int = 0) -> float:
    ebitda = _row_val(income, ["EBITDA", "Normalized EBITDA"], col)
    revenue = _row_val(income, ["Total Revenue", "Operating Revenue"], col)
    return _safe_div(ebitda, revenue) * 100


def net_profit_margin(income: pd.DataFrame, col: int = 0) -> float:
    net = _row_val(income, ["Net Income", "Net Income Common Stockholders"], col)
    revenue = _row_val(income, ["Total Revenue", "Operating Revenue"], col)
    return _safe_div(net, revenue) * 100


def roe(income: pd.DataFrame, balance: pd.DataFrame, col: int = 0) -> float:
    net = _row_val(income, ["Net Income", "Net Income Common Stockholders"], col)
    equity = _row_val(balance, ["Stockholders Equity", "Total Stockholder Equity",
                                 "Stockholders' Equity", "Common Stock Equity"], col)
    return _safe_div(net, equity) * 100


def roce(income: pd.DataFrame, balance: pd.DataFrame, col: int = 0) -> float:
    ebit = _row_val(income, ["EBIT", "Operating Income"], col)
    total_assets = _row_val(balance, ["Total Assets"], col)
    current_liab = _row_val(balance, ["Current Liabilities", "Total Current Liabilities",
                                       "Current Debt And Capital Lease Obligation"], col)
    capital_employed = total_assets - current_liab if not (np.isnan(total_assets) or np.isnan(current_liab)) else np.nan
    return _safe_div(ebit, capital_employed) * 100


# ---------------------------------------------------------------------------
# Liquidity
# ---------------------------------------------------------------------------

def current_ratio(balance: pd.DataFrame, col: int = 0) -> float:
    ca = _row_val(balance, ["Current Assets", "Total Current Assets"], col)
    cl = _row_val(balance, ["Current Liabilities", "Total Current Liabilities"], col)
    return _safe_div(ca, cl)


def quick_ratio(balance: pd.DataFrame, col: int = 0) -> float:
    ca = _row_val(balance, ["Current Assets", "Total Current Assets"], col)
    inv = _row_val(balance, ["Inventory"], col)
    cl = _row_val(balance, ["Current Liabilities", "Total Current Liabilities"], col)
    inv = inv if not np.isnan(inv) else 0
    return _safe_div(ca - inv, cl) if not np.isnan(ca) else np.nan


# ---------------------------------------------------------------------------
# Leverage
# ---------------------------------------------------------------------------

def debt_to_equity(balance: pd.DataFrame, col: int = 0) -> float:
    debt = _row_val(balance, ["Total Debt", "Long Term Debt", "Total Non Current Liabilities Net Minority Interest"], col)
    equity = _row_val(balance, ["Stockholders Equity", "Total Stockholder Equity",
                                 "Common Stock Equity"], col)
    return _safe_div(debt, equity)


def interest_coverage(income: pd.DataFrame, col: int = 0) -> float:
    ebit = _row_val(income, ["EBIT", "Operating Income"], col)
    interest = _row_val(income, ["Interest Expense", "Interest Expense Non Operating",
                                  "Net Interest Income"], col)
    interest = abs(interest) if not np.isnan(interest) else np.nan
    return _safe_div(ebit, interest)


# ---------------------------------------------------------------------------
# Colour coding helper
# ---------------------------------------------------------------------------

THRESHOLDS: dict[str, tuple[float, float]] = {
    "Gross Margin %": (20, 40),
    "EBITDA Margin %": (10, 25),
    "Net Profit Margin %": (5, 15),
    "ROE %": (10, 20),
    "ROCE %": (10, 20),
    "Current Ratio": (1.0, 2.0),
    "Quick Ratio": (0.8, 1.5),
    "Debt/Equity": (1.5, 0.5),   # inverted – lower is better
    "Interest Coverage": (2.0, 5.0),
}


def metric_color(name: str, value: float) -> str:
    """Return 'green', 'orange', or 'red' based on thresholds."""
    if np.isnan(value):
        return "gray"
    bounds = THRESHOLDS.get(name)
    if bounds is None:
        return "gray"
    low, high = bounds
    if name == "Debt/Equity":
        # lower is better
        if value <= high:
            return "green"
        elif value <= low:
            return "orange"
        return "red"
    if value >= high:
        return "green"
    elif value >= low:
        return "orange"
    return "red"
