"""Financial data tools using free APIs"""
import yfinance as yf
import requests
import pandas as pd
from typing import Optional, Dict, Any
from datetime import datetime, timedelta


class FinancialTools:
    """Collection of financial data tools using free APIs"""
    
    def __init__(self, sec_user_agent: str, fred_api_key: str = "", 
                 alpha_vantage_key: str = ""):
        self.sec_user_agent = sec_user_agent
        self.fred_api_key = fred_api_key
        self.alpha_vantage_key = alpha_vantage_key
    
    def get_stock_info(self, ticker: str) -> Dict[str, Any]:
        """Get basic stock information from Yahoo Finance"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            return {
                "symbol": ticker,
                "name": info.get("longName", "N/A"),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "market_cap": info.get("marketCap", "N/A"),
                "current_price": info.get("currentPrice", "N/A"),
                "pe_ratio": info.get("trailingPE", "N/A"),
                "forward_pe": info.get("forwardPE", "N/A"),
                "peg_ratio": info.get("pegRatio", "N/A"),
                "price_to_book": info.get("priceToBook", "N/A"),
                "dividend_yield": info.get("dividendYield", "N/A"),
                "52_week_high": info.get("fiftyTwoWeekHigh", "N/A"),
                "52_week_low": info.get("fiftyTwoWeekLow", "N/A"),
                "beta": info.get("beta", "N/A"),
            }
        except Exception as e:
            return {"error": f"Failed to fetch stock info: {e}"}
    
    def get_financials(self, ticker: str) -> Dict[str, Any]:
        """Get financial statements from Yahoo Finance"""
        try:
            stock = yf.Ticker(ticker)
            return {
                "income_statement": stock.income_stmt.to_dict() if stock.income_stmt is not None else {},
                "balance_sheet": stock.balance_sheet.to_dict() if stock.balance_sheet is not None else {},
                "cash_flow": stock.cashflow.to_dict() if stock.cashflow is not None else {},
            }
        except Exception as e:
            return {"error": f"Failed to fetch financials: {e}"}
    
    def get_price_history(self, ticker: str, period: str = "1y") -> Dict[str, Any]:
        """Get historical price data"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            if hist.empty:
                return {"error": "No price history available"}
            
            return {
                "current": float(hist['Close'].iloc[-1]),
                "1m_change": self._calc_change(hist, 30),
                "3m_change": self._calc_change(hist, 90),
                "6m_change": self._calc_change(hist, 180),
                "1y_change": self._calc_change(hist, 365),
                "avg_volume": float(hist['Volume'].mean()),
            }
        except Exception as e:
            return {"error": f"Failed to fetch price history: {e}"}
    
    def get_peers(self, ticker: str) -> list[str]:
        """Get peer companies (same sector)"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            sector = info.get("sector")
            
            # This is a simplified approach - could be enhanced
            # For now, return empty list and suggest manual peer selection
            return []
        except:
            return []
    
    def get_sec_filing(self, ticker: str, filing_type: str = "10-K") -> Dict[str, Any]:
        """Get SEC filing information (simplified - returns filing list)"""
        try:
            # SEC EDGAR CIK lookup is complex - simplified version
            headers = {"User-Agent": self.sec_user_agent}
            
            # Note: Full implementation would require CIK lookup and filing parsing
            # This is a placeholder that shows the concept
            return {
                "note": "SEC EDGAR integration requires CIK mapping and filing parsing",
                "filing_type": filing_type,
                "ticker": ticker,
                "suggestion": "Use financial statements from Yahoo Finance for now"
            }
        except Exception as e:
            return {"error": f"SEC filing fetch failed: {e}"}
    
    def get_fred_data(self, series_id: str) -> Dict[str, Any]:
        """Get economic data from FRED"""
        if not self.fred_api_key:
            return {"error": "FRED API key not configured"}
        
        try:
            url = f"https://api.stlouisfed.org/fred/series/observations"
            params = {
                "series_id": series_id,
                "api_key": self.fred_api_key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": 10
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            return {
                "series_id": series_id,
                "latest_value": data["observations"][0]["value"],
                "date": data["observations"][0]["date"],
            }
        except Exception as e:
            return {"error": f"FRED data fetch failed: {e}"}
    
    def _calc_change(self, hist: pd.DataFrame, days: int) -> float:
        """Calculate price change percentage over period"""
        if len(hist) < days:
            days = len(hist)
        if days < 2:
            return 0.0
        
        old_price = float(hist['Close'].iloc[-min(days, len(hist))])
        new_price = float(hist['Close'].iloc[-1])
        return round(((new_price - old_price) / old_price) * 100, 2)


# Tool registry for agent
TOOLS = {
    "get_stock_info": {
        "description": "Get basic stock information including price, ratios, and fundamentals",
        "params": {"ticker": "Stock ticker symbol (e.g., AAPL)"}
    },
    "get_financials": {
        "description": "Get detailed financial statements (income, balance sheet, cash flow)",
        "params": {"ticker": "Stock ticker symbol"}
    },
    "get_price_history": {
        "description": "Get historical price data and performance metrics",
        "params": {"ticker": "Stock ticker symbol", "period": "Time period (1mo, 3mo, 6mo, 1y, 5y)"}
    },
    "get_fred_data": {
        "description": "Get economic data from Federal Reserve (FRED)",
        "params": {"series_id": "FRED series ID (e.g., GDP, UNRATE, DFF)"}
    },
}
