"""Quick test of the Entry Point Scanner"""
import sys
from sentinel.llm import LocalLLM
from sentinel.scanner import EntryPointScanner

def test_scanner():
    # Initialize LLM
    llm = LocalLLM(
        endpoint="http://localhost:1234/v1",
        model="gpt-oss-20b-mlx",
        temperature=0.5
    )
    
    # Create scanner
    scanner = EntryPointScanner(llm)
    
    # Override watchlist with just a few stocks for quick testing
    scanner.WATCHLIST = {
        'Tech': ['AAPL', 'MSFT'],
        'ETFs': ['SPY']
    }
    
    print("🎯 Testing Entry Point Scanner...")
    print("Budget: $5000 | Risk: moderate\n")
    
    def on_progress(event):
        phase = event.get('phase', '')
        message = event.get('message', '')
        ticker = event.get('ticker', '')
        
        if ticker:
            print(f"  [{phase}] {message} ({ticker})")
        else:
            print(f"  [{phase}] {message}")
    
    # Run scan
    picks = scanner.scan(5000.0, 'moderate', on_progress=on_progress)
    
    print(f"\n✅ Found {len(picks)} entry points:\n")
    
    for i, pick in enumerate(picks, 1):
        print(f"{i}. {pick.ticker} - ${pick.price:.2f}")
        print(f"   Signal: {pick.signal_strength} | Risk: {pick.risk_level}")
        print(f"   Shares: {pick.shares_affordable} = ${pick.shares_affordable * pick.price:.2f}")
        print(f"   Score: {pick.total_score:.1f} (V:{pick.value_score:.0f} M:{pick.momentum_score:.0f} Q:{pick.quality_score:.0f})")
        print(f"   {pick.rationale}\n")
    
    return picks

if __name__ == "__main__":
    try:
        picks = test_scanner()
        sys.exit(0 if picks else 1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
