@echo off
title AUTO MILYADER - CONTROL CENTER & USER APP
echo Memulai Engine Auto Milyader...

:: Menjalankan User App di Background
start "User App" cmd /k "cd /d %~dp0domain_app && python app.py"

:: Menjalankan Admin App di Background
start "Admin App" cmd /k "cd /d %~dp0domain_admin && python admin.py"

:: Menjalankan WhatsApp API (Node.js) di Background
start "WhatsApp API" cmd /k "cd /d %~dp0domain_whatsapp_api && node app.js"

echo Engine sudah berjalan di background!
echo - User App: http://127.0.0.1:8010
echo - Admin App: http://127.0.0.1:8020
echo - WhatsApp API: http://localhost:3000
pause
