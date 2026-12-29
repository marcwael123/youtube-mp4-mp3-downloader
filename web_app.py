import os
import sys
import uuid
import threading
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

from downloader import get_video_info, download_media, open_path

app = Flask(__name__)
CORS(app)

# Store download task statuses
tasks = {}

DEFAULT_DOWNLOAD_DIR = os.path.join(os.path.expanduser('~'), 'Downloads')
if not os.path.exists(DEFAULT_DOWNLOAD_DIR):
    DEFAULT_DOWNLOAD_DIR = os.getcwd()

@app.route('/')
def index():
    return render_template('index.html', default_dir=DEFAULT_DOWNLOAD_DIR)

@app.route('/api/info', methods=['POST'])
def api_info():
    data = request.json or {}
    url = data.get('url', '').strip()
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    try:
        info = get_video_info(url)
        return jsonify(info)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/download', methods=['POST'])
def api_download():
    data = request.json or {}
    url = data.get('url', '').strip()
    format_type = data.get('format', 'MP4')
    quality = data.get('quality', 'Best Available')
    save_path = data.get('save_path', '').strip() or DEFAULT_DOWNLOAD_DIR
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400

    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        'percent': 0,
        'speed': '0 MB/s',
        'eta': '--',
        'downloaded': '0 B',
        'total': '0 B',
        'status': 'Starting download...',
        'completed': False,
        'error': None,
        'filepath': None
    }

    def run_download():
        def on_progress(p):
            tasks[task_id].update({
                'percent': p['percent'],
                'speed': p['speed'],
                'eta': p['eta'],
                'downloaded': p['downloaded'],
                'total': p['total']
            })

        def on_status(msg):
            tasks[task_id]['status'] = msg

        def on_done(filepath):
            tasks[task_id]['completed'] = True
            tasks[task_id]['filepath'] = filepath
            tasks[task_id]['percent'] = 100
            tasks[task_id]['status'] = 'Download Completed!'

        def on_error(err):
            tasks[task_id]['error'] = str(err)
            tasks[task_id]['status'] = f"Error: {err}"

        try:
            download_media(
                url=url,
                format_type=format_type,
                quality=quality,
                save_path=save_path,
                progress_callback=on_progress,
                status_callback=on_status,
                done_callback=on_done,
                error_callback=on_error
            )
        except Exception as e:
            tasks[task_id]['error'] = str(e)

    threading.Thread(target=run_download, daemon=True).start()
    return jsonify({'task_id': task_id})

@app.route('/api/status/<task_id>', methods=['GET'])
def api_status(task_id):
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task)

@app.route('/api/open-folder', methods=['POST'])
def api_open_folder():
    data = request.json or {}
    path = data.get('path', '').strip() or DEFAULT_DOWNLOAD_DIR
    if open_path(path):
        return jsonify({'success': True})
    return jsonify({'error': 'Path does not exist or could not be opened'}), 404

if __name__ == '__main__':
    port = 5000
    print(f"Starting YouTube Downloader Server on http://127.0.0.1:{port}")
    app.run(host='127.0.0.1', port=port, debug=False)
