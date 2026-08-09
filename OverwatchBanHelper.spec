# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files
import sys
import os

a = Analysis(
    ['main.py'],
    pathex=['src'],
    binaries=[],
    datas=[
        ('hero_portraits', 'hero_portraits'),
        ('screenshots', 'screenshots'),
        ('config.json', '.'),
    ],
    hiddenimports=[
        'path_setup',
        'ban_suggester',
        'config_manager',
        'hero_data',
        'image_analyzer',
        'screen_capture',
        'winrate_fetcher',
        'paths',
        'PIL',
        'PIL.Image',
        'PIL.ImageTk',
        'tkinter',
        'mss',
        'easyocr',
        'cv2',
        'requests',
        'bs4',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='OverwatchBanHelper',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
