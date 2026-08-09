#!/usr/bin/env python
"""Debug actual Blizzard API response structure"""
import _bootstrap  # noqa: F401

import requests
import json

params = {
    'input': 'PC',
    'map': 'busan',
    'region': 'Europe',
    'role': 'All',
    'rq': '1',
    'tier': 'Diamond'
}

url = "https://overwatch.blizzard.com/en-us/rates/data"
print(f"Fetching from {url}")
print(f"Params: {params}\n")

try:
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    
    data = response.json()
    
    print("=== Response Structure ===")
    print(f"Type: {type(data)}")
    print(f"Keys: {list(data.keys()) if isinstance(data, dict) else 'N/A'}")
    print(f"\n=== Full Response (first 1000 chars) ===")
    print(json.dumps(data, indent=2)[:1000])
    
    if isinstance(data, dict):
        for key in data.keys():
            value = data[key]
            print(f"\n'{key}': type={type(value).__name__}, ", end="")
            if isinstance(value, dict):
                print(f"keys={list(value.keys())[:5]}")
            elif isinstance(value, list):
                print(f"len={len(value)}, first_item_type={type(value[0]).__name__ if value else 'empty'}")
            else:
                print(f"value={str(value)[:50]}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
