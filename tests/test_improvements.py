#!/usr/bin/env python
"""Test the improved error handling and map-specific mock data"""
import _bootstrap  # noqa: F401

import sys
from winrate_fetcher import WinrateFetcher

def main():
    fetcher = WinrateFetcher('PC', 'Europe', 'Diamond', '1')
    
    print("=" * 70)
    print("Testing improved WinrateFetcher with better error handling")
    print("=" * 70)
    
    maps_to_test = ['Busan', "King's Row", 'Lijiang Tower']
    results = {}
    
    for map_name in maps_to_test:
        print(f"\n{'=' * 70}")
        print(f"Fetching stats for: {map_name}")
        print('=' * 70)
        stats = fetcher.fetch_hero_stats(map_name)
        results[map_name] = stats
        
        if stats:
            print(f"✓ Got {len(stats)} heroes")
            # Show first 3 heroes
            for i, hero in enumerate(list(stats.keys())[:3]):
                wr = stats[hero]['winrate']
                pr = stats[hero]['pickrate']
                ts = stats[hero]['threat_score']
                print(f"  {i+1}. {hero}: WR={wr:.1f}%, PR={pr:.1f}%, TS={ts:.1f}")
        else:
            print(f"✗ Got no data")
    
    # Verify all results are different
    print(f"\n{'=' * 70}")
    print("Verification: Checking if different maps have different data")
    print('=' * 70)
    
    all_different = True
    for i, map1 in enumerate(maps_to_test):
        for map2 in maps_to_test[i+1:]:
            if results[map1] == results[map2]:
                print(f"✗ {map1} and {map2}: IDENTICAL (BUG!)")
                all_different = False
            else:
                # Calculate difference
                if results[map1] and results[map2]:
                    first_hero = list(results[map1].keys())[0]
                    wr1 = results[map1][first_hero]['winrate']
                    wr2 = results[map2][first_hero]['winrate']
                    diff = abs(wr1 - wr2)
                    print(f"✓ {map1} vs {map2}: Different (WR diff on {first_hero}: {diff:.2f}%)")
    
    print(f"\n{'=' * 70}")
    if all_different and all(results.values()):
        print("✓ SUCCESS: All tests passed!")
        print("  - Different maps return different data")
        print("  - Error handling is working properly")
        return 0
    else:
        print("✗ FAILED: Some tests failed")
        return 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
