"""
Configuration manager for application settings
"""
import json
import os

from paths import CONFIG_PATH


class ConfigManager:
    def __init__(self, config_file=None):
        self.config_file = str(config_file or CONFIG_PATH)
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.get_default_config()
        else:
            return self.get_default_config()
    
    def save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def get_default_config(self):
        """Get default configuration"""
        return {
            "platform": "PC",
            "region": "Europe",
            "tier": "Diamond",
            "role_queue": "1",
            "map_selection": "Auto",
            "auto_capture_enabled": False,
            "auto_capture_interval": 10,
            "screenshot_delay": 2,
            "confidence_threshold": 0.6,
            "num_suggestions": 5,
            "competitive_number": "1"
        }
    
    def get(self, key, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """Set configuration value"""
        self.config[key] = value
    
    def get_platform(self):
        """Get platform setting"""
        return self.config.get("platform", "PC")
    
    def set_platform(self, platform):
        """Set platform setting"""
        self.config["platform"] = platform
        self.save_config()
    
    def get_region(self):
        """Get region setting"""
        return self.config.get("region", "Europe")
    
    def set_region(self, region):
        """Set region setting"""
        self.config["region"] = region
        self.save_config()
    
    def get_tier(self):
        """Get tier/rank setting"""
        return self.config.get("tier", "Diamond")
    
    def set_tier(self, tier):
        """Set tier/rank setting"""
        self.config["tier"] = tier
        self.save_config()
    
    def get_role_queue(self):
        """Get role queue setting"""
        return self.config.get("role_queue", "1")
    
    def set_role_queue(self, role_queue):
        """Set role queue setting"""
        self.config["role_queue"] = role_queue
        self.save_config()

    def get_map_selection(self):
        """Get map selection setting"""
        return self.config.get("map_selection", "Auto")

    def set_map_selection(self, map_selection):
        """Set map selection setting"""
        self.config["map_selection"] = map_selection
        self.save_config()
    
    def get_competitive_number(self):
        """Get competitive number setting"""
        return self.config.get("competitive_number", "1")
    
    def set_competitive_number(self, comp_number):
        """Set competitive number setting"""
        self.config["competitive_number"] = comp_number
        self.save_config()

    def get_auto_capture_enabled(self):
        """Get whether auto-capture is enabled"""
        return bool(self.config.get("auto_capture_enabled", False))

    def set_auto_capture_enabled(self, enabled):
        """Set whether auto-capture is enabled"""
        self.config["auto_capture_enabled"] = bool(enabled)
        self.save_config()

    def get_auto_capture_interval(self):
        """Get auto-capture interval in seconds"""
        interval = self.config.get("auto_capture_interval", 10)
        try:
            interval = int(interval)
        except (TypeError, ValueError):
            interval = 10
        return max(3, min(interval, 300))

    def set_auto_capture_interval(self, interval_seconds):
        """Set auto-capture interval in seconds"""
        try:
            interval = int(interval_seconds)
        except (TypeError, ValueError):
            interval = 10
        self.config["auto_capture_interval"] = max(3, min(interval, 300))
        self.save_config()
    
    def get_all_settings(self):
        """Get all settings"""
        return self.config.copy()
    
    def update_settings(self, settings_dict):
        """Update multiple settings at once"""
        self.config.update(settings_dict)
        self.save_config()


# Available options for dropdowns
PLATFORMS = ["PC", "Console"]
REGIONS = ["Americas", "Europe", "Asia"]
TIERS = ["All", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grandmaster"]
ROLE_QUEUES = {"Quick Play": "0", "Competitive": "1"}
