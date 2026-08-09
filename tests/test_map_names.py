#!/usr/bin/env python
"""Test map API name conversions"""
import _bootstrap  # noqa: F401

from winrate_fetcher import WinrateFetcher

fetcher = WinrateFetcher('PC', 'Europe', 'Diamond', '1')

test_maps = [
    "Lijiang Tower",
    "King's Row",
    "Busan",
    "Hanamura",
    "Watchpoint: Gibraltar",
    "Route 66"
]

print("=== Map API Name Conversions ===")
for map_name in test_maps:
    api_name = fetcher.get_map_api_name(map_name)
    print(f"{map_name:30} -> {api_name}")
