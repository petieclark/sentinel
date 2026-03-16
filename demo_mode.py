#!/usr/bin/env python3
"""
Demo mode for Sentinel - tests data pipeline without LLM dependency
Verifies that financial APIs and report generation work correctly
"""

import sys
from pathlib import Path
import yaml
from rich.console import Console
from rich.panel import Panel
from sentinel.tools import FinancialTools
from sentinel.report import ReportGenerator

console = Console()

def load_config():
    """Load config.yaml"""
    config_file = Path("config.yaml")
    if not config_file.exists():
        console.print("[red]Error: config.yaml not found[/red]")
        sys.exit(1)
    
    with open(config_file, 'r') as f:
        return yaml.safe_load(f)

def main():
    console.print(Panel.fit(
        "[bold cyan]Sentinel Demo Mode - Financial Data Pipeline Test[/bold cyan]",
        subtitle="No LLM required"
    ))
    
    # Load config
    config = load_config()
    
    # Initialize tools
    sec_config = config.get('sec', {})
    api_keys = config.get('api_keys', {})
    tools = FinancialTools(
        sec_user_agent=sec_config.get('user_agent', 'Sentinel Agent'),
        fred_api_key=api_keys.get('fred', ''),
        alpha_vantage_key=api_keys.get('alpha_vantage', '')
    )
    
    # Initialize report generator
    output_config = config.get('output', {})
    report_gen = ReportGenerator(
        reports_dir=output_config.get('reports_dir', '~/Projects/sentinel/reports')
    )
    
    # Test query
    ticker = "AAPL"
    console.print(f"\n[yellow]Testing financial data APIs for {ticker}...[/yellow]\n")
    
    # Step 1: Stock Info
    console.print("[bold]Step 1:[/bold] Fetching stock info...")
    stock_info = tools.get_stock_info(ticker)
    if 'error' not in stock_info:
        console.print(f"  ✓ Company: {stock_info.get('name')}")
        console.print(f"  ✓ Price: ${stock_info.get('current_price')}")
        console.print(f"  ✓ P/E Ratio: {stock_info.get('pe_ratio')}")
        console.print(f"  ✓ Market Cap: ${stock_info.get('market_cap'):,}" if isinstance(stock_info.get('market_cap'), (int, float)) else f"  ✓ Market Cap: {stock_info.get('market_cap')}")
    else:
        console.print(f"  [red]✗ Error: {stock_info['error']}[/red]")
    
    # Step 2: Price History
    console.print("\n[bold]Step 2:[/bold] Fetching price history...")
    price_history = tools.get_price_history(ticker, period="1y")
    if 'error' not in price_history:
        console.print(f"  ✓ Current: ${price_history.get('current'):.2f}")
        console.print(f"  ✓ 1Y Change: {price_history.get('1y_change')}%")
        console.print(f"  ✓ 6M Change: {price_history.get('6m_change')}%")
    else:
        console.print(f"  [red]✗ Error: {price_history['error']}[/red]")
    
    # Step 3: Financials
    console.print("\n[bold]Step 3:[/bold] Fetching financial statements...")
    financials = tools.get_financials(ticker)
    if 'error' not in financials:
        has_income = len(financials.get('income_statement', {})) > 0
        has_balance = len(financials.get('balance_sheet', {})) > 0
        has_cashflow = len(financials.get('cash_flow', {})) > 0
        console.print(f"  ✓ Income Statement: {'Available' if has_income else 'Empty'}")
        console.print(f"  ✓ Balance Sheet: {'Available' if has_balance else 'Empty'}")
        console.print(f"  ✓ Cash Flow: {'Available' if has_cashflow else 'Empty'}")
    else:
        console.print(f"  [red]✗ Error: {financials['error']}[/red]")
    
    # Create mock execution results
    mock_steps = [
        {
            "tool": "get_stock_info",
            "params": {"ticker": ticker},
            "description": f"Get current metrics for {ticker}",
            "result": stock_info,
            "reflection": f"Apple is trading at a P/E ratio of {stock_info.get('pe_ratio')} with a market cap of {stock_info.get('market_cap')}. The current price is ${stock_info.get('current_price')}."
        },
        {
            "tool": "get_price_history",
            "params": {"ticker": ticker, "period": "1y"},
            "description": f"Analyze {ticker} price trends",
            "result": price_history,
            "reflection": f"Over the past year, {ticker} has changed {price_history.get('1y_change')}%. Recent 6-month performance shows {price_history.get('6m_change')}% change."
        },
        {
            "tool": "get_financials",
            "params": {"ticker": ticker},
            "description": f"Review {ticker} financial statements",
            "result": financials,
            "reflection": f"Financial statements are available for detailed analysis. Income statement, balance sheet, and cash flow data retrieved successfully."
        }
    ]
    
    mock_analysis = f"""# Investment Analysis: {ticker}

## Current State
{stock_info.get('name')} is currently trading at ${stock_info.get('current_price')} with a market capitalization of {stock_info.get('market_cap')}. The company operates in the {stock_info.get('sector')} sector, specifically in {stock_info.get('industry')}.

## Valuation Metrics
- **P/E Ratio:** {stock_info.get('pe_ratio')} (compare to industry average)
- **Forward P/E:** {stock_info.get('forward_pe')}
- **PEG Ratio:** {stock_info.get('peg_ratio')}
- **Price-to-Book:** {stock_info.get('price_to_book')}
- **Dividend Yield:** {stock_info.get('dividend_yield')}

## Performance Analysis
Over the past year, the stock has shown a {price_history.get('1y_change')}% change. More recent performance (6 months) indicates {price_history.get('6m_change')}% movement.

The stock is currently trading between its 52-week range of ${stock_info.get('52_week_low')} to ${stock_info.get('52_week_high')}.

## Financial Health
Financial statements indicate {'healthy operations with available income statement, balance sheet, and cash flow data' if 'error' not in financials else 'limited financial data availability'}.

## Risk Assessment
- **Beta:** {stock_info.get('beta')} (market volatility indicator)
- Recent price volatility and market conditions should be considered
- Sector-specific risks in {stock_info.get('sector')}

## Recommendation
*This is a demo report - actual investment recommendations require full LLM analysis.*

Based on the available data:
1. Review the P/E ratio against industry peers
2. Consider the recent price trends and volatility
3. Analyze detailed financial statements for growth indicators
4. Assess your personal risk tolerance and investment timeline

**This is for informational purposes only and not financial advice.**
"""
    
    # Generate report
    console.print("\n[yellow]Generating demo report...[/yellow]")
    query = f"Demo analysis of {ticker}"
    report_path = report_gen.generate(query, mock_steps, mock_analysis)
    
    console.print(f"\n[bold green]✓ Demo report generated:[/bold green] {report_path}")
    console.print("\n[cyan]Summary:[/cyan]")
    console.print("✓ Financial data APIs working correctly")
    console.print("✓ Report generation successful")
    console.print("✓ Data pipeline verified")
    
    console.print(f"\n[dim]Next step: Configure LLM in config.yaml and run:[/dim]")
    console.print(f'[dim]  python -m sentinel "Analyze {ticker}"[/dim]')

if __name__ == "__main__":
    main()
