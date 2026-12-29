@echo off
title YouTube Downloader
cd /d "%~dp0"

if not exist ".win_setup_done" (
    echo ==========================================
    echo First time setup detected! Installing required packages...
    echo ==========================================
    python -m pip install -r requirements.txt
    if %errorlevel% equ 0 (
        echo. > .win_setup_done
        echo Setup complete!
    )
)

python app.py
