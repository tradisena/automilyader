import requests
import sqlite3
import os

def sync_contacts_to_db(session_name, db_path, table_name):
    # Menembak endpoint getContacts yang barusan kita cek di index.js
    url = f"http://localhost:3000/api/wa/contacts/{session_name}"
    
    print(f"[*] Menarik data kontak dari WhatsApp API (Sesi: {session_name})...")
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            contacts = data.get("data", [])
            total = data.get("total", 0)
            
            print(f"[+] Ditemukan {total} kontak di memori WhatsApp. Membuka database...")
            
            if total == 0:
                print("[!] Info: WhatsApp masih menyinkronkan kontak ke RAM, atau memang tidak ada kontak.")
                print("[!] Coba tunggu 10 detik lalu jalankan kembali script ini.")
                return
            
            # Memastikan folder database-nya ada
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Membuat tabel sesuai nama pemasar (pemasar01) jika belum ada
            cursor.execute(f'''
                CREATE TABLE IF NOT EXISTS {table_name} (
                    no_wa TEXT PRIMARY KEY,
                    nama TEXT,
                    tag_getcontact TEXT,
                    skor_ai INTEGER,
                    status TEXT
                )
            ''')
            
            inserted = 0
            # Memasukkan data ke database secara massal
            for c in contacts:
                no_wa = c['id']
                nama = c['name']
                
                try:
                    # INSERT OR IGNORE agar jika nomor sudah terdaftar, tidak memicu error duplikat database
                    cursor.execute(f"INSERT OR IGNORE INTO {table_name} (no_wa, nama, status) VALUES (?, ?, ?)", 
                                   (no_wa, nama, 'NEW'))
                    if cursor.rowcount > 0:
                        inserted += 1
                except Exception as db_err:
                    print(f"[X] Gagal memasukkan nomor {no_wa}: {db_err}")
                    
            conn.commit()
            conn.close()
            
            print(f"[+] SELESAI: {inserted} data kontak BARU berhasil dimasukkan ke tabel '{table_name}'!")
        else:
            print(f"[X] Gagal menarik kontak! Status: {response.status_code}, Detail: {response.text}")
    except Exception as e:
        print(f"[X] Koneksi ke Microservice Node.js Gagal: {e}")

if __name__ == "__main__":
    print("=== ENGINE SYNC CONTACTS WHATSAPP ===")
    
    # Path absolut menuju brankas database Anda
    DB_FILE = r"C:\project\automilyader\data\database\db_admin.sqlite" 
    
    # Eksekusi sinkronisasi!
    sync_contacts_to_db(session_name="pemasar01", db_path=DB_FILE, table_name="pemasar01")