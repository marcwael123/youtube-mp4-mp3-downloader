import os
import zipfile

def zip_project():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    zip_path = os.path.join(project_dir, "youtube_downloader.zip")

    exclude_dirs = {'__pycache__', '.git', '.venv', 'venv'}
    exclude_files = {'youtube_downloader.zip', '.win_setup_done', '.mac_setup_done', '.DS_Store', 'Thumbs.db'}
    exclude_exts = {'.pyc', '.mp4', '.mp3', '.part', '.webm', '.m4a', '.mkv', '.ytdl', '.tmp'}

    packed_count = 0
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(project_dir):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for file in files:
                _, ext = os.path.splitext(file.lower())
                if file in exclude_files or ext in exclude_exts or file.endswith('.part'):
                    continue
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, project_dir)

                # Read file data
                with open(file_path, 'rb') as f:
                    data = f.read()

                # Build ZipInfo with Unix permissions preserved for macOS
                zinfo = zipfile.ZipInfo.from_file(file_path, arcname)
                if file.endswith('.command') or file.endswith('.sh'):
                    zinfo.create_system = 3  # Unix
                    zinfo.external_attr = 0o100755 << 16  # -rwxr-xr-x

                zipf.writestr(zinfo, data, compress_type=zipfile.ZIP_DEFLATED)
                packed_count += 1

    zip_size_kb = os.path.getsize(zip_path) / 1024
    print(f"[OK] Packed {packed_count} files into '{zip_path}' ({zip_size_kb:.1f} KB)")

if __name__ == "__main__":
    zip_project()

