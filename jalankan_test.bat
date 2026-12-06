@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Automation Testing - Menu Cepat

set "PY=.venv\Scripts\python.exe"

if not exist "%PY%" (
    echo.
    echo Virtual environment belum ada.
    echo Jalankan dulu: python -m venv .venv
    echo Lalu pilih menu 8 untuk install dependensi.
    echo.
    pause
    exit /b 1
)

:menu
cls
echo ============================================
echo   AUTOMATION TESTING - MENU CEPAT
echo ============================================
echo   1. Semua test (cepat, headless)
echo   2. Smoke test
echo   3. Regression test
echo   4. API test
echo   5. Semua test (browser terlihat)
echo   6. Buka laporan hasil
echo   7. Cek kualitas kode (lint)
echo   8. Install / update dependensi
echo   9. Demo cepat (smoke, ringkas)
echo  10. Presentasi semua test (ringkas)
echo  11. Kontrol pengujian (web)
echo   0. Keluar
echo ============================================
set "pilihan="
set /p pilihan="Pilih menu [0-11]: "

if "%pilihan%"=="1" goto semua_headless
if "%pilihan%"=="2" goto smoke
if "%pilihan%"=="3" goto regression
if "%pilihan%"=="4" goto api
if "%pilihan%"=="5" goto semua_terlihat
if "%pilihan%"=="6" goto laporan
if "%pilihan%"=="7" goto lint
if "%pilihan%"=="8" goto install
if "%pilihan%"=="9" goto demo
if "%pilihan%"=="10" goto presentasi
if "%pilihan%"=="11" goto kontrol
if "%pilihan%"=="0" goto keluar

echo.
echo Pilihan tidak valid.
timeout /t 2 >nul
goto menu

:semua_headless
cls
echo Menjalankan SEMUA test (headless, 2 worker)...
set "HEADLESS=true"
set "TARGET_PENGUJIAN=Semua skenario"
"%PY%" -m pytest
goto selesai_test

:smoke
cls
echo Menjalankan SMOKE test...
set "HEADLESS=true"
set "TARGET_PENGUJIAN=Smoke test"
"%PY%" -m pytest -m smoke
goto selesai_test

:regression
cls
echo Menjalankan REGRESSION test...
set "HEADLESS=true"
set "TARGET_PENGUJIAN=Regression test"
"%PY%" -m pytest -m regression
goto selesai_test

:api
cls
echo Menjalankan API test...
set "TARGET_PENGUJIAN=API test"
"%PY%" -m pytest tests\api
goto selesai_test

:semua_terlihat
cls
echo Menjalankan SEMUA test dengan browser terlihat...
set "HEADLESS=false"
set "TARGET_PENGUJIAN=Semua skenario"
"%PY%" -m pytest
goto selesai_test

:laporan
cls
if exist "reports\laporan_pengujian.html" (
    start "" "reports\laporan_pengujian.html"
) else (
    echo Laporan belum ada. Jalankan test dulu.
    pause
)
goto menu

:lint
cls
echo Memeriksa kualitas kode...
"%PY%" -m ruff check .
goto selesai

:install
cls
echo Install dependensi...
"%PY%" -m pip install -r requirements.txt
"%PY%" -m playwright install chromium
goto selesai

:demo
cls
"%PY%" utils\presentasi.py --target smoke --bersihkan
goto selesai_test

:presentasi
cls
"%PY%" utils\presentasi.py --target semua --bersihkan
goto selesai_test

:kontrol
cls
echo Membuka Kontrol Pengujian...
echo Tekan Ctrl+C di jendela ini untuk menghentikan server.
echo.
"%PY%" utils\kontrol_pengujian.py
goto selesai

:selesai_test
if exist "reports\laporan_pengujian.html" (
    echo.
    echo Membuka laporan hasil pengujian...
    start "" "reports\laporan_pengujian.html"
)
goto selesai

:selesai
echo.
echo ============================================
echo Selesai. Tekan tombol apa saja untuk kembali.
if exist "reports\laporan_pengujian.html" (
    echo Laporan Bahasa Indonesia: reports\laporan_pengujian.html
)
echo ============================================
pause >nul
goto menu

:keluar
endlocal
exit /b 0
