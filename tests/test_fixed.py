#!/usr/bin/env python
"""Test the updated fetcher"""
import _bootstrap  # noqa: F401

from winrate_fetcher import WinrateFetcher

fetcher = WinrateFetcher('PC', 'Europe', 'Diamond', '1')

print("=" * 60)
print("Testing Lijiang Tower")
print("=" * 60)
stats1 = fetcher.fetch_hero_stats('Lijiang Tower')
print(f"\nGot {len(stats1)} heroes")
if stats1:
    first_hero = list(stats1.keys())[0]
    print(f"Sample: {first_hero} - WR={stats1[first_hero]['winrate']:.1f}%, PR={stats1[first_hero]['pickrate']:.1f}%")
    print("First 3 heroes:")
    for hero in list(stats1.keys())[:3]:
        print(f"  {hero}: WR={stats1[hero]['winrate']:.1f}%, PR={stats1[hero]['pickrate']:.1f}%")

print("\n" + "=" * 60)
print("Testing King's Row")
print("=" * 60)
stats2 = fetcher.fetch_hero_stats("King's Row")
print(f"\nGot {len(stats2)} heroes")
if stats2:
    first_hero = list(stats2.keys())[0]
    print(f"Sample: {first_hero} - WR={stats2[first_hero]['winrate']:.1f}%, PR={stats2[first_hero]['pickrate']:.1f}%")
    print("First 3 heroes:")
    for hero in list(stats2.keys())[:3]:
        print(f"  {hero}: WR={stats2[hero]['winrate']:.1f}%, PR={stats2[hero]['pickrate']:.1f}%")

print("\n" + "=" * 60)
print("Comparison")
print("=" * 60)
if stats1 == stats2:
    print("❌ ERROR: IDENTICAL DATA FOR DIFFERENT MAPS!")
else:
    print("✓ OK: Different data for different maps")
    # Show difference
    if stats1 and stats2:
        first_hero = list(stats1.keys())[0]
        wr1 = stats1[first_hero]['winrate']
        wr2 = stats2[first_hero]['winrate']
        print(f"  {first_hero} WR difference: {wr1:.1f}% vs {wr2:.1f}% (diff: {wr1-wr2:.1f}%)")
