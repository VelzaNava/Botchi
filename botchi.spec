# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for Velz Botchi
# Build: python -m PyInstaller botchi.spec --clean
#
# This produces a LITE build — Download, Clip, and Repair work fully.
# Subtitles via Whisper are excluded to keep the file size reasonable
# (~150-400 MB instead of 3-5 GB with torch).
# Users who want Whisper can install it separately with:
#   pip install openai-whisper

from PyInstaller.utils.hooks import collect_data_files

block_cipher = None

# ── Collect asset files from packages that need them ─────────────────────────
datas = []
datas += collect_data_files('customtkinter')   # themes, images, fonts

try:
    datas += collect_data_files('tkinterdnd2')  # DnD DLLs
except Exception:
    pass

try:
    datas += collect_data_files('whisper')      # whisper vocab files (full build only)
except Exception:
    pass

# ── Analysis ──────────────────────────────────────────────────────────────────
a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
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
    # Exclude the heavy ML stack — keeps the lite build small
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

# ── Executable ────────────────────────────────────────────────────────────────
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
    console=False,               # no terminal window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',      # set your icon here
)

# ── Collect into a folder (not onefile — faster startup) ─────────────────────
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
