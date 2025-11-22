from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import requests
import os
import time

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = '8555522427:AAE3-_ocACHXLfRzDEo8JCCokRTaORCQSlo'

TELEGRAM_CHAT_IDS = [
    '7617320093',
    '7848774309',
]

UPLOAD_FOLDER = '/home/johnvictorvj61/uploads'
BASE_URL = 'https://johnvictorvj61.pythonanywhere.com'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def send_to_telegram(message):
    for chat_id in TELEGRAM_CHAT_IDS:
        try:
            requests.post(
                f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage',
                json={
                    'chat_id': chat_id,
                    'text': message,
                    'parse_mode': 'HTML'
                },
                timeout=10
            )
        except Exception as e:
            print(f"Telegram error for {chat_id}: {e}")


@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    timestamp = int(time.time())
    safe_name = secure_filename(file.filename)
    filename = f"{timestamp}_{safe_name}"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    file_size = os.path.getsize(filepath)
    size_kb = file_size / 1024

    download_url = f"{BASE_URL}/files/{filename}"

    client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)

    message = f"""📁 <b>New Upload</b>
📄 {file.filename}
💾 {size_kb:.1f} KB
🌐 {client_ip}
⏰ {time.strftime('%Y-%m-%d %H:%M:%S')}
🔗 <a href="{download_url}">Download</a>"""

    send_to_telegram(message)

    return jsonify({
        'success': True,
        'filename': filename,
        'download_url': download_url
    })


@app.route('/files/<filename>')
def download_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route('/')
def home():
    return 'Upload server is running!'
