# Troubleshooting Guide

## LLM Issues

### Symptom: Agent hangs during "Planning" phase

**Cause:** LM Studio model not loaded or slow inference

**Solutions:**

#### 1. Verify LM Studio Model is Loaded

The `/v1/models` endpoint shows **downloaded** models, not **loaded** models.

1. Open LM Studio application
2. Go to "Local Server" tab
3. Click "Select a model to load"
4. Choose a model from the dropdown
5. Wait for it to load (shows "Ready" status)
6. Model must stay loaded while Sentinel runs

**Recommended models for Sentinel:**
- Fast: `gpt-oss-20b-mlx` or `openai/gpt-oss-20b` (20B parameters)
- Balanced: `qwen3-next-80b` or similar 70B models  
- Best quality: `qwen/qwen3-coder-next` (80B, but slow)

#### 2. Update config.yaml with loaded model

Match the model name EXACTLY as shown in LM Studio:

```yaml
llm:
  endpoint: "http://localhost:1234/v1"
  model: "gpt-oss-20b-mlx"  # ← Must match LM Studio exactly
  temperature: 0.7
  max_tokens: 1500  # Lower for faster responses
  timeout: 180  # Increase if using large models
```

#### 3. Test LLM connectivity

```bash
cd ~/Projects/sentinel
source .venv/bin/activate
python test_llm.py
```

Should output:
```
✓ Available models:
  - gpt-oss-20b-mlx
  - ...
✓ Response: hello
✓ LLM endpoint is working correctly!
```

If this hangs, the model is not loaded in LM Studio.

#### 4. Use Ollama instead

If LM Studio is problematic:

```bash
# Install Ollama
brew install ollama

# Pull a fast model
ollama pull qwen2.5-coder:20b

# Start server (runs automatically)
ollama serve
```

Update `config.yaml`:
```yaml
llm:
  endpoint: "http://localhost:11434/v1"
  model: "qwen2.5-coder:20b"
```

### Symptom: "LLM request failed: timeout"

**Cause:** Model is too large/slow for the timeout setting

**Solutions:**

1. **Increase timeout** in `config.yaml`:
   ```yaml
   llm:
     timeout: 300  # 5 minutes
   ```

2. **Reduce max_tokens**:
   ```yaml
   llm:
     max_tokens: 1000  # Faster generation
   ```

3. **Use a smaller/faster model**:
   - 20B models: ~5-10 seconds per response
   - 70-80B models: ~30-60 seconds per response

4. **Use quantized models** (if using Ollama):
   ```bash
   ollama pull qwen2.5-coder:20b-q4_K_M  # Faster quantization
   ```

### Symptom: "Model not found"

**Cause:** Model name mismatch between config and LM Studio

**Solution:**

1. List available models:
   ```bash
   curl http://localhost:1234/v1/models | python3 -m json.tool
   ```

2. Copy EXACT model ID into `config.yaml`:
   ```yaml
   llm:
     model: "exact-id-from-api"  # Case-sensitive!
   ```

## Financial Data Issues

### Symptom: "Failed to fetch stock info"

**Causes:**
- Invalid ticker symbol
- Yahoo Finance API rate limiting
- Network connectivity

**Solutions:**

1. **Verify ticker symbol**:
   ```bash
   python -c "import yfinance as yf; print(yf.Ticker('AAPL').info.get('longName'))"
   ```

2. **Wait for rate limits** (Yahoo Finance throttles aggressive requests)

3. **Check network**:
   ```bash
   ping yahoo.com
   ```

### Symptom: "SEC filing fetch failed"

**Note:** Full SEC EDGAR parsing is not yet implemented. The tool falls back to Yahoo Finance financial statements.

**Workaround:**
- Use `get_financials(ticker)` which pulls from Yahoo Finance
- Manually review SEC filings at https://www.sec.gov/edgar/searchedgar/companysearch.html

### Symptom: "FRED data fetch failed: FRED API key not configured"

**Solution:**

1. Get free FRED API key: https://fred.stlouisfed.org/docs/api/api_key.html

2. Add to `config.yaml`:
   ```yaml
   api_keys:
     fred: "your-api-key-here"
   ```

3. FRED is optional - agent works without it

## Installation Issues

### Symptom: "Command not found: sentinel"

**Cause:** Not using virtual environment or not installed in editable mode

**Solution:**
```bash
cd ~/Projects/sentinel
source .venv/bin/activate
pip list | grep sentinel  # Should show "sentinel 0.1.0"

# If not shown, reinstall:
uv pip install -e .
```

### Symptom: "ModuleNotFoundError: No module named 'yfinance'"

**Cause:** Dependencies not installed

**Solution:**
```bash
cd ~/Projects/sentinel
source .venv/bin/activate
uv pip install -e .
```

## Performance Optimization

### Agent is too slow

1. **Use smaller model**:
   ```yaml
   llm:
     model: "gpt-oss-20b-mlx"  # Instead of 80B
   ```

2. **Disable reflection** (faster but less accurate):
   ```yaml
   agent:
     enable_reflection: false
   ```

3. **Reduce max_steps**:
   ```yaml
   agent:
     max_steps: 8  # Fewer research steps
   ```

4. **Lower temperature** (faster generation):
   ```yaml
   llm:
     temperature: 0.3
   ```

### Reports are too verbose

Edit `sentinel/report.py` and modify `_create_report_content()` to customize output format.

## Common Errors

### "Config file not found"

**Cause:** Running from wrong directory

**Solution:**
```bash
cd ~/Projects/sentinel  # Must run from project root
python -m sentinel "query"
```

### "Loop detected, skipping duplicate"

**Cause:** Agent planned same step twice (this is normal/expected)

**Impact:** None - loop detection is working correctly

**Action:** No action needed - agent continues

### Empty reports directory

**Cause:** Reports saved to `~/Projects/sentinel/reports/` by default

**Verify:**
```bash
ls -la ~/Projects/sentinel/reports/
```

**Change location** in `config.yaml`:
```yaml
output:
  reports_dir: "/path/to/your/reports"
```

## Debug Mode

Enable verbose logging:

```python
# In sentinel/agent.py, add to __init__:
import logging
logging.basicConfig(level=logging.DEBUG)
```

Or run with Python debug flag:
```bash
python -u -m sentinel "query" 2>&1 | tee debug.log
```

## Getting Help

1. Check this troubleshooting guide
2. Review README.md for configuration examples
3. Test LLM endpoint with `test_llm.py`
4. Check LM Studio logs (Help → Show Logs)
5. Verify Yahoo Finance API status: https://finance.yahoo.com/

## Known Limitations

- **SEC EDGAR parsing not implemented** - uses Yahoo Finance instead
- **Peer detection limited** - manual peer selection recommended
- **No real-time data** - all data is delayed (Yahoo Finance)
- **Rate limits** - Yahoo Finance, Alpha Vantage have limits
- **LLM hallucinations possible** - always verify critical data
