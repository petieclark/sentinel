# Entry Point Finder - Quick Start Guide

**⏱️ 2-Minute Setup | 💰 Find Optimal Stock Entry Points**

## Step 1: Start the Server

```bash
cd ~/Projects/sentinel
source .venv/bin/activate
python -m uvicorn sentinel.api:app --host 0.0.0.0 --port 8500
```

**Or use the existing running server** (already at http://localhost:8500)

## Step 2: Open the Web UI

Open your browser to: **http://localhost:8500**

## Step 3: Use Entry Point Finder

1. **Click** the "🎯 Entry Point Finder" tab at the top
2. **Enter** your budget (e.g., `5000` for $5,000)
3. **Select** risk tolerance:
   - **Conservative**: Focus on quality + dividends
   - **Moderate**: Balanced approach (recommended)
   - **Aggressive**: Focus on momentum + value
4. **Click** "🎯 Find Entry Points"

## What Happens Next

The scanner will:
- ✅ Scan 30+ stocks across Tech, Finance, Healthcare, Energy, Consumer, ETFs
- ✅ Calculate 4 scores for each: Value, Momentum, Quality, Dividend
- ✅ Filter by your budget (only show affordable stocks)
- ✅ Rank by total score (weighted by risk tolerance)
- ✅ Generate AI investment rationale for top 5 picks

**Time**: ~15-20 seconds (watch live progress!)

## Results You'll See

Each of the top 5 picks shows:

```
MSFT - $401.32
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[Strong Signal]  [Medium Risk]

Shares: 12 = $4,815.84

Scores:
  Value:     50 | Momentum: 90
  Quality:   95 | Total:    79

💡 Rationale:
"Microsoft's stellar quality score of 95—backed by 
its dominant market position—makes the current 
price an attractive entry point."
```

## Example Scenarios

### Scenario 1: Conservative Retiree ($10,000)
```
Budget: 10000
Risk: Conservative
Result: High-quality dividend stocks (JNJ, V, SCHD, etc.)
```

### Scenario 2: Growth-Focused ($5,000)
```
Budget: 5000
Risk: Aggressive
Result: High-momentum tech + emerging stocks
```

### Scenario 3: Balanced Portfolio ($25,000)
```
Budget: 25000
Risk: Moderate
Result: Mix of value, momentum, quality picks
```

## Understanding the Scores

### Value Score (0-100)
- **High (70+)**: Stock is undervalued (low P/E, P/B, PEG)
- **Low (<40)**: Stock may be overvalued
- **Sweet Spot**: 60-80 (good value without red flags)

### Momentum Score (0-100)
- **High (70+)**: Strong upward trend, but may be overbought
- **Mid (40-60)**: Neutral momentum, good entry window
- **Low (<30)**: Downtrend, but potential bargain if quality is high
- **RSI < 30**: Oversold (opportunity)
- **RSI 30-40**: Slightly oversold (ideal entry)
- **RSI > 70**: Overbought (avoid)

### Quality Score (0-100)
- **High (80+)**: Excellent fundamentals (margins, cash flow, low debt)
- **Mid (50-70)**: Average quality
- **Low (<40)**: Weak fundamentals, higher risk

### Dividend Score (0-100)
- **High (70+)**: Strong dividend yield + sustainable payout
- **Mid (50-60)**: Modest dividend or non-dividend stock
- **Low (<40)**: Poor dividend characteristics

### Signal Strength
- **Strong**: Total score ≥ 75 + momentum ≥ 60 (high confidence)
- **Moderate**: Total score ≥ 60 (reasonable opportunity)
- **Speculative**: Total score < 60 (higher risk)

### Risk Level
- **Low**: High quality (70+) + good value (60+)
- **High**: Beta > 1.5 OR poor quality/value
- **Medium**: Everything else

## Tips for Best Results

1. **Start with Moderate Risk** - Good balance for most investors
2. **Check Signal Strength** - "Strong" picks have highest confidence
3. **Read the Rationale** - AI explains *why* it's a good entry
4. **Compare with Research Mode** - Use "📊 Research" tab for deep dives
5. **Don't Chase High Momentum Alone** - Quality matters more long-term
6. **Consider Budget Diversification** - Run multiple scans with smaller budgets

## Common Questions

**Q: Why isn't [ticker] showing up?**  
A: Either (1) it's not in the watchlist, or (2) it scored too low to make top 5.

**Q: Can I customize the stock universe?**  
A: Not via UI yet - edit `sentinel/scanner.py` WATCHLIST manually.

**Q: Are these guaranteed winners?**  
A: **NO!** This is research/educational. Not financial advice. Past ≠ future.

**Q: Why is my favorite stock rated "Speculative"?**  
A: Could be high valuation, weak momentum, or poor fundamentals right now.

**Q: Can I buy fractional shares?**  
A: Scanner shows whole shares. Many brokers support fractional—check yours.

**Q: How often should I run this?**  
A: Weekly or after major market moves. Daily is overkill (data doesn't change that fast).

## Next Steps

1. **Found interesting picks?** → Use Research Mode for deep analysis
2. **Want historical context?** → Check Yahoo Finance charts manually
3. **Ready to invest?** → Consult a financial advisor, not an AI! 😊

## Troubleshooting

**"LLM Offline" in status**  
→ Start LM Studio and ensure server is running on port 1234

**"Scan taking forever"**  
→ Check internet connection (Yahoo Finance API)  
→ Normal scan: 15-20 seconds for 30 stocks

**"No results found"**  
→ Budget too low (minimum ~$100)  
→ All stocks filtered out (rare—check logs)

**"Rationale is generic"**  
→ LLM timeout—still shows scores, just fallback text

---

## Ready to Try It?

**👉 http://localhost:8500 → Entry Point Finder tab → Go!**

Full docs: [ENTRY_POINT_FINDER.md](ENTRY_POINT_FINDER.md)

---

**⚠️ Disclaimer**: Not financial advice. For education/research only. Consult licensed advisors before investing. Past performance ≠ future results.
