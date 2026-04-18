import os
import sys
from pathlib import Path


APP_NAME = "Botchi"
APP_TITLE = "Velz Botchi"
APP_VERSION = "1.0.0"


def _resolve_base() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(os.path.abspath("."))


BASE_DIR = _resolve_base()

DOWNLOADS_DIR = BASE_DIR / "Downloads"
SUBTITLES_DIR = BASE_DIR / "Subtitles"
ASSETS_DIR = BASE_DIR / "assets"
MODELS_DIR = BASE_DIR / "models"
FFMPEG_BIN = BASE_DIR / "ffmpeg" / "bin"
FFMPEG_EXE = FFMPEG_BIN / "ffmpeg.exe"
FFPROBE_EXE = FFMPEG_BIN / "ffprobe.exe"

WIN_SIZE = "680x820"
WIN_MIN_W = 560
WIN_MIN_H = 700

BG = "#FFF5F7"
CARD = "#FDEEF2"
CARD2 = "#F8E4EA"
BORDER = "#EFCDD6"
PINK = "#F48FB1"
PINK_HOVER = "#EC7AA3"
PINK_DIM = "#F9D4DE"
TEXT = "#3B2A33"
MUTED = "#9A7986"
ENTRY_BG = "#FFFBFC"
ENTRY_BORDER = "#E8C9D1"
GREEN = "#8FB97C"
RED = "#E57F7F"
YT_RED = "#FF3B3B"
TW_PURPLE = "#B39DDB"
X_COLOR = "#2F2B35"
