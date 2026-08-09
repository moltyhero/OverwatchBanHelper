#!/usr/bin/env python
"""Debug OverFast API to see why we get 500"""
import requests

base_url = "https://overfast-api.tekrop.fr/heroes/stats"

# Test 1: Without competitive_division
print("=== Test 1: Without competitive_division ===")
params1 = {
    "platform": "pc",
    "gamemode": "competitive",
    "region": "europe",
    "map": "busan",
    "order_by": "hero:asc"
}
print(f"Params: {params1}")
try:
    r = requests.get(base_url, params=params1, timeout=10)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        print(f"Got {len(r.json())} heroes")
    else:
        print(f"Error: {r.text[:300]}")
except Exception as e:
    print(f"Exception: {e}")

# Test 2: With competitive_division
print("\n=== Test 2: With competitive_division ===")
params2 = {
    "platform": "pc",
    "gamemode": "competitive",
    "region": "europe",
    "map": "busan",
    "competitive_division": "diamond",
    "order_by": "hero:asc"
}
print(f"Params: {params2}")
try:
    r = requests.get(base_url, params=params2, timeout=10)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        print(f"Got {len(r.json())} heroes")
    else:
        print(f"Error: {r.text[:300]}")
except Exception as e:
    print(f"Exception: {e}")

# Test 3: Quickplay without division
print("\n=== Test 3: Quickplay without competitive_division ===")
params3 = {
    "platform": "pc",
    "gamemode": "quickplay",
    "region": "europe",
    "map": "busan",
    "order_by": "hero:asc"
}
print(f"Params: {params3}")
try:
    r = requests.get(base_url, params=params3, timeout=10)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        print(f"Got {len(r.json())} heroes")
    else:
        print(f"Error: {r.text[:300]}")
except Exception as e:
    print(f"Exception: {e}")

# Test 4: No map filter
print("\n=== Test 4: No map filter ===")
params4 = {
    "platform": "pc",
    "gamemode": "competitive",
    "region": "europe",
    "competitive_division": "diamond",
    "order_by": "hero:asc"
}
print(f"Params: {params4}")
try:
    r = requests.get(base_url, params=params4, timeout=10)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        print(f"Got {len(r.json())} heroes")
    else:
        print(f"Error: {r.text[:300]}")
except Exception as e:
    print(f"Exception: {e}")
