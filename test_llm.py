#!/usr/bin/env python3
"""Quick LLM endpoint test"""
import sys
from openai import OpenAI

# Test LM Studio endpoint
endpoint = "http://localhost:1234/v1"
client = OpenAI(base_url=endpoint, api_key="not-needed")

print(f"Testing endpoint: {endpoint}")
print("\n1. Testing /v1/models endpoint...")

try:
    models = client.models.list()
    print("✓ Available models:")
    for model in models.data:
        print(f"  - {model.id}")
except Exception as e:
    print(f"✗ Failed: {e}")
    sys.exit(1)

print("\n2. Testing chat completion (simple query)...")
try:
    response = client.chat.completions.create(
        model="qwen/qwen3-coder-next",  # Try default model from config
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'hello' and nothing else."}
        ],
        max_tokens=10,
        timeout=30
    )
    print(f"✓ Response: {response.choices[0].message.content}")
    print(f"  Model used: {response.model}")
except Exception as e:
    print(f"✗ Failed: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure LM Studio server is running")
    print("2. Make sure a model is loaded")
    print("3. Check the model name matches one from the list above")
    print("4. Try a smaller/faster model if timeout issues occur")
    sys.exit(1)

print("\n✓ LLM endpoint is working correctly!")
print("\nIf Sentinel times out, try:")
print("1. Use a smaller/faster model (20B instead of 80B)")
print("2. Increase timeout in config.yaml (llm.timeout)")
print("3. Reduce max_tokens in config.yaml")
