# 🎬 YouTube Video & MP3 Downloader (Cross-Platform)

A modern, high-performance single-window application to download YouTube videos as **MP4** or audio as **MP3** with custom quality options. Works on **macOS**, **Windows**, and **Linux**.

---

## ✨ Features

- 📹 **MP4 Video Download with Quality Selection**:
  - Best Available (Up to 4K / 2K)
  - 1080p Full HD
  - 720p HD
  - 480p SD
  - 360p Low

- 🎵 **MP3 Audio Extraction with Bitrate Selection**:
  - 320 kbps (Best Quality)
  - 256 kbps (High Quality)
  - 192 kbps (Medium Quality)
  - 128 kbps (Standard Quality)

- 🔍 **Link & Thumbnail Preview**:
  - Auto-fetches video title, channel badge, duration, and high-res thumbnail.

- ⚡ **Live Progress & Speed Indicator**:
  - Real-time progress bar, speed indicator (`MB/s`), downloaded size, and ETA.

- 📂 **Cross-Platform Open File/Folder Support**:
  - Seamlessly opens destination folder in macOS Finder, Windows File Explorer, or Linux File Manager.

---

## 🍏 How to Run on macOS

### 1. Install FFmpeg & Python Dependencies
Make sure Python 3 and FFmpeg are installed on your Mac (via Homebrew if needed):
```bash
brew install ffmpeg python
pip3 install -r requirements.txt
```

### 2. Launch the Application
- **Option A (Double-Click Launcher)**: Double-click **`run_mac.command`** in Finder to launch the desktop window directly.
  > **Note on macOS Security / "Apple could not verify..."**:
  > If macOS blocks the file with a warning, click **"Done"**, then **Right-Click (or Control + Click)** on `run_mac.command` and choose **"Open"** -> **"Open"**.
  > Alternatively, run `xattr -cr .` and `chmod +x run_mac.command` in Terminal.
- **Option B (Terminal)**:
  ```bash
  python3 app.py
  ```
- **Option C (Web Browser Mode)**:
  ```bash
  python3 app.py --web
  ```

---

## 🪟 How to Run on Windows

- **Option A**: Double-click **`YouTube Downloader.lnk`** on your Desktop or **`run.bat`** in the project folder.
- **Option B (Terminal)**:
  ```bash
  python app.py
  ```

---

## 🛠️ Requirements & Tech Stack

- **Python 3.10+**
- **yt-dlp**: Core video & audio downloader
- **FFmpeg**: Video stream merger & MP3 converter
- **CustomTkinter**: Modern dark-mode desktop window UI
- **Flask**: Web backend option
