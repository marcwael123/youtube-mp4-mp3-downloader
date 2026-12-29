#!/usr/bin/env bash
# macOS Launcher & Automatic First-Time Installer for YouTube Downloader
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

echo "=========================================="
echo "🎬 YouTube Media Downloader for macOS"
echo "=========================================="

MARKER_FILE="$DIR/.mac_setup_done"

if [ ! -f "$MARKER_FILE" ]; then
    echo "⚙️ First time setup detected! Installing required packages..."
    echo "--------------------------------------------------------"
    
    # Check Python 3
    if ! command -v python3 &>/dev/null; then
        echo "❌ Error: Python 3 was not found on your Mac."
        echo "Please install Python 3 from https://python.org or via Homebrew ('brew install python')."
        read -p "Press enter to exit..."
        exit 1
    fi

    # Upgrade pip and install requirements
    echo "📦 Installing Python packages (yt-dlp, customtkinter, Pillow, Flask)..."
    python3 -m pip install -r "$DIR/requirements.txt"
    
    if [ $? -ne 0 ]; then
        echo "⚠️ Notice: Some pip packages had warnings, attempting user-level install..."
        python3 -m pip install --user -r "$DIR/requirements.txt"
    fi

    # Check FFmpeg
    if ! command -v ffmpeg &>/dev/null; then
        echo "⚠️ Notice: FFmpeg is not installed."
        if command -v brew &>/dev/null; then
            echo "🍺 Installing FFmpeg via Homebrew..."
            brew install ffmpeg
        else
            echo "💡 Recommendation: Install FFmpeg using 'brew install ffmpeg' for high quality MP3 conversion."
        fi
    else
        echo "✅ FFmpeg detected!"
    fi

    # Create marker file so setup runs only once
    touch "$MARKER_FILE"
    echo "--------------------------------------------------------"
    echo "✅ First-time setup complete! Opening YouTube Downloader..."
    echo "=========================================="
    sleep 1
fi

# Always launch application directly
python3 "$DIR/app.py"
