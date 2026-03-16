"""Entry Point Finder - Scan and score stocks for optimal entry points"""
import time
from dataclasses import dataclass
from typing import Optional, Generator
import yfinance as yf
import numpy as np
from .llm import LocalLLM


@dataclass
class StockScore:
    """Scored stock candidate"""
    ticker: str
    name: str
    price: float
    shares_affordable: int
    value_score: float
    momentum_score: float
    quality_score: float
    dividend_score: float
    total_score: float
    signal_strength: str  # Strong/Moderate/Speculative
    risk_level: str  # Low/Medium/High
    rationale: str = ""
    
    def __repr__(self):
        return (f"{self.ticker}: ${self.price:.2f} x {self.shares_affordable} shares | "
                f"Score: {self.total_score:.1f} | {self.signal_strength} | {self.risk_level} risk")


class EntryPointScanner:
    """Scan stocks and find optimal entry points based on budget"""
    
    # Curated watchlist across sectors
    WATCHLIST = {
        'Tech': ['AAPL', 'MSFT', 'GOOG', 'NVDA', 'META', 'AMD', 'AMZN'],
        'Finance': ['JPM', 'BAC', 'GS', 'V', 'MA'],
        'Healthcare': ['JNJ', 'UNH', 'PFE', 'ABBV', 'LLY'],
        'Energy': ['XOM', 'CVX', 'NEE'],
        'Consumer': ['COST', 'WMT', 'HD', 'MCD'],
        'ETFs': ['SPY', 'QQQ', 'VTI', 'SCHD', 'VOO']
    }
    
    def __init__(self, llm: LocalLLM):
        self.llm = llm
    
    def scan(self, budget: float, risk_tolerance: str = 'moderate', 
             on_progress: Optional[callable] = None) -> list[StockScore]:
        """
        Scan stocks and return top entry point candidates
        
        Args:
            budget: Dollar amount available to invest
            risk_tolerance: conservative/moderate/aggressive
            on_progress: Callback for progress updates
        
        Returns:
            List of StockScore objects, ranked by total score
        """
        def emit(phase: str, message: str, **kwargs):
            if on_progress:
                on_progress({"phase": phase, "message": message, **kwargs})
        
        emit("scanning", "Building candidate list...")
        candidates = self._build_candidate_list()
        emit("scanning", f"Scanning {len(candidates)} stocks", count=len(candidates))
        
        scored_stocks = []
        for i, ticker in enumerate(candidates, 1):
            emit("scoring", f"Analyzing {ticker}...", ticker=ticker, progress=i, total=len(candidates))
            
            try:
                score = self._score_stock(ticker, budget, risk_tolerance)
                if score:
                    scored_stocks.append(score)
                time.sleep(0.5)  # Rate limit for Yahoo Finance
            except Exception as e:
                emit("error", f"Failed to analyze {ticker}: {e}", ticker=ticker)
                continue
        
        emit("ranking", f"Ranking {len(scored_stocks)} candidates...")
        scored_stocks.sort(key=lambda s: s.total_score, reverse=True)
        
        # Take top 5
        top_picks = scored_stocks[:5]
        
        emit("synthesizing", "Generating investment rationale...")
        self._add_llm_rationale(top_picks, budget, risk_tolerance)
        
        return top_picks
    
    def _build_candidate_list(self) -> list[str]:
        """Build list of tickers to scan"""
        candidates = []
        for sector, tickers in self.WATCHLIST.items():
            candidates.extend(tickers)
        return candidates
    
    def _score_stock(self, ticker: str, budget: float, risk_tolerance: str) -> Optional[StockScore]:
        """Score a single stock across multiple dimensions"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Get current price
            price = info.get('currentPrice') or info.get('regularMarketPrice')
            if not price:
                return None
            
            # Check affordability
            shares_affordable = int(budget / price)
            if shares_affordable == 0:
                # Can't afford even 1 share (note: fractional shares possible)
                return None
            
            # Get historical data for RSI
            hist = stock.history(period="3mo")
            if hist.empty:
                return None
            
            # Calculate scores
            value_score = self._calculate_value_score(info)
            momentum_score = self._calculate_momentum_score(info, hist)
            quality_score = self._calculate_quality_score(info)
            dividend_score = self._calculate_dividend_score(info)
            
            # Weighted total based on risk tolerance
            weights = self._get_risk_weights(risk_tolerance)
            total_score = (
                value_score * weights['value'] +
                momentum_score * weights['momentum'] +
                quality_score * weights['quality'] +
                dividend_score * weights['dividend']
            )
            
            # Determine signal strength
            signal_strength = self._classify_signal(total_score, momentum_score)
            risk_level = self._classify_risk(info, value_score, quality_score)
            
            return StockScore(
                ticker=ticker,
                name=info.get('shortName', ticker),
                price=price,
                shares_affordable=shares_affordable,
                value_score=value_score,
                momentum_score=momentum_score,
                quality_score=quality_score,
                dividend_score=dividend_score,
                total_score=total_score,
                signal_strength=signal_strength,
                risk_level=risk_level
            )
            
        except Exception as e:
            # Skip stocks with data issues
            return None
    
    def _calculate_value_score(self, info: dict) -> float:
        """Score based on valuation metrics (0-100)"""
        score = 50.0  # Neutral baseline
        
        # Forward P/E (lower is better, < 15 is good)
        fwd_pe = info.get('forwardPE')
        if fwd_pe:
            if fwd_pe < 15:
                score += 20
            elif fwd_pe < 25:
                score += 10
            elif fwd_pe > 40:
                score -= 10
        
        # P/B ratio (lower is better, < 3 is good)
        pb = info.get('priceToBook')
        if pb:
            if pb < 2:
                score += 15
            elif pb < 3:
                score += 5
            elif pb > 5:
                score -= 10
        
        # PEG ratio (< 1 is undervalued)
        peg = info.get('pegRatio')
        if peg and peg > 0:
            if peg < 1:
                score += 15
            elif peg < 1.5:
                score += 5
            elif peg > 2:
                score -= 5
        
        return max(0, min(100, score))
    
    def _calculate_momentum_score(self, info: dict, hist) -> float:
        """Score based on momentum indicators (0-100)"""
        score = 50.0
        
        # RSI (14-day)
        rsi = self._calculate_rsi(hist['Close'], period=14)
        if rsi:
            if 30 <= rsi <= 40:  # Slightly oversold - good entry
                score += 25
            elif 40 < rsi <= 50:  # Neutral-ish
                score += 10
            elif rsi < 30:  # Very oversold - risky but opportunity
                score += 15
            elif rsi > 70:  # Overbought - avoid
                score -= 20
        
        # Distance from 52-week low (closer = better entry)
        low_52 = info.get('fiftyTwoWeekLow')
        high_52 = info.get('fiftyTwoWeekHigh')
        current = info.get('currentPrice') or info.get('regularMarketPrice')
        
        if low_52 and high_52 and current:
            range_52 = high_52 - low_52
            if range_52 > 0:
                position_in_range = (current - low_52) / range_52
                # Reward stocks in lower 40% of range
                if position_in_range < 0.3:
                    score += 20
                elif position_in_range < 0.5:
                    score += 10
                elif position_in_range > 0.8:
                    score -= 10
        
        # 1-month price change (recent dip is opportunity)
        if len(hist) >= 21:  # ~1 month of trading days
            month_ago_price = hist['Close'].iloc[-21]
            current_price = hist['Close'].iloc[-1]
            pct_change = ((current_price - month_ago_price) / month_ago_price) * 100
            
            if -10 < pct_change < -2:  # Moderate dip
                score += 15
            elif pct_change < -10:  # Large dip - risky
                score += 5
        
        return max(0, min(100, score))
    
    def _calculate_quality_score(self, info: dict) -> float:
        """Score based on fundamental quality (0-100)"""
        score = 50.0
        
        # Profit margin (higher is better)
        profit_margin = info.get('profitMargins')
        if profit_margin:
            margin_pct = profit_margin * 100
            if margin_pct > 20:
                score += 20
            elif margin_pct > 10:
                score += 10
            elif margin_pct < 5:
                score -= 10
        
        # Debt-to-equity (lower is better)
        debt_to_equity = info.get('debtToEquity')
        if debt_to_equity is not None:
            if debt_to_equity < 50:
                score += 15
            elif debt_to_equity < 100:
                score += 5
            elif debt_to_equity > 200:
                score -= 15
        
        # Free cash flow yield
        fcf = info.get('freeCashflow')
        market_cap = info.get('marketCap')
        if fcf and market_cap and market_cap > 0:
            fcf_yield = (fcf / market_cap) * 100
            if fcf_yield > 5:
                score += 15
            elif fcf_yield > 3:
                score += 5
        
        # ROE (return on equity)
        roe = info.get('returnOnEquity')
        if roe:
            roe_pct = roe * 100
            if roe_pct > 15:
                score += 10
            elif roe_pct > 10:
                score += 5
            elif roe_pct < 5:
                score -= 5
        
        return max(0, min(100, score))
    
    def _calculate_dividend_score(self, info: dict) -> float:
        """Score based on dividend metrics (0-100)"""
        score = 50.0
        
        dividend_yield = info.get('dividendYield')
        if not dividend_yield:
            return 50.0  # Neutral for non-dividend stocks
        
        yield_pct = dividend_yield * 100
        
        # Yield attractiveness
        if yield_pct > 3:
            score += 20
        elif yield_pct > 2:
            score += 10
        elif yield_pct > 1:
            score += 5
        
        # Payout ratio (sustainable < 70%)
        payout_ratio = info.get('payoutRatio')
        if payout_ratio:
            ratio_pct = payout_ratio * 100
            if ratio_pct < 50:
                score += 15
            elif ratio_pct < 70:
                score += 5
            elif ratio_pct > 90:
                score -= 20  # Unsustainable
        
        return max(0, min(100, score))
    
    def _calculate_rsi(self, prices, period: int = 14) -> Optional[float]:
        """Calculate Relative Strength Index"""
        if len(prices) < period + 1:
            return None
        
        # Calculate price changes
        deltas = prices.diff()
        
        # Separate gains and losses
        gains = deltas.where(deltas > 0, 0.0)
        losses = -deltas.where(deltas < 0, 0.0)
        
        # Calculate average gains and losses
        avg_gain = gains.rolling(window=period).mean().iloc[-1]
        avg_loss = losses.rolling(window=period).mean().iloc[-1]
        
        if avg_loss == 0:
            return 100.0  # No losses = maximum RSI
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _get_risk_weights(self, risk_tolerance: str) -> dict:
        """Get scoring weights based on risk tolerance"""
        if risk_tolerance == 'conservative':
            return {
                'value': 0.25,
                'momentum': 0.15,
                'quality': 0.40,
                'dividend': 0.20
            }
        elif risk_tolerance == 'aggressive':
            return {
                'value': 0.20,
                'momentum': 0.45,
                'quality': 0.25,
                'dividend': 0.10
            }
        else:  # moderate
            return {
                'value': 0.30,
                'momentum': 0.30,
                'quality': 0.30,
                'dividend': 0.10
            }
    
    def _classify_signal(self, total_score: float, momentum_score: float) -> str:
        """Classify entry signal strength"""
        if total_score >= 75 and momentum_score >= 60:
            return "Strong"
        elif total_score >= 60:
            return "Moderate"
        else:
            return "Speculative"
    
    def _classify_risk(self, info: dict, value_score: float, quality_score: float) -> str:
        """Classify risk level"""
        # High quality + reasonable value = low risk
        if quality_score >= 70 and value_score >= 60:
            return "Low"
        
        # High volatility or poor fundamentals = high risk
        beta = info.get('beta')
        if beta and beta > 1.5:
            return "High"
        
        if quality_score < 50 or value_score < 40:
            return "High"
        
        return "Medium"
    
    def _add_llm_rationale(self, top_picks: list[StockScore], budget: float, risk_tolerance: str):
        """Use LLM to generate investment rationale for top picks"""
        for pick in top_picks:
            prompt = self._build_rationale_prompt(pick, budget, risk_tolerance)
            
            try:
                messages = [
                    {"role": "system", "content": "You are a financial analyst providing concise investment insights."},
                    {"role": "user", "content": prompt}
                ]
                
                rationale = self.llm.chat(messages, temperature=0.5)
                # Extract first sentence only
                pick.rationale = rationale.split('.')[0] + '.'
            except Exception as e:
                pick.rationale = f"Strong {pick.signal_strength.lower()} entry signal with {pick.risk_level.lower()} risk profile."
    
    def _build_rationale_prompt(self, pick: StockScore, budget: float, risk_tolerance: str) -> str:
        """Build prompt for LLM rationale generation"""
        return f"""Given this stock analysis for {pick.ticker} ({pick.name}):

Price: ${pick.price:.2f}
Affordable shares: {pick.shares_affordable} (${pick.shares_affordable * pick.price:.2f} of ${budget:.0f} budget)

Scores (0-100):
- Value: {pick.value_score:.1f}
- Momentum: {pick.momentum_score:.1f}
- Quality: {pick.quality_score:.1f}
- Dividend: {pick.dividend_score:.1f}
- Total: {pick.total_score:.1f}

Signal: {pick.signal_strength} | Risk: {pick.risk_level} | Risk Tolerance: {risk_tolerance}

Write ONE sentence explaining why this is a good entry point right now. Focus on the strongest score dimension and current market positioning."""
