@echo off
title Server PPKM Kabupaten Bandung (Bisa Dibuka di HP / Laptop Lain)
cd /d "%~dp0"
echo ========================================================
echo   MENJALANKAN SERVER UNTUK HP / PERANGKAT LAIN (WI-FI)
echo ========================================================
echo.
echo Cek IP Laptop Anda di bawah ini:
ipconfig | findstr /i "IPv4"
echo.
echo Silakan buka di browser HP Anda menggunakan:
echo http://[ALAMAT-IP-DI-ATAS]:8000
echo.
echo ========================================================
echo.
.\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
pause
