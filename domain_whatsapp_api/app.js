require('dotenv').config();

// ============================================================
// PENANGKAP ERROR GLOBAL (TAMBAHKAN INI DI BAGIAN ATAS APP.JS)
// ============================================================
process.on('uncaughtException', (err) => {
    console.error('\n🚨 [FATAL ERROR] Aplikasi Crash (Uncaught Exception):');
    console.error(err);
});

process.on('unhandledRejection', (reason, promise) => {
    console.error('\n🚨 [FATAL ERROR] Promise Gagal (Unhandled Rejection):');
    console.error(reason);
});
// ============================================================

const express = require('express');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// -- (BIARKAN ROUTE BAWAAN ANDA DI SINI) --
// const routes = require('./routes/index');
// app.use('/', routes);

app.listen(PORT, () => {
    console.log('========================================');
    console.log(` ${process.env.SERVICE_NAME || 'WhatsApp-API-Service'}`);
    console.log(` Port  : ${PORT}`);
    console.log(` Health: http://localhost:${PORT}/health`);
    console.log('========================================');
    console.log(' Endpoints:');
    console.log('  GET    /api/wa/sessions');
    console.log('  GET    /api/wa/status/:sessionName');
    console.log('  POST   /api/wa/send');
    console.log('  GET    /api/wa/contacts/:sessionName');
    console.log('  DELETE /api/wa/logout/:sessionName');
    console.log('========================================');
});