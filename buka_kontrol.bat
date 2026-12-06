@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Automation Testing - Kontrol Pengujian

set "PY=.venv\Scripts\python.exe"

if not exist "%PY%" (
    echo.
    echo Virtual environment belum ada.
    echo Jalankan dulu: python -m venv .venv
    echo Lalu buka jalankan_test.bat dan pilih menu 8.
    echo.
    pause
    exit /b 1
)

echo ============================================
echo   KONTROL PENGUJIAN
echo ============================================
echo   Server lokal akan terbuka di browser.
echo   Tekan Ctrl+C di jendela ini untuk berhenti.
echo ============================================
echo.

"%PY%" utils\kontrol_pengujian.py %*

echo.
echo Server Kontrol Pengujian sudah berhenti.
pause
endlocal
exit /b 0
