import os
import sys
import stat

def create_mac_shortcut(project_dir, desktop_dir):
    app_py = os.path.join(project_dir, "app.py")
    run_mac = os.path.join(project_dir, "run_mac.command")
    
    script_content = f"""#!/usr/bin/env bash
# Desktop Launcher for YouTube Downloader
DIR="{project_dir}"
"$DIR/run_mac.command"
"""
    
    paths = [
        os.path.join(desktop_dir, "YouTube Downloader.command"),
        run_mac
    ]

    for path in paths:
        try:
            if path != run_mac or not os.path.exists(run_mac):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(script_content)
            # Make executable (chmod +x)
            st = os.stat(path)
            os.chmod(path, st.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            print(f"[OK] Configured macOS launcher at: {path}")
        except Exception as e:
            print(f"[ERROR] Could not configure macOS launcher at {path}: {e}")

def create_windows_shortcut(project_dir, desktop_dir):
    try:
        import win32com.client
    except ImportError:
        print("[INFO] win32com not installed. Skipping Windows .lnk creation.")
        return

    python_exe = sys.executable
    pythonw_exe = os.path.join(os.path.dirname(python_exe), "pythonw.exe")
    if not os.path.exists(pythonw_exe):
        pythonw_exe = python_exe

    app_py = os.path.join(project_dir, "app.py")
    shortcut_paths = [
        os.path.join(desktop_dir, "YouTube Downloader.lnk"),
        os.path.join(project_dir, "YouTube Downloader.lnk")
    ]
    
    shell = win32com.client.Dispatch("WScript.Shell")

    for shortcut_path in shortcut_paths:
        try:
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.TargetPath = pythonw_exe
            shortcut.Arguments = f'"{app_py}"'
            shortcut.WorkingDirectory = project_dir
            shortcut.Description = "YouTube Video & MP3 Downloader"
            shortcut.IconLocation = "shell32.dll,22"
            shortcut.Save()
            print(f"[OK] Created Windows shortcut at: {shortcut_path}")
        except Exception as e:
            print(f"[ERROR] Failed to create Windows shortcut at {shortcut_path}: {e}")

def create_shortcuts():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    desktop_dir = os.path.join(os.path.expanduser('~'), 'Desktop')

    create_mac_shortcut(project_dir, desktop_dir)

    if sys.platform == 'win32':
        create_windows_shortcut(project_dir, desktop_dir)

if __name__ == "__main__":
    create_shortcuts()
