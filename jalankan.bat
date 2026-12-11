@echo off
title Server PPKM Kabupaten Bandung
cd /d "%~dp0"
echo ========================================================
echo   MENJALANKAN SERVER PPKM KABUPATEN BANDUNG
echo ========================================================
echo.
echo   Website Publik : http://127.0.0.1:8000/
echo   Login Pengurus : http://127.0.0.1:8000/pengurus/login/
echo.
echo   (Biarkan jendela ini tetap terbuka selama membuka web)
echo ========================================================
echo.
.\.venv\Scripts\python.exe manage.py runserver
pause
