import os
import sys
import re
import math
import shutil
import subprocess
import yt_dlp

DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-us,en;q=0.5',
}

def get_base_ydl_opts():
    """
    Constructs base options for yt-dlp, enabling Node.js JS runtime if available
    to ensure full 1080p / 4K high quality stream extraction and n-sig challenge solving.
    """
    opts = {
        'http_headers': DEFAULT_HEADERS,
        'quiet': True,
        'no_warnings': True,
    }
    if shutil.which('node'):
        opts['js_runtimes'] = {'node': {}}
    elif shutil.which('deno'):
        opts['js_runtimes'] = {'deno': {}}
    return opts

def open_path(path):
    """
    Cross-platform file & directory opener for Windows, macOS (darwin), and Linux.
    """
    if not path or not os.path.exists(path):
        return False
    try:
        if sys.platform == 'win32':
            os.startfile(path)
        elif sys.platform == 'darwin': # macOS
            subprocess.run(['open', path], check=True)
        else: # Linux
            subprocess.run(['xdg-open', path], check=True)
        return True
    except Exception as e:
        print(f"Error opening path {path}: {e}")
        return False

def format_duration(seconds):
    if not seconds:
        return "Unknown"
    seconds = int(seconds)
    minutes, secs = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"

def format_bytes(bytes_val):
    if not bytes_val:
        return "0 B"
    sizes = ["B", "KB", "MB", "GB"]
    i = int(math.floor(math.log(bytes_val, 1024)))
    p = math.pow(1024, i)
    s = round(bytes_val / p, 2)
    return f"{s} {sizes[i]}"

def get_video_info(url):
    """
    Extracts metadata from a YouTube URL without downloading.
    Returns dict: title, channel, duration_str, thumbnail_url, qualities available.
    """
    ydl_opts = get_base_ydl_opts()
    ydl_opts['extract_flat'] = False
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        
        duration_sec = info.get('duration', 0)
        duration_str = format_duration(duration_sec)
        
        thumbnails = info.get('thumbnails', [])
        thumbnail_url = info.get('thumbnail', '')
        if thumbnails:
            valid_thumbs = [t for t in thumbnails if t.get('url')]
            if valid_thumbs:
                thumbnail_url = valid_thumbs[-1]['url']
        
        return {
            'title': info.get('title', 'Unknown Title'),
            'channel': info.get('uploader') or info.get('channel') or 'YouTube Channel',
            'duration': duration_str,
            'duration_sec': duration_sec,
            'thumbnail': thumbnail_url,
            'url': url,
            'id': info.get('id', '')
        }

def download_media(url, format_type, quality, save_path, progress_callback=None, status_callback=None, done_callback=None, error_callback=None):
    """
    Downloads media with given settings and progress updates.
    """
    def progress_hook(d):
        if d['status'] == 'downloading':
            total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            downloaded_bytes = d.get('downloaded_bytes') or 0
            speed = d.get('speed') or 0
            eta = d.get('eta') or 0
            
            percent = 0.0
            if total_bytes > 0:
                percent = (downloaded_bytes / total_bytes) * 100
            elif d.get('_percent_str'):
                try:
                    clean_p = re.sub(r'\x1b\[[0-9;]*m', '', d['_percent_str']).strip().replace('%', '')
                    percent = float(clean_p)
                except ValueError:
                    percent = 0.0
            
            speed_str = f"{format_bytes(speed)}/s" if speed else "Calculating..."
            eta_str = f"{eta}s" if eta else "--"
            downloaded_str = format_bytes(downloaded_bytes)
            total_str = format_bytes(total_bytes) if total_bytes else "Unknown"
            
            if progress_callback:
                progress_callback({
                    'percent': min(percent, 99.9),
                    'speed': speed_str,
                    'eta': eta_str,
                    'downloaded': downloaded_str,
                    'total': total_str
                })
                
            if status_callback:
                status_callback(f"Downloading: {percent:.1f}% ({downloaded_str} / {total_str})")
                
        elif d['status'] == 'finished':
            if status_callback:
                status_callback("Download complete! Finalizing & processing file...")
            if progress_callback:
                progress_callback({
                    'percent': 99.9,
                    'speed': 'Done',
                    'eta': '0s',
                    'downloaded': '100%',
                    'total': '100%'
                })

    os.makedirs(save_path, exist_ok=True)
    outtmpl = os.path.join(save_path, '%(title)s.%(ext)s')
    
    ydl_opts = get_base_ydl_opts()
    ydl_opts['outtmpl'] = outtmpl
    ydl_opts['progress_hooks'] = [progress_hook]

    if format_type.upper() == 'MP3':
        kbps = quality.split()[0] if ' ' in quality else quality.replace('k', '')
        if not kbps.isdigit():
            kbps = '320'
            
        ydl_opts.update({
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': kbps,
            }],
        })
    else:
        # High Quality MP4 Video Options (merging best video + best audio via FFmpeg)
        if '1080' in quality:
            fmt = 'bestvideo[height<=1080]+bestaudio/best[height<=1080]/best'
        elif '720' in quality:
            fmt = 'bestvideo[height<=720]+bestaudio/best[height<=720]/best'
        elif '480' in quality:
            fmt = 'bestvideo[height<=480]+bestaudio/best[height<=480]/best'
        elif '360' in quality:
            fmt = 'bestvideo[height<=360]+bestaudio/best[height<=360]/best'
        else: # Best Available (4K / 2K / 1080p)
            fmt = 'bestvideo+bestaudio/best'

        ydl_opts.update({
            'format': fmt,
            'merge_output_format': 'mp4',
        })

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                info = ydl.extract_info(url, download=True)
            except yt_dlp.utils.DownloadError as error:
                if "HTTP Error 403" not in str(error):
                    raise
                if status_callback:
                    status_callback("Refreshing expired or rejected stream URLs…")
                info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if format_type.upper() == 'MP3':
                base, _ = os.path.splitext(filename)
                filename = base + '.mp3'
            
        if status_callback:
            status_callback("Success! High quality download completed.")
        if done_callback:
            done_callback(filename)
        return filename

    except Exception as e:
        error_msg = str(e)
        if status_callback:
            status_callback(f"Error: {error_msg}")
        if error_callback:
            error_callback(error_msg)
        raise e
