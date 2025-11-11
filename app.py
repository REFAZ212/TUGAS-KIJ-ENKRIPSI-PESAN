from flask import Flask, render_template_string, request, redirect, url_for
import mysql.connector
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import base64
import hashlib

app = Flask(__name__)

# Konfigurasi Database
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'secure_message_db'
}

# Kunci enkripsi (RAHASIA!)
SECRET_KEY = 'my-super-secret-encryption-key-2024-very-strong'

def get_db_connection():
    """Membuat koneksi ke database"""
    return mysql.connector.connect(**DB_CONFIG)

def encrypt_message(plaintext):
    """Enkripsi pesan menggunakan AES-256-CBC"""
    # Hash secret key menjadi 32 bytes untuk AES-256
    key = hashlib.sha256(SECRET_KEY.encode()).digest()
    
    # Generate IV random
    iv = get_random_bytes(16)
    
    # Buat cipher AES
    cipher = AES.new(key, AES.MODE_CBC, iv)
    
    # Padding plaintext ke kelipatan 16 bytes
    padding_length = 16 - (len(plaintext) % 16)
    padded_plaintext = plaintext + (chr(padding_length) * padding_length)
    
    # Enkripsi
    encrypted = cipher.encrypt(padded_plaintext.encode())
    
    return {
        'encrypted': base64.b64encode(encrypted).decode('utf-8'),
        'iv': base64.b64encode(iv).decode('utf-8')
    }

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Secure Messenger - Enkripsi Pesan</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
            background-color: #000000;
            background-image: 
                linear-gradient(rgba(255, 255, 255, 0.15) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.15) 1px, transparent 1px);
            background-size: 30px 30px;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
            color: #ffffff;
        }
        
        .wrapper {
            background: rgba(20, 20, 35, 0.95);
            border-radius: 24px;
            padding: 50px 40px;
            max-width: 550px;
            width: 100%;
            box-shadow: 0 25px 80px rgba(0, 0, 0, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.08);
            backdrop-filter: blur(10px);
        }
        
        .header {
            text-align: center;
            margin-bottom: 35px;
        }
        
        .icon-lock {
            width: 70px;
            height: 70px;
            margin: 0 auto 15px;
            filter: drop-shadow(0 0 15px rgba(79, 172, 254, 0.5));
        }
        
        h1 {
            font-size: 2.2em;
            margin-bottom: 8px;
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-weight: 700;
        }
        
        .tagline {
            color: #a0a0b8;
            font-size: 0.95em;
            margin-bottom: 20px;
        }
        
        .badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px 20px;
            border-radius: 25px;
            font-size: 0.88em;
            font-weight: 600;
            letter-spacing: 0.5px;
        }
        
        .badge svg {
            width: 16px;
            height: 16px;
        }
        
        .notification {
            padding: 16px 20px;
            border-radius: 12px;
            margin-bottom: 25px;
            animation: fadeInDown 0.4s ease;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .notification svg {
            width: 20px;
            height: 20px;
            flex-shrink: 0;
        }
        
        .notification.success {
            background: rgba(16, 185, 129, 0.15);
            border: 2px solid #10b981;
            color: #34d399;
        }
        
        .notification.error {
            background: rgba(239, 68, 68, 0.15);
            border: 2px solid #ef4444;
            color: #f87171;
        }
        
        .input-group {
            margin-bottom: 28px;
        }
        
        label {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 12px;
            color: #4facfe;
            font-weight: 600;
            font-size: 1.05em;
        }
        
        label svg {
            width: 18px;
            height: 18px;
        }
        
        textarea {
            width: 100%;
            padding: 18px 20px;
            background: rgba(15, 15, 25, 0.9);
            border: 2px solid rgba(79, 172, 254, 0.25);
            border-radius: 14px;
            color: #ffffff;
            font-size: 16px;
            font-family: inherit;
            resize: vertical;
            min-height: 140px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        textarea::placeholder {
            color: #6b7280;
        }
        
        textarea:focus {
            outline: none;
            border-color: #4facfe;
            box-shadow: 0 0 0 4px rgba(79, 172, 254, 0.15);
            background: rgba(15, 15, 25, 1);
        }
        
        .btn-submit {
            width: 100%;
            padding: 18px;
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            border: none;
            border-radius: 14px;
            font-size: 17px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            text-transform: uppercase;
            letter-spacing: 1.2px;
            box-shadow: 0 10px 25px rgba(79, 172, 254, 0.3);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
        }
        
        .btn-submit svg {
            width: 20px;
            height: 20px;
        }
        
        .btn-submit:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 35px rgba(79, 172, 254, 0.5);
        }
        
        .btn-submit:active {
            transform: translateY(-1px);
        }
        
        @keyframes fadeInDown {
            from {
                opacity: 0;
                transform: translateY(-15px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .footer-info {
            text-align: center;
            margin-top: 30px;
            padding-top: 25px;
            border-top: 1px solid rgba(255, 255, 255, 0.08);
            color: #6b7280;
            font-size: 0.88em;
        }
        
        .footer-info-content {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }
        
        .footer-info svg {
            width: 16px;
            height: 16px;
        }
        
        .tech-stack {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(79, 172, 254, 0.1);
            padding: 6px 14px;
            border-radius: 15px;
            font-size: 0.85em;
            color: #4facfe;
            margin-top: 10px;
        }
        
        .tech-stack svg {
            width: 14px;
            height: 14px;
        }
    </style>
</head>
<body>
    <div class="wrapper">
        <div class="header">
            <svg class="icon-lock" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="5" y="11" width="14" height="10" rx="2" stroke="url(#gradient1)" stroke-width="2"/>
                <path d="M8 11V7C8 4.79086 9.79086 3 12 3C14.2091 3 16 4.79086 16 7V11" stroke="url(#gradient1)" stroke-width="2" stroke-linecap="round"/>
                <circle cx="12" cy="15" r="1.5" fill="url(#gradient1)"/>
                <line x1="12" y1="16.5" x2="12" y2="18" stroke="url(#gradient1)" stroke-width="1.5" stroke-linecap="round"/>
                <defs>
                    <linearGradient id="gradient1" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" style="stop-color:#4facfe;stop-opacity:1" />
                        <stop offset="100%" style="stop-color:#00f2fe;stop-opacity:1" />
                    </linearGradient>
                </defs>
            </svg>
            <h1>Secure Messenger</h1>
            <p class="tagline">Enkripsi pesan Anda dengan teknologi AES-256</p>
            <span class="badge">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="currentColor" stroke-width="2"/>
                    <path d="M9 12L11 14L15 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                AES-256-CBC ENCRYPTION
            </span>
        </div>
        
        {% if notification %}
            <div class="notification {{ notification_type }}">
                {% if notification_type == 'success' %}
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="currentColor" stroke-width="2"/>
                    <path d="M8 12L11 15L16 9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                {% else %}
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                    <path d="M12 8V12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    <circle cx="12" cy="16" r="1" fill="currentColor"/>
                </svg>
                {% endif %}
                <span>{{ notification }}</span>
            </div>
        {% endif %}
        
        <form method="POST" action="/">
            <div class="input-group">
                <label for="message">
                    <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M3 8L10.89 13.26C11.2187 13.4793 11.6049 13.5963 12 13.5963C12.3951 13.5963 12.7813 13.4793 13.11 13.26L21 8M5 19H19C19.5304 19 20.0391 18.7893 20.4142 18.4142C20.7893 18.0391 21 17.5304 21 17V7C21 6.46957 20.7893 5.96086 20.4142 5.58579C20.0391 5.21071 19.5304 5 19 5H5C4.46957 5 3.96086 5.21071 3.58579 5.58579C3.21071 5.96086 3 6.46957 3 7V17C3 17.5304 3.21071 18.0391 3.58579 18.4142C3.96086 18.7893 4.46957 19 5 19Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                    Pesan Rahasia Anda
                </label>
                <textarea 
                    name="message" 
                    id="message" 
                    placeholder="Tulis pesan rahasia Anda di sini..."
                    required
                    autofocus
                ></textarea>
            </div>
            <button type="submit" class="btn-submit">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="5" y="11" width="14" height="10" rx="2" stroke="currentColor" stroke-width="2"/>
                    <path d="M8 11V7C8 4.79086 9.79086 3 12 3C14.2091 3 16 4.79086 16 7V11" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                Enkripsi & Simpan
            </button>
        </form>
        
        <div class="footer-info">
            <div class="footer-info-content">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M19 21H5C3.89543 21 3 20.1046 3 19V5C3 3.89543 3.89543 3 5 3H13L21 11V19C21 20.1046 20.1046 21 19 21Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M13 3V9C13 9.55228 13.4477 10 14 10H21" stroke="currentColor" stroke-width="2"/>
                </svg>
                Pesan tersimpan terenkripsi di database
            </div>
            <div class="tech-stack">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M17.25 6.75L22.5 12L17.25 17.25M6.75 17.25L1.5 12L6.75 6.75M14.25 3.75L9.75 20.25" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                Python Flask + MySQL
            </div>
        </div>
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def index():
    notification = None
    notification_type = None
    
    if request.method == 'POST':
        message = request.form.get('message', '').strip()
        
        if message:
            try:
                # Enkripsi pesan
                result = encrypt_message(message)
                
                # Simpan ke database
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO messages (encrypted_message, iv_key) VALUES (%s, %s)",
                    (result['encrypted'], result['iv'])
                )
                conn.commit()
                cursor.close()
                conn.close()
                
                notification = "Pesan berhasil dienkripsi dan disimpan dengan aman!"
                notification_type = "success"
            except Exception as e:
                notification = f"Terjadi kesalahan: {str(e)}"
                notification_type = "error"
        else:
            notification = "Pesan tidak boleh kosong!"
            notification_type = "error"
    
    return render_template_string(
        HTML_TEMPLATE,
        notification=notification,
        notification_type=notification_type
    )

if __name__ == '__main__':
    print("\n🚀 Server berjalan di: http://localhost:5000")
    print("📌 Tekan CTRL+C untuk menghentikan server\n")
    app.run(debug=True, host='0.0.0.0', port=5000)