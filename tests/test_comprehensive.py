#!/usr/bin/env python
"""Comprehensive test of the fixed WinrateFetcher"""
import _bootstrap  # noqa: F401

import sys
from winrate_fetcher import WinrateFetcher

def test_different_maps():
    """Test that different maps return different data"""
    fetcher = WinrateFetcher('PC', 'Europe', 'Diamond', '1')
    
    print("=" * 70)
    print("TEST 1: Different maps should return different data")
    print("=" * 70)
    
    # Test two maps
    maps_to_test = [
        'Lijiang Tower',
        "King's Row",
        'Busan'
    ]
    
    all_stats = {}
    for map_name in maps_to_test:
        print(f"\nFetching stats for {map_name}...")
        stats = fetcher.fetch_hero_stats(map_name)
        all_stats[map_name] = stats
        
        if stats:
            first_hero = list(stats.keys())[0]
            wr = stats[first_hero]['winrate']
            pr = stats[first_hero]['pickrate']
            print(f"  ✓ Got {len(stats)} heroes")
            print(f"    Sample: {first_hero} - WR={wr:.1f}%, PR={pr:.1f}%")
        else:
            print(f"  ✗ Got no data")
            return False
    
    # Verify all are different
    print("\n" + "-" * 70)
    print("Comparing results...")
    print("-" * 70)
    
    all_identical = True
    for i, map1 in enumerate(maps_to_test):
        for map2 in maps_to_test[i+1:]:
            if all_stats[map1] == all_stats[map2]:
                print(f"✗ {map1} and {map2}: IDENTICAL (should be different)")
                all_identical = False
            else:
                # Show the difference
                first_hero = list(all_stats[map1].keys())[0]
                wr1 = all_stats[map1][first_hero]['winrate']
                wr2 = all_stats[map2][first_hero]['winrate']
                diff = abs(wr1 - wr2)
                print(f"✓ {map1} vs {map2}: Different (WR diff: {diff:.1f}%)")
    
    if all_identical:
        print("\n✗ FAILED: All maps returned identical data!")
        return False
    else:
        print("\n✓ PASSED: Different maps return different data")
        return True

if __name__ == '__main__':
    try:
        success = test_different_maps()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
