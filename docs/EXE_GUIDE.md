# Running Overwatch Ban Helper

## Option 1: Execute Directly
Simply run the executable file in the `dist` folder:
```
dist\OverwatchBanHelper.exe
```

## Option 2: Use run.bat
Double-click `run.bat` in the project folder. This will launch the executable.

## Option 3: Create a Desktop Shortcut
Run `create_shortcut.bat` to create a shortcut on your desktop for easy access.

## Building a New Executable
If you modify the code and need to rebuild the executable:

1. Ensure you're in the project directory
2. Run: `.\venv\Scripts\pyinstaller.exe OverwatchBanHelper.spec --distpath dist`

This will create a new executable in the `dist` folder.

## What's Included
The executable bundles:
- Python 3.12 runtime
- All required libraries (tkinter, mss, EasyOCR, OpenCV, requests, BeautifulSoup)
- Hero portrait images
- Configuration files

The executable is completely standalone and doesn't require Python or a terminal to run.

## File Size
**Size: ~1.5 GB** - This includes the PyTorch library used by EasyOCR for text recognition.

If you want to reduce the size, you can:
1. Remove EasyOCR if you don't need OCR functionality
2. Use UPX compression in the PyInstaller build
3. Create a minimal version without pre-loaded models

## Troubleshooting
If the exe doesn't run:
1. Check that Windows Defender or your antivirus hasn't quarantined it
2. Try running from `Command Prompt` or `PowerShell` to see error messages
3. Ensure you have write permissions in the application directory
