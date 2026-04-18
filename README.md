# velz botchi

a small desktop app for downloading, clipping, and subtitling video content. built for personal use but cleaned up enough to share.

![screenshot placeholder](assets/logo.png)

---

## what it does

- **download** — paste a YouTube, Twitch, or X/Twitter URL and pick your quality. opens a picker after probing the video so you choose exactly which resolution (or audio only) you want
- **subtitles** — two paths:
  - pull native captions straight from a URL via yt-dlp (no AI, instant)
  - transcribe a local file with Whisper (offline, works on anything). splits into 1-hour chunks so 5-hour streams don't explode your ram
- **repair** — fix a broken or corrupted video file. three modes: quick remux, rebuild the container index, or full re-encode

---

## setup

you need Python 3.10+ and ffmpeg on your PATH, or drop a `ffmpeg/bin/` folder next to the script.

```
pip install -r requirements.txt
python main.py
```

or if you're on Windows just run `run.bat`.

---

## optional dependencies

| package | what it unlocks |
|---|---|
| `openai-whisper` | local transcription tab |
| `tkinterdnd2` | drag & drop files into the app |
| `Pillow` | platform badge icons in the UI |

the app runs fine without any of them, those features just grey out.

---

## folder layout

```
velzbotchi/
  main.py        — ui + all tab logic
  core.py        — download / subtitle / repair pipelines
  utils.py       — ffmpeg helpers, icon drawing, path utils
  config.py      — colors, paths, app constants
  assets/        — icon files
  run.bat        — windows shortcut
```

---

## notes

whisper models download on first use into a `models/` folder next to the script. the smallest one (`base`) is ~145 MB, the best one (`large-v3`) is ~3 GB.

native caption fetching only works on platforms that have them — YouTube auto-generated captions, manually uploaded subs, etc. if nothing's found the app tells you and suggests using Whisper instead.
