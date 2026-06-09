// ============================================================
// routes/index.js
// ============================================================
const express = require('express');
const router = express.Router();
const waCtrl = require('../controllers/waCtrl');

// GET  /api/wa/sessions              → list semua sesi aktif
router.get('/sessions', waCtrl.listSessions);

// GET  /api/wa/status/:sessionName   → status sesi + QR jika belum login
router.get('/status/:sessionName', waCtrl.getSessionStatus);

// POST /api/wa/send                  → kirim pesan teks
router.post('/send', waCtrl.sendMessage);

// GET  /api/wa/contacts/:sessionName → ambil daftar kontak
router.get('/contacts/:sessionName', waCtrl.getContacts);

// DELETE /api/wa/logout/:sessionName → logout & hapus sesi
router.delete('/logout/:sessionName', waCtrl.logoutSession);

module.exports = router;