# Overwatch Ban Helper

An application that analyzes your Overwatch game screen during the ban phase and suggests which heroes to ban based on:
- Current map
- Hero winrates on that map
- Heroes already selected by your team

## Features

- 🎯 Real-time screen capture and analysis
- 📊 Fetches live hero winrate data from Blizzard
- 🧠 Smart ban suggestions avoiding your team's picks
- ⚙️ Configurable for different regions, platforms, and ranks
- 🖼️ OCR-based text and image recognition

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Project layout

```
OverwatchBanHelper/
  main.py              # Application entry point
  config.json          # User settings
  src/                 # Core application modules
  scripts/             # Utilities (demo, portrait downloader)
  tests/               # Tests and API debug scripts
  docs/                # Additional documentation
  data/                # Reference data (e.g. OpenAPI spec)
  hero_portraits/      # Hero images for screen matching
  screenshots/         # Captured screen regions
```

## Usage

1. Run the application:
```bash
python main.py
```

Or use `run.bat` on Windows.

2. Configure your settings (Platform, Region, Rank) in the settings panel

3. When in the ban screen:
   - Click "Capture & Analyze" button
   - The app will scan your screen and suggest heroes to ban

## Configuration

Edit `config.json` in the project root to set default values:
- `platform`: PC, Console
- `region`: Europe, Americas, Asia
- `tier`: Bronze, Silver, Gold, Platinum, Diamond, Master, Grandmaster
- `role_queue`: 1 (Open Queue) or 2 (Role Queue)

## How It Works

1. **Screen Capture**: Captures your game window
2. **Map Detection**: Uses OCR to read map name from top-right corner
3. **Team Hero Detection**: Analyzes left side to identify picked heroes
4. **Winrate Fetch**: Retrieves hero winrates for the detected map from Blizzard API
5. **Ban Suggestion**: Recommends highest winrate heroes that aren't picked by team

## Note

This tool only uses screen capture and publicly available data. It does not interact with game files or memory.
