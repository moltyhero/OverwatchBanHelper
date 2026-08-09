@echo off
REM Create a desktop shortcut for Overwatch Ban Helper

setlocal enabledelayedexpansion

set "EXE_PATH=%~dp0dist\OverwatchBanHelper.exe"
set "ICON_PATH=%~dp0dist\OverwatchBanHelper.exe"
set "DESKTOP=%USERPROFILE%\Desktop"

REM Check if exe exists
if not exist "%EXE_PATH%" (
    echo ERROR: Cannot find OverwatchBanHelper.exe in dist folder
    echo Please build the executable first: pyinstaller OverwatchBanHelper.spec
    pause
    exit /b 1
)

REM Use PowerShell to create the shortcut
powershell -Command ^
    "$WshShell = New-Object -ComObject WScript.Shell;" ^
    "$Shortcut = $WshShell.CreateShortcut('%DESKTOP%\Overwatch Ban Helper.lnk');" ^
    "$Shortcut.TargetPath = '%EXE_PATH%';" ^
    "$Shortcut.WorkingDirectory = '%~dp0';" ^
    "$Shortcut.IconLocation = '%ICON_PATH%';" ^
    "$Shortcut.Save()"

echo Shortcut created successfully on Desktop!
pause
