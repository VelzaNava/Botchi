import os
import sys
from pathlib import Path


APP_NAME  = "Botchi"
APP_TITLE = "Velz Botchi"
APP_VERSION = "1.2.0"


def _resolve_dirs() -> tuple:
    """Return (base_dir, res_dir).

    base_dir — where user-facing folders live (Downloads, Subtitles…).
               Always next to the .exe so the user can find their files.

    res_dir  — where bundled app resources live (ffmpeg, assets).
               Same as base_dir in dev mode.
               In a PyInstaller ≥6 build this is the _internal/ subfolder.
               In an older PyInstaller build it's next to the exe too.
    """
    if getattr(sys, "frozen", False):
        exe_dir  = Path(sys.executable).parent
        internal = exe_dir / "_internal"
        res_dir  = internal if internal.is_dir() else exe_dir
        return exe_dir, res_dir
    cwd = Path(os.path.abspath("."))
    return cwd, cwd


BASE_DIR, RES_DIR = _resolve_dirs()

# User-facing output folders (always next to the exe / project root)
DOWNLOADS_DIR = BASE_DIR / "Downloads"
SUBTITLES_DIR = BASE_DIR / "Subtitles"
MODELS_DIR    = BASE_DIR / "models"       # whisper downloads here; user may want to keep

# Bundled app resources (inside _internal when frozen with PyInstaller ≥6)
ASSETS_DIR  = RES_DIR / "assets"
FFMPEG_BIN  = RES_DIR / "ffmpeg" / "bin"
FFMPEG_EXE  = FFMPEG_BIN / "ffmpeg.exe"
FFPROBE_EXE = FFMPEG_BIN / "ffprobe.exe"

WIN_SIZE  = "680x820"
WIN_MIN_W = 560
WIN_MIN_H = 700

BG           = "#FFF5F7"
CARD         = "#FDEEF2"
CARD2        = "#F8E4EA"
BORDER       = "#EFCDD6"
PINK         = "#F48FB1"
PINK_HOVER   = "#EC7AA3"
PINK_DIM     = "#F9D4DE"
TEXT         = "#3B2A33"
MUTED        = "#9A7986"
ENTRY_BG     = "#FFFBFC"
ENTRY_BORDER = "#E8C9D1"
GREEN        = "#8FB97C"
RED          = "#E57F7F"
YT_RED       = "#FF3B3B"
TW_PURPLE    = "#B39DDB"
X_COLOR      = "#2F2B35"
