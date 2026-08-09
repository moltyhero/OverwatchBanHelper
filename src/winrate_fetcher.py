"""
Winrate fetcher module for retrieving hero statistics from Blizzard
"""
import requests
from hero_data import get_api_name, MAPS, ALL_HEROES
import re
import unicodedata


class WinrateFetcher:
    def __init__(
        self,
        platform="PC",
        region="Europe",
        tier="Diamond",
        role_queue="2",
        competitive_number="1",
    ):
        self.platform = platform
        self.region = region
        self.tier = tier
        self.role_queue = role_queue
        self.competitive_number = competitive_number
        self.base_url = "https://overwatch.blizzard.com/en-us/rates/"
        self.overfast_base_url = "https://overfast-api.tekrop.fr"
        self._hero_api_to_display = {get_api_name(hero): hero for hero in ALL_HEROES}
        self._known_heroes = set(ALL_HEROES)
        self._hero_name_aliases = {
            "Dva": "D.Va",
            "Lucio": "Lúcio",
            "Torbjorn": "Torbjörn"
        }
    
    def update_settings(
        self,
        platform=None,
        region=None,
        tier=None,
        role_queue=None,
        competitive_number=None,
    ):
        """Update fetcher settings"""
        if platform:
            self.platform = platform
        if region:
            self.region = region
        if tier:
            self.tier = tier
        if role_queue is not None:
            self.role_queue = role_queue
        if competitive_number is not None:
            self.competitive_number = competitive_number

    def _to_blizzard_rq(self):
        """Map app queue settings to Blizzard rates API rq parameter."""
        if str(self.role_queue).strip() == "0":
            return "0"
        comp = str(self.competitive_number).strip()
        return comp if comp else "1"
    
    def get_map_api_name(self, map_name):
        """Convert map display name to API format, removing accents"""
        if not map_name:
            return ""

        # Handle special cases
        map_conversions = {
            "King's Row": "kings-row",
            "Lijiang Tower": "lijiang-tower",
            "Watchpoint: Gibraltar": "watchpoint-gibraltar",
            "Route 66": "route-66",
            "Blizzard World": "blizzard-world",
            "Shambali Monastery": "shambali-monastery",
            "New Queen Street": "new-queen-street",
            "Circuit Royal": "circuit-royal",
            "Paraíso": "paraiso",
            "Esperança": "esperanca"
        }

        # Normalize apostrophe variants and collapse whitespace for stable key matching.
        normalized_display = str(map_name).strip().replace("’", "'").replace("`", "'")
        normalized_display = re.sub(r"\s+", " ", normalized_display)

        # Common OCR output can insert a space between the word and the "s"
        # e.g. "King S Row" instead of "King's Row" — normalize that to the canonical form.
        normalized_display = re.sub(r"(?i)\bking\s+s\s+row\b", "King's Row", normalized_display)
        
        if normalized_display in map_conversions:
            return map_conversions[normalized_display]
        
        # Remove accents from the map name
        name_without_accents = unicodedata.normalize('NFKD', normalized_display)
        name_without_accents = name_without_accents.encode('ascii', 'ignore').decode('ascii')

        # Strip punctuation and build a clean API slug.
        slug = name_without_accents.lower().replace("'", "")
        slug = slug.replace(":", "")
        slug = re.sub(r"[^a-z0-9]+", "-", slug)
        return slug.strip("-")
    
    def fetch_hero_stats(self, map_name):
        """
        Fetch hero statistics for a specific map
        Returns dict of {hero_name: {'winrate': float, 'pickrate': float, 'threat_score': float}}
        """
        # Keep each source isolated so one failure does not skip the next fallback.
        try:
            hero_stats = self._fetch_hero_stats_overfast(map_name)
            if hero_stats:
                print(f"Fetched stats for {len(hero_stats)} heroes from OverFast API")
                return hero_stats
            print("OverFast returned no hero stats, falling back to Blizzard rates endpoint")
        except Exception as e:
            print(f"OverFast fetch failed ({e}); falling back to Blizzard rates endpoint")

        try:
            hero_stats = self._fetch_hero_stats_blizzard(map_name)
            if hero_stats:
                print(f"Fetched stats for {len(hero_stats)} heroes from Blizzard rates endpoint")
                return hero_stats
            print("Blizzard rates returned no hero stats")
        except Exception as e:
            print(f"Blizzard rates fetch failed ({e})")

        print("No hero stats available from API sources, using mock data")
        return self._get_mock_hero_stats(map_name)

    def _to_overfast_platform(self):
        return "console" if str(self.platform).lower() == "console" else "pc"

    def _to_overfast_region(self):
        region_map = {
            "americas": "americas",
            "europe": "europe",
            "asia": "asia"
        }
        return region_map.get(str(self.region).strip().lower(), "europe")

    def _to_overfast_gamemode(self):
        # Existing app uses role_queue "0" for quick play, "1" for competitive.
        return "quickplay" if str(self.role_queue).strip() == "0" else "competitive"

    def _to_overfast_competitive_division(self):
        tier = str(self.tier).strip().lower()
        allowed = {
            "bronze", "silver", "gold", "platinum", "diamond", "master", "grandmaster"
        }
        return tier if tier in allowed else None

    def _overfast_hero_key_to_display_name(self, hero_key):
        if not hero_key:
            return None
        key = str(hero_key).strip().lower()
        return self._hero_api_to_display.get(key)

    def _normalize_blizzard_hero_name(self, hero_name):
        """Normalize hero names from Blizzard payload to known in-app display names."""
        if not hero_name:
            return None

        candidate = str(hero_name).strip()
        if candidate in self._known_heroes:
            return candidate

        alias = self._hero_name_aliases.get(candidate)
        if alias in self._known_heroes:
            return alias

        api_candidate = get_api_name(candidate)
        mapped = self._hero_api_to_display.get(api_candidate)
        if mapped in self._known_heroes:
            return mapped

        # Keep new/unknown heroes from Blizzard instead of dropping them.
        return candidate

    def _fetch_hero_stats_overfast(self, map_name):
        """Fetch hero stats from OverFast /heroes/stats."""
        map_key = self.get_map_api_name(map_name)
        params = {
            "platform": self._to_overfast_platform(),
            "gamemode": self._to_overfast_gamemode(),
            "region": self._to_overfast_region(),
            "order_by": "hero:asc"
        }
        
        # Only add map if it's a valid non-empty key
        if map_key:
            params["map"] = map_key

        # Competitive division applies only to competitive data.
        if params["gamemode"] == "competitive":
            division = self._to_overfast_competitive_division()
            if division:
                params["competitive_division"] = division

        url = f"{self.overfast_base_url}/heroes/stats"
        print(f"Fetching hero stats from OverFast API: {url}")
        print(f"Parameters: {params}")

        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code >= 400:
                error_message = None
                try:
                    payload = response.json()
                    error_message = payload.get("error") if isinstance(payload, dict) else None
                except Exception:
                    error_message = response.text[:200] if response.text else None

                print(f"API Error - Status {response.status_code}: {error_message}")
                return {}

            data = response.json()
            
            if not isinstance(data, list):
                print(f"Warning: Expected list from API, got {type(data).__name__}")
                return {}

            hero_stats = {}
            for row in data:
                hero_name = self._overfast_hero_key_to_display_name(row.get("hero"))
                if not hero_name:
                    continue

                win_rate = float(row.get("winrate", 0) or 0)
                pick_rate = float(row.get("pickrate", 0) or 0)

                if win_rate < 0 or pick_rate < 0:
                    continue

                hero_stats[hero_name] = {
                    "winrate": win_rate,
                    "pickrate": pick_rate,
                    "threat_score": (win_rate - 50.0) * pick_rate
                }

            return hero_stats
            
        except requests.exceptions.Timeout:
            print(f"OverFast API timeout")
            return {}
        except requests.exceptions.RequestException as e:
            print(f"OverFast API request error: {e}")
            return {}

    def _fetch_hero_stats_blizzard(self, map_name):
        """Fallback: fetch hero stats from Blizzard /rates/data endpoint."""
        map_api_name = self.get_map_api_name(map_name)
        params = {
            'input': self.platform,
            'map': map_api_name,
            'region': self.region,
            'role': 'All',
            'rq': self._to_blizzard_rq(),
            'tier': self.tier
        }

        print("Fetching hero stats from: https://overwatch.blizzard.com/en-us/rates/data")
        print(f"Parameters: {params}")
        try:
            response = requests.get("https://overwatch.blizzard.com/en-us/rates/data", params=params, timeout=10)
            response.raise_for_status()
            
            # Try to parse as JSON
            try:
                data = response.json()
                print(f"Blizzard API returned valid JSON")
                return self._parse_hero_stats_from_json(data, map_name)
            except ValueError as json_err:
                # Not JSON - might be HTML or error page
                print(f"Blizzard API returned non-JSON response (Content-Type: {response.headers.get('content-type', 'unknown')})")
                print(f"Response starts with: {response.text[:200]}")
                print(f"JSON parse error: {json_err}")
                print(f"Using mock data")
                return self._get_mock_hero_stats(map_name)
                
        except requests.exceptions.RequestException as e:
            print(f"Blizzard API request failed: {e}")
            print(f"Using mock data")
            return self._get_mock_hero_stats(map_name)
    
    def fetch_winrates(self, map_name):
        """
        Fetch hero winrates for a specific map (legacy method)
        Returns dict of {hero_name: winrate}
        For backward compatibility
        """
        stats = self.fetch_hero_stats(map_name)
        return {hero: data['winrate'] for hero, data in stats.items()}
    
    def _unwrap_blizzard_rates_payload(self, api_data):
        """
        Normalize Blizzard /rates/data JSON to the hero list or hero dict payload.

        Current API shape:
          {"rates": {"rates": [<hero rows>], "extrema": {...}, "selected": {...}}, "columns": [...]}
        Legacy shapes:
          {"rates": [<hero rows>]}
          {"rates": {"<hero_name>": {...}, ...}}
        """
        if not isinstance(api_data, dict):
            return None

        rates = api_data.get('rates')
        if not rates:
            return None

        if isinstance(rates, dict) and 'rates' in rates:
            inner = rates.get('rates')
            if isinstance(inner, (list, dict)):
                return inner

        return rates

    def _parse_hero_stats_from_json(self, api_data, map_name=None):
        """
        Parse hero statistics from JSON API response from Blizzard
        The API structure can be:
        - {'rates': {'rates': [...], 'extrema': {...}, 'selected': {...}}, 'columns': [...}}  (wrapped list)
        - {'rates': {'<hero_name>': {...}, '<hero_name>': {...}, ...}}  (dict of heroes)
        - {'rates': [{hero: {name: '...'}, cells: {...}}, ...]}  (list of hero objects)
        """
        hero_stats = {}
        
        try:
            # Validate input is a dict
            if not isinstance(api_data, dict):
                print(f"Warning: Expected dict from API, got {type(api_data).__name__}")
                print(f"Falling back to mock data")
                return self._get_mock_hero_stats(map_name)
            
            # Extract rates - can be dict or list (unwrap nested wrapper when present)
            rates = self._unwrap_blizzard_rates_payload(api_data)
            if not rates:
                print(f"Warning: No 'rates' key in API response")
                print(f"Falling back to mock data")
                return self._get_mock_hero_stats(map_name)
            
            # Handle dict format: {'<hero_name>': {...hero_data...}, ...}
            if isinstance(rates, dict):
                print(f"Parsing rates as dict format ({len(rates)} heroes)")
                for hero_name, hero_data in rates.items():
                    if not isinstance(hero_data, dict):
                        continue
                    
                    cells = hero_data.get('cells', {})
                    if not isinstance(cells, dict):
                        continue
                    
                    display_name = (
                        cells.get('name')
                        or hero_data.get('hero', {}).get('name')
                        or hero_name
                    )
                    hero_name = self._normalize_blizzard_hero_name(display_name)
                    if not hero_name:
                        continue
                    
                    win_rate = cells.get('winrate', 0)
                    pick_rate = cells.get('pickrate', 0)
                    
                    # Skip invalid data (negative values indicate no data)
                    if win_rate < 0 or pick_rate < 0:
                        continue
                    
                    # Debug: Show values for specific heroes
                    if hero_name in ['Illari', 'Sigma']:
                        print(f"  {hero_name}: WR={win_rate}%, PR={pick_rate}%")
                    
                    # Calculate threat score combining both metrics
                    threat_score = (win_rate - 50.0) * pick_rate
                    
                    hero_stats[hero_name] = {
                        'winrate': win_rate,
                        'pickrate': pick_rate,
                        'threat_score': threat_score
                    }
            
            # Handle list format: [{'hero': {'name': '...'}, 'cells': {...}}, ...]
            elif isinstance(rates, list):
                print(f"Parsing rates as list format ({len(rates)} heroes)")
                for hero_data in rates:
                    if not isinstance(hero_data, dict):
                        continue
                    
                    cells = hero_data.get('cells', {})
                    if not isinstance(cells, dict):
                        continue

                    # Get hero name from hero object or cells
                    raw_hero_name = (
                        hero_data.get('hero', {}).get('name')
                        or cells.get('name')
                    )
                    hero_name = self._normalize_blizzard_hero_name(raw_hero_name)
                    
                    if hero_name and isinstance(cells, dict):
                        win_rate = cells.get('winrate', 0)
                        pick_rate = cells.get('pickrate', 0)
                        
                        # Skip invalid data (negative values indicate no data)
                        if win_rate < 0 or pick_rate < 0:
                            continue
                        
                        # Debug: Show values for specific heroes
                        if hero_name in ['Illari', 'Sigma']:
                            print(f"  {hero_name}: WR={win_rate}%, PR={pick_rate}%")
                        
                        # Calculate threat score combining both metrics
                        threat_score = (win_rate - 50.0) * pick_rate
                        
                        hero_stats[hero_name] = {
                            'winrate': win_rate,
                            'pickrate': pick_rate,
                            'threat_score': threat_score
                        }
            else:
                print(f"Warning: 'rates' is {type(rates).__name__}, expected dict or list")
                return self._get_mock_hero_stats(map_name)
            
            # If we got data, return it
            if hero_stats:
                print(f"Successfully parsed {len(hero_stats)} hero stats from JSON API")
                return hero_stats
            else:
                print("Warning: No hero data found in JSON, using mock data")
                return self._get_mock_hero_stats(map_name)
                
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            print("Falling back to mock data")
            return self._get_mock_hero_stats(map_name)
    
    def _parse_hero_stats_from_html(self, soup):
        """
        Parse hero statistics from HTML
        The Blizzard page embeds data in the HTML text as:
        HeroNameWinRate%PickRate%
        (Note: Order confirmed as WinRate then PickRate)
        """
        hero_stats = {}
        
        try:
            # Get all text content
            text = soup.get_text()
            
            # All heroes we're looking for
            from hero_data import ALL_HEROES
            
            # Create pattern to match hero name followed by percentages
            # Format: HeroNameWW.W%PP.P% where first % is WIN rate, second is PICK rate
            # Example: "Ana47.3%42.4%" means Ana has 47.3% winrate and 42.4% pickrate
            for hero in ALL_HEROES:
                # Escape special characters in hero name for regex
                hero_pattern = re.escape(hero)
                
                # Pattern: Hero name followed by win rate % then pick rate %
                pattern = rf'{hero_pattern}([\d.]+)%([\d.]+)%'
                
                # Use findall to see all occurrences
                matches = re.finditer(pattern, text)
                match_list = list(matches)
                
                if match_list:
                    # Use first match (should be the main stats)
                    match = match_list[0]
                    win_rate = float(match.group(1))
                    pick_rate = float(match.group(2))
                    
                    # Debug: Show all matches for problem heroes
                    if hero in ['Illari', 'Sigma']:
                        print(f"  DEBUG {hero}: Found {len(match_list)} match(es)")
                        for i, m in enumerate(match_list):
                            wr = float(m.group(1))
                            pr = float(m.group(2))
                            start_pos = max(0, m.start() - 30)
                            end_pos = min(len(text), m.end() + 30)
                            context = text[start_pos:end_pos]
                            print(f"    Match {i}: WR={wr}%, PR={pr}%")
                            print(f"      Context: ...{context.strip()}...")
                    
                    # Calculate threat score combining both metrics
                    threat_score = (win_rate - 50.0) * pick_rate
                    
                    hero_stats[hero] = {
                        'winrate': win_rate,
                        'pickrate': pick_rate,
                        'threat_score': threat_score
                    }
                    
            # If we got data, return it
            if hero_stats:
                print(f"Successfully parsed {len(hero_stats)} hero stats from HTML")
                return hero_stats
            else:
                print("Warning: No hero data found in HTML, using mock data")
                return self._get_mock_hero_stats()
                
        except Exception as e:
            print(f"Error parsing HTML: {e}")
            print("Falling back to mock data")
            return self._get_mock_hero_stats()
    
    def _parse_winrates_from_html(self, soup):
        """
        Legacy method for backward compatibility
        """
        stats = self._parse_hero_stats_from_html(soup)
        return {hero: data['winrate'] for hero, data in stats.items()}
    
    def _get_mock_hero_stats(self, map_name=None):
        """
        Return mock hero stats for testing
        Fallback when actual parsing fails
        Map-specific so you can debug which map is which
        """
        # Base mock data with winrate, pickrate, and threat score
        mock_winrates = {
            "D.Va": 51.2, "Doomfist": 49.8, "Zarya": 53.5, "Reinhardt": 50.1,
            "Roadhog": 48.9, "Sigma": 52.3, "Winston": 51.7, "Wrecking Ball": 47.5,
            "Ashe": 50.5, "Bastion": 54.2, "Cassidy": 49.3, "Echo": 51.8,
            "Genji": 48.2, "Hanzo": 50.9, "Junkrat": 52.1, "Mei": 53.0,
            "Pharah": 51.5, "Reaper": 52.8, "Sojourn": 50.3, "Soldier: 76": 49.7,
            "Sombra": 48.5, "Symmetra": 54.5, "Torbjörn": 52.6, "Tracer": 50.2,
            "Widowmaker": 49.1, "Ana": 51.3, "Baptiste": 50.8, "Brigitte": 52.4,
            "Kiriko": 50.6, "Lúcio": 51.1, "Mercy": 52.2, "Moira": 53.7,
            "Zenyatta": 49.9
        }
        
        # Assign random but reasonable pickrates
        mock_pickrates = {
            "D.Va": 8.1, "Doomfist": 10.6, "Zarya": 7.5, "Reinhardt": 13.5,
            "Roadhog": 7.4, "Sigma": 9.9, "Winston": 7.2, "Wrecking Ball": 6.3,
            "Ashe": 16.6, "Bastion": 11.3, "Cassidy": 28.4, "Echo": 5.4,
            "Genji": 19.8, "Hanzo": 8.8, "Junkrat": 5.5, "Mei": 6.0,
            "Pharah": 2.7, "Reaper": 9.6, "Sojourn": 19.2, "Soldier: 76": 22.6,
            "Sombra": 7.1, "Symmetra": 2.6, "Torbjörn": 3.6, "Tracer": 9.1,
            "Widowmaker": 6.8, "Ana": 42.4, "Baptiste": 12.6, "Brigitte": 7.3,
            "Kiriko": 34.1, "Lúcio": 8.7, "Mercy": 19.8, "Moira": 20.1,
            "Zenyatta": 11.4
        }
        
        # Apply map-specific adjustments to make mock data visibly different per map
        map_adjustments = {
            "lijiang-tower": 1.5,  # +1.5% to all
            "kings-row": -1.5,     # -1.5% to all
            "busan": 0.5,          # +0.5% to all
            "ilios": -0.5,         # -0.5% to all
            "nepal": 1.0,          # +1.0% to all
            "oasis": -1.0,         # -1.0% to all
        }
        
        map_key = self.get_map_api_name(map_name) if map_name else ""
        adjustment = map_adjustments.get(map_key, 0)
        
        stats = {}
        for hero in mock_winrates:
            wr = mock_winrates[hero] + adjustment
            pr = mock_pickrates.get(hero, 10.0)
            stats[hero] = {
                'winrate': wr,
                'pickrate': pr,
                'threat_score': (wr - 50.0) * pr
            }
        return stats
    
    def _get_mock_winrates(self, map_name=None):
        """
        Legacy method for backward compatibility
        """
        stats = self._get_mock_hero_stats(map_name)
        return {hero: data['winrate'] for hero, data in stats.items()}
    
    def get_highest_winrate_heroes(self, winrates, count=5, exclude_heroes=None):
        """
        Get top N heroes by winrate, excluding specified heroes
        Returns list of tuples (hero_name, winrate)
        """
        if exclude_heroes is None:
            exclude_heroes = []
        
        # Filter out excluded heroes
        filtered = {hero: wr for hero, wr in winrates.items() 
                   if hero not in exclude_heroes}
        
        # Sort by winrate descending
        sorted_heroes = sorted(filtered.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_heroes[:count]
    
    def get_highest_threat_heroes(self, hero_stats, count=5, exclude_heroes=None):
        """
        Get top N heroes by threat score (combination of winrate and pickrate)
        Returns list of tuples (hero_name, stats_dict)
        """
        if exclude_heroes is None:
            exclude_heroes = []
        
        # Filter out excluded heroes
        filtered = {hero: stats for hero, stats in hero_stats.items() 
                   if hero not in exclude_heroes}
        
        # Sort by threat score descending
        sorted_heroes = sorted(filtered.items(), 
                             key=lambda x: x[1]['threat_score'], 
                             reverse=True)
        
        return sorted_heroes[:count]
