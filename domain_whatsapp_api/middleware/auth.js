// ============================================================
// middleware/auth.js
// Semua request ke service ini WAJIB bawa API Key yang benar
// Header: x-api-key: <WA_API_KEY dari .env>
// ============================================================

const validateApiKey = (req, res, next) => {
    // Ambil API key dari header request
    const apiKey = req.headers['x-api-key'];

    // Jika tidak ada header sama sekali
    if (!apiKey) {
        return res.status(401).json({
            success: false,
            message: 'Akses ditolak. Header x-api-key tidak ditemukan.'
        });
    }

    // Jika API key salah
    if (apiKey !== process.env.WA_API_KEY) {
        return res.status(403).json({
            success: false,
            message: 'Akses ditolak. API Key tidak valid.'
        });
    }

    // Key benar, lanjut ke handler
    next();
};

module.exports = validateApiKey;