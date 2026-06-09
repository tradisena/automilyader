import os
import requests
from flask import Flask, render_template, request, jsonify, Response
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# ============================================================
# KONFIGURASI
# Nilai diambil dari .env — jangan hardcode di sini
# ============================================================
WA_SERVICE_URL = os.getenv('WA_SERVICE_URL', 'http://localhost:3001/api/wa')
WA_API_KEY     = os.getenv('WA_API_KEY', '')
APP_SECRET_KEY = os.getenv('APP_SECRET_KEY', 'ganti-ini-dengan-secret-panjang')

app.secret_key = APP_SECRET_KEY

# ============================================================
# HALAMAN — serve 9 template HTML user
# ============================================================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/device')
def device():
    return render_template('device.html')

@app.route('/pesan')
def pesan():
    return render_template('pesan.html')

@app.route('/broadcast')
def broadcast():
    return render_template('broadcast.html')

@app.route('/kontak')
def kontak():
    return render_template('kontak.html')

@app.route('/automation')
def automation():
    return render_template('automation.html')

@app.route('/akun')
def akun():
    return render_template('akun.html')

@app.route('/maps-scraper')
def maps_scraper():
    return render_template('maps-scraper.html')

@app.route('/landing-page')
def landing_page():
    return render_template('landing-page.html')

# ============================================================
# PROXY — forward semua /proxy/wa/* ke WA service
# API Key disimpan di server, TIDAK pernah sampai ke browser
#
# Contoh:
#   Frontend hit  : POST /proxy/wa/send
#   Flask forward : POST http://localhost:3001/api/wa/send
#                   + header x-api-key otomatis ditambahkan
# ============================================================
@app.route('/proxy/wa/', defaults={'wa_path': ''}, methods=['GET', 'POST', 'DELETE', 'PUT'])
@app.route('/proxy/wa/<path:wa_path>',             methods=['GET', 'POST', 'DELETE', 'PUT'])
def proxy_wa(wa_path):
    # Bangun URL tujuan
    target_url = f"{WA_SERVICE_URL}/{wa_path}"

    # Siapkan headers — inject API Key, teruskan Content-Type dari client
    headers = {
        'x-api-key':    WA_API_KEY,
        'Content-Type': request.headers.get('Content-Type', 'application/json'),
    }

    # Teruskan query string jika ada (misal ?foo=bar)
    params = request.args.to_dict()

    try:
        resp = requests.request(
            method  = request.method,
            url     = target_url,
            headers = headers,
            params  = params,
            json    = request.get_json(silent=True),  # body JSON jika ada
            timeout = 15
        )

        # Kembalikan response dari WA service ke frontend
        return Response(
            response = resp.content,
            status   = resp.status_code,
            mimetype = resp.headers.get('Content-Type', 'application/json')
        )

    except requests.exceptions.ConnectionError:
        return jsonify({
            'success': False,
            'message': 'WA Service tidak bisa dijangkau. Pastikan service berjalan.'
        }), 503

    except requests.exceptions.Timeout:
        return jsonify({
            'success': False,
            'message': 'WA Service timeout. Coba lagi.'
        }), 504

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Proxy error: {str(e)}'
        }), 500

# ============================================================
# HEALTH CHECK — untuk monitoring / docker healthcheck
# ============================================================
@app.route('/health')
def health():
    # Cek koneksi ke WA service sekalian
    wa_status = 'unknown'
    try:
        r = requests.get(
            f"{WA_SERVICE_URL.replace('/api/wa', '')}/health",
            timeout=3
        )
        wa_status = 'ok' if r.status_code == 200 else 'error'
    except:
        wa_status = 'unreachable'

    return jsonify({
        'status':     'ok',
        'service':    'domain_app',
        'port':       8010,
        'wa_service': wa_status
    })

# ============================================================
# 404 HANDLER
# ============================================================
@app.errorhandler(404)
def not_found(e):
    return render_template('index.html'), 404

# ============================================================
# RUN
# ============================================================
if __name__ == '__main__':
    port  = int(os.getenv('PORT', 8010))
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'

    print(f"{'='*45}")
    print(f"  domain_app — Auto Milyader")
    print(f"  Port  : {port}")
    print(f"  Debug : {debug}")
    print(f"  WA    : {WA_SERVICE_URL}")
    print(f"{'='*45}")

    app.run(host='0.0.0.0', port=port, debug=debug)