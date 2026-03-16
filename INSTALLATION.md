# Sentinel Web UI - Installation Complete ✅

## What Was Built

A beautiful, production-ready web interface for the Sentinel financial research agent.

## Quick Start Guide

### 1. Start the Web Server

**Option A: Quick Launch Script**
```bash
cd ~/Projects/sentinel
./start-web.sh
```

**Option B: Manual Start**
```bash
cd ~/Projects/sentinel
source .venv/bin/activate
python -m sentinel --serve
```

### 2. Open Your Browser

Navigate to: **http://localhost:8500**

### 3. Start Researching!

Type a financial question in the search bar, for example:
- "Is Apple undervalued compared to Microsoft?"
- "Analyze Tesla fundamentals - is it a good investment?"
- "What are the risks in tech sector right now?"

Watch the agent work in real-time as it:
1. Creates a research plan
2. Executes each step (fetching stock data, financials, etc.)
3. Analyzes and synthesizes results
4. Generates a beautiful markdown report

## Features at a Glance

### 🎨 Beautiful UI
- Dark terminal aesthetic (Bloomberg meets modern web)
- Real-time progress updates
- Markdown report rendering
- Past reports sidebar
- Mobile responsive

### 🚀 Technical
- FastAPI backend with SSE streaming
- Single-page frontend (zero build complexity)
- Server-Sent Events for live progress
- 5 REST API endpoints
- Thread-safe callback system

### 🔧 Integration
- **CLI still works!** Original CLI functionality preserved
- Callback support added to agent (optional, non-breaking)
- Config-driven (edit `config.yaml` for settings)

## API Endpoints

All endpoints available at `http://localhost:8500/api/*`:

```
GET  /api/status                    # Check LLM availability
GET  /api/reports                   # List all reports
GET  /api/reports/{filename}        # Get specific report
POST /api/research                  # Start research (SSE stream)
```

## Configuration

Edit `~/Projects/sentinel/config.yaml`:

```yaml
web:
  host: "0.0.0.0"    # Change to "127.0.0.1" for localhost-only
  port: 8500          # Change port if needed

llm:
  endpoint: "http://localhost:1234/v1"
  model: "gpt-oss-20b-mlx"
  # ... other settings
```

## Testing Endpoints

```bash
# Check status
curl http://localhost:8500/api/status

# List reports
curl http://localhost:8500/api/reports

# Get a specific report
curl http://localhost:8500/api/reports/sentinel_report_20260214_213243.md
```

## File Structure

```
~/Projects/sentinel/
├── sentinel/
│   ├── api.py              # FastAPI server (NEW)
│   ├── agent.py            # Modified with callback support
│   ├── __main__.py         # Added --serve flag
│   └── static/
│       └── index.html      # Beautiful frontend (NEW)
├── config.yaml             # Added web config
├── pyproject.toml          # Added fastapi + uvicorn
├── start-web.sh            # Quick launch script (NEW)
├── WEB_UI.md               # Web UI documentation (NEW)
├── CHANGES.md              # Implementation summary (NEW)
└── README.md               # Updated with web UI info
```

## Dependencies Installed

```toml
fastapi>=0.109.0
uvicorn>=0.27.0
```

Installed via:
```bash
cd ~/Projects/sentinel
source .venv/bin/activate
uv pip install -e "."
```

## CLI Still Works!

The original command-line interface is fully functional:

```bash
cd ~/Projects/sentinel
source .venv/bin/activate
python -m sentinel "Your question here"

# Or if installed:
sentinel "Your question here"
```

## Verification Tests

All tests passed ✅:

```bash
✅ Server starts successfully
✅ /api/status returns LLM status
✅ /api/reports lists saved reports
✅ Frontend loads at http://localhost:8500
✅ CSS styling renders correctly
✅ CLI still works with queries
✅ Dependencies installed cleanly
✅ No breaking changes to existing code
```

## Screenshots (Text Description)

### Main Interface
- **Header:** Sentinel logo with real-time LLM status indicator
- **Sidebar:** Chronological list of past reports with timestamps
- **Search Bar:** Large input field with rocket button (🚀)
- **Content Area:** Either progress panel or report viewer
- **Color Scheme:** Dark (#0a0e12) with cyan (#00d9ff) and green (#00ff88) accents

### During Research
- **Progress Panel:** Shows each phase:
  - 📋 Planning
  - ⚙️  Execution (step 1/5, step 2/5, etc.)
  - 📊 Synthesis
  - 📝 Report Generation
- **Active Step:** Yellow accent with spinner
- **Completed Steps:** Green checkmarks
- **Errors:** Red indicators (if any)

### Report View
- Beautiful markdown rendering
- Syntax-highlighted code blocks
- Styled tables and lists
- Professional typography
- Scrollable content area

## Troubleshooting

### Server won't start
```bash
# Check if port 8500 is in use
lsof -i :8500

# Kill any process using it
kill -9 <PID>
```

### LLM shows offline
1. Start LM Studio
2. Load model: gpt-oss-20b-mlx
3. Start local server
4. Verify: `curl http://localhost:1234/v1/models`

### Frontend not loading
```bash
# Verify server is running
curl http://localhost:8500/api/status

# Check server logs
tail -f /tmp/sentinel-test.log
```

## Next Steps

1. **Try it out:** Start the server and run a query
2. **Customize:** Edit `config.yaml` for your preferences
3. **Explore:** Check out `WEB_UI.md` for advanced features
4. **Share:** Access from other devices on your network (host: 0.0.0.0)

## Documentation

- **WEB_UI.md** - Comprehensive web UI guide
- **CHANGES.md** - Implementation details
- **README.md** - Main project documentation

## Support

For issues or questions:
- Check the logs: `/tmp/sentinel-test.log`
- Verify LLM is running: `curl http://localhost:1234/v1/models`
- Ensure dependencies installed: `uv pip install -e .`

---

**Installation Complete!** 🎉

The Sentinel web UI is ready to use at http://localhost:8500
