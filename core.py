import argparse
import os
import subprocess
from typing import Callable, Optional, Tuple

from config import APP_NAME


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=APP_NAME.lower(),
        description=f"{APP_NAME} - download, subtitle and repair tool",
    )
    parser.add_argument(
        "--output", "--downloads", dest="downloads",
        metavar="DIR", default=None,
        help="Override the downloads output directory",
    )
    parser.add_argument(
        "--subtitles", dest="subtitles",
        metavar="DIR", default=None,
        help="Override the subtitles output directory",
    )
    return parser.parse_args()


# Repair pipeline

def repair_video(
    input_path: str,
    output_path: str,
    mode: str,
    log: Callable[[str], None] = print,
    ffmpeg_exe: str = "ffmpeg",
) -> Tuple[bool, str]:
    if not os.path.exists(input_path):
        return False, f"File not found: {input_path}"

    base_flags = [ffmpeg_exe, "-err_detect", "ignore_err", "-i", input_path]

    if mode == "Quick":
        cmd = base_flags + ["-c", "copy", "-y", output_path]
        desc = "Remuxing streams (no re-encode)..."
    elif mode == "Rebuild":
        cmd = base_flags + ["-c", "copy", "-movflags", "faststart+use_metadata_tags", "-y", output_path]
        desc = "Rebuilding container index (faststart)..."
    elif mode == "Deep":
        cmd = base_flags + ["-c:v", "libx264", "-preset", "fast", "-crf", "23",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "faststart",
                            "-y", output_path]
        desc = "Re-encoding video + audio (this will take a while)..."
    else:
        return False, f"Unknown mode: {mode}"

    log(desc)
    log(f"$ {' '.join(cmd)}")

    try:
        NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, creationflags=NO_WINDOW,
        )
        interesting = ("error", "warning", "frame=", "time=", "size=", "corrupt", "invalid", "missing")
        for line in proc.stdout:
            line = line.strip()
            if line and any(kw in line.lower() for kw in interesting):
                log(line[-100:] if len(line) > 100 else line)
        proc.wait()
    except FileNotFoundError:
        return False, f"FFmpeg not found at: {ffmpeg_exe}"
    except Exception as exc:
        return False, str(exc)

    if proc.returncode == 0 and os.path.exists(output_path):
        kb = os.path.getsize(output_path) // 1024
        return True, f"Saved {kb:,} KB -> {output_path}"

    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        kb = os.path.getsize(output_path) // 1024
        return True, f"Partial recovery ({kb:,} KB) -> {output_path}"

    return False, f"FFmpeg exited with code {proc.returncode}"


# Download pipeline

def probe_opts(ffmpeg_bin: str) -> dict:
    """yt-dlp opts for a metadata-only probe (no download)."""
    return {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "ffmpeg_location": ffmpeg_bin,
    }


def parse_qualities(info: dict) -> dict:
    """Extract available quality tiers from a yt-dlp info dict."""
    formats = info.get("formats") or [info]
    found = set()
    for f in formats:
        h = f.get("height")
        if h:
            found.add(h)
    standard = [2160, 1440, 1080, 720, 480, 360, 240]
    heights = [h for h in standard if h in found]
    has_audio = any(
        f.get("acodec") and f.get("acodec") != "none" for f in formats
    )
    return {
        "title": info.get("title", "Unknown"),
        "duration": info.get("duration"),
        "heights": heights,
        "has_audio": has_audio,
    }


def quality_ydl_opts(downloads_dir: str, ffmpeg_bin: str,
                     quality: str, hook=None) -> dict:
    """Build yt-dlp opts for a specific quality tier.

    quality is one of: 'audio', 'best', or a height string like '1080'.
    """
    base = {
        "outtmpl": os.path.join(downloads_dir, "%(title)s.%(ext)s"),
        "ffmpeg_location": ffmpeg_bin,
        "quiet": True,
        "no_warnings": True,
    }
    if hook:
        base["progress_hooks"] = [hook]

    if quality == "audio":
        base["format"] = "bestaudio/best"
        base["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "320",
        }]
    elif quality == "best":
        base["format"] = (
            "bestvideo[ext=mp4][vcodec^=avc]+bestaudio[ext=m4a]/"
            "bestvideo[ext=mp4][vcodec!^=av01]+bestaudio[ext=m4a]/"
            "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        )
        base["merge_output_format"] = "mp4"
    else:
        h = int(quality)
        base["format"] = (
            f"bestvideo[height<={h}][ext=mp4][vcodec^=avc]+bestaudio[ext=m4a]/"
            f"bestvideo[height<={h}][ext=mp4][vcodec!^=av01]+bestaudio[ext=m4a]/"
            f"bestvideo[height<={h}][ext=mp4]+bestaudio[ext=m4a]/"
            f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/best"
        )
        base["merge_output_format"] = "mp4"
    return base


def resolve_dl_output(ydl, info: dict, downloads_dir: str, quality: str) -> str:
    """Find the actual output file after a quality-based download."""
    filename = ydl.prepare_filename(info)
    base = os.path.splitext(filename)[0]
    if quality == "audio":
        mp3 = base + ".mp3"
        if os.path.exists(mp3):
            return mp3
    else:
        for ext in (".mp4", ".mkv", ".webm"):
            if os.path.exists(base + ext):
                return base + ext
    title = info.get("title", "")[:25]
    if title:
        for f in os.listdir(downloads_dir):
            if title in f:
                return os.path.join(downloads_dir, f)
    return filename


# Subtitles pipeline (native captions via yt-dlp, no AI)

def subs_ydl_opts(out_dir: str, ffmpeg_bin: str,
                  langs: list, hook=None) -> dict:
    """yt-dlp opts to pull native / auto-generated captions and convert to SRT."""
    opts = {
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": langs,
        "subtitlesformat": "srt/best",
        "outtmpl": os.path.join(out_dir, "%(title)s.%(ext)s"),
        "ffmpeg_location": ffmpeg_bin,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [{"key": "FFmpegSubtitlesConvertor", "format": "srt"}],
    }
    if hook:
        opts["progress_hooks"] = [hook]
    return opts


def find_subs_output(ydl, info: dict, out_dir: str, langs: list) -> Optional[str]:
    """Find the .srt file produced by a subs-only extraction."""
    filename = ydl.prepare_filename(info)
    base = os.path.splitext(filename)[0]
    for lang in langs:
        candidate = f"{base}.{lang}.srt"
        if os.path.exists(candidate):
            return candidate
    if os.path.exists(base + ".srt"):
        return base + ".srt"
    # Wider search: any .srt that shares part of the title
    title = info.get("title", "")[:25]
    if title and os.path.isdir(out_dir):
        for f in os.listdir(out_dir):
            if f.endswith(".srt") and title in f:
                return os.path.join(out_dir, f)
    return None


# Whisper model mapping

def whisper_model_name(choice: str) -> str:
    if "Fastest" in choice:
        return "base"
    if "Balanced" in choice:
        return "small"
    return "large-v3"


# Clip pipeline

def clip_video(
    input_path: str,
    output_path: str,
    start_sec: float,
    end_sec: Optional[float],
    audio_only: bool,
    fast_mode: bool,
    log: Callable[[str], None] = print,
    ffmpeg_exe: str = "ffmpeg",
) -> Tuple[bool, str]:
    """Trim input_path to [start_sec, end_sec) and write to output_path.

    end_sec=None means clip to end of file.
    fast_mode uses stream copy (instant, keyframe-aligned cuts).
    audio_only extracts MP3 regardless of fast_mode.
    """
    if not os.path.exists(input_path):
        return False, f"File not found: {input_path}"

    duration = (end_sec - start_sec) if end_sec is not None else None

    cmd = [ffmpeg_exe, "-y"]

    if fast_mode and not audio_only:
        cmd += ["-ss", str(start_sec)]
        if duration is not None:
            cmd += ["-t", str(duration)]
        cmd += ["-i", input_path, "-c", "copy"]
    else:
        cmd += ["-i", input_path, "-ss", str(start_sec)]
        if duration is not None:
            cmd += ["-t", str(duration)]
        if audio_only:
            cmd += ["-vn", "-c:a", "libmp3lame", "-q:a", "2"]
        else:
            cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "faststart"]

    cmd.append(output_path)
    log(f"$ {' '.join(cmd)}")

    try:
        NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, creationflags=NO_WINDOW,
        )
        interesting = ("error", "warning", "frame=", "time=", "size=", "corrupt")
        for line in proc.stdout:
            line = line.strip()
            if line and any(kw in line.lower() for kw in interesting):
                log(line[-100:] if len(line) > 100 else line)
        proc.wait()
    except FileNotFoundError:
        return False, f"FFmpeg not found: {ffmpeg_exe}"
    except Exception as exc:
        return False, str(exc)

    if proc.returncode == 0 and os.path.exists(output_path):
        kb = os.path.getsize(output_path) // 1024
        return True, f"Saved {kb:,} KB → {output_path}"

    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        kb = os.path.getsize(output_path) // 1024
        return True, f"Partial output ({kb:,} KB) → {output_path}"

    return False, f"FFmpeg exited with code {proc.returncode}"
