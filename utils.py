import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Optional, Tuple

import customtkinter as ctk

from config import ASSETS_DIR, FFMPEG_EXE, FFPROBE_EXE, X_COLOR

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def detect_platform(url: str) -> Optional[str]:
    u = url.lower()
    if re.search(r"(youtube\.com|youtu\.be)", u):
        return "youtube"
    if re.search(r"twitch\.tv", u):
        return "twitch"
    if re.search(r"(twitter\.com|x\.com)", u):
        return "x"
    return None


def time_format(seconds: float) -> str:
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def save_srt(segments, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, 1):
            f.write(f"{i}\n")
            f.write(f"{time_format(seg['start'])} --> {time_format(seg['end'])}\n")
            f.write(seg["text"].strip() + "\n\n")


def get_ffmpeg() -> str:
    if FFMPEG_EXE.exists():
        return str(FFMPEG_EXE)
    return shutil.which("ffmpeg") or "ffmpeg"


def get_ffprobe() -> str:
    if FFPROBE_EXE.exists():
        return str(FFPROBE_EXE)
    return shutil.which("ffprobe") or "ffprobe"


def get_media_duration(path: str, ffprobe_exe: str) -> Optional[float]:
    try:
        out = subprocess.run(
            [ffprobe_exe, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", path],
            capture_output=True, text=True, creationflags=NO_WINDOW, timeout=30,
        )
        return float(out.stdout.strip())
    except (ValueError, subprocess.SubprocessError):
        return None


def extract_audio_chunk(input_path: str, output_path: str,
                        start_s: float, duration_s: float,
                        ffmpeg_exe: str) -> bool:
    cmd = [ffmpeg_exe, "-y", "-ss", str(start_s), "-t", str(duration_s),
           "-i", input_path, "-ac", "1", "-ar", "16000",
           "-c:a", "pcm_s16le", output_path]
    try:
        subprocess.run(cmd, capture_output=True, creationflags=NO_WINDOW, check=True)
        return True
    except subprocess.SubprocessError:
        return False


def validate_destination(path) -> Tuple[bool, str]:
    p = Path(path)
    if not p.exists():
        try:
            p.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            return False, str(e)
    if not os.access(p, os.W_OK):
        return False, f"Not writable: {p}"
    return True, str(p)


def _make_icon(name: str, bg_color, draw_fn: Callable, size: int = 22):
    if not HAS_PIL:
        return None
    custom = ASSETS_DIR / f"{name}.png"
    try:
        if custom.exists():
            img = Image.open(custom).convert("RGBA")
            img = img.resize((size, size), Image.LANCZOS)
        else:
            img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([0, 0, size - 1, size - 1], radius=6, fill=bg_color)
            draw_fn(d, size)
        return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
    except Exception:
        return None


def _yt_draw(d, s: int) -> None:
    cx, cy, o = s // 2, s // 2, s // 5
    d.polygon([(cx - o + 2, cy - o), (cx - o + 2, cy + o), (cx + o + 1, cy)], fill=(255, 255, 255))


def _tw_draw(d, s: int) -> None:
    m = s / 8
    d.rectangle([int(m * 1.5), int(m * 1.0), int(m * 6.5), int(m * 5.2)], fill=(255, 255, 255))
    d.polygon(
        [(int(m * 1.5), int(m * 5.2)), (int(m * 1.5), int(m * 7.0)), (int(m * 3.2), int(m * 5.2))],
        fill=(255, 255, 255),
    )
    ew = max(int(m * 0.55), 2)
    for x in (int(m * 3.2), int(m * 4.8)):
        d.rectangle([x, int(m * 2.4), x + ew, int(m * 4.2)], fill=(145, 70, 255))


def _x_draw(d, s: int) -> None:
    pad = max(int(s * 0.14), 2)
    w = max(int(s * 0.13), 2)
    d.line([(pad, pad), (s - pad, s - pad)], fill=X_COLOR, width=w)
    d.line([(s - pad, pad), (pad, s - pad)], fill=X_COLOR, width=w)


def _make_blank_icon():
    if not HAS_PIL:
        return None
    try:
        img = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
        return ctk.CTkImage(light_image=img, dark_image=img, size=(1, 1))
    except Exception:
        return None


def open_folder(path: str) -> None:
    """Open path (file or folder) in the system file explorer."""
    p = Path(path)
    folder = p.parent if p.is_file() else p
    try:
        if sys.platform == "win32":
            os.startfile(str(folder))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(folder)])
        else:
            subprocess.Popen(["xdg-open", str(folder)])
    except Exception:
        pass


def get_clipboard_url(tk_root) -> str:
    """Return clipboard text if it looks like a URL, else empty string."""
    try:
        text = tk_root.clipboard_get().strip()
        if text.startswith(("http://", "https://")):
            return text
    except Exception:
        pass
    return ""


def parse_time_str(s: str) -> Optional[float]:
    """Parse '1:23:45', '1:23', '90', '90.5' into float seconds.

    Returns None if the string cannot be parsed.
    """
    s = s.strip()
    if not s:
        return None
    try:
        parts = s.split(":")
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        if len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
        return float(s)
    except (ValueError, IndexError):
        return None
