"""CLI entry point for Sentinel"""
import sys
import yaml
from pathlib import Path
from rich.console import Console
from .llm import LocalLLM
from .tools import FinancialTools
from .report import ReportGenerator
from .agent import SentinelAgent


def start_web_server():
    """Start the FastAPI web server"""
    import uvicorn
    from pathlib import Path
    
    # Load config for web settings
    config = load_config()
    web_config = config.get('web', {})
    host = web_config.get('host', '0.0.0.0')
    port = web_config.get('port', 8500)
    
    console = Console()
    console.print(f"[green]✓[/green] Starting web server on http://{host}:{port}")
    console.print(f"[dim]Access the UI at http://localhost:{port}[/dim]\n")
    
    # Run uvicorn
    uvicorn.run(
        "sentinel.api:app",
        host=host,
        port=port,
        reload=False,
        log_level="info"
    )


def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file"""
    config_file = Path(config_path)
    if not config_file.exists():
        # Look in project root
        config_file = Path(__file__).parent.parent / "config.yaml"
    
    if not config_file.exists():
        raise FileNotFoundError(
            f"Config file not found. Please create config.yaml in project root.\n"
            f"Looked in: {config_path} and {config_file}"
        )
    
    with open(config_file, 'r') as f:
        return yaml.safe_load(f)


def main():
    """Main CLI entry point"""
    console = Console()
    
    # Parse command line arguments
    if len(sys.argv) < 2:
        console.print("[red]Error:[/red] No query provided")
        console.print("\n[yellow]Usage:[/yellow]")
        console.print('  python -m sentinel "Your financial question here"')
        console.print('  python -m sentinel --serve  # Start web UI')
        console.print('  sentinel "Is AAPL undervalued compared to peers?"')
        console.print("\n[yellow]Examples:[/yellow]")
        console.print('  • "Analyze Tesla (TSLA) - is it a good investment?"')
        console.print('  • "Compare Apple and Microsoft fundamentals"')
        console.print('  • "What are the risks investing in tech sector right now?"')
        sys.exit(1)
    
    # Check for --serve flag
    if sys.argv[1] == '--serve':
        console.print("[cyan]🚀 Starting Sentinel Web UI...[/cyan]")
        start_web_server()
        return
    
    query = " ".join(sys.argv[1:])
    
    # Load configuration
    try:
        config = load_config()
    except Exception as e:
        console.print(f"[red]Config Error:[/red] {e}")
        sys.exit(1)
    
    # Initialize components
    try:
        # LLM
        llm_config = config.get('llm', {})
        llm = LocalLLM(
            endpoint=llm_config.get('endpoint', 'http://localhost:1234/v1'),
            model=llm_config.get('model', 'qwen/qwen3-coder-next'),
            temperature=llm_config.get('temperature', 0.7),
            max_tokens=llm_config.get('max_tokens', 2000),
            timeout=llm_config.get('timeout', 120)
        )
        
        # Check LLM availability
        console.print("[dim]Checking LLM endpoint...[/dim]")
        if not llm.is_available():
            console.print(
                "[yellow]⚠️  Warning:[/yellow] LLM endpoint not responding.\n"
                f"Make sure LM Studio is running at {llm_config.get('endpoint')}\n"
                "The agent will attempt to continue but may fail.\n"
            )
        else:
            console.print("[green]✓[/green] LLM endpoint ready\n")
        
        # Tools
        api_keys = config.get('api_keys', {})
        sec_config = config.get('sec', {})
        tools = FinancialTools(
            sec_user_agent=sec_config.get('user_agent', 'Sentinel Agent'),
            fred_api_key=api_keys.get('fred', ''),
            alpha_vantage_key=api_keys.get('alpha_vantage', '')
        )
        
        # Report Generator
        output_config = config.get('output', {})
        report_gen = ReportGenerator(
            reports_dir=output_config.get('reports_dir', '~/Projects/sentinel/reports')
        )
        
        # Agent
        agent_config = config.get('agent', {})
        agent = SentinelAgent(
            llm=llm,
            tools=tools,
            report_gen=report_gen,
            max_steps=agent_config.get('max_steps', 15),
            enable_reflection=agent_config.get('enable_reflection', True),
            verbose=agent_config.get('verbose', True)
        )
        
    except Exception as e:
        console.print(f"[red]Initialization Error:[/red] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Run research
    try:
        report_path = agent.research(query)
        console.print(f"\n[bold green]🎉 Research complete![/bold green]")
        console.print(f"[dim]Open report:[/dim] {report_path}")
    except KeyboardInterrupt:
        console.print("\n[yellow]Research interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[red]Research Error:[/red] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
