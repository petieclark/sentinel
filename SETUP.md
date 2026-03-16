# Setup Guide

Quick setup guide for Sentinel Financial Research Agent.

## Prerequisites

- macOS (tested on Mac Studio)
- Python 3.10+ (3.12 recommended)
- `uv` package manager (already installed)
- LM Studio or Ollama for local LLM inference

## Step 1: Install LM Studio

### Download & Install

1. Visit https://lmstudio.ai/
2. Download macOS version
3. Install application
4. Open LM Studio

### Download a Model

1. Click "Search" (🔍 icon)
2. Recommended models for Sentinel:
   - **Fast**: Search "gpt-oss-20b" → Download MLX version
   - **Balanced**: Search "qwen2.5-coder" → Download 70B MLX
   - **Best**: Search "qwen3" → Download 80B version

3. Wait for download to complete (models are large: 10-40GB)

### Load Model & Start Server

1. Go to "Local Server" tab (↔️ icon)
2. Click "Select a model to load"
3. Choose your downloaded model from dropdown
4. Wait for "Ready" status (green indicator)
5. Click "Start Server"
6. Note the port (default: 1234)

**Important:** Keep LM Studio running while using Sentinel!

## Step 2: Install Sentinel

```bash
cd ~/Projects/sentinel

# Create virtual environment
uv venv

# Activate it
source .venv/bin/activate

# Install dependencies
uv pip install -e .
```

## Step 3: Configure

Edit `config.yaml`:

```yaml
llm:
  endpoint: "http://localhost:1234/v1"
  model: "gpt-oss-20b-mlx"  # ← Match your loaded model!
  temperature: 0.7
  max_tokens: 1500  # Start conservative
  timeout: 120      # Increase for large models

agent:
  max_steps: 15
  enable_reflection: true
  verbose: true

api_keys:
  fred: ""  # Optional - get from fred.stlouisfed.org
  alpha_vantage: ""  # Optional - get from alphavantage.co

output:
  reports_dir: "~/Projects/sentinel/reports"
```

### Get Model Name

Run this to see exact model names:

```bash
curl http://localhost:1234/v1/models | python3 -m json.tool
```

Copy the `"id"` field into config.yaml `llm.model`.

## Step 4: Test Installation

### Test LLM Connection

```bash
source .venv/bin/activate
python test_llm.py
```

Expected output:
```
✓ Available models:
  - gpt-oss-20b-mlx
✓ Response: hello
✓ LLM endpoint is working correctly!
```

If this hangs, go back to Step 1 and verify:
- LM Studio is running
- A model is loaded (green "Ready" status)
- Server is started

### Test Financial APIs

```bash
python -c "import yfinance as yf; stock = yf.Ticker('AAPL'); print(stock.info.get('longName'))"
```

Should output: `Apple Inc.`

## Step 5: Run First Query

```bash
source .venv/bin/activate

# Simple query
python -m sentinel "What is Apple's current P/E ratio?"

# Full analysis (takes longer)
python -m sentinel "Analyze Apple (AAPL) - is it a good investment right now?"
```

**First run notes:**
- First LLM call may take 30-60 seconds (model loading)
- 20B models: ~5-10 sec per step
- 80B models: ~30-60 sec per step
- Full analysis: 5-15 minutes depending on model

## Step 6: View Report

```bash
cd ~/Projects/sentinel/reports
ls -lt  # Shows newest first
open sentinel_report_*.md  # Opens in default markdown viewer
```

## Alternative: Using Ollama

If LM Studio is problematic, use Ollama:

### Install Ollama

```bash
brew install ollama
```

### Pull a Model

```bash
# Fast model (20B)
ollama pull qwen2.5-coder:20b

# Or larger for better quality
ollama pull qwen2.5-coder:70b
```

### Start Server

```bash
ollama serve
```

Runs on `http://localhost:11434` by default.

### Update Config

```yaml
llm:
  endpoint: "http://localhost:11434/v1"
  model: "qwen2.5-coder:20b"
```

### Test

```bash
curl http://localhost:11434/v1/models
```

## Optional: Free API Keys

### FRED (Federal Reserve Economic Data)

1. Visit: https://fred.stlouisfed.org/docs/api/api_key.html
2. Create free account
3. Get API key
4. Add to `config.yaml`:
   ```yaml
   api_keys:
     fred: "your-key-here"
   ```

Enables macroeconomic data queries (GDP, inflation, interest rates).

### Alpha Vantage (Stock Data)

1. Visit: https://www.alphavantage.co/support/#api-key
2. Get free key (25 calls/day)
3. Add to `config.yaml`:
   ```yaml
   api_keys:
     alpha_vantage: "your-key-here"
   ```

Provides alternative stock data source (currently not heavily used).

## Verification Checklist

✅ LM Studio installed and model loaded
✅ Server running on port 1234
✅ Python virtual environment activated
✅ Dependencies installed (`uv pip install -e .`)
✅ `config.yaml` model name matches loaded model
✅ `test_llm.py` returns successful response
✅ Yahoo Finance test returns "Apple Inc."
✅ First query completes and generates report

## Next Steps

- Read `README.md` for usage examples
- Check `TROUBLESHOOTING.md` if you encounter issues
- Experiment with different queries
- Customize `config.yaml` for your preferences

## Performance Tips

**For faster results:**
- Use 20B models (gpt-oss-20b-mlx)
- Set `enable_reflection: false`
- Lower `max_steps` to 8-10
- Reduce `max_tokens` to 1000

**For better quality:**
- Use 70-80B models (qwen3-next-80b)
- Keep `enable_reflection: true`
- Increase `temperature` to 0.8
- Allow full 15 steps

## Support

If you encounter issues:

1. Check `TROUBLESHOOTING.md`
2. Run `test_llm.py` to diagnose
3. Verify LM Studio model is loaded and ready
4. Check Yahoo Finance API status
5. Review LM Studio logs (Help → Show Logs)

---

**You're ready!** Run your first query:

```bash
source .venv/bin/activate
python -m sentinel "Is Tesla (TSLA) a good investment?"
```
