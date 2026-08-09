# Overwatch Ban Helper - Setup Guide

## Quick Start

### 1. Installation

#### Windows
1. **Install Python 3.8+** from [python.org](https://www.python.org/downloads/)
   - ✅ Make sure to check "Add Python to PATH" during installation

2. **Run the setup script:**
   ```cmd
   setup.bat
   ```
   This will:
   - Create a virtual environment
   - Install all required dependencies

3. **Run the application:**
   ```cmd
   run.bat
   ```

#### Manual Installation
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

## First Time Use

### Step 1: Configure Settings
1. Open the application
2. Set your game settings:
   - **Platform**: Choose PC or Console
   - **Region**: Select your region (Americas, Europe, Asia)
   - **Rank**: Choose your competitive rank
   - **Queue Type**: Open Queue or Role Queue

### Step 2: Get Ban Suggestions
1. Start Overwatch and enter a competitive match
2. Wait for the **Ban Phase** screen to appear
3. Switch to the Ban Helper application (Alt+Tab)
4. Click **"📸 Capture & Analyze Screen"**
5. Wait a few seconds for analysis
6. View the recommended heroes to ban!

## How It Works

### Screen Capture Process
```
1. Full Screen Capture
   ↓
2. Extract Map Name (top-right corner)
   ↓
3. Detect Team Hero Picks (left side)
   ↓
4. Fetch Hero Winrates from Blizzard API
   ↓
5. Generate Ban Suggestions
   - Highest winrate heroes
   - Excludes team picks
```

### What Gets Analyzed

- **Map Detection**: Reads map name from top-right corner using OCR
- **Team Picks**: Identifies heroes already selected by your teammates
- **Winrates**: Fetches current hero performance data for the detected map
- **Suggestions**: Recommends the highest winrate heroes (that your team didn't pick)

## Tips for Best Results

### 🎯 Timing
- **Use during the ban phase** when the ban screen is fully visible
- Make sure the map name is shown in the top-right corner
- Ensure team selections are visible on the left side

### 🖥️ Display Settings
- Use **fullscreen or borderless windowed** mode
- Standard 16:9 resolution works best
- Avoid overlays that might obscure the UI

### ⚙️ Settings
- Update your **Region/Rank** settings to match your account
- Different ranks have different hero performance statistics
- Role Queue vs Open Queue has different meta considerations

## Troubleshooting

### "Could not detect map name"
**Solutions:**
- Make sure you're in the ban phase screen
- Check that map name is visible in top-right corner
- Try capturing again after the screen fully loads
- Ensure game is in English (OCR is trained for English text)

### "No hero picks detected"
**Note:** Hero detection is challenging and may not always work perfectly. The app will still suggest bans based on overall winrates even if team picks aren't detected.

**Improvements:**
- Make sure teammates have made their selections
- The left side hero portrait area should be visible

### Application runs slowly
**First-time setup:** The OCR engine downloads language models on first run (~100MB). This only happens once.

**During analysis:** Processing takes 3-10 seconds depending on your CPU. This is normal.

### Dependencies won't install
**Windows users:** You may need to install Visual C++ Build Tools for some packages.

**Solution:**
- Download and install [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
- Try setup.bat again

## Advanced Usage

### Custom Configuration
Edit `config.json` manually to adjust:
```json
{
  "platform": "PC",
  "region": "Europe",
  "tier": "Diamond",
  "role_queue": "2",
  "screenshot_delay": 2,
  "confidence_threshold": 0.6,
  "num_suggestions": 5
}
```

### Screenshot Storage
Captured screenshots are saved to `screenshots/` folder for debugging purposes.

### Logs
All activity is logged in the application's log panel at the bottom.

## API Information

The application fetches hero statistics from:
```
https://overwatch.blizzard.com/en-us/rates/
```

Parameters:
- `input`: Platform (PC/Console)
- `map`: Map name
- `region`: Geographic region
- `tier`: Competitive rank
- `rq`: Role queue type

## Known Limitations

1. **OCR Accuracy**: Map and hero detection depends on OCR which isn't 100% accurate
2. **English Only**: Currently optimized for English game client
3. **Screen Resolution**: Works best with standard 16:9 resolutions
4. **API Availability**: Requires active internet connection to fetch winrate data
5. **No Automation**: User must manually trigger capture (no auto-detection)

## Future Enhancements

Potential improvements:
- [ ] Template matching for more accurate hero detection
- [ ] Multiple language support
- [ ] Hotkey for quick capture
- [ ] Auto-detection of ban phase
- [ ] Historical ban recommendations
- [ ] Counter-pick analysis
- [ ] Role-specific ban suggestions

## Support

For issues or questions:
1. Check the log panel in the application
2. Review screenshots in `screenshots/` folder
3. Ensure your settings match your game configuration

## Legal & Ethics

⚠️ **Important Notes:**
- This tool only uses **screen capture** and **publicly available data**
- It does **NOT** read game memory or files
- It does **NOT** automate any game actions
- All data is from official Blizzard statistics pages

Using this tool is similar to manually looking up hero winrates on a website - it just automates the process.

## Credits

Built with:
- **Python 3.8+**
- **Tkinter** - GUI framework
- **EasyOCR** - Optical character recognition
- **mss** - Screen capture
- **OpenCV** - Image processing
- **Requests** - HTTP client

Hero statistics provided by Blizzard Entertainment.
