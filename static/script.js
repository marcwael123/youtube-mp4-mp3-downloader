let currentFormat = 'MP4';
let activeTaskId = null;
let pollTimer = null;

const mp4Qualities = [
    "Best Available (Up to 4K)",
    "1080p Full HD",
    "720p HD",
    "480p SD",
    "360p Low"
];

const mp3Qualities = [
    "320 kbps (Best Quality)",
    "256 kbps (High Quality)",
    "192 kbps (Medium Quality)",
    "128 kbps (Standard Quality)"
];

document.addEventListener('DOMContentLoaded', () => {
    updateQualityOptions();
});

function selectFormat(fmt) {
    currentFormat = fmt;
    document.getElementById('btnFmtMP4').classList.toggle('active', fmt === 'MP4');
    document.getElementById('btnFmtMP3').classList.toggle('active', fmt === 'MP3');
    updateQualityOptions();
}

function updateQualityOptions() {
    const select = document.getElementById('qualitySelect');
    select.innerHTML = '';
    const list = currentFormat === 'MP4' ? mp4Qualities : mp3Qualities;
    
    list.forEach(q => {
        const opt = document.createElement('option');
        opt.value = q;
        opt.textContent = q;
        select.appendChild(opt);
    });
}

async function fetchInfo() {
    const url = document.getElementById('urlInput').value.trim();
    if (!url) {
        alert('Please enter a YouTube link.');
        return;
    }

    const fetchBtnText = document.getElementById('fetchBtnText');
    const fetchSpinner = document.getElementById('fetchSpinner');
    const videoCard = document.getElementById('videoCard');

    fetchBtnText.classList.add('hidden');
    fetchSpinner.classList.remove('hidden');

    try {
        const response = await fetch('/api/info', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Failed to fetch details');
        }

        document.getElementById('videoTitle').textContent = data.title || 'YouTube Video';
        document.getElementById('videoChannel').textContent = `📺 ${data.channel || 'Channel'}`;
        document.getElementById('videoDuration').textContent = `⏱️ ${data.duration || '00:00'}`;
        
        if (data.thumbnail) {
            document.getElementById('videoThumb').src = data.thumbnail;
        }

        videoCard.classList.remove('hidden');
    } catch (err) {
        alert(`Error: ${err.message}`);
    } finally {
        fetchBtnText.classList.remove('hidden');
        fetchSpinner.classList.add('hidden');
    }
}

async function startDownload() {
    const url = document.getElementById('urlInput').value.trim();
    if (!url) {
        alert('Please enter a YouTube link.');
        return;
    }

    const quality = document.getElementById('qualitySelect').value;
    const save_path = document.getElementById('savePathInput').value.trim();

    const downloadBtn = document.getElementById('downloadBtn');
    const progressBox = document.getElementById('progressBox');

    downloadBtn.disabled = true;
    downloadBtn.textContent = '⏳ STARTING DOWNLOAD...';
    progressBox.classList.remove('hidden');

    try {
        const response = await fetch('/api/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url,
                format: currentFormat,
                quality,
                save_path
            })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Download failed');
        }

        activeTaskId = data.task_id;
        pollProgress();
    } catch (err) {
        alert(`Download error: ${err.message}`);
        downloadBtn.disabled = false;
        downloadBtn.textContent = '⬇️ RETRY DOWNLOAD';
    }
}

function pollProgress() {
    if (!activeTaskId) return;

    if (pollTimer) clearInterval(pollTimer);

    pollTimer = setInterval(async () => {
        try {
            const response = await fetch(`/api/status/${activeTaskId}`);
            const data = await response.json();

            if (response.ok) {
                const percent = Math.min(data.percent || 0, 100);
                document.getElementById('progressBar').style.width = `${percent}%`;
                document.getElementById('percentText').textContent = `${percent.toFixed(1)}%`;
                document.getElementById('statusText').textContent = data.status || 'Downloading...';
                
                document.getElementById('metricsText').textContent = 
                    `Speed: ${data.speed || '--'} | Size: ${data.downloaded || '0'} / ${data.total || '0'} | ETA: ${data.eta || '--'}`;

                if (data.completed) {
                    clearInterval(pollTimer);
                    const downloadBtn = document.getElementById('downloadBtn');
                    downloadBtn.disabled = false;
                    downloadBtn.textContent = '🎉 DOWNLOAD AGAIN';
                    document.getElementById('statusText').textContent = '🎉 Download Complete!';
                } else if (data.error) {
                    clearInterval(pollTimer);
                    const downloadBtn = document.getElementById('downloadBtn');
                    downloadBtn.disabled = false;
                    downloadBtn.textContent = '❌ RETRY DOWNLOAD';
                    document.getElementById('statusText').textContent = `Failed: ${data.error}`;
                }
            }
        } catch (err) {
            console.error('Progress error:', err);
        }
    }, 800);
}

async function openFolder() {
    const path = document.getElementById('savePathInput').value.trim();
    try {
        await fetch('/api/open-folder', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ path })
        });
    } catch (err) {
        console.error('Open folder error:', err);
    }
}
