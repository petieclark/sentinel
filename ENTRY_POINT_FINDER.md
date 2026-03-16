# Entry Point Finder

The Entry Point Finder is a new mode in Sentinel that helps identify optimal stock entry points based on your budget and risk tolerance.

## Features

### Intelligent Stock Scoring

The scanner evaluates stocks across four dimensions:

1. **Value Score** (0-100)
   - Forward P/E ratio vs sector average
   - Price-to-Book (P/B) ratio
   - PEG ratio (Price/Earnings to Growth)
   - Lower valuations = higher scores

2. **Momentum Score** (0-100)
   - 14-day RSI (Relative Strength Index)
   - Distance from 52-week low (closer = better entry)
   - Recent 1-month price movement (dips = opportunities)
   - RSI 30-40 = sweet spot for entry

3. **Quality Score** (0-100)
   - Profit margins
   - Debt-to-equity ratio
   - Free cash flow yield
   - Return on equity (ROE)

4. **Dividend Score** (0-100)
   - Dividend yield
   - Payout ratio sustainability
   - Neutral (50) for non-dividend stocks

### Risk-Adjusted Weighting

Scoring weights adapt to your risk tolerance:

- **Conservative**: 40% quality, 25% value, 20% dividend, 15% momentum
- **Moderate**: 30% each for value/momentum/quality, 10% dividend
- **Aggressive**: 45% momentum, 25% quality, 20% value, 10% dividend

### Stock Universe

Scans across multiple sectors:

- **Tech**: AAPL, MSFT, GOOG, NVDA, META, AMD, AMZN
- **Finance**: JPM, BAC, GS, V, MA
- **Healthcare**: JNJ, UNH, PFE, ABBV, LLY
- **Energy**: XOM, CVX, NEE
- **Consumer**: COST, WMT, HD, MCD
- **ETFs**: SPY, QQQ, VTI, SCHD, VOO

Total: 30+ candidates

## How to Use

### Web UI

1. Open http://localhost:8500
2. Click **"🎯 Entry Point Finder"** tab
3. Enter your budget (e.g., $5,000)
4. Select risk tolerance (Conservative/Moderate/Aggressive)
5. Click **"Find Entry Points"**

The scanner will:
- Scan all candidates (~30 stocks)
- Score each based on current market data
- Filter by affordability
- Rank by total score
- Generate AI-powered investment rationale for top 5 picks

### API

```bash
curl -X POST http://localhost:8500/api/entry-point \
  -H "Content-Type: application/json" \
  -d '{
    "budget": 5000,
    "risk_tolerance": "moderate"
  }'
```

Returns SSE (Server-Sent Events) stream with progress updates and final results.

### Results

Each recommendation includes:

- **Ticker & Name**: e.g., MSFT - Microsoft Corporation
- **Current Price**: Real-time from Yahoo Finance
- **Shares Affordable**: How many shares your budget can buy
- **Score Breakdown**: Value, Momentum, Quality, Dividend scores
- **Signal Strength**: Strong / Moderate / Speculative
- **Risk Level**: Low / Medium / High
- **AI Rationale**: LLM-generated investment thesis

## Technical Details

### RSI Calculation

14-day Relative Strength Index:

```python
avg_gain = mean of up days over 14 periods
avg_loss = mean of down days over 14 periods
RS = avg_gain / avg_loss
RSI = 100 - (100 / (1 + RS))
```

**Interpretation**:
- RSI < 30: Oversold (opportunity, but risky)
- RSI 30-40: Slightly oversold (good entry)
- RSI 40-60: Neutral
- RSI > 70: Overbought (avoid)

### Signal Classification

- **Strong**: Total score ≥ 75 AND momentum ≥ 60
- **Moderate**: Total score ≥ 60
- **Speculative**: Total score < 60

### Risk Classification

- **Low**: Quality ≥ 70 AND value ≥ 60
- **High**: Beta > 1.5 OR quality < 50 OR value < 40
- **Medium**: Everything else

### Rate Limiting

Yahoo Finance requests are throttled with 0.5s delays between tickers to avoid rate limits.

Full scan of 30 stocks takes ~15-20 seconds.

## Example Output

```
🎯 Entry Point Recommendations

1. MSFT - $401.32
   Signal: Strong | Risk: Medium
   Shares: 12 = $4,815.84
   Scores: Value 50 | Momentum 90 | Quality 95 | Total 79
   
   "Microsoft's stellar quality score of 95—backed by its 
   dominant market position—makes the current price an 
   attractive entry point."

2. AAPL - $255.78
   Signal: Moderate | Risk: Medium
   Shares: 19 = $4,859.82
   Scores: Value 40 | Momentum 50 | Quality 80 | Total 60
   
   "Apple's dividend score of 85, combined with solid cash
   flow, presents a reasonable entry at current levels."
```

## Testing

Test with a small subset:

```bash
cd ~/Projects/sentinel
source .venv/bin/activate
python test_scanner.py
```

This tests with just 3 stocks (AAPL, MSFT, SPY) for quick validation.

## Architecture

```
sentinel/
├── scanner.py          # Entry point scanner logic
├── api.py              # Added /api/entry-point endpoint
└── static/
    └── index.html      # Dual-mode UI (Research + Entry Point)
```

### Key Classes

**EntryPointScanner**:
- `scan()`: Main entry point, returns list of StockScore objects
- `_score_stock()`: Scores a single ticker across 4 dimensions
- `_calculate_rsi()`: Implements 14-day RSI
- `_add_llm_rationale()`: Generates AI investment thesis

**StockScore** (dataclass):
- Ticker, name, price, shares affordable
- Individual scores + total score
- Signal strength, risk level
- LLM-generated rationale

## Dependencies

All dependencies already installed in Sentinel's venv:
- `yfinance` 1.1.0: Yahoo Finance data
- `pandas` 3.0.0: Time series calculations
- `numpy` 2.4.2: Numerical operations

## Notes

- **Data Source**: Free Yahoo Finance API (no API key required)
- **LLM**: Uses same local LM Studio endpoint as research mode
- **Budget Filter**: Stocks you can't afford (price > budget) are excluded
- **Fractional Shares**: If shares_affordable = 0, stock is noted but skipped
- **Market Hours**: Works outside market hours (uses last close price)
- **No Trading**: This is research only—no actual trades executed

## Future Enhancements

Potential improvements:
- [ ] Technical chart patterns (head & shoulders, support/resistance)
- [ ] Options strategy suggestions
- [ ] Portfolio diversification recommendations
- [ ] Backtesting with historical data
- [ ] Custom watchlist support
- [ ] Sector rotation analysis
- [ ] Save/compare scans over time
