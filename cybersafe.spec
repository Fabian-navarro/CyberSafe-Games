# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for building a standalone CyberSafeChallenges.exe.

Produces a single-file Windows executable bundling Python, Kivy, SDL2/GLEW/ANGLE,
fonts, audio, and fallback game data so it runs on any Windows computer with no
Python installation. External .toml files placed beside the .exe automatically
override the bundled defaults so teachers can edit scenarios directly.
"""
from kivy_deps import angle, glew, sdl2
from PyInstaller.building.build_main import Analysis, EXE, PYZ
from PyInstaller.building.datastruct import Tree

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets/fonts', 'assets/fonts'),
        ('assets/audio', 'assets/audio'),
        ('assets/images', 'assets/images'),
        ('assets/chat_game.toml', 'assets'),
        ('assets/connections_game.toml', 'assets'),
        ('assets/sort_game.toml', 'assets'),
    ],
    hiddenimports=[
        'toml',
        'win32com',
        'win32com.client',
        'pythoncom',
        'pywintypes',
        'kivy.core.window.window_sdl2',
        'kivy.core.text.text_sdl2',
        'kivy.core.image.img_sdl2',
        'kivy.core.audio.audio_sdl2',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    *[Tree(p) for p in (sdl2.dep_bins + glew.dep_bins + angle.dep_bins)],
    name='CyberSafeChallenges',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
