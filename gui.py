import os
import sys
import threading
import urllib.request
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import io
import customtkinter as ctk

from downloader import get_video_info, download_media, open_path

# Set CustomTkinter Appearance & Theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class YouTubeDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Configuration
        self.title("YouTube Video & MP3 Downloader")
        self.geometry("740x720")
        self.minsize(680, 640)
        self.configure(fg_color="#0F0F0F") # Modern YouTube dark background

        # State Variables
        self.current_video_info = None
        self.download_thread = None
        self.last_downloaded_file = None
        
        # Default download path (Downloads folder)
        default_downloads = os.path.join(os.path.expanduser('~'), 'Downloads')
        if not os.path.exists(default_downloads):
            default_downloads = os.getcwd()
        self.save_folder = tk.StringVar(value=default_downloads)

        self.format_var = tk.StringVar(value="📹 MP4 (Video)")
        self.quality_var = tk.StringVar()

        # Build User Interface
        self.create_widgets()
        self.update_quality_options()

    def create_widgets(self):
        # Container Scrollable Frame for smooth UI
        self.main_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)

        # --- Header Section ---
        self.header_frame = ctk.CTkFrame(self.main_container, fg_color="#1F1F1F", corner_radius=12)
        self.header_frame.pack(fill="x", pady=(0, 15), ipady=10)

        self.header_title = ctk.CTkLabel(
            self.header_frame, 
            text="🎬 YouTube Downloader", 
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color="#FF0033"
        )
        self.header_title.pack(anchor="w", padx=20, pady=(10, 2))

        self.header_subtitle = ctk.CTkLabel(
            self.header_frame, 
            text="Download YouTube videos as high quality MP4 or MP3 audio seamlessly.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#AAAAAA"
        )
        self.header_subtitle.pack(anchor="w", padx=20, pady=(0, 10))

        # --- URL Input Section ---
        self.url_frame = ctk.CTkFrame(self.main_container, fg_color="#181818", corner_radius=12)
        self.url_frame.pack(fill="x", pady=(0, 15), ipadx=10, ipady=10)

        self.url_label = ctk.CTkLabel(
            self.url_frame, 
            text="YouTube Link (Video or Shorts):", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#FFFFFF"
        )
        self.url_label.pack(anchor="w", padx=15, pady=(5, 5))

        self.url_input_row = ctk.CTkFrame(self.url_frame, fg_color="transparent")
        self.url_input_row.pack(fill="x", padx=15, pady=(0, 5))

        self.url_entry = ctk.CTkEntry(
            self.url_input_row,
            placeholder_text="https://www.youtube.com/watch?v=... or https://youtu.be/...",
            height=42,
            font=ctk.CTkFont(size=13),
            border_color="#333333",
            fg_color="#0F0F0F",
            text_color="#FFFFFF"
        )
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.url_entry.bind("<Return>", lambda e: self.on_fetch_click())

        self.fetch_btn = ctk.CTkButton(
            self.url_input_row,
            text="🔍 Fetch Info",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=42,
            width=110,
            fg_color="#CC0029",
            hover_color="#FF0033",
            command=self.on_fetch_click
        )
        self.fetch_btn.pack(side="right")

        # --- Video Preview Card (Initially Hidden) ---
        self.card_frame = ctk.CTkFrame(self.main_container, fg_color="#222222", corner_radius=12)
        # Not packed until info is fetched

        self.card_inner = ctk.CTkFrame(self.card_frame, fg_color="transparent")
        self.card_inner.pack(fill="x", padx=15, pady=15)

        self.thumbnail_label = ctk.CTkLabel(self.card_inner, text="", width=180, height=100)
        self.thumbnail_label.pack(side="left", padx=(0, 15))

        self.card_details = ctk.CTkFrame(self.card_inner, fg_color="transparent")
        self.card_details.pack(side="left", fill="both", expand=True)

        self.video_title_label = ctk.CTkLabel(
            self.card_details, 
            text="Video Title Here", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FFFFFF",
            wraplength=380,
            justify="left",
            anchor="w"
        )
        self.video_title_label.pack(anchor="w", pady=(0, 5))

        self.video_meta_row = ctk.CTkFrame(self.card_details, fg_color="transparent")
        self.video_meta_row.pack(anchor="w", pady=(2, 0))

        self.channel_badge = ctk.CTkLabel(
            self.video_meta_row,
            text="Channel Name",
            font=ctk.CTkFont(size=12),
            fg_color="#333333",
            text_color="#DDD",
            corner_radius=6,
            padx=8, pady=3
        )
        self.channel_badge.pack(side="left", padx=(0, 8))

        self.duration_badge = ctk.CTkLabel(
            self.video_meta_row,
            text="⏱️ 00:00",
            font=ctk.CTkFont(size=12),
            fg_color="#333333",
            text_color="#DDD",
            corner_radius=6,
            padx=8, pady=3
        )
        self.duration_badge.pack(side="left")

        # --- Format & Quality Options Section ---
        self.opts_frame = ctk.CTkFrame(self.main_container, fg_color="#181818", corner_radius=12)
        self.opts_frame.pack(fill="x", pady=(0, 15), ipadx=10, ipady=10)

        self.opts_title = ctk.CTkLabel(
            self.opts_frame, 
            text="Download Format & Quality:", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#FFFFFF"
        )
        self.opts_title.pack(anchor="w", padx=15, pady=(5, 10))

        self.format_row = ctk.CTkFrame(self.opts_frame, fg_color="transparent")
        self.format_row.pack(fill="x", padx=15, pady=(0, 10))

        self.format_selector = ctk.CTkSegmentedButton(
            self.format_row,
            values=["📹 MP4 (Video)", "🎵 MP3 (Audio)"],
            variable=self.format_var,
            command=self.on_format_change,
            height=38,
            font=ctk.CTkFont(size=13, weight="bold"),
            selected_color="#CC0029",
            selected_hover_color="#FF0033",
            unselected_color="#2A2A2A"
        )
        self.format_selector.pack(side="left", fill="x", expand=True, padx=(0, 15))

        self.quality_dropdown = ctk.CTkOptionMenu(
            self.format_row,
            variable=self.quality_var,
            height=38,
            width=200,
            font=ctk.CTkFont(size=13),
            dropdown_font=ctk.CTkFont(size=12),
            button_color="#333333",
            button_hover_color="#444444",
            fg_color="#2A2A2A"
        )
        self.quality_dropdown.pack(side="right")

        # --- Save Location Section ---
        self.location_frame = ctk.CTkFrame(self.main_container, fg_color="#181818", corner_radius=12)
        self.location_frame.pack(fill="x", pady=(0, 15), ipadx=10, ipady=10)

        self.loc_label = ctk.CTkLabel(
            self.location_frame, 
            text="Save Destination:", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#FFFFFF"
        )
        self.loc_label.pack(anchor="w", padx=15, pady=(5, 5))

        self.loc_row = ctk.CTkFrame(self.location_frame, fg_color="transparent")
        self.loc_row.pack(fill="x", padx=15, pady=(0, 5))

        self.loc_entry = ctk.CTkEntry(
            self.loc_row,
            textvariable=self.save_folder,
            height=38,
            font=ctk.CTkFont(size=12),
            border_color="#333333",
            fg_color="#0F0F0F",
            text_color="#DDDDDD"
        )
        self.loc_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.browse_btn = ctk.CTkButton(
            self.loc_row,
            text="📂 Browse...",
            font=ctk.CTkFont(size=12, weight="bold"),
            height=38,
            width=100,
            fg_color="#333333",
            hover_color="#444444",
            command=self.on_browse_click
        )
        self.browse_btn.pack(side="right")

        # --- Progress & Download Section ---
        self.progress_frame = ctk.CTkFrame(self.main_container, fg_color="#181818", corner_radius=12)
        self.progress_frame.pack(fill="x", pady=(0, 15), ipadx=10, ipady=15)

        self.download_btn = ctk.CTkButton(
            self.progress_frame,
            text="⬇️ DOWNLOAD NOW",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            fg_color="#CC0029",
            hover_color="#FF0033",
            corner_radius=10,
            command=self.on_download_click
        )
        self.download_btn.pack(fill="x", padx=15, pady=(5, 12))

        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            height=12,
            corner_radius=6,
            progress_color="#FF0033",
            fg_color="#333333"
        )
        self.progress_bar.pack(fill="x", padx=15, pady=(0, 8))
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            self.progress_frame,
            text="Ready to download. Paste a YouTube link to get started!",
            font=ctk.CTkFont(size=13),
            text_color="#AAAAAA"
        )
        self.status_label.pack(anchor="w", padx=15, pady=(2, 2))

        self.metrics_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#888888"
        )
        self.metrics_label.pack(anchor="w", padx=15, pady=(0, 5))

        # Action Buttons (Open Folder / Open File)
        self.actions_row = ctk.CTkFrame(self.progress_frame, fg_color="transparent")
        # Packed after download completion

        self.open_folder_btn = ctk.CTkButton(
            self.actions_row,
            text="📁 Open Folder",
            font=ctk.CTkFont(size=12, weight="bold"),
            height=34,
            fg_color="#2A2A2A",
            hover_color="#3A3A3A",
            command=self.on_open_folder
        )
        self.open_folder_btn.pack(side="left", padx=(0, 10))

        self.play_file_btn = ctk.CTkButton(
            self.actions_row,
            text="▶️ Play Downloaded File",
            font=ctk.CTkFont(size=12, weight="bold"),
            height=34,
            fg_color="#2A2A2A",
            hover_color="#3A3A3A",
            command=self.on_play_file
        )
        self.play_file_btn.pack(side="left")

    def update_quality_options(self):
        selected_fmt = self.format_var.get()
        if "MP3" in selected_fmt:
            qualities = [
                "320 kbps (Best Quality)",
                "256 kbps (High Quality)",
                "192 kbps (Medium Quality)",
                "128 kbps (Standard Quality)"
            ]
        else:
            qualities = [
                "Best Available (Up to 4K)",
                "1080p Full HD",
                "720p HD",
                "480p SD",
                "360p Low"
            ]
        
        self.quality_dropdown.configure(values=qualities)
        self.quality_var.set(qualities[0])

    def on_format_change(self, value):
        self.update_quality_options()

    def on_browse_click(self):
        folder = filedialog.askdirectory(initialdir=self.save_folder.get(), title="Select Download Folder")
        if folder:
            self.save_folder.set(folder)

    def on_fetch_click(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Missing Link", "Please enter a valid YouTube link.")
            return

        self.status_label.configure(text="🔍 Fetching video details from YouTube...", text_color="#3399FF")
        self.fetch_btn.configure(state="disabled", text="Fetching...")
        
        # Run in thread to prevent UI freezing
        threading.Thread(target=self._fetch_info_thread, args=(url,), daemon=True).start()

    def _fetch_info_thread(self, url):
        try:
            info = get_video_info(url)
            self.current_video_info = info
            
            # Fetch thumbnail image
            thumb_image = None
            if info.get('thumbnail'):
                try:
                    req = urllib.request.Request(info['thumbnail'], headers={'User-Agent': 'Mozilla/5.0'})
                    raw_data = urllib.request.urlopen(req).read()
                    image = Image.open(io.BytesIO(raw_data))
                    image = image.resize((160, 90), Image.Resampling.LANCZOS)
                    thumb_image = ctk.CTkImage(light_image=image, dark_image=image, size=(160, 90))
                except Exception as e:
                    print("Thumbnail fetch failed:", e)

            # Update UI in main thread
            self.after(0, lambda: self._update_ui_info(info, thumb_image))

        except Exception as e:
            err_msg = str(e)
            self.after(0, lambda: self._show_fetch_error(err_msg))

    def _update_ui_info(self, info, thumb_image):
        self.fetch_btn.configure(state="normal", text="🔍 Fetch Info")
        
        self.video_title_label.configure(text=info.get('title', 'YouTube Video'))
        self.channel_badge.configure(text=f"📺 {info.get('channel', 'Channel')}")
        self.duration_badge.configure(text=f"⏱️ {info.get('duration', '00:00')}")
        
        if thumb_image:
            self.thumbnail_label.configure(image=thumb_image, text="")
        else:
            self.thumbnail_label.configure(image=None, text="[No Image]")

        self.card_frame.pack(fill="x", pady=(0, 15), before=self.opts_frame)
        self.status_label.configure(text="Ready to download! Select format and click Download Now.", text_color="#00CC66")

    def _show_fetch_error(self, err):
        self.fetch_btn.configure(state="normal", text="🔍 Fetch Info")
        self.status_label.configure(text=f"Failed to fetch video details: {err}", text_color="#FF3333")
        messagebox.showerror("Error Fetching Info", f"Could not load YouTube URL:\n{err}")

    def on_download_click(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Missing Link", "Please enter a valid YouTube link.")
            return

        target_dir = self.save_folder.get().strip()
        if not os.path.exists(target_dir):
            try:
                os.makedirs(target_dir, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Invalid Folder", f"Cannot create download directory: {e}")
                return

        fmt_choice = "MP3" if "MP3" in self.format_var.get() else "MP4"
        quality_choice = self.quality_var.get()

        # UI Updates for download start
        self.download_btn.configure(state="disabled", text="⏳ DOWNLOADING...")
        self.fetch_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.status_label.configure(text="Starting download process...", text_color="#3399FF")
        self.metrics_label.configure(text="Connecting to YouTube...")
        self.actions_row.pack_forget()

        # Start download thread
        threading.Thread(
            target=self._download_thread, 
            args=(url, fmt_choice, quality_choice, target_dir), 
            daemon=True
        ).start()

    def _download_thread(self, url, fmt_choice, quality_choice, target_dir):
        def on_progress(p_data):
            percent = p_data['percent'] / 100.0
            speed = p_data['speed']
            eta = p_data['eta']
            dl = p_data['downloaded']
            tot = p_data['total']
            
            metrics = f"Speed: {speed}   |   Size: {dl} / {tot}   |   ETA: {eta}"
            
            self.after(0, lambda: self.progress_bar.set(percent))
            self.after(0, lambda: self.metrics_label.configure(text=metrics))

        def on_status(msg):
            self.after(0, lambda: self.status_label.configure(text=msg, text_color="#3399FF"))

        def on_done(filepath):
            self.last_downloaded_file = filepath
            self.after(0, lambda: self._on_download_success(filepath))

        def on_error(err_str):
            self.after(0, lambda: self._on_download_failed(err_str))

        try:
            download_media(
                url=url,
                format_type=fmt_choice,
                quality=quality_choice,
                save_path=target_dir,
                progress_callback=on_progress,
                status_callback=on_status,
                done_callback=on_done,
                error_callback=on_error
            )
        except Exception as e:
            # Error handled via error callback
            pass

    def _on_download_success(self, filepath):
        self.progress_bar.set(1.0)
        self.download_btn.configure(state="normal", text="⬇️ DOWNLOAD AGAIN")
        self.fetch_btn.configure(state="normal")
        self.status_label.configure(text="🎉 Download Complete Successfully!", text_color="#00FF66")
        self.metrics_label.configure(text=f"Saved to: {os.path.basename(filepath)}")
        
        self.actions_row.pack(fill="x", padx=15, pady=(5, 0))

    def _on_download_failed(self, err_str):
        self.progress_bar.set(0)
        self.download_btn.configure(state="normal", text="⬇️ RETRY DOWNLOAD")
        self.fetch_btn.configure(state="normal")
        self.status_label.configure(text="❌ Download Failed!", text_color="#FF3333")
        self.metrics_label.configure(text=f"Error details: {err_str[:80]}...")
        messagebox.showerror("Download Failed", f"An error occurred while downloading:\n{err_str}")

    def on_open_folder(self):
        folder = self.save_folder.get()
        if not open_path(folder):
            messagebox.showerror("Error", f"Could not open folder: {folder}")

    def on_play_file(self):
        if self.last_downloaded_file:
            if not open_path(self.last_downloaded_file):
                messagebox.showerror("Error", "Could not open file.")
        else:
            messagebox.showinfo("File Not Found", "The downloaded file could not be found.")

if __name__ == "__main__":
    app = YouTubeDownloaderApp()
    app.mainloop()
