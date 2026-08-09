#!/usr/bin/env python
"""Test script to debug API calls"""
import _bootstrap  # noqa: F401

from winrate_fetcher import WinrateFetcher
import sys

try:
    fetcher = WinrateFetcher('PC', 'Europe', 'Diamond', '1')
    
    print('=== Testing Lijiang Tower ===')
    stats1 = fetcher.fetch_hero_stats('Lijiang Tower')
    print(f'Got {len(stats1)} heroes')
    if stats1:
        first_hero = list(stats1.keys())[0]
        print(f'{first_hero}: WR={stats1[first_hero]["winrate"]}%, PR={stats1[first_hero]["pickrate"]}%')
    
    print()
    print('=== Testing Kings Row ===')
    stats2 = fetcher.fetch_hero_stats('Kings Row')
    print(f'Got {len(stats2)} heroes')
    if stats2:
        first_hero = list(stats2.keys())[0]
        print(f'{first_hero}: WR={stats2[first_hero]["winrate"]}%, PR={stats2[first_hero]["pickrate"]}%')
    
    print()
    if stats1 == stats2:
        print('ERROR: Both maps returned IDENTICAL data!')
        sys.exit(1)
    else:
        print('OK: Different maps have different data')
        sys.exit(0)
except Exception as e:
    print(f'ERROR: {e}')
    import traceback
    traceback.print_exc()
    sys.exit(1)
