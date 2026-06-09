from playwright.sync_api import sync_playwright
import time
import re

def sanitize_number(phone_number):
    clean_num = re.sub(r'\D', '', str(phone_number))
    if clean_num.startswith('628'):
        return clean_num[2:]
    elif clean_num.startswith('08'):
        return clean_num[1:]
    return clean_num

def scrape_getcontact_tags(phone_number):
    target_digits = sanitize_number(phone_number)
    print(f"[*] Memulai Engine Getcontact (V16 - hn-search Mode) untuk nomor: {target_digits}...")

    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            default_context = browser.contexts[0]
            
            page = None
            for p_tab in default_context.pages:
                if "getcontact.com" in p_tab.url:
                    page = p_tab
                    break
            
            if not page:
                print("[!] Membuka tab Getcontact baru...")
                page = default_context.new_page()
                page.goto("https://web.getcontact.com", wait_until="domcontentloaded")
            
            # ==============================================================
            # EKSEKUSI KLIK MENGGUNAKAN KELAS ASLI (.hn-search)
            # ==============================================================
            search_input = page.locator('#numberInput').first
            
            if not search_input.is_visible():
                print("[!] Kolom tersembunyi. Menggunakan class '.hn-search' hasil temuan Anda...")
                
                # Karena class-nya sudah valid, injeksi JS murni pasti 100% bekerja dan anti tertimpa CMD
                js_click = """
                () => {
                    let btn = document.querySelector('.hn-search');
                    if (btn) {
                        btn.click();
                        return "SUKSES";
                    }
                    return "GAGAL";
                }
                """
                click_status = page.evaluate(js_click)
                print(f"[+] Status Klik Kaca Pembesar: {click_status}")
                time.sleep(1.5) # Tunggu animasi kolom keluar

            # ==============================================================
            # POIN 1 & 2: Eksekusi Ketik
            # ==============================================================
            if not search_input.is_visible():
                print("[X] Kolom pencarian masih tidak terlihat.")
                return []

            print("[+] Kolom pencarian siap. Memasukkan nomor...")
            search_input.evaluate('el => el.focus()')
            search_input.fill("")
            
            print(f"[*] Mengetik nomor {target_digits}...")
            search_input.press_sequentially(target_digits, delay=100)
            time.sleep(0.5)

            print("[*] Menekan tombol Enter...")
            search_input.press("Enter")
                
            # ==============================================================
            # SISTEM ANTI-POPUP (Mendeteksi "Nomor ini tidak valid")
            # ==============================================================
            print("[*] Menunggu respon web / mendeteksi popup error (2 detik)...")
            time.sleep(2)
            
            # Cek apakah ada popup nomor tidak valid seperti di layar Anda
            invalid_popup = page.locator('text="Nomor ini tidak valid."').first
            if invalid_popup.is_visible():
                print("[X] PERINGATAN: Getcontact menolak nomor ini (Nomor Tidak Valid)!")
                print("[*] Mengeklik tombol 'Ok' untuk menutup popup...")
                # Klik tombol Ok berwarna biru
                page.locator('button:has-text("Ok")').first.click(force=True)
                time.sleep(1)
                
                # Reset UI dengan klik logo agar tidak error untuk pencarian berikutnya
                page.evaluate('document.querySelector("a[href=\'/\']").click()')
                return []

            time.sleep(3) # Lanjutkan sisa waktu tunggu render normal jika nomor valid

            # ==============================================================
            # EXPAND MODAL TAG & SEDOT DATA
            # ==============================================================
            print("[*] Menyuntikkan JavaScript untuk membuka Modal Tag...")
            js_injector = """
            () => {
                let btnCollapse = document.querySelector('a[data-target="#tagList"]');
                if (btnCollapse) { btnCollapse.click(); return "Target 1 (data-target) diklik."; }
                
                let allElements = document.querySelectorAll('div, span, button, a');
                for (let el of allElements) {
                    if (el.textContent && el.textContent.includes('Penanda Lainnya') && el.offsetHeight > 0) {
                        el.click(); return "Target 2 (Pencarian Teks JS) diklik.";
                    }
                }
                return "Info: Tombol tidak ditemukan.";
            }
            """
            page.evaluate(js_injector)
            time.sleep(3)

            print("[*] Menyedot data tag secara presisi...")
            tags_js = """
            () => {
                let elements = document.querySelectorAll('#tagList div, #tagList span, div[class*="tag"]');
                let results = [];
                for (let el of elements) {
                    if (el.children.length === 0 && el.textContent) {
                        let text = el.textContent.trim();
                        if (text.length > 2 && !text.includes("Penanda") && !results.includes(text)) {
                            results.push(text);
                        }
                    }
                }
                return results;
            }
            """
            extracted_tags = page.evaluate(tags_js)
            
            # ==============================================================
            # AUTO RESET KE HOME
            # ==============================================================
            print("\n[*] Data sukses disedot! Jeda 2 detik sebelum kembali ke Home...")
            time.sleep(2)
            print("[*] Mengembalikan posisi layar ke halaman utama (Home)...")
            
            js_go_home = """
            () => {
                let logo = document.querySelector('a[href="/"]');
                if (logo) { logo.click(); return "Navigasi via Klik Logo."; }
                window.location.href = "https://web.getcontact.com";
                return "Navigasi via JS Redirect.";
            }
            """
            home_status = page.evaluate(js_go_home)
            print(f"[+] Status Reset: {home_status}")
            time.sleep(2)
            
            return extracted_tags
            
        except Exception as e:
            print(f"[X] Terjadi error fatal: {e}")
            return []

if __name__ == "__main__":
    print("=== TEST ENGINE GETCONTACT READER ===")
    
    # Tes dengan nomor H. Aminah
    hasil = scrape_getcontact_tags("08115568899")
    
    print(f"\n[+] HASIL AKHIR: BERHASIL MENGAMBIL {len(hasil)} TAGS!")
    print("=" * 40)
    for tag in hasil[:10]: 
        print(f"🏷️ {tag}")
    print("=" * 40)
    
    input("\n[PAUSED] Selesai. Tekan tombol ENTER untuk menutup layar ini...")