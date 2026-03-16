# 🔍 Sentinel - Autonomous Financial Research Agent

Sentinel is a local-first financial research agent that uses local LLMs and free APIs to generate comprehensive investment analysis reports.

## Features

- 🏠 **100% Local LLM inference** - No OpenAI/Anthropic API costs
- 💰 **Free financial data APIs** - Yahoo Finance, SEC EDGAR, FRED
- 🤖 **Autonomous agent architecture** - Plan → Execute → Reflect
- 🌐 **Beautiful Web UI** - Dark terminal aesthetic with real-time progress
- 🎯 **Entry Point Finder** - Budget-based stock scanner with multi-dimensional scoring
- 📊 **Rich terminal UI** - CLI with progress indicators and output
- 📝 **Markdown reports** - Timestamped, detailed research reports
- 🛡️ **Loop detection** - Prevents infinite loops and redundant work
- 🔄 **Self-reflection** - Validates its own work and iterates

## Architecture

```
sentinel/
├── __main__.py    # CLI entry point
├── agent.py       # Core agent loop (plan → execute → reflect)
├── planner.py     # Task decomposition via LLM
├── tools.py       # Financial data tools (yfinance, EDGAR, FRED)
├── llm.py         # LM Studio / Ollama client wrapper
└── report.py      # Markdown report generator
```

## Requirements

### Local LLM Server

**Option 1: LM Studio** (Recommended)
1. Download from https://lmstudio.ai/
2. Load a model (recommended: `qwen/qwen3-coder-next` 80B or `llama-3.3-70b`)
3. Start local server (default: http://localhost:1234/v1)

**Option 2: Ollama**
```bash
# Install Ollama
brew install ollama

# Pull a model
ollama pull qwen2.5-coder:70b

# Start server (automatically runs on port 11434)
ollama serve
```

Update `config.yaml` with your LLM endpoint.

### Python Dependencies

Managed via `uv` (already installed on this machine):
```bash
uv pip install -e .
```

## Configuration

Edit `config.yaml`:

```yaml
llm:
  endpoint: "http://localhost:1234/v1"  # LM Studio endpoint
  model: "qwen/qwen3-coder-next"        # Model name
  temperature: 0.7
  max_tokens: 2000

agent:
  max_steps: 15                         # Maximum execution steps
  enable_reflection: true               # Self-reflection on results
  verbose: true                         # Detailed console output

api_keys:
  fred: ""                              # Optional: FRED API key
  alpha_vantage: ""                     # Optional: Alpha Vantage key

output:
  reports_dir: "~/Projects/sentinel/reports"
```

### Optional: Free API Keys

**FRED (Federal Reserve Economic Data)**
- Get free key: https://fred.stlouisfed.org/docs/api/api_key.html
- Enables macroeconomic data (GDP, inflation, interest rates)

**Alpha Vantage** (25 calls/day free tier)
- Get free key: https://www.alphavantage.co/support/#api-key
- Additional stock data source

## Usage

### Web UI (Recommended)

Launch the beautiful web interface:

```bash
cd ~/Projects/sentinel
./start-web.sh

# Or manually:
source .venv/bin/activate
python -m sentinel --serve
```

Then open your browser to: **http://localhost:8500**

Features:
- 🎨 Dark terminal aesthetic (Bloomberg terminal meets modern web)
- ⚡ Real-time progress updates as agent works
- 📚 Past reports sidebar
- 🎯 **Entry Point Finder** - Find optimal stock entry points based on budget
- 📱 Mobile responsive
- 🚀 Single-page app (no complex frontend build)

The web UI includes two modes:

**📊 Research Mode** - Deep-dive analysis on any financial question
**🎯 Entry Point Finder** - Budget-based stock scanner

See [WEB_UI.md](WEB_UI.md) and [ENTRY_POINT_FINDER.md](ENTRY_POINT_FINDER.md) for detailed documentation.

### CLI Usage

```bash
# Activate venv
source .venv/bin/activate

# Run research query
python -m sentinel "Is Apple (AAPL) undervalued compared to its peers?"

# Or use installed command
sentinel "Analyze Tesla (TSLA) - is it a good investment?"
```

### Example Queries

**Stock Analysis:**
```bash
sentinel "Analyze Apple (AAPL) - is it a good investment right now?"
sentinel "Is Microsoft (MSFT) overvalued based on fundamentals?"
```

**Comparative Analysis:**
```bash
sentinel "Compare Apple (AAPL) vs Microsoft (MSFT) as investments"
sentinel "Which is better: Tesla or Rivian for long-term growth?"
```

**Sector Analysis:**
```bash
sentinel "What are the risks of investing in tech sector right now?"
sentinel "Is the banking sector undervalued in current market?"
```

**Deep Dives:**
```bash
sentinel "Deep dive into NVIDIA's financial statements - any red flags?"
sentinel "Analyze Amazon's cash flow trends over past 3 years"
```

### 🎯 Entry Point Finder (Web UI Only)

New mode that scans 30+ stocks to find optimal entry points based on your budget.

**How it works:**
1. Open http://localhost:8500
2. Click "Entry Point Finder" tab
3. Enter budget (e.g., $5,000)
4. Select risk tolerance (Conservative/Moderate/Aggressive)
5. Click "Find Entry Points"

**What you get:**
- Top 5 stock recommendations ranked by multi-dimensional score
- Budget-based affordability (how many shares you can buy)
- Value, Momentum, Quality, and Dividend scores
- Signal strength (Strong/Moderate/Speculative)
- Risk level (Low/Medium/High)
- AI-generated investment rationale for each pick

**Scoring methodology:**
- **Value**: P/E ratio, P/B ratio, PEG ratio
- **Momentum**: 14-day RSI, distance from 52-week low, recent dips
- **Quality**: Profit margins, debt-to-equity, free cash flow
- **Dividend**: Yield and payout ratio sustainability

**Stock universe:**
- Tech: AAPL, MSFT, GOOG, NVDA, META, AMD, AMZN
- Finance: JPM, BAC, GS, V, MA
- Healthcare: JNJ, UNH, PFE, ABBV, LLY
- Energy: XOM, CVX, NEE
- Consumer: COST, WMT, HD, MCD
- ETFs: SPY, QQQ, VTI, SCHD, VOO

Full documentation: [ENTRY_POINT_FINDER.md](ENTRY_POINT_FINDER.md)

## Output

Reports are saved to `~/Projects/sentinel/reports/` with timestamps:
```
sentinel_report_20260214_212500.md
```

Each report includes:
- Executive Summary (AI-generated investment analysis)
- Research Process (step-by-step data gathering)
- Methodology (how the analysis was conducted)
- Disclaimers (legal notices)

## Troubleshooting

### LLM Endpoint Not Responding

**Symptoms:**
```
⚠️  Warning: LLM endpoint not responding.
```

**Solutions:**
1. **LM Studio:** Make sure LM Studio is running and server is started
   - Open LM Studio → Local Server tab → Start Server
   - Default port: 1234
   
2. **Ollama:** Start the Ollama service
   ```bash
   ollama serve
   ```
   - Update `config.yaml` endpoint to `http://localhost:11434/v1`

3. **Check endpoint:**
   ```bash
   curl http://localhost:1234/v1/models
   ```

### Model Not Found

Update `config.yaml` with the exact model name from your LLM server:

**LM Studio:** Use the model identifier shown in the server tab
**Ollama:** Use format `model-name:tag` (e.g., `qwen2.5-coder:70b`)

### API Rate Limits

**Yahoo Finance:** Built-in rate limiting, should handle most queries
**FRED:** Requires API key for high-volume usage
**Alpha Vantage:** 25 calls/day on free tier - agent manages this automatically

### Empty Financial Data

Some tickers may not have complete data on Yahoo Finance. The agent will:
- Note missing data in reflections
- Continue with available information
- Suggest alternative data sources in report

## Architecture Details

### Agent Loop

1. **Planning Phase**
   - LLM decomposes query into specific tool calls
   - Creates ordered execution plan (3-7 steps typically)

2. **Execution Phase**
   - Runs each tool sequentially
   - Loop detection prevents redundant calls
   - Max step limit prevents infinite loops

3. **Reflection Phase** (optional, enabled by default)
   - After each tool call, LLM analyzes results
   - Extracts key insights
   - Builds context for next steps

4. **Synthesis Phase**
   - Compiles all data and reflections
   - Generates comprehensive investment analysis
   - Provides specific recommendation with reasoning

5. **Report Generation**
   - Creates formatted markdown report
   - Saves with timestamp
   - Includes full methodology and disclaimers

### Available Tools

- `get_stock_info(ticker)` - Current price, ratios, fundamentals
- `get_financials(ticker)` - Income statement, balance sheet, cash flow
- `get_price_history(ticker, period)` - Historical prices and trends
- `get_fred_data(series_id)` - Economic data (requires API key)

## Limitations

- **Not real-time financial advice** - For educational/research purposes only
- **Data accuracy** - Depends on source APIs (Yahoo Finance, etc.)
- **LLM hallucinations** - Local models may occasionally produce errors
- **Limited peer comparison** - Manual peer selection recommended
- **SEC EDGAR** - Filing parsing not yet implemented (uses financials from Yahoo Finance)

## Future Enhancements

- [ ] Full SEC EDGAR filing parser (10-K, 10-Q extraction)
- [ ] Automated peer group detection
- [ ] News sentiment analysis via RSS feeds
- [ ] Technical analysis (chart patterns, indicators)
- [ ] Portfolio optimization tools
- [ ] Real-time market data streaming
- [ ] Multi-model ensemble (cross-validate with different LLMs)

## License

MIT - For personal use by Petie Clark

## Disclaimers

⚠️ **This tool is for informational and educational purposes only.**

- Not financial advice
- Consult a licensed financial advisor before making investment decisions
- Past performance does not guarantee future results
- Data accuracy depends on third-party APIs
- No warranty or liability for losses incurred

---

**Built with:** Python 3.12, LM Studio, Yahoo Finance, Rich
**Author:** Sentinel AI System for Petie Clark
**Version:** 0.1.0
