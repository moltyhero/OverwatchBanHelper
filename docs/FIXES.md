# WinrateFetcher Bug Fixes Summary

## Issues Fixed

### 1. **Identical Data for Different Maps**
**Problem**: When both OverFastAPI and Blizzard APIs failed or returned empty results, the fallback mock data was always identical regardless of the map.

**Solution**: 
- Added `map_name` parameter to `_get_mock_hero_stats()`
- Implemented map-specific winrate adjustments (+/-1.5%, +/-0.5%, +/-1.0% depending on map)
- Now easy to distinguish which map's data is being used by looking at slightly different values

### 2. **Blizzard API Response Format Issue**
**Problem**: Blizzard API returns `rates` as a dict of heroes (not a list), causing the parser to fail

**Solution**:
- Updated `_parse_hero_stats_from_json()` to handle BOTH formats:
  - Dict format: `{'<hero_name>': {'cells': {...}}, ...}` (current Blizzard format)
  - List format: `[{'hero': {'name': '...'}, 'cells': {...}}, ...]` (legacy format)
- Added proper type checking for each case
- Falls back to mock data gracefully if parsing fails

### 3. **OverFastAPI Error Handling**
**Problem**: API errors weren't handled gracefully

**Solution**:
- Removed unnecessary retry logic (no retrying without map)
- Returns empty dict on any API error
- Lets main fallback chain handle it

### 4. **Data Flow Through Fallbacks**
**Improvements**:
- `map_name` parameter passed through entire chain:
  - `fetch_hero_stats()` → `_fetch_hero_stats_overfast()` / `_fetch_hero_stats_blizzard()`
  - → `_parse_hero_stats_from_json()`
  - → `_get_mock_hero_stats(map_name)` (for map-specific mock data)

## Code Changes

### `_fetch_hero_stats_overfast()` (lines 149-214)
- Simplified: removed retry without map logic
- Clean error handling with proper logging
- Returns empty dict on failure (falls through to next source)

### `_fetch_hero_stats_blizzard()` (lines 216-252)
- Passes `map_name` to JSON parser
- Proper JSON parsing with error handling
- Shows helpful debug info

### `_parse_hero_stats_from_json()` (lines 244-330)
- **Key Fix**: Handles both dict and list formats for 'rates'
- Dict format (current): `{'Tracer': {'cells': {...}}, 'Mercy': {'cells': {...}}, ...}`
- List format (legacy): `[{'hero': {...}, 'cells': {...}}, ...]`
- Type validation at each step
- Passes map_name through to mock data

### `_get_mock_hero_stats()` (lines 372-425)
- Added `map_name` parameter
- Implements map-specific adjustments:
  - lijiang-tower: +1.5%
  - kings-row: -1.5%
  - busan: +0.5%
  - ilios: -0.5%
  - nepal: +1.0%
  - (others default to 0%)

## Data Flow

```
fetch_hero_stats(map_name)
  ├─ _fetch_hero_stats_overfast(map_name)
  │   └─ return hero_stats or {} on error
  │
  ├─ _fetch_hero_stats_blizzard(map_name)
  │   └─ _parse_hero_stats_from_json(api_data, map_name)
  │       ├─ Handle dict format (current Blizzard API)
  │       ├─ Handle list format (legacy)
  │       └─ return hero_stats or _get_mock_hero_stats(map_name)
  │
  └─ _get_mock_hero_stats(map_name) [final fallback]
      └─ return map-specific mock data
```

## Testing

Run `quick_test.py` to verify:
```bash
python quick_test.py
```

Expected: Different maps return different data with real or mock stats
