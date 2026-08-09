"""
Hero data for Overwatch
Contains all hero names and their mappings
"""
import requests
from bs4 import BeautifulSoup
import os
import json
from pathlib import Path

from paths import HERO_PORTRAITS_DIR, DATA_DIR

# All Overwatch heroes by role
HEROES = {
    "Tank": [
        "D.Va", "Doomfist", "Hazard", "Junker Queen", "Mauga", "Orisa", 
        "Ramattra", "Reinhardt", "Roadhog", "Sigma", "Winston", "Wrecking Ball", "Zarya"
    ],
    "Damage": [
        "Ashe", "Bastion", "Cassidy", "Echo", "Genji", "Hanzo", 
        "Junkrat", "Mei", "Pharah", "Reaper", "Sojourn", "Soldier: 76", 
        "Sombra", "Symmetra", "Torbjörn", "Tracer", "Venture", "Widowmaker",
        "Shion"
    ],
    "Support": [
        "Ana", "Baptiste", "Brigitte", "Illari", "Juno", "Kiriko", 
        "Lifeweaver", "Lúcio", "Mercy", "Moira", "Zenyatta"
    ]
}

# Flattened list of all heroes
ALL_HEROES = []
for role in HEROES.values():
    ALL_HEROES.extend(role)

# Hero caching (detect new heroes from OverFast API and persist)
HEROES_CACHE_FILE = DATA_DIR / "heroes_cache.json"


def fetch_heroes_from_api():
    """Fetch hero list from OverFast API (returns list of display names)."""
    try:
        url = "https://overfast-api.tekrop.fr/heroes"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        names = []
        for entry in data:
            if isinstance(entry, dict):
                name = entry.get("name") or entry.get("displayName")
                if name and isinstance(name, str):
                    names.append(name)

        if not names:
            return None

        return sorted(set(names), key=str.lower)
    except Exception:
        return None


def _load_heroes_cache():
    try:
        if HEROES_CACHE_FILE.exists():
            with open(HEROES_CACHE_FILE, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
                if isinstance(data, list) and data:
                    return data
    except Exception:
        pass
    return None


def _save_heroes_cache(heroes_list):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(HEROES_CACHE_FILE, 'w', encoding='utf-8') as fh:
            json.dump(heroes_list, fh, ensure_ascii=False, indent=2)
    except Exception:
        pass


def refresh_heroes_cache():
    """Query OverFast for heroes and merge into local hero cache and `HEROES`.

    New heroes that are not assigned to a role are appended to the Damage role
    so they are discoverable by the rest of the app.
    """
    try:
        api_list = fetch_heroes_from_api()
        if not api_list:
            return

        existing = _load_heroes_cache() or ALL_HEROES

        seen = {h.lower(): h for h in existing}
        changed = False
        for h in api_list:
            if h.lower() not in seen:
                seen[h.lower()] = h
                changed = True

        merged = list(seen.values())
        if changed:
            _save_heroes_cache(merged)
            globals()['ALL_HEROES'] = merged

            # Ensure newly discovered heroes are present in a role (append to Damage)
            damage = HEROES.get('Damage')
            damage_lower = {x.lower() for x in damage}
            new_assigned = 0
            for h in merged:
                if h.lower() not in damage_lower and all(h.lower() not in {x.lower() for x in v} for v in HEROES.values()):
                    damage.append(h)
                    damage_lower.add(h.lower())
                    new_assigned += 1

            if new_assigned > 0:
                print(f"Assigned {new_assigned} new hero(es) to Damage role and updated hero cache")
    except Exception:
        pass


# Initialize ALL_HEROES from cache if present, then refresh quickly
_cached_heroes = _load_heroes_cache()
if _cached_heroes:
    globals()['ALL_HEROES'] = _cached_heroes

try:
    refresh_heroes_cache()
except Exception:
    pass

# Map display names to API names (lowercase, no special chars)
HERO_NAME_MAPPING = {
    "D.Va": "dva",
    "Soldier: 76": "soldier-76",
    "Torbjörn": "torbjorn",
    "Lúcio": "lucio",
    "Junker Queen": "junker-queen",
    "Wrecking Ball": "wrecking-ball"
}

# Get API name for hero
def get_api_name(hero_name):
    """Convert hero display name to API format"""
    if hero_name in HERO_NAME_MAPPING:
        return HERO_NAME_MAPPING[hero_name]
    return hero_name.lower().replace(" ", "-").replace(":", "")

# Get display name from API name
def get_display_name(api_name):
    """Convert API name to display format"""
    for display, api in HERO_NAME_MAPPING.items():
        if api == api_name:
            return display
    return api_name.replace("-", " ").title()

# Get portrait filename for hero (removes special characters that don't match filenames)
def get_portrait_filename(hero_name):
    """Convert hero display name to portrait filename"""
    # Remove colons to match actual portrait files (e.g., "Soldier: 76" -> "Soldier 76")
    # Keep accented characters as the portrait files use them (e.g., Lúcio, Torbjörn)
    return hero_name.replace(":", "")


def _portrait_candidate_paths(hero_name, portraits_dir=None):
    portraits_dir = portraits_dir or HERO_PORTRAITS_DIR
    """Return likely portrait file paths for a hero."""
    candidates = []
    base_names = [
        hero_name,
        get_portrait_filename(hero_name),
        get_api_name(hero_name),
        get_api_name(hero_name).replace("-", " "),
    ]

    seen = set()
    for base in base_names:
        if not base:
            continue
        key = base.lower()
        if key in seen:
            continue
        seen.add(key)
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            candidates.append(str(portraits_dir / f"{base}{ext}"))
    return candidates


def _download_portrait_from_overfast(hero_name, portraits_dir=None):
    portraits_dir = portraits_dir or HERO_PORTRAITS_DIR
    """Download portrait from OverFast API when local portrait is missing."""
    try:
        hero_key = get_api_name(hero_name)
        response = requests.get(f"https://overfast-api.tekrop.fr/heroes/{hero_key}", timeout=10)
        response.raise_for_status()
        payload = response.json()

        portrait_url = payload.get("portrait") if isinstance(payload, dict) else None
        if not portrait_url:
            return None

        image_response = requests.get(portrait_url, timeout=10)
        image_response.raise_for_status()
        if not image_response.content:
            return None

        os.makedirs(portraits_dir, exist_ok=True)
        output_path = portraits_dir / f"{get_portrait_filename(hero_name)}.png"
        with open(output_path, "wb") as f:
            f.write(image_response.content)
        return str(output_path)
    except Exception:
        return None


def get_portrait_path(hero_name, auto_download=True):
    """Resolve a local portrait path; optionally auto-download if missing."""
    for candidate in _portrait_candidate_paths(hero_name):
        if os.path.exists(candidate):
            return candidate

    if auto_download:
        downloaded = _download_portrait_from_overfast(hero_name)
        if downloaded and os.path.exists(downloaded):
            return downloaded

    return None

# Default fallback map list (used if website fetch fails)
DEFAULT_MAPS = [
    "Busan", "Ilios", "Lijiang Tower", "Nepal", "Oasis", "Samoa",  # Control
    "Circuit Royal", "Dorado", "Havana", "Junkertown", "Rialto", "Route 66", "Shambali Monastery", "Watchpoint: Gibraltar",  # Escort
    "Aatlis", "New Junk City", "Suravasa",  # Flashpoint
    "Blizzard World", "Eichenwalde", "Hollywood", "King's Row", "Midtown", "Numbani", "Paraíso",  # Hybrid
    "Colosseo", "Esperança", "New Queen Street", "Runasapi"  # Push
    , "Neon Junction"
]

def fetch_maps_from_website():
    """
    Fetch the list of maps from the Blizzard Overwatch website.
    Returns a list of map display names extracted from the map select dropdown.
    Falls back to DEFAULT_MAPS if the fetch fails.
    """
    try:
        url = "https://overwatch.blizzard.com/en-us/rates/?input=PC&region=Europe&role=Support&rq=0&tier=All"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the map select dropdown
        map_select = soup.find('select', {'id': 'filter-map-select'})
        if not map_select:
            print("Warning: Could not find map select element on website. Using default maps.")
            return DEFAULT_MAPS
        
        maps = []
        
        # Extract all option elements (excluding "All Maps")
        for option in map_select.find_all('option'):
            # Skip the "All Maps" option
            if option.get('value') == 'all-maps':
                continue
            
            # Get the display name from data-title attribute
            title = option.get('data-title')
            if title and title != 'all_maps':
                maps.append(title)
        
        if not maps:
            print("Warning: No maps found on website. Using default maps.")
            return DEFAULT_MAPS
        
        print(f"Successfully loaded {len(maps)} maps from Blizzard website")
        return maps
    
    except requests.exceptions.RequestException as e:
        print(f"Warning: Failed to fetch maps from website ({e}). Using default maps.")
        return DEFAULT_MAPS
    except Exception as e:
        print(f"Warning: Error parsing map data ({e}). Using default maps.")
        return DEFAULT_MAPS


def fetch_maps_from_api():
    """
    Fetch map names from OverFast API.
    Returns a list of map display names, or None when unavailable.
    """
    try:
        url = "https://overfast-api.tekrop.fr/maps"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()
        maps = []
        for entry in data:
            name = entry.get("name") if isinstance(entry, dict) else None
            if name and isinstance(name, str):
                maps.append(name)

        if not maps:
            print("Warning: No maps found in OverFast API response.")
            return None

        # Deduplicate while preserving stable order.
        maps = sorted(set(maps), key=str.lower)
        print(f"Successfully loaded {len(maps)} maps from OverFast API")
        return maps

    except requests.exceptions.RequestException as e:
        print(f"Warning: Failed to fetch maps from OverFast API ({e}).")
        return None
    except Exception as e:
        print(f"Warning: Error parsing maps from OverFast API ({e}).")
        return None


def fetch_maps():
    """Load maps using API-first strategy with graceful fallback."""
    api_maps = fetch_maps_from_api()
    if api_maps:
        return api_maps

    website_maps = fetch_maps_from_website()
    if website_maps:
        return website_maps

    return DEFAULT_MAPS

# Map caching (persist detected maps so new maps like "Neon Junction" are kept)
MAPS_CACHE_FILE = DATA_DIR / "maps_cache.json"


def _load_map_cache():
    try:
        if MAPS_CACHE_FILE.exists():
            with open(MAPS_CACHE_FILE, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
                if isinstance(data, list) and data:
                    return data
    except Exception:
        pass
    return None


def _save_map_cache(maps_list):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(MAPS_CACHE_FILE, 'w', encoding='utf-8') as fh:
            json.dump(maps_list, fh, ensure_ascii=False, indent=2)
    except Exception:
        pass


def refresh_maps_cache():
    """Fast scan for maps (API-first) and merge into cached MAPS.

    This is intended to be fast and non-destructive: it queries the OverFast
    maps endpoint and, if any new maps are found, merges them into the
    in-memory `MAPS` list and persists the cache to disk.
    """
    try:
        api_list = fetch_maps_from_api()
        if not api_list:
            return

        # Load existing from cache or fallback to current defaults
        _initial_maps = _load_map_cache() or fetch_maps()
        _seen_maps = {}
        for m in (_initial_maps or []) + DEFAULT_MAPS:
            if not m:
                continue
            _seen_maps.setdefault(m.lower(), m)
        existing = list(_seen_maps.values())

        # Merge while preserving order and avoiding duplicates (case-insensitive)
        seen = {m.lower(): m for m in existing}
        changed = False
        for m in api_list:
            if m.lower() not in seen:
                seen[m.lower()] = m
                changed = True

        merged = list(seen.values())
        if changed:
            _save_map_cache(merged)
            # Update global MAPS
            globals()['MAPS'] = merged
            print(f"Map cache updated with {len(merged) - len(existing)} new map(s)")
    except Exception:
        pass


# Initialize MAPS from cache, API, website, or defaults (in that order)
# Initialize MAPS from cache, API, website, or defaults (in that order)
# Ensure DEFAULT_MAPS entries are always present as a baseline (e.g., Neon Junction)
_initial_maps = _load_map_cache() or fetch_maps()
_seen_maps = {}
for m in (_initial_maps or []) + DEFAULT_MAPS:
    if not m:
        continue
    _seen_maps.setdefault(m.lower(), m)
MAPS = list(_seen_maps.values())
# Note: map cache refresh is now manual (triggered from the UI) to avoid
# network calls on every startup. Call `refresh_maps_cache()` to update.

# Map name variations for OCR matching
MAP_VARIATIONS = {
    "AATLIS": "Aatlis",
    "KING'S ROW": "King's Row",
    "KINGS ROW": "King's Row",
    "LIJIANG": "Lijiang Tower",
    "LIJIANG TOWER": "Lijiang Tower",
    "TOWER": "Lijiang Tower",  # Truncated name
    "WATCHPOINT": "Watchpoint: Gibraltar",
    "ROUTE66": "Route 66",
    "ROUTE 66": "Route 66",
    "BLIZZARDWORLD": "Blizzard World",
    "BLIZZARD WORLD": "Blizzard World",
    "SHAMBALI": "Shambali Monastery",
    "HUMBANI": "Numbani",
    "HUMBANL": "Numbani",
    "PARAISO": "Paraíso",  # Without accent
    "PARAÍSO": "Paraíso",  # With accent
    "ESPERANCA": "Esperança",  # Without accent
    "ESPERANÇA": "Esperança",  # With accent
    "CIRCUIT": "Circuit Royal",
    "QUEENS": "New Queen Street",
    "QUEEN": "New Queen Street",
    "RUNASAPI": "Runasapi",

    # OCR variants for King's Row (common OCR inserts a space or loses the apostrophe)
    "KING S ROW": "King's Row",
    "KING S' ROW": "King's Row",
    "KING S'ROW": "King's Row",
    "NEONJUNCTION": "Neon Junction",
    "NEON JUNCTION": "Neon Junction",
}

def normalize_map_name(detected_name):
    """Normalize detected map name to standard format"""
    if not detected_name or len(detected_name) < 2:
        return None
    
    # Skip if it's just numbers
    if detected_name.strip().isdigit():
        return None
    
    detected_upper = detected_name.upper().strip()

    # Normalize quote/apostrophe variants that OCR commonly produces.
    detected_upper = detected_upper.replace('’', "'").replace('`', "'")
    
    # Remove parenthetical content (e.g., "(LUNAR NEW YEAR)")
    if '(' in detected_upper:
        detected_upper = detected_upper.split('(')[0].strip()
    
    # Remove common OCR artifacts and numbers
    detected_upper = ''.join(c for c in detected_upper if not c.isdigit())
    detected_upper = detected_upper.strip()
    
    # Skip if too short after filtering
    if len(detected_upper) < 3:
        return None
    
    # Normalize accented characters for matching
    # Replace í with i, á with a, etc. for fuzzy matching
    normalized = detected_upper.replace('Í', 'I').replace('Á', 'A').replace('Ç', 'C')
    
    # Check direct variations (both original and normalized)
    if detected_upper in MAP_VARIATIONS:
        return MAP_VARIATIONS[detected_upper]
    if normalized in MAP_VARIATIONS:
        return MAP_VARIATIONS.get(normalized, MAP_VARIATIONS.get(detected_upper))
    
    # Check if it's a partial match with any known map
    for map_name in MAPS:
        map_upper = map_name.upper()
        map_normalized = map_upper.replace('Í', 'I').replace('Á', 'A').replace('Ç', 'C')
        
        # Check if detected is in map name or vice versa (using normalized versions)
        if normalized in map_normalized or map_normalized in normalized:
            # Make sure it's a significant match (at least 60% of the shorter string)
            min_len = min(len(normalized), len(map_normalized))
            max_len = max(len(normalized), len(map_normalized))
            if min_len >= 4 and (min_len / max_len) >= 0.6:
                return map_name
    
    return None
