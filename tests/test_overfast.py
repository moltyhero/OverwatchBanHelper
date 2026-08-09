#!/usr/bin/env python
"""Debug OverfastAPI calls"""
import requests

base_url = "https://overfast-api.tekrop.fr/heroes/stats"

# Test parameters for Lijiang Tower
params1 = {
    "platform": "pc",
    "gamemode": "competitive",
    "region": "europe",
    "map": "lijiang-tower",
    "order_by": "hero:asc"
}

# Test parameters for Kings Row
params2 = {
    "platform": "pc",
    "gamemode": "competitive",
    "region": "europe",
    "map": "kings-row",
    "order_by": "hero:asc"
}

print("=== Testing OverfastAPI for Lijiang Tower ===")
print(f"URL: {base_url}")
print(f"Params: {params1}")
try:
    response1 = requests.get(base_url, params=params1, timeout=10)
    print(f"Status: {response1.status_code}")
    if response1.status_code == 200:
        data1 = response1.json()
        print(f"Got {len(data1)} heroes")
        if data1:
            first = data1[0]
            print(f"First hero: {first.get('hero')} - WR={first.get('winrate')}%, PR={first.get('pickrate')}%")
    else:
        print(f"Error: {response1.text[:300]}")
except Exception as e:
    print(f"Exception: {e}")

print("\n=== Testing OverfastAPI for Kings Row ===")
print(f"URL: {base_url}")
print(f"Params: {params2}")
try:
    response2 = requests.get(base_url, params=params2, timeout=10)
    print(f"Status: {response2.status_code}")
    if response2.status_code == 200:
        data2 = response2.json()
        print(f"Got {len(data2)} heroes")
        if data2:
            first = data2[0]
            print(f"First hero: {first.get('hero')} - WR={first.get('winrate')}%, PR={first.get('pickrate')}%")
    else:
        print(f"Error: {response2.text[:300]}")
except Exception as e:
    print(f"Exception: {e}")

print("\n=== Comparing Results ===")
try:
    if response1.status_code == 200 and response2.status_code == 200:
        if data1 == data2:
            print("ERROR: Identical data for different maps!")
        else:
            print("OK: Different data for different maps")
except:
    pass
