// ============================================================
// controllers/waCtrl.js
// ============================================================
const { default: makeWASocket, useMultiFileAuthState, DisconnectReason } = require('@whiskeysockets/baileys');
const pino = require('pino');
const QRCode = require('qrcode');
const path = require('path');
const fs = require('fs');

const sessions = {};

// ============================================================
// ROOT PROJECT = folder tempat app.js berada
// ============================================================
const PROJECT_ROOT = path.join(__dirname, '..');
const SESSIONS_DIR = path.join(PROJECT_ROOT, 'data', 'whatsapp_sessions');

if (!fs.existsSync(SESSIONS_DIR)) {
    fs.mkdirSync(SESSIONS_DIR, { recursive: true });
    console.log(`[+] Folder sessions dibuat: ${SESSIONS_DIR}`);
}

// ============================================================
// HELPER
// ============================================================
function getContactsFile(sessionName) {
    return path.join(SESSIONS_DIR, `session_${sessionName}`, 'contacts.json');
}

function getAuthFolder(sessionName) {
    return path.join(SESSIONS_DIR, `session_${sessionName}`, 'auth_info');
}

function saveContacts(sessionName, newContacts) {
    const file = getContactsFile(sessionName);
    let contacts = {};

    if (fs.existsSync(file)) {
        try { contacts = JSON.parse(fs.readFileSync(file, 'utf8')); } catch(e) {}
    }

    let updated = false;
    for (const c of newContacts) {
        if (c.id !== 'status@broadcast' && c.id.endsWith('@s.whatsapp.net')) {
            contacts[c.id] = c.name || c.notify || 'Tanpa Nama';
            updated = true;
        }
    }

    if (updated) {
        fs.writeFileSync(file, JSON.stringify(contacts, null, 2));
    }
}

// ============================================================
// CORE: BUAT / RESTART SESSION BAILEYS
// ============================================================
async function createSession(sessionName) {
    const authFolder = getAuthFolder(sessionName);

    if (!fs.existsSync(authFolder)) {
        fs.mkdirSync(authFolder, { recursive: true });
    }

    const { state, saveCreds } = await useMultiFileAuthState(authFolder);

    const sock = makeWASocket({
        auth: state,
        printQRInTerminal: true,
        logger: pino({ level: 'silent' }),
        browser: ['AutoMilyader', 'Chrome', '1.0.0']
    });

    sessions[sessionName] = {
        sock,
        status: 'connecting',
        qr: null,
        connectedAt: null
    };

    sock.ev.on('creds.update', saveCreds);

    sock.ev.on('messaging-history.set', ({ contacts }) => {
        console.log(`[*] Sesi ${sessionName}: Menyedot ${contacts.length} kontak...`);
        saveContacts(sessionName, contacts);
    });

    sock.ev.on('contacts.upsert', (contacts) => {
        saveContacts(sessionName, contacts);
    });

    sock.ev.on('connection.update', async (update) => {
        const { connection, lastDisconnect, qr } = update;

        if (qr) {
            console.log(`[*] Sesi ${sessionName}: QR Code siap di-scan...`);
            sessions[sessionName].status = 'qr';
            sessions[sessionName].qr = await QRCode.toDataURL(qr);
        }

        if (connection === 'close') {
            const shouldReconnect = lastDisconnect?.error?.output?.statusCode !== DisconnectReason.loggedOut;
            console.log(`[!] Sesi ${sessionName} terputus. Reconnect: ${shouldReconnect}`);

            if (shouldReconnect) {
                createSession(sessionName);
            } else {
                sessions[sessionName].status = 'logged_out';
                sessions[sessionName].qr = null;
                fs.rmSync(authFolder, { recursive: true, force: true });
                console.log(`[X] Sesi ${sessionName} LOGGED OUT.`);
            }
        } else if (connection === 'open') {
            console.log(`[+] Sesi ${sessionName} BERHASIL TERHUBUNG!`);
            sessions[sessionName].status = 'connected';
            sessions[sessionName].qr = null;
            sessions[sessionName].connectedAt = new Date().toISOString();
        }
    });
}

// ============================================================
// ENDPOINT 1: GET /api/wa/status/:sessionName
// ============================================================
exports.getSessionStatus = async (req, res) => {
    const { sessionName } = req.params;

    if (!sessions[sessionName]) {
        await createSession(sessionName);
        return res.status(200).json({
            success: true,
            status: 'connecting',
            qr: null,
            message: 'Sesi baru dimulai, panggil endpoint ini lagi untuk mendapatkan QR.'
        });
    }

    res.status(200).json({
        success: true,
        status: sessions[sessionName].status,
        qr: sessions[sessionName].qr,
        connectedAt: sessions[sessionName].connectedAt
    });
};

// ============================================================
// ENDPOINT 2: POST /api/wa/send
// Body JSON: { sessionName, number, message }
// ============================================================
exports.sendMessage = async (req, res) => {
    const { sessionName, number, message } = req.body;

    if (!sessionName || !number || !message) {
        return res.status(400).json({
            success: false,
            message: 'Field sessionName, number, dan message wajib diisi.'
        });
    }

    if (!sessions[sessionName] || sessions[sessionName].status !== 'connected') {
        return res.status(400).json({
            success: false,
            message: `Sesi '${sessionName}' belum terhubung. Status: ${sessions[sessionName]?.status || 'tidak ada'}`
        });
    }

    try {
        let formattedNumber = number.replace(/\D/g, '');
        if (formattedNumber.startsWith('0')) formattedNumber = '62' + formattedNumber.substring(1);
        const jid = `${formattedNumber}@s.whatsapp.net`;

        await sessions[sessionName].sock.sendMessage(jid, { text: message });
        res.status(200).json({ success: true, message: 'Pesan berhasil dikirim!' });
    } catch (error) {
        console.error('[!] Error sendMessage:', error);
        res.status(500).json({ success: false, error: error.message });
    }
};

// ============================================================
// ENDPOINT 3: GET /api/wa/contacts/:sessionName
// ============================================================
exports.getContacts = async (req, res) => {
    const { sessionName } = req.params;

    try {
        const file = getContactsFile(sessionName);

        if (!fs.existsSync(file)) {
            return res.status(200).json({
                success: true, total: 0, data: [],
                message: 'Belum ada kontak tersimpan untuk sesi ini.'
            });
        }

        const rawContacts = JSON.parse(fs.readFileSync(file, 'utf8'));
        const contactList = Object.keys(rawContacts).map(id => ({
            id: id.split('@')[0],
            name: rawContacts[id]
        }));

        res.status(200).json({ success: true, total: contactList.length, data: contactList });
    } catch (error) {
        console.error('[!] Error getContacts:', error);
        res.status(500).json({ success: false, error: error.message });
    }
};

// ============================================================
// ENDPOINT 4: DELETE /api/wa/logout/:sessionName
// ============================================================
exports.logoutSession = async (req, res) => {
    const { sessionName } = req.params;

    if (!sessions[sessionName]) {
        return res.status(404).json({ success: false, message: `Sesi '${sessionName}' tidak ditemukan.` });
    }

    try {
        await sessions[sessionName].sock.logout();
    } catch (e) {}

    delete sessions[sessionName];

    const authFolder = getAuthFolder(sessionName);
    if (fs.existsSync(authFolder)) {
        fs.rmSync(authFolder, { recursive: true, force: true });
    }

    console.log(`[X] Sesi ${sessionName} berhasil di-logout.`);
    res.status(200).json({ success: true, message: `Sesi '${sessionName}' berhasil di-logout.` });
};

// ============================================================
// ENDPOINT 5: GET /api/wa/sessions
// ============================================================
exports.listSessions = (req, res) => {
    const list = Object.keys(sessions).map(name => ({
        sessionName: name,
        status: sessions[name].status,
        connectedAt: sessions[name].connectedAt
    }));

    res.status(200).json({
        success: true,
        total: list.length,
        sessions: list
    });
};