"""
Example/Demo script showing how to use the components
Run this to test individual components without the GUI
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import path_setup  # noqa: F401

from screen_capture import ScreenCapture
from winrate_fetcher import WinrateFetcher
from ban_suggester import BanSuggester


def demo_screen_capture():
    """Demo screen capture functionality"""
    print("=== Screen Capture Demo ===")
    capture = ScreenCapture()
    
    print("Capturing full screen...")
    screenshot = capture.capture_full_screen()
    print(f"Screenshot size: {screenshot.size}")
    
    print("Extracting map region...")
    map_region = capture.get_map_name_region(screenshot)
    print(f"Map region size: {map_region.size}")
    
    print("Extracting team selection region...")
    team_region = capture.get_team_selection_region(screenshot)
    print(f"Team region size: {team_region.size}")
    
    print("Saving screenshot...")
    filepath = capture.save_screenshot(screenshot, "demo_screenshot.png")
    print(f"Saved to: {filepath}")
    print()


def demo_winrate_fetcher():
    """Demo winrate fetching"""
    print("=== Winrate Fetcher Demo ===")
    fetcher = WinrateFetcher(
        platform="PC",
        region="Europe",
        tier="Diamond",
        role_queue="2"
    )
    
    print("Fetching winrates for Busan...")
    winrates = fetcher.fetch_winrates("Busan")
    print(f"Retrieved {len(winrates)} hero winrates")
    
    # Show top 5
    top_heroes = fetcher.get_highest_winrate_heroes(winrates, count=5)
    print("\nTop 5 heroes by winrate:")
    for i, (hero, wr) in enumerate(top_heroes, 1):
        print(f"  {i}. {hero}: {wr:.1f}%")
    print()


def demo_ban_suggester():
    """Demo ban suggestion logic"""
    print("=== Ban Suggester Demo ===")
    
    # Mock winrate data
    winrates = {
        "Bastion": 54.2,
        "Symmetra": 54.5,
        "Moira": 53.7,
        "Zarya": 53.5,
        "Mei": 53.0,
        "Reaper": 52.8,
        "Torbjörn": 52.6,
        "Brigitte": 52.4,
        "Sigma": 52.3,
        "Mercy": 52.2,
    }
    
    # Mock team picks
    team_picks = ["Sigma", "Reaper"]
    
    suggester = BanSuggester()
    
    print(f"Team has picked: {', '.join(team_picks)}")
    print("\nGenerating ban suggestions...")
    
    suggestions = suggester.suggest_bans(winrates, team_picks, num_suggestions=5)
    
    print("\nRecommended bans:")
    for i, (hero, wr, reason) in enumerate(suggestions, 1):
        print(f"  {i}. {hero} ({wr:.1f}%) - {reason}")
    
    # Show role distribution
    distribution = suggester.get_role_distribution(suggestions)
    print(f"\nRole distribution: {distribution}")
    print()


def demo_all():
    """Run all demos"""
    print("=" * 50)
    print(" Overwatch Ban Helper - Component Demo")
    print("=" * 50)
    print()
    
    try:
        demo_screen_capture()
    except Exception as e:
        print(f"Screen capture demo error: {e}\n")
    
    try:
        demo_winrate_fetcher()
    except Exception as e:
        print(f"Winrate fetcher demo error: {e}\n")
    
    try:
        demo_ban_suggester()
    except Exception as e:
        print(f"Ban suggester demo error: {e}\n")
    
    print("=" * 50)
    print(" Demo Complete!")
    print("=" * 50)


if __name__ == "__main__":
    demo_all()
