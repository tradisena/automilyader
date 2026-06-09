import sqlite3
import os

BASE_DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data'))

def get_master_db():
    """Koneksi ke Master DB Aplikasi (Admin & Token global)"""
    master_path = os.path.join(BASE_DATA_DIR, 'database.sqlite')
    conn = sqlite3.connect(master_path)
    conn.row_factory = sqlite3.Row
    return conn

def get_user_db(pemasar_id):
    """Koneksi ke DB Operasional WA & Kontak Pemasar (Sangat sibuk)"""
    user_dir = os.path.join(BASE_DATA_DIR, f'whatsapp_sessions/session_{pemasar_id}')
    if not os.path.exists(user_dir): os.makedirs(user_dir)
        
    db_path = os.path.join(user_dir, 'leads_data.sqlite')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def get_ai_brain_db(pemasar_id):
    """
    [SIAP UNTUK LOCAL/HYBRID AI]
    Koneksi ke DB Memori & Scoring AI terpisah agar tidak mengganggu performa WA Core.
    """
    user_dir = os.path.join(BASE_DATA_DIR, f'whatsapp_sessions/session_{pemasar_id}')
    if not os.path.exists(user_dir): os.makedirs(user_dir)
        
    db_path = os.path.join(user_dir, 'ai_brain.sqlite')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # Inisialisasi tabel memori AI jika belum terbentuk
    _init_ai_brain_tables(conn)
    return conn

def _init_ai_brain_tables(conn):
    """Membuat tabel analisa AI dan memori lokal"""
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ai_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            whatsapp_number TEXT UNIQUE,
            finance_power_score INTEGER,
            target_persona TEXT, -- PNS / Pengusaha / Ulama
            ai_reasoning TEXT,   # Alasan AI memberikan score tersebut
            vector_embeddings BLOB, # Siap untuk Local AI / Vector Search jangka panjang
            last_analyzed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()