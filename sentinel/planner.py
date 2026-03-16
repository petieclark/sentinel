"""Task planner - decomposes questions into actionable steps"""
from typing import List, Dict
from .llm import LocalLLM
from .tools import TOOLS


class TaskPlanner:
    """Decomposes complex financial questions into executable steps"""
    
    def __init__(self, llm: LocalLLM):
        self.llm = llm
    
    def create_plan(self, query: str, context: str = "") -> List[Dict[str, str]]:
        """
        Create an execution plan for the given query
        Returns list of steps with tool calls
        """
        tools_desc = self._format_tools()
        
        system_prompt = f"""You are a financial research task planner. Break down user queries into specific, actionable steps using available tools.

Available tools:
{tools_desc}

Rules:
1. Each step should call ONE tool with specific parameters
2. Steps should build on each other logically
3. Be specific with ticker symbols and parameters
4. Keep plans focused (3-7 steps typically)
5. Output ONLY a numbered list of steps in this format:
   1. tool_name(param1=value1, param2=value2) - Brief description
   
Example for "Is AAPL a good investment?":
1. get_stock_info(ticker=AAPL) - Get current metrics and fundamentals
2. get_price_history(ticker=AAPL, period=1y) - Analyze price trends
3. get_financials(ticker=AAPL) - Review financial statements
4. get_stock_info(ticker=MSFT) - Compare to peer Microsoft
5. get_fred_data(series_id=DFF) - Check interest rate environment"""

        user_prompt = f"Create an execution plan for: {query}"
        if context:
            user_prompt += f"\n\nContext from previous steps:\n{context}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response = self.llm.chat(messages, temperature=0.3)
            return self._parse_plan(response)
        except Exception as e:
            # Fallback to simple plan
            return [{"tool": "get_stock_info", "params": {"ticker": "AAPL"}, 
                    "description": f"Error creating plan: {e}"}]
    
    def _format_tools(self) -> str:
        """Format tools documentation for prompt"""
        lines = []
        for tool_name, tool_info in TOOLS.items():
            params = ", ".join([f"{k}={v}" for k, v in tool_info["params"].items()])
            lines.append(f"- {tool_name}({params}): {tool_info['description']}")
        return "\n".join(lines)
    
    def _parse_plan(self, plan_text: str) -> List[Dict[str, str]]:
        """Parse LLM output into structured plan steps"""
        steps = []
        lines = plan_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or not line[0].isdigit():
                continue
            
            # Remove step number
            if '. ' in line:
                line = line.split('. ', 1)[1]
            
            # Parse tool_name(params) - description
            if '(' in line and ')' in line:
                tool_part = line.split(' - ')[0] if ' - ' in line else line
                desc = line.split(' - ')[1] if ' - ' in line else ""
                
                tool_name = tool_part.split('(')[0].strip()
                params_str = tool_part.split('(')[1].split(')')[0]
                
                # Parse parameters
                params = {}
                if params_str:
                    for param in params_str.split(','):
                        if '=' in param:
                            key, value = param.split('=', 1)
                            params[key.strip()] = value.strip()
                
                steps.append({
                    "tool": tool_name,
                    "params": params,
                    "description": desc.strip()
                })
        
        return steps if steps else [{"tool": "error", "params": {}, "description": "Failed to parse plan"}]
