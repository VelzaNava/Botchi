#Hi velz here I left the comments out here cuz its very funnie


#oh my god/// why are you looking at my code omg BBBBAKA you're looking through
# a girl's personal things KYAAAA omgg/////

#okay i'm kidding but im so anxious about others looking at my code so
#if you've found your way here i guess i'll show you around
#because im an anxious wreck and also i love my script baby

import math
import os
import re
import shutil
import sys
import tempfile
import threading
from tkinter import filedialog, messagebox

import customtkinter as ctk

from config import (
    APP_TITLE, APP_VERSION, WIN_SIZE, WIN_MIN_W, WIN_MIN_H,
    ASSETS_DIR, MODELS_DIR, FFMPEG_BIN,
    DOWNLOADS_DIR, SUBTITLES_DIR,
    BG, CARD, CARD2, BORDER,
    PINK, PINK_HOVER, PINK_DIM,
    TEXT, MUTED, ENTRY_BG, ENTRY_BORDER,
    GREEN, RED, YT_RED, TW_PURPLE, X_COLOR,
)
from utils import (
    detect_platform, save_srt, get_ffmpeg, get_ffprobe,
    get_media_duration, extract_audio_chunk, validate_destination,
    _make_icon, _yt_draw, _tw_draw, _x_draw, _make_blank_icon,
    open_folder, get_clipboard_url, parse_time_str,
)
from core import (
    repair_video, probe_opts, parse_qualities, quality_ydl_opts,
    resolve_dl_output, subs_ydl_opts, find_subs_output,
    whisper_model_name, parse_args, clip_video,
)

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES, DND_TEXT
    HAS_DND = True
except ImportError:
    HAS_DND = False

try:
    import yt_dlp
    HAS_YTDLP = True
except ImportError:
    HAS_YTDLP = False

try:
    import whisper
    HAS_WHISPER = callable(getattr(whisper, "load_model", None))
except ImportError:
    HAS_WHISPER = False

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

if getattr(sys, "frozen", False):
    sys.path.append(os.path.join(sys._MEIPASS, "Lib", "site-packages"))
    os.environ["PATH"] += os.pathsep + sys._MEIPASS

os.environ["PATH"] += os.pathsep + str(FFMPEG_BIN)

for _d in (DOWNLOADS_DIR, SUBTITLES_DIR, ASSETS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

_FONT_LABEL = ("Segoe UI", 10, "bold")
_FONT_BODY  = ("Segoe UI", 12)
_FONT_SMALL = ("Segoe UI", 10)
_FONT_TITLE = ("Segoe UI", 27, "bold")
_FONT_BTN   = ("Segoe UI", 14, "bold")
_FONT_MONO  = ("Consolas", 10)

REPAIRED_DIR = str(DOWNLOADS_DIR.parent / "Repaired")

CHUNK_SECONDS = 3600

_TAB_DOWNLOAD  = "📥  Download"
_TAB_CLIP      = "✂️  Clip"
_TAB_SUBTITLES = "📝  Subtitles"
_TAB_REPAIR    = "🔧  Repair"

_LANG_OPTIONS = [
    "Japanese",
    "English",
    "Filipino (Tagalog)",
    "Korean",
    "Chinese (Simplified)",
    "Spanish",
    "French",
    "Auto-detect",
]


class QualityDialog(ctk.CTkToplevel):
    """Modal picker that lists every quality tier yt-dlp reported for a URL."""

    def __init__(self, parent, info_summary: dict, on_choose):
        super().__init__(parent)
        self.title("Choose quality")
        self.configure(fg_color=BG)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._choice   = None
        self._on_choose = on_choose

        title = info_summary.get("title", "Unknown")
        if len(title) > 58:
            title = title[:55] + "..."
        duration = info_summary.get("duration")
        heights  = info_summary.get("heights", [])
        has_audio = info_summary.get("has_audio", False)

        wrap = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14,
                            border_width=1, border_color=BORDER)
        wrap.pack(padx=18, pady=18, fill="both", expand=True)

        ctk.CTkLabel(wrap, text=title, font=("Segoe UI", 13, "bold"),
                     text_color=TEXT, wraplength=360, justify="left").pack(
            anchor="w", padx=16, pady=(14, 0))

        if duration:
            mins, secs = divmod(int(duration), 60)
            hrs, mins  = divmod(mins, 60)
            dur_txt = f"{hrs:d}:{mins:02d}:{secs:02d}" if hrs else f"{mins:d}:{secs:02d}"
            ctk.CTkLabel(wrap, text=f"duration  {dur_txt}",
                         font=_FONT_SMALL, text_color=MUTED).pack(
                anchor="w", padx=16, pady=(2, 8))

        ctk.CTkLabel(wrap, text="VIDEO", font=_FONT_LABEL,
                     text_color=MUTED).pack(anchor="w", padx=16, pady=(6, 4))

        grid = ctk.CTkFrame(wrap, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=(0, 6))

        def _pick(q):
            self._choice = q
            self.destroy()

        if heights:
            for idx, h in enumerate(heights):
                btn = ctk.CTkButton(
                    grid, text=f"{h}p", width=96, height=34, corner_radius=8,
                    fg_color=PINK, hover_color=PINK_HOVER,
                    text_color="#FFFFFF", font=("Segoe UI", 12, "bold"),
                    command=lambda h=h: _pick(str(h)),
                )
                btn.grid(row=idx // 3, column=idx % 3, padx=4, pady=4, sticky="w")
        else:
            ctk.CTkLabel(grid, text="no video tiers detected",
                         font=_FONT_SMALL, text_color=MUTED).pack(anchor="w")

        best_row = ctk.CTkFrame(wrap, fg_color="transparent")
        best_row.pack(fill="x", padx=16, pady=(4, 0))
        ctk.CTkButton(
            best_row, text="Best available", height=34, corner_radius=8,
            fg_color=GREEN, hover_color=PINK_HOVER,
            text_color="#FFFFFF", font=("Segoe UI", 12, "bold"),
            command=lambda: _pick("best"),
        ).pack(fill="x")

        ctk.CTkLabel(wrap, text="AUDIO", font=_FONT_LABEL,
                     text_color=MUTED).pack(anchor="w", padx=16, pady=(14, 4))
        audio_btn = ctk.CTkButton(
            wrap, text="Audio only (MP3 320)", height=34, corner_radius=8,
            fg_color=PINK, hover_color=PINK_HOVER,
            text_color="#FFFFFF", font=("Segoe UI", 12, "bold"),
            command=lambda: _pick("audio"),
        )
        audio_btn.pack(fill="x", padx=16, pady=(0, 10))
        if not has_audio:
            audio_btn.configure(state="disabled", fg_color=PINK_DIM)

        ctk.CTkButton(
            wrap, text="Cancel", height=30, corner_radius=8,
            fg_color="transparent", border_width=1, border_color=BORDER,
            hover_color=CARD2, text_color=TEXT, font=_FONT_BODY,
            command=self.destroy,
        ).pack(fill="x", padx=16, pady=(0, 14))

        self.update_idletasks()
        px = parent.winfo_rootx() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        py = parent.winfo_rooty() + (parent.winfo_height() // 3) - (self.winfo_height() // 3)
        self.geometry(f"+{max(px, 0)}+{max(py, 0)}")

        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.wait_window(self)
        if self._choice:
            self._on_choose(self._choice)


class VelzBotchi:
    def __init__(self, downloads_dir=None, subtitles_dir=None):
        self._downloads_dir = str(downloads_dir or DOWNLOADS_DIR)
        self._subtitles_dir = str(subtitles_dir or SUBTITLES_DIR)
        self._repaired_dir  = REPAIRED_DIR

        self._cancel_event  = threading.Event()
        self._sub_input     = None
        self._repair_input  = None
        self._clip_input    = None

        ctk.set_appearance_mode("light")

        self.root = ctk.CTk()
        if HAS_DND:
            TkinterDnD._require(self.root)
        self.root.title(APP_TITLE)
        self.root.geometry(WIN_SIZE)
        self.root.resizable(True, True)
        self.root.minsize(WIN_MIN_W, WIN_MIN_H)
        self.root.configure(fg_color=BG)

        ico_path = ASSETS_DIR / "icon.ico"
        if sys.platform == "win32" and ico_path.exists():
            try:
                self.root.iconbitmap(str(ico_path))
            except Exception:
                pass

        if HAS_PIL:
            png_path = ASSETS_DIR / "icon.png"
            if png_path.exists():
                try:
                    self._ico = ImageTk.PhotoImage(Image.open(png_path))
                    self.root.iconphoto(True, self._ico)
                except Exception:
                    pass

        self._yt_icon    = _make_icon("youtube", YT_RED, _yt_draw)
        self._tw_icon    = _make_icon("twitch", TW_PURPLE, _tw_draw)
        self._x_icon     = _make_icon("x", "#16181C", _x_draw)
        self._empty_icon = _make_blank_icon()

        self._build_ui()

        # Auto-paste URL from clipboard if one is ready
        self.root.after(600, self._auto_paste_clipboard)

    # ── Layout helpers ────────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._divider(self.root, color=BORDER)

        self.tabs = ctk.CTkTabview(
            self.root,
            fg_color=CARD,
            segmented_button_fg_color=CARD2,
            segmented_button_selected_color=PINK,
            segmented_button_selected_hover_color=PINK_HOVER,
            segmented_button_unselected_color=CARD2,
            segmented_button_unselected_hover_color=BORDER,
            text_color=TEXT,
            text_color_disabled=MUTED,
            border_width=1,
            border_color=BORDER,
            corner_radius=18,
        )
        self.tabs.pack(fill="both", expand=True, padx=20, pady=(10, 22))

        for name in (_TAB_DOWNLOAD, _TAB_CLIP, _TAB_SUBTITLES, _TAB_REPAIR):
            self.tabs.add(name)

        self._build_download_tab(self.tabs.tab(_TAB_DOWNLOAD))
        self._build_clip_tab(self.tabs.tab(_TAB_CLIP))
        self._build_subtitles_tab(self.tabs.tab(_TAB_SUBTITLES))
        self._build_repair_tab(self.tabs.tab(_TAB_REPAIR))

    def _build_header(self):
        hdr = ctk.CTkFrame(self.root, fg_color="transparent")
        hdr.pack(pady=(22, 10), padx=28, fill="x")

        left = ctk.CTkFrame(hdr, fg_color="transparent")
        left.pack(side="left", anchor="w")

        nm = ctk.CTkFrame(left, fg_color="transparent")
        nm.pack(anchor="w")
        ctk.CTkLabel(nm, text="Velz ", font=_FONT_TITLE, text_color=PINK).pack(side="left")
        ctk.CTkLabel(nm, text="Botchi", font=_FONT_TITLE, text_color=TEXT).pack(side="left")

        sub = ctk.CTkFrame(left, fg_color="transparent")
        sub.pack(anchor="w", pady=(3, 0))
        ctk.CTkLabel(sub, text="your cozy little clipping companion",
                     font=_FONT_SMALL, text_color=MUTED).pack(side="left")
        ctk.CTkLabel(sub, text=f"  v{APP_VERSION}",
                     font=_FONT_SMALL, text_color=BORDER).pack(side="left")

    def _divider(self, parent, color=BORDER, padx=20, pady=(0, 0)):
        line = ctk.CTkFrame(parent, height=1, fg_color=color, corner_radius=0)
        line.pack(fill="x", padx=padx, pady=pady)

    def _card(self, parent, title=None):
        frame = ctk.CTkFrame(parent, fg_color=CARD2, corner_radius=14,
                             border_width=1, border_color=BORDER)
        frame.pack(fill="x", padx=16, pady=(10, 0))
        if title:
            hdr = ctk.CTkFrame(frame, fg_color="transparent")
            hdr.pack(fill="x", padx=14, pady=(10, 0))
            ctk.CTkLabel(hdr, text=title, font=_FONT_LABEL,
                         text_color=MUTED).pack(side="left")
        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=14, pady=(5, 12))
        return inner

    def _outline_btn(self, parent, text, command, width=88):
        return ctk.CTkButton(
            parent, text=text, width=width, height=34, corner_radius=8,
            fg_color="transparent", border_width=1,
            border_color=BORDER, hover_color=CARD2,
            text_color=TEXT, font=_FONT_BODY,
            command=command,
        )

    def _action_btn(self, parent, text, command):
        return ctk.CTkButton(
            parent, text=text, height=46, corner_radius=14,
            fg_color=PINK, hover_color=PINK_HOVER,
            text_color="#FFFFFF", font=_FONT_BTN,
            command=command,
        )

    def _folder_row(self, parent, label: str, var: ctk.StringVar, default: str):
        """Labelled folder picker: [label] [editable path] [📂] [Open]"""
        var.set(default)
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(8, 0))

        ctk.CTkLabel(row, text=label, font=_FONT_LABEL,
                     text_color=MUTED, width=78, anchor="w").pack(side="left")

        entry = ctk.CTkEntry(
            row, textvariable=var, height=32, corner_radius=6,
            fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
            text_color=TEXT, placeholder_text_color=MUTED,
            font=_FONT_MONO,
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        def _browse():
            cur  = var.get()
            init = cur if os.path.isdir(cur) else str(DOWNLOADS_DIR.parent)
            picked = filedialog.askdirectory(initialdir=init)
            if picked:
                var.set(picked)

        ctk.CTkButton(
            row, text="\U0001f4c2", width=34, height=32, corner_radius=6,
            fg_color=ENTRY_BG, hover_color=BORDER,
            border_width=1, border_color=ENTRY_BORDER,
            text_color=TEXT, font=("Segoe UI", 13),
            command=_browse,
        ).pack(side="left")

        ctk.CTkButton(
            row, text="Open", width=46, height=32, corner_radius=6,
            fg_color=ENTRY_BG, hover_color=BORDER,
            border_width=1, border_color=ENTRY_BORDER,
            text_color=MUTED, font=_FONT_SMALL,
            command=lambda: open_folder(var.get()),
        ).pack(side="left", padx=(4, 0))

    def _drop_zone(self, parent, on_drop, hint="or drag & drop a file here"):
        if not HAS_DND:
            return
        zone = ctk.CTkFrame(parent, fg_color=ENTRY_BG, corner_radius=8,
                            border_width=1, border_color=ENTRY_BORDER, height=36)
        zone.pack(fill="x", pady=(8, 0))
        zone.pack_propagate(False)
        lbl = ctk.CTkLabel(zone, text=hint, font=_FONT_SMALL,
                           text_color=MUTED, cursor="hand2")
        lbl.place(relx=0.5, rely=0.5, anchor="center")

        def _enter(e):
            zone.configure(border_color=PINK)
            lbl.configure(text_color=PINK)
        def _leave(e):
            zone.configure(border_color=ENTRY_BORDER)
            lbl.configure(text_color=MUTED, text=hint)
        def _drop(e):
            zone.configure(border_color=ENTRY_BORDER)
            lbl.configure(text_color=MUTED, text=hint)
            raw  = e.data.strip()
            path = re.sub(r'^\{(.+)\}$', r'\1', raw).strip()
            on_drop(path)

        for w in (zone, lbl):
            w.drop_target_register(DND_FILES)
            w.dnd_bind("<<DragEnter>>", _enter)
            w.dnd_bind("<<DragLeave>>", _leave)
            w.dnd_bind("<<Drop>>",      _drop)

    def _status_bar(self, parent, placeholder):
        lbl = ctk.CTkLabel(parent, text=f"◦  {placeholder}",
                           font=_FONT_SMALL, text_color=MUTED)
        lbl.pack(pady=(10, 4))
        bar = ctk.CTkProgressBar(parent, height=3, corner_radius=2,
                                 fg_color=ENTRY_BG, progress_color=PINK)
        bar.pack(fill="x", padx=16)
        bar.set(0)
        return lbl, bar

    # ── Tab: Download ─────────────────────────────────────────────────────────

    def _build_download_tab(self, tab):
        tagline = ctk.CTkFrame(tab, fg_color="transparent")
        tagline.pack(fill="x", padx=16, pady=(14, 0))
        ctk.CTkLabel(tagline, text="every clipper's best friend",
                     font=("Segoe UI", 13, "bold"), text_color=PINK).pack(side="left")
        ctk.CTkLabel(tagline, text="  — grab any VOD, any platform, any format",
                     font=_FONT_SMALL, text_color=MUTED).pack(side="left")

        # Step 1 – URL
        url_card = ctk.CTkFrame(tab, fg_color=CARD2, corner_radius=10,
                                border_width=1, border_color=BORDER)
        url_card.pack(fill="x", padx=16, pady=(12, 0))

        top_row = ctk.CTkFrame(url_card, fg_color="transparent")
        top_row.pack(fill="x", padx=14, pady=(10, 4))

        ctk.CTkLabel(top_row, text="① PASTE A URL", font=_FONT_LABEL,
                     text_color=MUTED).pack(side="left")

        self._dl_badge = ctk.CTkLabel(top_row, text="", image=self._empty_icon,
                                      compound="left", font=_FONT_LABEL,
                                      text_color=MUTED)
        self._dl_badge.pack(side="right")

        self.dl_url_var = ctk.StringVar()
        self.dl_url_var.trace_add("write", self._on_url_change)

        url_row = ctk.CTkFrame(url_card, fg_color="transparent")
        url_row.pack(fill="x", padx=14, pady=(0, 12))

        url_entry = ctk.CTkEntry(
            url_row, textvariable=self.dl_url_var, height=40,
            placeholder_text="paste a YouTube / Twitch / X URL…",
            fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
            text_color=TEXT, placeholder_text_color=MUTED,
            corner_radius=8, font=_FONT_BODY,
        )
        url_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            url_row, text="Paste", width=58, height=40, corner_radius=8,
            fg_color=ENTRY_BG, hover_color=BORDER,
            border_width=1, border_color=ENTRY_BORDER,
            text_color=MUTED, font=_FONT_SMALL,
            command=self._paste_url,
        ).pack(side="left")

        if HAS_DND:
            def _url_drop(e):
                raw = e.data.strip()
                url = re.sub(r'^\{(.+)\}$', r'\1', raw).strip()
                self.dl_url_var.set(url)
                self._on_url_change()
            url_entry._entry.drop_target_register(DND_TEXT, DND_FILES)
            url_entry._entry.dnd_bind("<<Drop>>", _url_drop)

        hint = ctk.CTkFrame(tab, fg_color="transparent")
        hint.pack(fill="x", padx=16, pady=(6, 0))
        ctk.CTkLabel(hint, text="② A quality picker opens automatically after we probe the URL.",
                     font=_FONT_SMALL, text_color=MUTED).pack(side="left")

        self.dl_folder_var = ctk.StringVar()
        self._folder_row(tab, "③ Save to", self.dl_folder_var, self._downloads_dir)

        # Action row: Download + Cancel
        action_row = ctk.CTkFrame(tab, fg_color="transparent")
        action_row.pack(fill="x", padx=16, pady=(14, 0))

        self.dl_btn = self._action_btn(action_row, "Download", self.do_download)
        self.dl_btn.pack(side="left", fill="x", expand=True)

        self.dl_cancel_btn = ctk.CTkButton(
            action_row, text="Cancel", width=86, height=46, corner_radius=14,
            fg_color="transparent", border_width=1, border_color=BORDER,
            hover_color=CARD2, text_color=MUTED, font=_FONT_BODY,
            command=self._cancel_download, state="disabled",
        )
        self.dl_cancel_btn.pack(side="right", padx=(8, 0))

        self.dl_status_lbl, self.dl_bar = self._status_bar(tab, "Paste a URL to get started")

        self.dl_queued_lbl = ctk.CTkLabel(tab, text="", font=_FONT_SMALL, text_color=MUTED)
        self.dl_queued_lbl.pack()

    def _paste_url(self):
        try:
            text = self.root.clipboard_get().strip()
            if text:
                self.dl_url_var.set(text)
        except Exception:
            pass

    def _auto_paste_clipboard(self):
        url = get_clipboard_url(self.root)
        if url and not self.dl_url_var.get().strip():
            self.dl_url_var.set(url)

    def _on_url_change(self, *_):
        url      = self.dl_url_var.get().strip()
        platform = detect_platform(url)
        if platform == "youtube":
            icon, label, color = self._yt_icon, "  YouTube", YT_RED
        elif platform == "twitch":
            icon, label, color = self._tw_icon, "  Twitch", TW_PURPLE
        elif platform == "x":
            icon, label, color = self._x_icon, "  X / Twitter", X_COLOR
        else:
            self._dl_badge.configure(image=self._empty_icon, text="", text_color=MUTED)
            return
        self._dl_badge.configure(image=icon or self._empty_icon, text=label, text_color=color)

    def _cancel_download(self):
        self._cancel_event.set()
        self._set_status(self.dl_status_lbl, "Cancelling…")

    # ── Tab: Clip ─────────────────────────────────────────────────────────────

    def _build_clip_tab(self, tab):
        tagline = ctk.CTkFrame(tab, fg_color="transparent")
        tagline.pack(fill="x", padx=16, pady=(14, 0))
        ctk.CTkLabel(tagline, text="trim any video or extract audio",
                     font=("Segoe UI", 13, "bold"), text_color=PINK).pack(side="left")
        ctk.CTkLabel(tagline, text="  — fast stream copy or frame-accurate re-encode",
                     font=_FONT_SMALL, text_color=MUTED).pack(side="left")

        # Step 1 – Source
        src = self._card(tab, "① SOURCE FILE")
        file_row = ctk.CTkFrame(src, fg_color="transparent")
        file_row.pack(fill="x")

        self._outline_btn(file_row, "Browse", self._browse_clip_file).pack(side="left")

        self._use_dl_btn = self._outline_btn(
            file_row, "Use Downloaded", self._use_downloaded_for_clip, width=140)
        self._use_dl_btn.pack(side="left", padx=(6, 0))

        self.clip_file_lbl = ctk.CTkLabel(file_row, text="no file selected",
                                           font=_FONT_BODY, text_color=MUTED)
        self.clip_file_lbl.pack(side="left", padx=10)

        def _clip_drop(path):
            self._clip_input = path
            self._update_clip_label(os.path.basename(path))
        self._drop_zone(src, _clip_drop)

        # Step 2 – Time range
        time_card = self._card(tab, "② TIME RANGE")

        time_row = ctk.CTkFrame(time_card, fg_color="transparent")
        time_row.pack(fill="x")

        ctk.CTkLabel(time_row, text="Start", font=_FONT_BODY,
                     text_color=TEXT, width=42, anchor="w").pack(side="left")
        self.clip_start_var = ctk.StringVar(value="0:00:00")
        ctk.CTkEntry(
            time_row, textvariable=self.clip_start_var, width=106, height=34,
            fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
            text_color=TEXT, font=_FONT_MONO, corner_radius=8,
        ).pack(side="left", padx=(4, 18))

        ctk.CTkLabel(time_row, text="End", font=_FONT_BODY,
                     text_color=TEXT, width=36, anchor="w").pack(side="left")
        self.clip_end_var = ctk.StringVar(value="")
        ctk.CTkEntry(
            time_row, textvariable=self.clip_end_var, width=106, height=34,
            placeholder_text="end of file",
            fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
            text_color=TEXT, placeholder_text_color=MUTED,
            font=_FONT_MONO, corner_radius=8,
        ).pack(side="left", padx=(4, 14))

        self.clip_dur_lbl = ctk.CTkLabel(time_row, text="", font=_FONT_SMALL,
                                          text_color=MUTED)
        self.clip_dur_lbl.pack(side="left")

        for var in (self.clip_start_var, self.clip_end_var):
            var.trace_add("write", self._update_clip_duration)

        ctk.CTkLabel(time_card,
                     text="Accepted formats:  1:23:45  •  1:23  •  90  •  90.5 (seconds)",
                     font=_FONT_SMALL, text_color=MUTED).pack(anchor="w", pady=(6, 0))

        # Step 3 – Output format
        fmt_card = self._card(tab, "③ OUTPUT FORMAT")

        self.clip_format = ctk.StringVar(value="Video (MP4)")
        ctk.CTkSegmentedButton(
            fmt_card,
            values=["Video (MP4)", "Audio only (MP3)"],
            variable=self.clip_format,
            fg_color=ENTRY_BG, selected_color=PINK,
            selected_hover_color=PINK_HOVER, unselected_color=ENTRY_BG,
            unselected_hover_color=BORDER, text_color=TEXT,
            font=("Segoe UI", 12, "bold"), corner_radius=8, height=34,
        ).pack(fill="x", pady=(0, 8))

        self.clip_mode = ctk.StringVar(value="Fast (stream copy)")
        ctk.CTkSegmentedButton(
            fmt_card,
            values=["Fast (stream copy)", "Quality (re-encode)"],
            variable=self.clip_mode,
            command=self._on_clip_mode_change,
            fg_color=ENTRY_BG, selected_color=PINK,
            selected_hover_color=PINK_HOVER, unselected_color=ENTRY_BG,
            unselected_hover_color=BORDER, text_color=TEXT,
            font=("Segoe UI", 12, "bold"), corner_radius=8, height=34,
        ).pack(fill="x", pady=(0, 6))

        self._clip_mode_hint = ctk.CTkLabel(
            fmt_card,
            text="Stream copy: instant, keyframe-aligned cuts (may be off by ±1 s)",
            font=_FONT_SMALL, text_color=MUTED, anchor="w",
        )
        self._clip_mode_hint.pack(fill="x")

        # Folder + action
        self.clip_folder_var = ctk.StringVar()
        self._folder_row(tab, "④ Save to", self.clip_folder_var, self._downloads_dir)

        self.clip_btn = self._action_btn(tab, "✂️  Clip It!", self.do_clip)
        self.clip_btn.pack(fill="x", padx=16, pady=(14, 0))

        self.clip_status_lbl, self.clip_bar = self._status_bar(
            tab, "Select a file and set your time range")

    def _browse_clip_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Media files",
                        "*.mp4 *.mkv *.mov *.avi *.webm *.wav *.mp3 *.m4a *.opus *.flac")])
        if path:
            self._clip_input = path
            self._update_clip_label(os.path.basename(path))

    def _use_downloaded_for_clip(self):
        if self._sub_input and os.path.exists(self._sub_input):
            self._clip_input = self._sub_input
            self._update_clip_label(os.path.basename(self._sub_input))
        else:
            self._set_status(self.clip_status_lbl, "Download something first")

    def _update_clip_label(self, name):
        short = name if len(name) < 46 else name[:42] + "…"
        self.clip_file_lbl.configure(text=short, text_color=TEXT)

    def _update_clip_duration(self, *_):
        start_s = parse_time_str(self.clip_start_var.get())
        end_str  = self.clip_end_var.get().strip()

        if start_s is None:
            self.clip_dur_lbl.configure(text="invalid start", text_color=RED)
            return
        if not end_str:
            self.clip_dur_lbl.configure(text="", text_color=MUTED)
            return
        end_s = parse_time_str(end_str)
        if end_s is None:
            self.clip_dur_lbl.configure(text="invalid end", text_color=RED)
            return
        dur = end_s - start_s
        if dur <= 0:
            self.clip_dur_lbl.configure(text="⚠️ end ≤ start", text_color=RED)
            return
        m, s = divmod(int(dur), 60)
        h, m = divmod(m, 60)
        dur_str = f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
        self.clip_dur_lbl.configure(text=f"clip = {dur_str}", text_color=MUTED)

    def _on_clip_mode_change(self, v):
        hints = {
            "Fast (stream copy)":  "Stream copy: instant, keyframe-aligned cuts (may be off by ±1 s)",
            "Quality (re-encode)": "Re-encode: frame-accurate cuts, slower, slightly larger file",
        }
        self._clip_mode_hint.configure(text=hints.get(v, ""))

    # ── Tab: Subtitles ────────────────────────────────────────────────────────

    def _build_subtitles_tab(self, tab):
        tagline = ctk.CTkFrame(tab, fg_color="transparent")
        tagline.pack(fill="x", padx=16, pady=(14, 0))
        ctk.CTkLabel(tagline, text="turn any clip into subtitles",
                     font=("Segoe UI", 13, "bold"), text_color=PINK).pack(side="left")
        ctk.CTkLabel(tagline, text="  — works offline on any video or audio file",
                     font=_FONT_SMALL, text_color=MUTED).pack(side="left")

        # Step 1 – Source file
        src = self._card(tab, "① SOURCE FILE")
        file_row = ctk.CTkFrame(src, fg_color="transparent")
        file_row.pack(fill="x")
        self._outline_btn(file_row, "Browse", self._browse_sub_file).pack(side="left")
        self.sub_file_lbl = ctk.CTkLabel(file_row, text="no file selected",
                                         font=_FONT_BODY, text_color=MUTED)
        self.sub_file_lbl.pack(side="left", padx=10)

        def _sub_drop(path):
            self._sub_input = path
            self._update_sub_label(os.path.basename(path))
        self._drop_zone(src, _sub_drop)

        # OR native captions
        url_card = self._card(tab, "OR  GRAB NATIVE CAPTIONS FROM A URL")
        self.sub_url_var = ctk.StringVar()
        ctk.CTkEntry(
            url_card, textvariable=self.sub_url_var, height=34,
            placeholder_text="paste a YouTube / Twitch / X URL…",
            fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
            text_color=TEXT, placeholder_text_color=MUTED,
            corner_radius=8, font=_FONT_BODY,
        ).pack(fill="x", pady=(0, 6))
        ctk.CTkButton(
            url_card, text="Fetch native captions", height=34, corner_radius=8,
            fg_color=GREEN, hover_color=PINK_HOVER,
            text_color="#FFFFFF", font=("Segoe UI", 12, "bold"),
            command=self.do_native_subs,
        ).pack(fill="x")

        # Step 2 – Settings
        stg = self._card(tab, "② SETTINGS")

        lang_row = ctk.CTkFrame(stg, fg_color="transparent")
        lang_row.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(lang_row, text="Language", width=88,
                     font=_FONT_BODY, text_color=TEXT, anchor="w").pack(side="left")
        self.sub_lang = ctk.StringVar(value="Japanese")
        ctk.CTkOptionMenu(
            lang_row, variable=self.sub_lang,
            values=_LANG_OPTIONS,
            width=220, height=32, corner_radius=8,
            fg_color=ENTRY_BG, button_color=ENTRY_BORDER,
            button_hover_color=BORDER, text_color=TEXT,
            dropdown_fg_color=CARD2, dropdown_hover_color=BORDER,
            dropdown_text_color=TEXT, font=_FONT_BODY,
        ).pack(side="left", padx=(8, 0))

        model_row = ctk.CTkFrame(stg, fg_color="transparent")
        model_row.pack(fill="x")
        ctk.CTkLabel(model_row, text="Model", width=88,
                     font=_FONT_BODY, text_color=TEXT, anchor="w").pack(side="left")
        self.sub_model = ctk.StringVar(value="Balanced (Recommended)")
        ctk.CTkOptionMenu(
            model_row, variable=self.sub_model,
            values=["Fastest (Lower accuracy)", "Balanced (Recommended)", "Slowest (Higher accuracy)"],
            width=260, height=32, corner_radius=8,
            fg_color=ENTRY_BG, button_color=ENTRY_BORDER,
            button_hover_color=BORDER, text_color=TEXT,
            dropdown_fg_color=CARD2, dropdown_hover_color=BORDER,
            dropdown_text_color=TEXT, font=_FONT_BODY,
        ).pack(side="left", padx=(8, 0))

        self.sub_folder_var = ctk.StringVar()
        self._folder_row(tab, "③ Save to", self.sub_folder_var, self._subtitles_dir)

        self.sub_btn = self._action_btn(tab, "Generate Subtitles", self.do_subtitles)
        self.sub_btn.pack(fill="x", padx=16, pady=(14, 0))

        self.sub_status_lbl, self.sub_bar = self._status_bar(
            tab, "Select a file or download something first")

    def _browse_sub_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Media files",
                        "*.mp4 *.mkv *.mov *.avi *.webm *.wav *.mp3 *.m4a *.opus *.flac")])
        if path:
            self._sub_input = path
            self._update_sub_label(os.path.basename(path))

    def _update_sub_label(self, name):
        short = name if len(name) < 46 else name[:42] + "…"
        self.sub_file_lbl.configure(text=short, text_color=TEXT)

    # ── Tab: Repair ───────────────────────────────────────────────────────────

    def _build_repair_tab(self, tab):
        tagline = ctk.CTkFrame(tab, fg_color="transparent")
        tagline.pack(fill="x", padx=16, pady=(14, 0))
        ctk.CTkLabel(tagline, text="fix a corrupted video",
                     font=("Segoe UI", 13, "bold"), text_color=PINK).pack(side="left")
        ctk.CTkLabel(tagline, text="  — remux, rebuild, or re-encode your file",
                     font=_FONT_SMALL, text_color=MUTED).pack(side="left")

        fc = self._card(tab, "① BROKEN FILE")
        f_row = ctk.CTkFrame(fc, fg_color="transparent")
        f_row.pack(fill="x")
        self._outline_btn(f_row, "Browse", self._browse_repair_file).pack(side="left")
        self.repair_file_lbl = ctk.CTkLabel(f_row, text="no file selected",
                                            font=_FONT_BODY, text_color=MUTED)
        self.repair_file_lbl.pack(side="left", padx=10)

        def _repair_drop(path):
            self._repair_input = path
            name  = os.path.basename(path)
            short = name if len(name) < 46 else name[:42] + "…"
            self.repair_file_lbl.configure(text=short, text_color=TEXT)
        self._drop_zone(fc, _repair_drop)

        mc = self._card(tab, "② REPAIR MODE")

        mode_descriptions = {
            "Quick":   "Remux container only — no quality loss, fastest",
            "Rebuild": "Rebuild moov atom + faststart — fixes most seek issues",
            "Deep":    "Full re-encode (x264/AAC) — best recovery, slow",
        }
        self.repair_mode = ctk.StringVar(value="Quick")

        ctk.CTkSegmentedButton(
            mc,
            values=list(mode_descriptions.keys()),
            variable=self.repair_mode,
            command=lambda v: self._repair_mode_hint.configure(
                text=mode_descriptions.get(v, "")),
            fg_color=ENTRY_BG, selected_color=PINK,
            selected_hover_color=PINK_HOVER, unselected_color=ENTRY_BG,
            unselected_hover_color=BORDER, text_color=TEXT,
            font=("Segoe UI", 12, "bold"), corner_radius=8, height=34,
        ).pack(fill="x", pady=(0, 6))

        self._repair_mode_hint = ctk.CTkLabel(mc, text=mode_descriptions["Quick"],
                                              font=_FONT_SMALL, text_color=MUTED,
                                              anchor="w", wraplength=480)
        self._repair_mode_hint.pack(fill="x")

        self.repair_folder_var = ctk.StringVar()
        self._folder_row(tab, "③ Save to", self.repair_folder_var, self._repaired_dir)

        self.repair_btn = self._action_btn(tab, "Repair File", self.do_repair)
        self.repair_btn.pack(fill="x", padx=16, pady=(14, 0))

        self.repair_status_lbl, self.repair_bar = self._status_bar(
            tab, "Select a broken file to repair")

        self.repair_log_box = ctk.CTkTextbox(
            tab, height=96, corner_radius=8,
            fg_color=ENTRY_BG, border_width=1, border_color=BORDER,
            text_color=MUTED, font=_FONT_MONO, state="disabled",
        )
        self.repair_log_box.pack(fill="x", padx=16, pady=(10, 0))

    def _browse_repair_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Video files", "*.mp4 *.mkv *.mov *.avi *.webm")])
        if path:
            self._repair_input = path
            name  = os.path.basename(path)
            short = name if len(name) < 46 else name[:42] + "…"
            self.repair_file_lbl.configure(text=short, text_color=TEXT)

    # ── UI state helpers ──────────────────────────────────────────────────────

    def _set_status(self, lbl, text, color=None):
        dot = "●  " if color else "◦  "
        self.root.after(0, lambda: lbl.configure(
            text=dot + text, text_color=color or MUTED))

    def _set_busy(self, btn, bar, busy, cancel_btn=None):
        def _apply():
            if busy:
                bar.configure(mode="indeterminate")
                bar.start()
                btn.configure(state="disabled", fg_color=PINK_DIM)
                if cancel_btn:
                    cancel_btn.configure(state="normal")
            else:
                bar.stop()
                bar.configure(mode="determinate")
                bar.set(0)
                btn.configure(state="normal", fg_color=PINK)
                if cancel_btn:
                    cancel_btn.configure(state="disabled")
        self.root.after(0, _apply)

    def _finish_bar(self, bar):
        self.root.after(0, lambda: (
            bar.stop(), bar.configure(mode="determinate"), bar.set(1.0)))

    def _log(self, text):
        def _do():
            self.repair_log_box.configure(state="normal")
            self.repair_log_box.insert("end", text + "\n")
            self.repair_log_box.see("end")
            self.repair_log_box.configure(state="disabled")
        self.root.after(0, _do)

    # ── Actions: Download ─────────────────────────────────────────────────────

    def do_download(self):
        if not HAS_YTDLP:
            messagebox.showerror("yt-dlp Missing",
                                 "yt-dlp is not installed.\n\nRun:\n  pip install yt-dlp")
            return
        url = self.dl_url_var.get().strip()
        if not url:
            self._set_status(self.dl_status_lbl, "Paste a URL first")
            return
        self._cancel_event.clear()
        threading.Thread(target=self._probe_thread, args=(url,), daemon=True).start()

    def _probe_thread(self, url):
        self._set_busy(self.dl_btn, self.dl_bar, True, self.dl_cancel_btn)
        platform = detect_platform(url) or "server"
        self._set_status(self.dl_status_lbl, f"Probing {platform.title()}…")

        try:
            with yt_dlp.YoutubeDL(probe_opts(str(FFMPEG_BIN))) as ydl:
                info = ydl.extract_info(url, download=False)
            summary = parse_qualities(info)
        except Exception as exc:
            self._set_status(self.dl_status_lbl, "Probe failed", RED)
            msg = str(exc)[:400]
            self.root.after(0, lambda: messagebox.showerror("Error", msg))
            self._set_busy(self.dl_btn, self.dl_bar, False, self.dl_cancel_btn)
            return

        self._set_busy(self.dl_btn, self.dl_bar, False, self.dl_cancel_btn)
        self._set_status(self.dl_status_lbl, "Pick a quality to continue")

        def _chose(quality):
            self._cancel_event.clear()
            threading.Thread(
                target=self._download_thread,
                args=(url, quality), daemon=True,
            ).start()

        self.root.after(0, lambda: QualityDialog(self.root, summary, _chose))

    def _download_thread(self, url, quality):
        self._set_busy(self.dl_btn, self.dl_bar, True, self.dl_cancel_btn)
        platform = detect_platform(url) or "server"
        out_dir  = self.dl_folder_var.get() or self._downloads_dir

        ok, err = validate_destination(out_dir)
        if not ok:
            self._set_status(self.dl_status_lbl, err, RED)
            self._set_busy(self.dl_btn, self.dl_bar, False, self.dl_cancel_btn)
            return

        label = "audio" if quality == "audio" else (
            "best" if quality == "best" else f"{quality}p")
        self._set_status(self.dl_status_lbl,
                         f"Connecting to {platform.title()} ({label})…")

        def _prog(d):
            if self._cancel_event.is_set():
                raise Exception("Download cancelled by user")
            if d["status"] == "downloading":
                pct = d.get("_percent_str", "").strip()
                spd = d.get("_speed_str", "").strip()
                self._set_status(self.dl_status_lbl, f"Downloading  {pct}   {spd}")
            elif d["status"] == "finished":
                self._set_status(self.dl_status_lbl, "Processing…")

        try:
            opts = quality_ydl_opts(out_dir, str(FFMPEG_BIN), quality, _prog)
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                out  = resolve_dl_output(ydl, info, out_dir, quality)

            short = os.path.basename(out)
            # Auto-feed Clip and Subtitles tabs
            self._sub_input  = out
            self._clip_input = out
            self.root.after(0, lambda: self._update_sub_label(short))
            self.root.after(0, lambda: self._update_clip_label(short))
            self.root.after(0, lambda: self.dl_queued_lbl.configure(
                text="→ queued in Clip & Subtitles tabs", text_color=MUTED))
            self._finish_bar(self.dl_bar)
            self._set_status(self.dl_status_lbl, f"Saved: {short}", GREEN)

        except Exception as exc:
            msg = str(exc)
            if "cancelled" in msg.lower():
                self._set_status(self.dl_status_lbl, "Download cancelled", MUTED)
            else:
                self._set_status(self.dl_status_lbl, "Download failed", RED)
                short_msg = msg[:400]
                self.root.after(0, lambda: messagebox.showerror("Error", short_msg))
        finally:
            self._cancel_event.clear()
            self._set_busy(self.dl_btn, self.dl_bar, False, self.dl_cancel_btn)

    # ── Actions: Subtitles ────────────────────────────────────────────────────

    def do_subtitles(self):
        if not HAS_WHISPER:
            messagebox.showerror(
                "Transcription unavailable",
                "openai-whisper is not installed.\n\nRun:  pip install openai-whisper")
            return
        if not self._sub_input or not os.path.exists(self._sub_input):
            self._set_status(self.sub_status_lbl, "Select or download a file first")
            return
        threading.Thread(target=self._subtitles_thread, daemon=True).start()

    def _subtitles_thread(self):
        self._set_busy(self.sub_btn, self.sub_bar, True)
        try:
            out_dir = self.sub_folder_var.get() or self._subtitles_dir
            ok, err = validate_destination(out_dir)
            if not ok:
                self._set_status(self.sub_status_lbl, err, RED)
                return

            name     = os.path.splitext(os.path.basename(self._sub_input))[0]
            srt_path = os.path.join(out_dir, f"{name}_subs.srt")
            model_name = whisper_model_name(self.sub_model.get())

            self._set_status(self.sub_status_lbl, f"Loading {model_name} model…")
            model = whisper.load_model(model_name, download_root=str(MODELS_DIR))

            lang = self.sub_lang.get()
            opts = {}
            if lang == "Japanese":
                opts["language"] = "ja"
            elif lang == "English":
                opts["language"] = "en"
            elif lang == "Filipino (Tagalog)":
                opts["language"] = "tl"
            elif lang == "Korean":
                opts["language"] = "ko"
            elif lang == "Chinese (Simplified)":
                opts["language"] = "zh"
            elif lang == "Spanish":
                opts["language"] = "es"
            elif lang == "French":
                opts["language"] = "fr"
            # Auto-detect: no language key set, model figures it out

            ffmpeg  = get_ffmpeg()
            ffprobe = get_ffprobe()
            duration = get_media_duration(self._sub_input, ffprobe)

            if duration and duration > CHUNK_SECONDS:
                segments = self._transcribe_chunked(model, opts, duration, ffmpeg)
            else:
                self._set_status(self.sub_status_lbl, "Transcribing audio…")
                result   = model.transcribe(self._sub_input, **opts)
                segments = result["segments"]

            self._set_status(self.sub_status_lbl, "Writing .srt…")
            save_srt(segments, srt_path)

            self._finish_bar(self.sub_bar)
            self._set_status(self.sub_status_lbl,
                             f"Done! → {os.path.basename(srt_path)}", GREEN)

        except Exception as exc:
            self._set_status(self.sub_status_lbl, "Transcription failed", RED)
            msg = str(exc)[:400]
            self.root.after(0, lambda: messagebox.showerror("Error", msg))
        finally:
            self._set_busy(self.sub_btn, self.sub_bar, False)

    def _transcribe_chunked(self, model, opts, duration, ffmpeg):
        n       = math.ceil(duration / CHUNK_SECONDS)
        tmp_dir = tempfile.mkdtemp(prefix="velzbotchi_")
        segments = []
        try:
            for i in range(n):
                offset = i * CHUNK_SECONDS
                length = min(CHUNK_SECONDS, duration - offset)
                self._set_status(self.sub_status_lbl,
                                 f"Transcribing part {i + 1}/{n}…")
                tmp_wav = os.path.join(tmp_dir, f"chunk_{i}.wav")
                if not extract_audio_chunk(self._sub_input, tmp_wav, offset, length, ffmpeg):
                    raise RuntimeError(f"Failed to extract chunk {i + 1}")
                result = model.transcribe(tmp_wav, **opts)
                for seg in result["segments"]:
                    seg["start"] += offset
                    seg["end"]   += offset
                segments.extend(result["segments"])
                os.remove(tmp_wav)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
        return segments

    def _sub_lang_codes(self):
        lang = self.sub_lang.get()
        if lang == "Japanese":
            return ["ja"]
        if lang == "English":
            return ["en"]
        if lang == "Filipino (Tagalog)":
            return ["fil", "tl"]
        if lang == "Korean":
            return ["ko"]
        if lang == "Chinese (Simplified)":
            return ["zh-Hans", "zh"]
        if lang == "Spanish":
            return ["es"]
        if lang == "French":
            return ["fr"]
        # Auto-detect: try all common ones
        return ["en", "ja", "fil", "tl", "es", "fr", "de", "ko", "zh-Hans"]

    def do_native_subs(self):
        if not HAS_YTDLP:
            messagebox.showerror("yt-dlp Missing",
                                 "yt-dlp is not installed.\n\nRun:\n  pip install yt-dlp")
            return
        url = self.sub_url_var.get().strip()
        if not url:
            self._set_status(self.sub_status_lbl, "Paste a URL to fetch captions")
            return
        threading.Thread(target=self._native_subs_thread,
                         args=(url,), daemon=True).start()

    def _native_subs_thread(self, url):
        self._set_busy(self.sub_btn, self.sub_bar, True)
        try:
            out_dir = self.sub_folder_var.get() or self._subtitles_dir
            ok, err = validate_destination(out_dir)
            if not ok:
                self._set_status(self.sub_status_lbl, err, RED)
                return

            langs = self._sub_lang_codes()
            self._set_status(self.sub_status_lbl,
                             f"Fetching captions ({', '.join(langs)})…")

            def _prog(d):
                if d.get("status") == "finished":
                    self._set_status(self.sub_status_lbl, "Converting to SRT…")

            opts = subs_ydl_opts(out_dir, str(FFMPEG_BIN), langs, _prog)
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                srt  = find_subs_output(ydl, info, out_dir, langs)

            if not srt:
                self._set_status(self.sub_status_lbl,
                                 "No native captions found for this URL", RED)
                self.root.after(0, lambda: messagebox.showinfo(
                    "No captions",
                    "This video has no native or auto-generated captions in the "
                    "chosen language(s).\n\nTry downloading the file and using the Subtitles tab instead."))
                return

            self._finish_bar(self.sub_bar)
            self._set_status(self.sub_status_lbl,
                             f"Saved → {os.path.basename(srt)}", GREEN)

        except Exception as exc:
            self._set_status(self.sub_status_lbl, "Caption fetch failed", RED)
            msg = str(exc)[:400]
            self.root.after(0, lambda: messagebox.showerror("Error", msg))
        finally:
            self._set_busy(self.sub_btn, self.sub_bar, False)

    # ── Actions: Clip ─────────────────────────────────────────────────────────

    def do_clip(self):
        if not self._clip_input or not os.path.exists(self._clip_input):
            self._set_status(self.clip_status_lbl, "Select a source file first")
            return

        start = parse_time_str(self.clip_start_var.get())
        if start is None:
            self._set_status(self.clip_status_lbl, "Invalid start time — use 0:00:00 format", RED)
            return

        end_str = self.clip_end_var.get().strip()
        end     = parse_time_str(end_str) if end_str else None

        if end is not None and end <= start:
            self._set_status(self.clip_status_lbl, "End time must be after start time", RED)
            return

        threading.Thread(
            target=self._clip_thread, args=(start, end), daemon=True,
        ).start()

    def _clip_thread(self, start_sec: float, end_sec):
        self._set_busy(self.clip_btn, self.clip_bar, True)
        try:
            out_dir = self.clip_folder_var.get() or self._downloads_dir
            ok_dir, err_dir = validate_destination(out_dir)
            if not ok_dir:
                self._set_status(self.clip_status_lbl, err_dir, RED)
                return

            audio_only = "Audio" in self.clip_format.get()
            fast_mode  = "Fast"  in self.clip_mode.get()
            ext        = ".mp3" if audio_only else ".mp4"

            name      = os.path.splitext(os.path.basename(self._clip_input))[0]
            start_tag = self.clip_start_var.get().replace(":", "-")
            out_path  = os.path.join(out_dir, f"{name}_clip_{start_tag}{ext}")

            dur_label = ""
            if end_sec is not None:
                dur = int(end_sec - start_sec)
                m, s = divmod(dur, 60)
                h, m = divmod(m, 60)
                dur_label = f" ({h}:{m:02d}:{s:02d})" if h else f" ({m}:{s:02d})"

            mode_str = "Audio" if audio_only else ("Fast" if fast_mode else "Quality")
            self._set_status(self.clip_status_lbl, f"Clipping{dur_label}  [{mode_str}]…")

            ok, msg = clip_video(
                self._clip_input, out_path,
                start_sec, end_sec,
                audio_only, fast_mode,
                print,
                get_ffmpeg(),
            )

            if ok:
                # Auto-feed the Subtitles tab with the clip
                if not audio_only:
                    self._sub_input = out_path
                    short = os.path.basename(out_path)
                    self.root.after(0, lambda: self._update_sub_label(short))

                kb = os.path.getsize(out_path) // 1024 if os.path.exists(out_path) else 0
                self._finish_bar(self.clip_bar)
                self._set_status(self.clip_status_lbl,
                                 f"Saved {kb:,} KB → {os.path.basename(out_path)}", GREEN)
            else:
                self._set_status(self.clip_status_lbl, "Clip failed", RED)
                self.root.after(0, lambda: messagebox.showerror("Clip Error", msg))

        except Exception as exc:
            self._set_status(self.clip_status_lbl, "Clip failed", RED)
            m = str(exc)[:400]
            self.root.after(0, lambda: messagebox.showerror("Error", m))
        finally:
            self._set_busy(self.clip_btn, self.clip_bar, False)

    # ── Actions: Repair ───────────────────────────────────────────────────────

    def do_repair(self):
        if not self._repair_input or not os.path.exists(self._repair_input):
            self._set_status(self.repair_status_lbl, "Select a broken file first")
            return
        threading.Thread(target=self._repair_thread, daemon=True).start()

    def _repair_thread(self):
        self._set_busy(self.repair_btn, self.repair_bar, True)

        self.root.after(0, lambda: (
            self.repair_log_box.configure(state="normal"),
            self.repair_log_box.delete("1.0", "end"),
            self.repair_log_box.configure(state="disabled"),
        ))

        inp     = self._repair_input
        ext     = os.path.splitext(inp)[1]
        name    = os.path.splitext(os.path.basename(inp))[0]
        out_dir = self.repair_folder_var.get() or self._repaired_dir

        ok_dir, err_dir = validate_destination(out_dir)
        if not ok_dir:
            self._set_status(self.repair_status_lbl, err_dir, RED)
            self._set_busy(self.repair_btn, self.repair_bar, False)
            return

        out  = os.path.join(out_dir, f"{name}_repaired{ext}")
        mode = self.repair_mode.get()

        self._set_status(self.repair_status_lbl, f"Repairing ({mode})…")
        self._log(f"Input:  {inp}")
        self._log(f"Output: {out}")
        self._log(f"Mode:   {mode}")
        self._log("─" * 44)

        ok, msg = repair_video(inp, out, mode, self._log, get_ffmpeg())

        self._log(f"\nResult: {'OK' if ok else 'FAILED'}  —  {msg}")

        if ok:
            self._finish_bar(self.repair_bar)
            self._set_status(self.repair_status_lbl,
                             f"Repaired → {os.path.basename(out)}", GREEN)
        else:
            self._set_status(self.repair_status_lbl, "Repair failed", RED)

        self._set_busy(self.repair_btn, self.repair_bar, False)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    args = parse_args()
    app  = VelzBotchi(
        downloads_dir=args.downloads or None,
        subtitles_dir=args.subtitles or None,
    )
    app.run()


#if you actually did peek into my code and got this far im honestly a lil
#happy ?? like awww you wanted to see it ?? you want meee pien pien
#anyway if you did read this dm me rn or approach me on discord
#i would love to know what you think hehe if my code is a goddamn mess
