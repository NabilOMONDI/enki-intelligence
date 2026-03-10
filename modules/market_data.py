"""
enki/modules/market_data.py
Fetches price, fundamentals, and financials via yfinance.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def get_price_history(ticker: str, period: str = "6mo") -> pd.DataFrame:
    """Returns OHLCV dataframe for the given ticker and period."""
    try:
        t = yf.Ticker(ticker)
        df = t.history(period=period)
        df.index = pd.to_datetime(df.index)
        return df
    except Exception as e:
        return pd.DataFrame()


def get_fundamentals(ticker: str) -> dict:
    """Returns key fundamental metrics as a flat dict."""
    try:
        t = yf.Ticker(ticker)
        info = t.info

        def safe(key, default="N/A"):
            val = info.get(key, default)
            if val is None:
                return default
            return val

        return {
            "name": safe("longName", ticker.upper()),
            "sector": safe("sector"),
            "industry": safe("industry"),
            "market_cap": safe("marketCap"),
            "pe_ratio": safe("trailingPE"),
            "forward_pe": safe("forwardPE"),
            "ps_ratio": safe("priceToSalesTrailing12Months"),
            "pb_ratio": safe("priceToBook"),
            "ev_ebitda": safe("enterpriseToEbitda"),
            "revenue": safe("totalRevenue"),
            "revenue_growth": safe("revenueGrowth"),
            "gross_margins": safe("grossMargins"),
            "operating_margins": safe("operatingMargins"),
            "profit_margins": safe("profitMargins"),
            "roe": safe("returnOnEquity"),
            "roa": safe("returnOnAssets"),
            "debt_equity": safe("debtToEquity"),
            "current_ratio": safe("currentRatio"),
            "free_cashflow": safe("freeCashflow"),
            "dividend_yield": safe("dividendYield"),
            "beta": safe("beta"),
            "52w_high": safe("fiftyTwoWeekHigh"),
            "52w_low": safe("fiftyTwoWeekLow"),
            "avg_volume": safe("averageVolume"),
            "short_ratio": safe("shortRatio"),
            "analyst_target": safe("targetMeanPrice"),
            "recommendation": safe("recommendationKey"),
            "analyst_count": safe("numberOfAnalystOpinions"),
            "description": safe("longBusinessSummary", ""),
            "website": safe("website", ""),
            "employees": safe("fullTimeEmployees"),
            "country": safe("country"),
            "currency": safe("currency", "USD"),
            "exchange": safe("exchange"),
            "current_price": safe("currentPrice", safe("regularMarketPrice")),
            "previous_close": safe("previousClose"),
            "day_high": safe("dayHigh"),
            "day_low": safe("dayLow"),
            "volume": safe("volume"),
        }
    except Exception as e:
        return {"name": ticker.upper(), "error": str(e)}


def get_recent_news(ticker: str) -> list:
    """Returns list of recent news items from yfinance."""
    try:
        t = yf.Ticker(ticker)
        news = t.news or []
        result = []
        for item in news[:8]:
            content = item.get("content", {})
            result.append({
                "title": content.get("title", item.get("title", "")),
                "publisher": content.get("provider", {}).get("displayName", item.get("publisher", "")),
                "url": content.get("canonicalUrl", {}).get("url", item.get("link", "")),
                "summary": content.get("summary", ""),
            })
        return result
    except Exception as e:
        return []


def get_earnings_history(ticker: str) -> pd.DataFrame:
    """Returns earnings history dataframe."""
    try:
        t = yf.Ticker(ticker)
        earnings = t.earnings_history
        if earnings is not None and not earnings.empty:
            return earnings.tail(8)
        return pd.DataFrame()
    except Exception:
        return pd.DataFrame()


def format_large_number(n) -> str:
    """Formats large numbers into readable strings."""
    if n == "N/A" or n is None:
        return "N/A"
    try:
        n = float(n)
        if n >= 1e12:
            return f"${n/1e12:.2f}T"
        elif n >= 1e9:
            return f"${n/1e9:.2f}B"
        elif n >= 1e6:
            return f"${n/1e6:.2f}M"
        elif n >= 1e3:
            return f"${n/1e3:.2f}K"
        else:
            return f"${n:.2f}"
    except (ValueError, TypeError):
        return "N/A"


def format_pct(n) -> str:
    if n == "N/A" or n is None:
        return "N/A"
    try:
        return f"{float(n)*100:.1f}%"
    except (ValueError, TypeError):
        return "N/A"


def format_ratio(n, decimals=2) -> str:
    if n == "N/A" or n is None:
        return "N/A"
    try:
        return f"{float(n):.{decimals}f}x"
    except (ValueError, TypeError):
        return "N/A"
