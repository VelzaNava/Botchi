# How to Download Velz Botchi

No experience needed. Just follow the steps below.

---

## Step 1 — Open the download page

Click this link or paste it into your browser:

**https://github.com/VelzaNava/Botchi/releases**

---

## Step 2 — Find the latest release

You'll see a page that looks like this:

```
Velz Botchi v1.2.0
───────────────────
Assets
  📦 VelzBotchi-v1.2.0.zip      ← click this
  Source code (zip)
  Source code (tar.gz)
```

Click the **.zip file** (the one that says VelzBotchi, not "Source code").
It will start downloading. Your browser might ask where to save it — just save it anywhere, like your Desktop or Downloads folder.

---

## Step 3 — Open the zip

Go to where you saved the zip file.

**Right-click** on it → click **"Extract All..."**

![extract all]

A window will pop up asking where to extract. Just click **Extract** — it will create a new folder in the same place.

---

## Step 4 — Open the folder

Open the folder that was just created. It should be named something like `VelzBotchi-v1.2.0`.

Inside you'll see another folder called **`VelzBotchi`**. Open that too.

You should now see a bunch of files including one called **`VelzBotchi.exe`**.

---

## Step 5 — Run the app

Double-click **`VelzBotchi.exe`**.

> **Windows might show a warning** that says something like
> *"Windows protected your PC"* or *"Unknown publisher"*.
> This is normal for apps that aren't from the Microsoft Store.
>
> Click **"More info"** → then click **"Run anyway"**.

The app will open. That's it — you're done!

---

## What the app can do

| Tab | What it does |
|-----|-------------|
| 📥 Download | Paste a YouTube, Twitch, or X/Twitter link and download it |
| ✂️ Clip | Trim any video — set a start and end time |
| 📝 Subtitles | Pull captions from a URL or generate them from a local file |
| 🔧 Repair | Fix a corrupted or broken video file |

---

## The app won't open / something looks wrong

- **"VelzBotchi.exe is not recognized"** — make sure you extracted the zip first. Don't try to run the exe from inside the zip.
- **Nothing happens when I double-click** — right-click the exe → **"Run as administrator"** and try again.
- **A black window flashes and closes** — same fix, right-click → Run as administrator.
- **The Download tab gives an error** — make sure you have an internet connection.

---

## Do I need to install anything?

**No.** Everything the app needs is already inside the folder. You don't need Python, FFmpeg, or anything else.

The only exception is the **Subtitles transcription** feature (generating subtitles from a local file). If you want that, open Command Prompt and run:

```
pip install openai-whisper
```

Everything else works out of the box.

---

## Can I move the folder?

Yes, you can move the `VelzBotchi` folder anywhere you like — your Desktop, Documents, an external drive, whatever. Just keep all the files inside it together. Don't move just the exe on its own.

---

*Made by Velz*
