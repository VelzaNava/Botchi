# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for Velz Botchi
# Usage: python -m PyInstaller botchi.spec --clean
#
# Produces a LITE build — Download, Clip, and Repair are fully self-contained.
# Subtitles via Whisper are excluded to keep size reasonable (~150-400 MB).
# Users who want Whisper can install it separately: pip install openai-whisper
#
# FFmpeg and assets are embedded automatically — the user just
# unzips and double-clicks VelzBotchi.exe, nothing else needed.

import os
from PyInstaller.utils.hooks import collect_data_files

block_cipher = None

# ── Data files from packages ──────────────────────────────────────────────────
datas = []
datas += collect_data_files('customtkinter')   # themes, fonts, images

try:
    datas += collect_data_files('tkinterdnd2')  # drag-and-drop support
except Exception:
    pass

# NOTE: do NOT collect whisper data files here.
# Doing so creates an empty whisper/ folder in _internal which tricks Python
# into importing it as a blank namespace package instead of the real package.

# Bundle the assets folder (icons etc.)
if os.path.isdir('assets'):
    datas += [('assets', 'assets')]

# ── Binaries: embed FFmpeg so the user needs nothing extra ────────────────────
binaries = []
if os.path.isfile('ffmpeg/bin/ffmpeg.exe'):
    binaries += [
        ('ffmpeg/bin/ffmpeg.exe',  'ffmpeg/bin'),
        ('ffmpeg/bin/ffprobe.exe', 'ffmpeg/bin'),
    ]
else:
    print("[!] ffmpeg/bin/ffmpeg.exe not found — users will need ffmpeg on PATH")

# ── Analysis ──────────────────────────────────────────────────────────────────
a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=binaries,
    datas=datas,
    hiddenimports=[
        'customtkinter',
        'PIL._tkinter_finder',
        'PIL.Image',
        'PIL.ImageDraw',
        'PIL.ImageTk',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # Exclude heavy ML stack for the lite build — keeps size ~150-400 MB
    excludes=[
        'torch', 'torchvision', 'torchaudio',
        'whisper',
        'numpy',
        'scipy',
        'matplotlib',
        'pandas',
        'sklearn',
        'tensorflow',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ── Exe ───────────────────────────────────────────────────────────────────────
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='VelzBotchi',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,         # no black terminal window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if os.path.isfile('assets/icon.ico') else None,
)

# ── Collect into a folder (faster startup than onefile) ───────────────────────
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VelzBotchi',
)
