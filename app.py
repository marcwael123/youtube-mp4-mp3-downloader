import sys
import argparse

def main():
    parser = argparse.ArgumentParser(description="YouTube Video & MP3 Downloader")
    parser.add_argument("--web", "-w", action="store_true", help="Launch in Web Browser mode")
    args = parser.parse_args()

    if args.web:
        print("Launching Web Mode on http://127.0.0.1:5000 ...")
        from web_app import app
        import webbrowser
        webbrowser.open("http://127.0.0.1:5000")
        app.run(host="127.0.0.1", port=5000, debug=False)
    else:
        print("Launching Native Desktop Window...")
        from gui import YouTubeDownloaderApp
        app = YouTubeDownloaderApp()
        app.mainloop()

if __name__ == "__main__":
    main()
