# Sentinel Web UI

A beautiful, terminal-inspired web interface for the Sentinel financial research agent.

## Features

### Backend (FastAPI)
- **POST /api/research** - Start research with Server-Sent Events (SSE) for real-time progress
- **GET /api/reports** - List all saved reports
- **GET /api/reports/{filename}** - Retrieve a specific report
- **GET /api/status** - Check LLM availability and system status

### Frontend
- **Dark Terminal Aesthetic** - Bloomberg terminal meets modern web
- **Real-Time Progress** - Watch the agent plan, execute, and synthesize live
- **Report Viewer** - Beautiful markdown rendering with syntax highlighting
- **Past Reports Sidebar** - Quick access to historical research
- **Mobile Responsive** - Works on all screen sizes
- **Single Page App** - Zero dependencies, pure HTML/CSS/JS + marked.js

## Quick Start

### Option 1: Launch Script
```bash
cd ~/Projects/sentinel
./start-web.sh
```

### Option 2: Direct Command
```bash
cd ~/Projects/sentinel
source .venv/bin/activate
python -m sentinel --serve
```

### Option 3: Installed CLI
```bash
sentinel --serve
```

The web UI will be available at: **http://localhost:8500**

## Configuration

Edit `config.yaml`:
```yaml
web:
  host: "0.0.0.0"  # Bind to all interfaces (use 127.0.0.1 for local-only)
  port: 8500        # Web server port
```

## Usage

1. **Start the server** using one of the methods above
2. **Open your browser** to http://localhost:8500
3. **Enter a financial question** in the search bar
4. **Watch the agent work** - real-time progress updates for each step
5. **View the report** - beautifully rendered markdown with analysis

### Example Queries
- "Is Apple undervalued compared to Microsoft?"
- "Analyze Tesla's fundamentals - is it a good investment?"
- "What are the risks investing in tech sector right now?"
- "Compare NVIDIA and AMD financial health"

## Architecture

### Streaming Progress
The backend uses Server-Sent Events (SSE) to stream research progress in real-time:

1. **Planning Phase** - Agent creates execution plan
2. **Execution Phase** - Step-by-step tool execution with live updates
3. **Synthesis Phase** - AI analysis of gathered data
4. **Report Generation** - Final markdown report saved

### Callbacks
The `SentinelAgent` now supports an optional `on_step` callback:

```python
def on_step(event: dict):
    print(event)
    # Example event:
    # {
    #   "phase": "execution",
    #   "step": 2,
    #   "total_steps": 5,
    #   "tool": "get_stock_info",
    #   "description": "Fetch Tesla company info",
    #   "status": "executing"
    # }

agent = SentinelAgent(llm, tools, report_gen, on_step=on_step)
```

## CLI Still Works!

The original CLI remains fully functional:

```bash
python -m sentinel "Your question here"
# or
sentinel "Your question here"
```

## Tech Stack

**Backend:**
- FastAPI 0.109+
- Uvicorn (ASGI server)
- Server-Sent Events (SSE) for streaming

**Frontend:**
- Vanilla JavaScript (no framework bloat)
- Marked.js for markdown rendering
- Pure CSS (no preprocessors)
- Dark terminal theme with green/cyan accents

## Development

### Project Structure
```
sentinel/
├── api.py              # FastAPI server
├── agent.py            # Modified to support callbacks
├── __main__.py         # CLI entry point (added --serve)
├── static/
│   └── index.html      # Single-page web app
└── ...
```

### Adding New Endpoints

Edit `sentinel/api.py`:

```python
@app.get("/api/custom")
async def custom_endpoint():
    return {"message": "Hello"}
```

### Customizing the UI

Edit `sentinel/static/index.html`:
- Modify CSS variables in `:root` for colors
- Update JavaScript for new features
- Add new event handlers for backend events

## Troubleshooting

### Web UI not loading
- Check the server is running: `curl http://localhost:8500/api/status`
- Verify port 8500 is not in use: `lsof -i :8500`
- Check LM Studio is running at http://localhost:1234/v1

### LLM shows as offline
- Start LM Studio
- Load the model: `gpt-oss-20b-mlx` (or update config.yaml)
- Verify endpoint: `curl http://localhost:1234/v1/models`

### Reports not appearing
- Check `~/Projects/sentinel/reports/` directory exists
- Verify permissions: `ls -la ~/Projects/sentinel/reports/`
- Run a CLI query first to test: `sentinel "test query"`

## Security Notes

- **Local-only by default** - Change `host: "0.0.0.0"` to `host: "127.0.0.1"` in config.yaml for localhost-only access
- **No authentication** - Do not expose to the internet without adding auth
- **Path traversal protection** - Report filenames are validated
- **No secrets in frontend** - All API keys stay server-side

## Future Enhancements

Possible additions:
- WebSocket support for bidirectional communication
- Report export (PDF, CSV)
- Multi-user support with authentication
- Chart visualization for financial data
- Saved query templates
- Report comparison mode
- Dark/light theme toggle

## License

Same as parent project (Sentinel).
