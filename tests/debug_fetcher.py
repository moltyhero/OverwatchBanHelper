#!/usr/bin/env python
"""Debug actual WinrateFetcher calls with details"""
import _bootstrap  # noqa: F401

from winrate_fetcher import WinrateFetcher

fetcher = WinrateFetcher('PC', 'Europe', 'Diamond', '1')

# Examine the parameter conversion
print("=== Parameter Conversion ===")
print(f"Platform: {fetcher._to_overfast_platform()}")
print(f"Region: {fetcher._to_overfast_region()}")
print(f"Gamemode: {fetcher._to_overfast_gamemode()}")
print(f"Division: {fetcher._to_overfast_competitive_division()}")

# Test map conversions
print("\n=== Map API Names ===")
print(f"Lijiang Tower -> {fetcher.get_map_api_name('Lijiang Tower')}")
print(f"Kings Row -> {fetcher.get_map_api_name(\"King's Row\")}")

# Now trace the actual fetch
print("\n=== Fetch Lijiang Tower ===")
stats1 = fetcher.fetch_hero_stats('Lijiang Tower')
print(f"Got {len(stats1)} heroes")
if stats1:
    for hero in list(stats1.keys())[:3]:
        print(f"  {hero}: WR={stats1[hero]['winrate']}%, PR={stats1[hero]['pickrate']}%")

print("\n=== Fetch Kings Row ===")
stats2 = fetcher.fetch_hero_stats("King's Row")
print(f"Got {len(stats2)} heroes")
if stats2:
    for hero in list(stats2.keys())[:3]:
        print(f"  {hero}: WR={stats2[hero]['winrate']}%, PR={stats2[hero]['pickrate']}%")

print("\n=== Compare ===")
if stats1 == stats2:
    print("ERROR: IDENTICAL DATA FOR BOTH MAPS!")
    # Check if it's mock data
    if len(stats1) > 0:
        first_hero = list(stats1.keys())[0]
        wr = stats1[first_hero]['winrate']
        if wr > 50:  # Likely mock data
            print("This appears to be mock data (identical values)")
else:
    print("OK: Different data for different maps")
