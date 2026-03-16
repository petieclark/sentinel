"""Core agent - plan → execute → reflect loop"""
from typing import List, Dict, Any
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from .llm import LocalLLM
from .planner import TaskPlanner
from .tools import FinancialTools
from .report import ReportGenerator


class SentinelAgent:
    """Autonomous financial research agent with plan-execute-reflect architecture"""
    
    def __init__(self, llm: LocalLLM, tools: FinancialTools, 
                 report_gen: ReportGenerator, max_steps: int = 15,
                 enable_reflection: bool = True, verbose: bool = True,
                 on_step: callable = None):
        self.llm = llm
        self.tools = tools
        self.report_gen = report_gen
        self.planner = TaskPlanner(llm)
        self.max_steps = max_steps
        self.enable_reflection = enable_reflection
        self.verbose = verbose
        self.console = Console()
        self.on_step = on_step  # Callback for streaming progress
        
        self.execution_history: List[Dict] = []
        self.visited_states = set()  # For loop detection
    
    def research(self, query: str) -> str:
        """Main research method - returns path to generated report"""
        self.console.print(Panel.fit(
            f"[bold cyan]Query:[/bold cyan] {query}",
            title="🔍 Sentinel Financial Research Agent"
        ))
        
        # Phase 1: Planning
        self.console.print("\n[yellow]📋 Phase 1: Planning[/yellow]")
        if self.on_step:
            self.on_step({"phase": "planning", "status": "in_progress"})
        plan = self.planner.create_plan(query)
        self._display_plan(plan)
        if self.on_step:
            self.on_step({"phase": "planning", "status": "complete", "plan": plan})
        
        # Phase 2: Execution
        self.console.print("\n[yellow]⚙️  Phase 2: Execution[/yellow]")
        if self.on_step:
            self.on_step({"phase": "execution", "status": "in_progress"})
        execution_results = self._execute_plan(plan)
        if self.on_step:
            self.on_step({"phase": "execution", "status": "complete"})
        
        # Phase 3: Synthesis
        self.console.print("\n[yellow]📊 Phase 3: Analysis & Synthesis[/yellow]")
        if self.on_step:
            self.on_step({"phase": "synthesis", "status": "in_progress"})
        final_analysis = self._synthesize_results(query, execution_results)
        if self.on_step:
            self.on_step({"phase": "synthesis", "status": "complete"})
        
        # Phase 4: Report Generation
        self.console.print("\n[yellow]📝 Phase 4: Report Generation[/yellow]")
        if self.on_step:
            self.on_step({"phase": "report", "status": "in_progress"})
        report_path = self.report_gen.generate(query, execution_results, final_analysis)
        if self.on_step:
            self.on_step({"phase": "report", "status": "complete", "report_path": report_path})
        
        self.console.print(f"\n[bold green]✅ Report saved to:[/bold green] {report_path}")
        return report_path
    
    def _display_plan(self, plan: List[Dict]):
        """Display execution plan"""
        for i, step in enumerate(plan, 1):
            tool = step.get('tool', 'unknown')
            desc = step.get('description', '')
            params = step.get('params', {})
            param_str = ', '.join([f"{k}={v}" for k, v in params.items()])
            self.console.print(f"  {i}. [cyan]{tool}[/cyan]({param_str}) - {desc}")
    
    def _execute_plan(self, plan: List[Dict]) -> List[Dict]:
        """Execute plan steps with reflection"""
        results = []
        context = ""
        
        for step_num, step in enumerate(plan, 1):
            if step_num > self.max_steps:
                self.console.print(f"[yellow]⚠️  Max steps ({self.max_steps}) reached[/yellow]")
                break
            
            # Loop detection
            state = f"{step['tool']}:{str(step['params'])}"
            if state in self.visited_states:
                self.console.print(f"[yellow]⚠️  Loop detected, skipping duplicate: {step['tool']}[/yellow]")
                continue
            self.visited_states.add(state)
            
            self.console.print(f"\n[bold]Step {step_num}/{len(plan)}:[/bold] {step.get('description', step['tool'])}")
            
            # Notify callback
            if self.on_step:
                self.on_step({
                    "phase": "execution",
                    "step": step_num,
                    "total_steps": len(plan),
                    "tool": step['tool'],
                    "description": step.get('description', step['tool']),
                    "status": "executing"
                })
            
            # Execute tool
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=self.console,
                transient=True
            ) as progress:
                task = progress.add_task(f"Executing {step['tool']}...", total=None)
                result = self._execute_tool(step['tool'], step['params'])
                progress.update(task, completed=True)
            
            # Notify callback of completion
            if self.on_step:
                self.on_step({
                    "phase": "execution",
                    "step": step_num,
                    "total_steps": len(plan),
                    "tool": step['tool'],
                    "description": step.get('description', step['tool']),
                    "status": "complete",
                    "has_error": 'error' in result if isinstance(result, dict) else False
                })
            
            # Display result summary
            if isinstance(result, dict) and 'error' in result:
                self.console.print(f"  [red]❌ Error:[/red] {result['error']}")
            else:
                self.console.print(f"  [green]✓[/green] Data retrieved")
            
            # Reflect on result
            reflection = ""
            if self.enable_reflection and 'error' not in result:
                reflection = self._reflect_on_result(step, result, context)
                if self.verbose and reflection:
                    self.console.print(f"  [dim]💭 {reflection[:150]}...[/dim]")
                context += f"\n{reflection}"
            
            results.append({
                **step,
                "result": result,
                "reflection": reflection
            })
        
        return results
    
    def _execute_tool(self, tool_name: str, params: Dict) -> Any:
        """Execute a single tool call"""
        try:
            if tool_name == "get_stock_info":
                return self.tools.get_stock_info(params.get("ticker", ""))
            elif tool_name == "get_financials":
                return self.tools.get_financials(params.get("ticker", ""))
            elif tool_name == "get_price_history":
                return self.tools.get_price_history(
                    params.get("ticker", ""),
                    params.get("period", "1y")
                )
            elif tool_name == "get_fred_data":
                return self.tools.get_fred_data(params.get("series_id", ""))
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"error": str(e)}
    
    def _reflect_on_result(self, step: Dict, result: Any, context: str) -> str:
        """Reflect on step result to extract insights"""
        prompt = f"""Analyze this financial data result and extract 2-3 key insights.

Step: {step.get('description', step['tool'])}
Result: {str(result)[:1000]}

Previous context: {context[:500]}

Provide brief, actionable insights (2-3 sentences max):"""
        
        try:
            messages = [
                {"role": "system", "content": "You are a financial analyst. Extract key insights concisely."},
                {"role": "user", "content": prompt}
            ]
            return self.llm.chat(messages, temperature=0.5)
        except:
            return ""
    
    def _synthesize_results(self, query: str, results: List[Dict]) -> str:
        """Synthesize all results into final analysis"""
        # Compile reflections only (not raw data - avoids context overflow on local models)
        data_summary = []
        for r in results:
            if 'error' not in r.get('result', {}):
                reflection = r.get('reflection', 'Data retrieved')
                # Truncate each reflection to avoid blowing up context
                if len(reflection) > 300:
                    reflection = reflection[:300] + "..."
                data_summary.append(f"- {r['description']}: {reflection}")
        
        prompt = f"""Based on the financial research conducted, provide a comprehensive investment analysis.

Original Question: {query}

Research Findings:
{chr(10).join(data_summary)}

Provide a structured analysis covering:
1. Current State (company fundamentals, market position)
2. Financial Health (key metrics, trends)
3. Valuation Assessment (is it undervalued/overvalued?)
4. Risks & Opportunities
5. Final Recommendation (with clear reasoning)

Be specific, data-driven, and balanced. Acknowledge uncertainties."""
        
        try:
            messages = [
                {"role": "system", "content": "You are an expert financial analyst providing investment research."},
                {"role": "user", "content": prompt}
            ]
            analysis = self.llm.chat(messages, temperature=0.7)
            
            # Display summary
            self.console.print(Panel(
                analysis[:500] + "..." if len(analysis) > 500 else analysis,
                title="🎯 Executive Summary",
                border_style="green"
            ))
            
            return analysis
        except Exception as e:
            return f"Failed to synthesize results: {e}\n\nRaw data available in report."
