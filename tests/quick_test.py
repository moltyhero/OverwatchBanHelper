#!/usr/bin/env python
"""Quick test of the fixed fetcher"""
import _bootstrap  # noqa: F401

from winrate_fetcher import WinrateFetcher

fetcher = WinrateFetcher('PC', 'Europe', 'Diamond', '1')

print("Testing different maps...\n")

# Test multiple maps
for map_name in ['Busan', "King's Row", 'Lijiang Tower']:
    print(f"{'='*60}")
    print(f"Fetching: {map_name}")
    print('='*60)
    stats = fetcher.fetch_hero_stats(map_name)
    if stats:
        print(f"✓ Got {len(stats)} heroes")
        for i, hero in enumerate(list(stats.keys())[:2]):
            print(f"  {hero}: WR={stats[hero]['winrate']:.1f}%, PR={stats[hero]['pickrate']:.1f}%")
    else:
        print("✗ Got no data")
    print()
