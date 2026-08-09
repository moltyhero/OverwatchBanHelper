#!/usr/bin/env python
"""Parse openapi.json to check heroes/stats endpoint"""
import _bootstrap  # noqa: F401

import json
from pathlib import Path

with open(Path(__file__).resolve().parent.parent / "data" / "openapi.json", "r") as f:
    spec = json.load(f)

# Find the /heroes/stats endpoint
endpoint = spec['paths'].get('/heroes/stats', {}).get('get', {})
print("=== /heroes/stats endpoint ===")
print(f"Summary: {endpoint.get('summary', 'N/A')}")
print(f"Description: {endpoint.get('description', 'N/A')}")

print("\n=== Parameters ===")
for param in endpoint.get('parameters', []):
    name = param.get('name')
    required = param.get('required', False)
    schema = param.get('schema', {})
    desc = param.get('description', '')
    print(f"\n{name} (required={required})")
    print(f"  Description: {desc}")
    print(f"  Schema: {schema}")
