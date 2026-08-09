@echo off
echo Starting Overwatch Ban Helper...
echo.

REM Check if venv exists
if not exist "venv" (
    echo Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate venv and run
call venv\Scripts\activate.bat
python main.py

pause
