"""FastAPI web server for Sentinel"""
import asyncio
import json
from pathlib import Path
from typing import AsyncGenerator
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yaml
from queue import Queue
import threading

from .llm import LocalLLM
from .tools import FinancialTools
from .report import ReportGenerator
from .agent import SentinelAgent
from .scanner import EntryPointScanner


class ResearchRequest(BaseModel):
    query: str


class EntryPointRequest(BaseModel):
    budget: float
    risk_tolerance: str = "moderate"  # conservative/moderate/aggressive


class Config:
    """Shared configuration"""
    _instance = None
    
    def __init__(self):
        config_path = Path(__file__).parent.parent / "config.yaml"
        with open(config_path, 'r') as f:
            self.data = yaml.safe_load(f)
        
        # Initialize components
        llm_config = self.data.get('llm', {})
        self.llm = LocalLLM(
            endpoint=llm_config.get('endpoint', 'http://localhost:1234/v1'),
            model=llm_config.get('model', 'qwen/qwen3-coder-next'),
            temperature=llm_config.get('temperature', 0.7),
            max_tokens=llm_config.get('max_tokens', 2000),
            timeout=llm_config.get('timeout', 120)
        )
        
        api_keys = self.data.get('api_keys', {})
        sec_config = self.data.get('sec', {})
        self.tools = FinancialTools(
            sec_user_agent=sec_config.get('user_agent', 'Sentinel Agent'),
            fred_api_key=api_keys.get('fred', ''),
            alpha_vantage_key=api_keys.get('alpha_vantage', '')
        )
        
        output_config = self.data.get('output', {})
        self.report_gen = ReportGenerator(
            reports_dir=output_config.get('reports_dir', '~/Projects/sentinel/reports')
        )
        
        agent_config = self.data.get('agent', {})
        self.agent_config = agent_config
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = Config()
        return cls._instance


app = FastAPI(title="Sentinel Financial Research API", version="0.1.0")

# CORS middleware for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/status")
async def get_status():
    """Check LLM and system status"""
    config = Config.get_instance()
    llm_available = config.llm.is_available()
    
    return {
        "llm_available": llm_available,
        "llm_endpoint": config.data['llm']['endpoint'],
        "llm_model": config.data['llm']['model'],
        "max_steps": config.agent_config.get('max_steps', 15)
    }


@app.get("/api/reports")
async def list_reports():
    """List all saved reports"""
    config = Config.get_instance()
    reports_dir = Path(config.data['output']['reports_dir']).expanduser()
    
    if not reports_dir.exists():
        return {"reports": []}
    
    reports = []
    for file in sorted(reports_dir.glob("*.md"), reverse=True):
        reports.append({
            "filename": file.name,
            "created": file.stat().st_mtime,
            "size": file.stat().st_size
        })
    
    return {"reports": reports}


@app.get("/api/reports/{filename}")
async def get_report(filename: str):
    """Get a specific report"""
    config = Config.get_instance()
    reports_dir = Path(config.data['output']['reports_dir']).expanduser()
    report_path = reports_dir / filename
    
    # Security: prevent path traversal
    if not report_path.resolve().is_relative_to(reports_dir.resolve()):
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    with open(report_path, 'r') as f:
        content = f.read()
    
    return {
        "filename": filename,
        "content": content,
        "created": report_path.stat().st_mtime
    }


async def research_stream(query: str) -> AsyncGenerator[str, None]:
    """Run research and stream progress via SSE"""
    config = Config.get_instance()
    
    # Queue for thread-safe communication
    event_queue = Queue()
    
    def on_step(event: dict):
        """Callback to capture agent progress"""
        event_queue.put(event)
    
    def run_research():
        """Run research in background thread"""
        try:
            agent = SentinelAgent(
                llm=config.llm,
                tools=config.tools,
                report_gen=config.report_gen,
                max_steps=config.agent_config.get('max_steps', 15),
                enable_reflection=config.agent_config.get('enable_reflection', True),
                verbose=False,  # Disable console output for web
                on_step=on_step
            )
            
            report_path = agent.research(query)
            event_queue.put({"phase": "complete", "report_path": report_path})
        except Exception as e:
            event_queue.put({"phase": "error", "error": str(e)})
        finally:
            event_queue.put(None)  # Signal completion
    
    # Start research in background thread
    thread = threading.Thread(target=run_research, daemon=True)
    thread.start()
    
    # Stream events
    while True:
        # Non-blocking check with timeout
        try:
            event = event_queue.get(timeout=0.1)
        except:
            await asyncio.sleep(0.1)
            continue
        
        if event is None:
            break
        
        yield f"data: {json.dumps(event)}\n\n"
        await asyncio.sleep(0.01)  # Small delay for browser parsing
    
    yield "data: {\"phase\": \"done\"}\n\n"


@app.post("/api/research")
async def research(request: ResearchRequest):
    """Start research with streaming progress"""
    if not request.query or len(request.query.strip()) == 0:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    return StreamingResponse(
        research_stream(request.query),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )


async def entry_point_stream(budget: float, risk_tolerance: str) -> AsyncGenerator[str, None]:
    """Scan for entry points and stream progress via SSE"""
    config = Config.get_instance()
    
    # Queue for thread-safe communication
    event_queue = Queue()
    
    def on_progress(event: dict):
        """Callback to capture scanner progress"""
        event_queue.put(event)
    
    def run_scan():
        """Run scan in background thread"""
        try:
            scanner = EntryPointScanner(llm=config.llm)
            picks = scanner.scan(budget, risk_tolerance, on_progress=on_progress)
            
            # Send results
            event_queue.put({
                "phase": "complete",
                "picks": [
                    {
                        "ticker": p.ticker,
                        "name": p.name,
                        "price": p.price,
                        "shares": p.shares_affordable,
                        "total_cost": p.price * p.shares_affordable,
                        "value_score": p.value_score,
                        "momentum_score": p.momentum_score,
                        "quality_score": p.quality_score,
                        "dividend_score": p.dividend_score,
                        "total_score": p.total_score,
                        "signal_strength": p.signal_strength,
                        "risk_level": p.risk_level,
                        "rationale": p.rationale
                    }
                    for p in picks
                ]
            })
        except Exception as e:
            event_queue.put({"phase": "error", "error": str(e)})
        finally:
            event_queue.put(None)  # Signal completion
    
    # Start scan in background thread
    thread = threading.Thread(target=run_scan, daemon=True)
    thread.start()
    
    # Stream events
    while True:
        try:
            event = event_queue.get(timeout=0.1)
        except:
            await asyncio.sleep(0.1)
            continue
        
        if event is None:
            break
        
        yield f"data: {json.dumps(event)}\n\n"
        await asyncio.sleep(0.01)
    
    yield "data: {\"phase\": \"done\"}\n\n"


@app.post("/api/entry-point")
async def find_entry_points(request: EntryPointRequest):
    """Find optimal entry points based on budget"""
    if request.budget <= 0:
        raise HTTPException(status_code=400, detail="Budget must be positive")
    
    if request.risk_tolerance not in ['conservative', 'moderate', 'aggressive']:
        raise HTTPException(status_code=400, detail="Invalid risk tolerance")
    
    return StreamingResponse(
        entry_point_stream(request.budget, request.risk_tolerance),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )


# Serve static files (frontend)
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")


@app.get("/")
async def root():
    """Serve index.html"""
    static_file = Path(__file__).parent / "static" / "index.html"
    if static_file.exists():
        return FileResponse(static_file)
    return {"message": "Sentinel API is running. Frontend not found."}
