#!/bin/bash
# Test the Entry Point Finder API endpoint

echo "🧪 Testing Entry Point Finder API"
echo "=================================="
echo ""

# Check server status
echo "1. Checking server status..."
STATUS=$(curl -s http://localhost:8500/api/status)
echo "$STATUS" | python3 -m json.tool
echo ""

# Test entry point endpoint with minimal scan (will take ~5-10 seconds)
echo "2. Testing entry point scan (budget: $2500, moderate risk)..."
echo "   This will scan ~30 stocks, please wait..."
echo ""

curl -N -X POST http://localhost:8500/api/entry-point \
  -H "Content-Type: application/json" \
  -d '{"budget": 2500, "risk_tolerance": "moderate"}' 2>&1 | \
  grep -E '(data:|phase|ticker|message|signal_strength)' | head -30

echo ""
echo "✅ Test complete!"
echo ""
echo "To view in browser: http://localhost:8500"
