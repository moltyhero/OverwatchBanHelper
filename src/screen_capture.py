"""
Screen capture module for capturing Overwatch game window
"""
import mss
import numpy as np
from PIL import Image
import os
import ctypes

from paths import SCREENSHOTS_DIR


class ScreenCapture:
    def __init__(self):
        # Don't create mss instance here due to threading issues
        # Create it in the method where it's used
        self._cached_overwatch_hwnd = None

    def _get_primary_monitor_region(self):
        """Return primary monitor region for mss capture."""
        with mss.mss() as sct:
            monitor = sct.monitors[1]
        return {
            'top': int(monitor['top']),
            'left': int(monitor['left']),
            'width': int(monitor['width']),
            'height': int(monitor['height'])
        }

    def _get_overwatch_window_region(self):
        """Return Overwatch window bounds on Windows, or None when unavailable."""
        if os.name != "nt":
            return None

        user32 = ctypes.windll.user32
        current_pid = os.getpid()

        class RECT(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long),
            ]

        def rect_to_region(rect):
            width = int(rect.right - rect.left)
            height = int(rect.bottom - rect.top)
            if width < 100 or height < 100:
                return None
            return {
                'top': int(rect.top),
                'left': int(rect.left),
                'width': width,
                'height': height
            }

        def get_window_region(hwnd):
            if not user32.IsWindow(hwnd) or not user32.IsWindowVisible(hwnd):
                return None

            rect = RECT()

            # Try to use extended frame bounds first for accurate outer window edges.
            try:
                dwmapi = ctypes.windll.dwmapi
                DWMWA_EXTENDED_FRAME_BOUNDS = 9
                result = dwmapi.DwmGetWindowAttribute(
                    hwnd,
                    DWMWA_EXTENDED_FRAME_BOUNDS,
                    ctypes.byref(rect),
                    ctypes.sizeof(rect)
                )
                if result == 0:
                    return rect_to_region(rect)
            except Exception:
                pass

            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                return rect_to_region(rect)
            return None

        # Reuse cached hwnd when possible.
        if self._cached_overwatch_hwnd:
            cached_region = get_window_region(self._cached_overwatch_hwnd)
            if cached_region:
                return cached_region
            self._cached_overwatch_hwnd = None

        candidates = []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def enum_windows_proc(hwnd, lparam):
            if not user32.IsWindowVisible(hwnd):
                return True

            # Never match this helper application's own window.
            window_pid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(window_pid))
            if int(window_pid.value) == current_pid:
                return True

            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True

            buff = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buff, length + 1)
            title = (buff.value or "").strip()
            if not title:
                return True

            lowered = title.lower()
            if "ban helper" in lowered:
                return True
            if "overwatch" in lowered and "battle.net" not in lowered:
                candidates.append((hwnd, title))
            return True

        user32.EnumWindows(enum_windows_proc, 0)

        for hwnd, _title in candidates:
            region = get_window_region(hwnd)
            if region:
                self._cached_overwatch_hwnd = hwnd
                return region

        return None

    def capture_game_window(self, allow_fallback=False):
        """Capture Overwatch window region; optionally fallback to primary monitor."""
        region = self._get_overwatch_window_region()
        if region is None:
            if not allow_fallback:
                raise RuntimeError("Overwatch window not found. Open Overwatch in windowed/borderless mode.")
            region = self._get_primary_monitor_region()
        return self.capture_region(region)

    def _get_map_region_bounds(self, game_region):
        """Compute absolute map-name region bounds from game window bounds."""
        left = int(game_region['left'] + game_region['width'] * 0.70)
        top = int(game_region['top'] + game_region['height'] * 0.015)
        width = int(game_region['width'] * 0.29)
        height = int(game_region['height'] * 0.065)
        return {
            'left': left,
            'top': top,
            'width': max(50, width),
            'height': max(20, height)
        }

    def capture_map_region(self, allow_fallback=False):
        """Capture only the map-name area from the Overwatch window."""
        game_region = self._get_overwatch_window_region()
        if game_region is None:
            if not allow_fallback:
                raise RuntimeError("Overwatch window not found. Open Overwatch in windowed/borderless mode.")
            game_region = self._get_primary_monitor_region()

        map_region_bounds = self._get_map_region_bounds(game_region)
        return self.capture_region(map_region_bounds)
        
    def capture_full_screen(self):
        """Capture only Overwatch window (no desktop/other apps)."""
        return self.capture_game_window(allow_fallback=False)
    
    def capture_region(self, region):
        """
        Capture a specific region of the screen
        region: dict with 'top', 'left', 'width', 'height'
        """
        with mss.mss() as sct:
            screenshot = sct.grab(region)
            img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
        return img
    
    def get_map_name_region(self, full_image):
        """
        Extract the top-right region where map name appears
        Based on the ban screen, map name (e.g., PARAÍSO) is in top-right
        Returns cropped image of map name area
        """
        width, height = full_image.size
        # Map name is in top-right corner
        # The map name appears above the "HYBRID/ESCORT/etc" label
        # We want to capture just the map name, avoiding the timer counter
        left = int(width * 0.70)   # Extended left to capture full map names
        top = int(height * 0.015)  # Very top
        right = int(width * 0.99)  # Almost to edge
        bottom = int(height * 0.08) # Small vertical range
        
        map_region = full_image.crop((left, top, right, bottom))
        return map_region
    
    def get_team_selection_region(self, full_image):
        """
        Extract the left side region with ONLY the 5 team hero portraits
        Excludes the ban preview boxes on the right
        
        The ban screen shows:
        - Far left (0-8%): Large hero portraits with borders (team picks)
        - Right of those (8-20%): Small ban preview boxes (not team heroes)
        """
        width, height = full_image.size
        # Only capture the 5 large hero portraits on the far left
        # Exclude the ban preview boxes to the right
        left = 0
        top = int(height * 0.15)      # Below header
        right = int(width * 0.08)      # Only first 8% width (just the large portraits)
        bottom = int(height * 0.75)    # Most of the vertical space
        
        team_region = full_image.crop((left, top, right, bottom))
        return team_region
    
    def get_hero_portraits_region(self, full_image):
        """
        Extract just the hero portrait icons area (even more focused)
        This is the small icons next to player names showing selected heroes
        """
        width, height = full_image.size
        # Hero portraits are small icons to the right of player portraits
        left = int(width * 0.05)    # Skip player portrait area
        top = int(height * 0.2)     # Where hero selections start
        right = int(width * 0.13)   # Narrow band for hero icons
        bottom = int(height * 0.7)  # Where selections end
        
        portraits_region = full_image.crop((left, top, right, bottom))
        return portraits_region
    
    def get_hero_grid_region(self, full_image):
        """
        Extract the center region where the hero grid appears
        Returns cropped image of hero selection grid
        """
        width, height = full_image.size
        # Hero grid is in the center
        left = int(width * 0.2)
        top = int(height * 0.15)
        right = int(width * 0.85)
        bottom = int(height * 0.75)
        
        grid_region = full_image.crop((left, top, right, bottom))
        return grid_region
    
    def save_screenshot(self, image, filename="screenshot.png"):
        """Save screenshot to file"""
        os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
        filepath = SCREENSHOTS_DIR / filename
        image.save(filepath)
        return str(filepath)
    
    def to_numpy(self, image):
        """Convert PIL Image to numpy array for OpenCV"""
        return np.array(image)
