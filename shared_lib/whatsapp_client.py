import requests
import json

def send_whatsapp_message(session_name, number, message):
    """
    Fungsi kurir untuk menembak API Node.js Lokal (Port 3000)
    agar mengirimkan pesan WhatsApp secara otomatis.
    """
    url = "http://localhost:3000/api/wa/send"
    
    # Bungkus data sesuai format yang diminta oleh waCtrl.js
    payload = {
        "sessionName": session_name,
        "number": number,
        "message": message
    }
    
    headers = {
        "Content-Type": "application/json"
    }

    try:
        # Tembak API Node.js
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"[+] API Node.js Response: {result['message']}")
            return True
        else:
            print(f"[X] Gagal mengirim! Kode Status: {response.status_code}, Detail: {response.text}")
            return False
            
    except Exception as e:
        print(f"[X] Koneksi ke Microservice Node.js Gagal: {e}")
        return False

if __name__ == "__main__":
    print("=== TEST ENGINE WHATSAPP SENDER ===")
    
    # Target uji coba sesuai instruksi Anda
    sesi = "pemasar01"
    nomor_tujuan = "085796965997"
    pesan_teks = "Assalamualaikum suamiku,,"
    
    print(f"[*] Memerintahkan Node.js mengirim pesan ke {nomor_tujuan} via sesi '{sesi}'...")
    send_whatsapp_message(sesi, nomor_tujuan, pesan_teks)