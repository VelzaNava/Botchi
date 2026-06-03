# velz botchi

a small desktop app for downloading, clipping, and subtitling video content. built for personal use but cleaned up enough to share.

---

## what it does

- **📥 download** — paste a YouTube, Twitch, or X/Twitter URL and pick your quality. opens a picker after probing the video so you choose exactly which resolution (or audio only) you want
- **✂️ clip** — trim any local video by start/end time. fast stream copy (instant) or quality re-encode (frame-accurate). can also extract audio as MP3
- **📝 subtitles** — two paths:
  - pull native captions straight from a URL via yt-dlp (no AI, instant)
  - transcribe a local file with Whisper (offline, works on anything). supports Japanese, English, Filipino (Tagalog), Korean, Chinese, Spanish, French, and auto-detect
- **🔧 repair** — fix a broken or corrupted video file. three modes: quick remux, rebuild the container index, or full re-encode

---

## releases / downloads

head to the [**Releases**](https://github.com/VelzaNava/Botchi/releases) page to grab the latest zip.

just download, unzip, and double-click `VelzBotchi.exe` — no installation needed.

> the lite release includes Download, Clip, and Repair. for the Subtitles tab (Whisper transcription) install openai-whisper separately:
> ```
> pip install openai-whisper
> ```

---

## how to run on another pc (easiest way)

**no installation needed** — just zip the whole `Velzbotchi` folder (including the `python/` and `ffmpeg/` subfolders) and send it.

on the other pc:

1. unzip the folder anywhere
2. double-click **`run.bat`**

that's it. python and ffmpeg are already bundled inside the folder.

> ⚠️ the `python/` and `ffmpeg/` folders can be large. make sure to include them or it won't work.

---

## how to run from source (developer way)

if you don't want to carry the bundled python around, install it yourself:

**requirements:** Python 3.10+ and ffmpeg on your PATH (or drop a `ffmpeg/bin/` folder next to the scripts)

```
pip install -r requirements.txt
python main.py
```

or on Windows just run `run.bat` (it will use `python\python.exe` if it exists, otherwise fall back to system python).

---

## optional dependencies

| package | what it unlocks |
|---|---|
| `openai-whisper` | local transcription in the Subtitles tab |
| `tkinterdnd2` | drag & drop files into the app |
| `Pillow` | platform badge icons (YouTube/Twitch/X) in the UI |

the app runs fine without any of them, those features just grey out.

---

## folder layout

```
velzbotchi/
  main.py        — ui + all tab logic
  core.py        — download / clip / repair pipelines
  utils.py       — ffmpeg helpers, icon drawing, path utils
  config.py      — colors, paths, app constants
  assets/        — icon files
  ffmpeg/        — bundled ffmpeg (bin/ffmpeg.exe + ffprobe.exe)
  python/        — bundled python with all dependencies pre-installed
  run.bat        — windows launcher
  requirements.txt
```

---

## notes

- whisper models download on first use into a `models/` folder next to the script. the smallest one (`base`) is ~145 MB, the best one (`large-v3`) is ~3 GB
- native caption fetching only works on platforms that have them. if nothing's found the app tells you and suggests using Whisper instead
- after a download, the file is automatically queued in both the Clip and Subtitles tabs so you don't have to pick it again
