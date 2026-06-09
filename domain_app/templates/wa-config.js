// ============================================================
// wa-config.js — Konfigurasi Global WA API Service
// Include file ini di semua halaman HTML
// ============================================================
const WA_CONFIG = {
    BASE_URL: 'http://localhost:3001',
    API_KEY: 'automilyader-wa-secret-2024',
    DEFAULT_SESSION: 'utama'
};

const WA_HEADERS = {
    'Content-Type': 'application/json',
    'x-api-key': WA_CONFIG.API_KEY
};

async function waFetch(path, options = {}) {
    const res = await fetch(WA_CONFIG.BASE_URL + path, {
        ...options,
        headers: { ...WA_HEADERS, ...(options.headers || {}) }
    });
    return res.json();
}