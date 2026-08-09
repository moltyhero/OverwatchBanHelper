"""
Download hero portrait images from the official Overwatch website
These will be used for template matching to detect picked heroes
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import path_setup  # noqa: F401

import requests
from bs4 import BeautifulSoup
import os
from hero_data import ALL_HEROES
from paths import HERO_PORTRAITS_DIR
import time

def download_hero_portraits():
    """Download hero portrait images by parsing blz-image tags"""
    
    portraits_dir = HERO_PORTRAITS_DIR
    os.makedirs(portraits_dir, exist_ok=True)
    
    url = "https://overwatch.blizzard.com/en-us/heroes/"
    
    print("Fetching Overwatch heroes page...")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        print(f"Page loaded ({len(response.text)} bytes)")
        print("Parsing HTML for hero portraits...")
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find all blz-image tags with heroCardPortrait class
        hero_images = soup.find_all('blz-image', class_='heroCardPortrait')
        
        print(f"Found {len(hero_images)} hero portrait images")
        
        # Extract image data
        image_map = {}
        for img in hero_images:
            alt = img.get('alt', '').lower()
            src = img.get('src', '')
            if alt and src:
                image_map[alt] = src
                print(f"  {alt}: {src[:80]}...")
        
        # Download images for each hero
        downloaded = []
        
        for hero in ALL_HEROES:
            # Try to match hero name to alt text
            hero_lower = hero.lower()
            # Normalize accents for matching
            hero_normalized = hero_lower.replace('ö', 'o').replace('ú', 'u').replace('í', 'i').replace('á', 'a')
            hero_slug = hero_normalized.replace(' ', '').replace('.', '').replace(':', '').replace('-', '')
            
            # Find matching alt text
            matching_alt = None
            for alt in image_map.keys():
                alt_clean = alt.replace(' ', '').replace('.', '').replace(':', '').replace('-', '')
                if hero_slug == alt_clean or hero_normalized == alt or hero_lower == alt:
                    matching_alt = alt
                    break
            
            if matching_alt:
                img_url = image_map[matching_alt]
                try:
                    print(f"\n{hero}: Downloading...")
                    img_response = requests.get(img_url, headers=headers, timeout=10)
                    img_response.raise_for_status()
                    
                    if len(img_response.content) > 500:  # Valid image
                        filename = portraits_dir / f"{hero}.png"
                        with open(filename, 'wb') as f:
                            f.write(img_response.content)
                        print(f"  ✓ Saved to {filename}")
                        downloaded.append(hero)
                        time.sleep(0.2)
                except Exception as e:
                    print(f"  ✗ Failed: {e}")
            else:
                print(f"\n{hero}: ✗ No matching image found (tried: {hero_slug})")
        
        print(f"\n{'='*60}")
        print(f"✓ Downloaded {len(downloaded)}/{len(ALL_HEROES)} hero portraits")
        
        failed = [h for h in ALL_HEROES if h not in downloaded]
        if failed:
            print(f"\n✗ Missing {len(failed)} heroes:")
            print(f"  {', '.join(failed)}")
            print(f"\n💡 Check if hero names in hero_data.py match the alt tags")
        
        print(f"{'='*60}")
        return downloaded
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return []

if __name__ == "__main__":
    print("Overwatch Ban Helper - Hero Portrait Downloader")
    print("=" * 60)
    download_hero_portraits()
