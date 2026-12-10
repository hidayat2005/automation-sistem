
import os
import re
import shutil
import time

import pytest

from config.settings import (
    DEFAULT_TIMEOUT,
    HEADLESS,
    NAVIGATION_TIMEOUT,
    SCREENSHOT_DIR,
    TEST_RESULTS_DIR,
)
from utils.report import buat_laporan, nama_file_aman

# =====================================================
# 1. PENYIMPANAN HASIL PENGUJIAN
# =====================================================

HASIL_PENGUJIAN = {}

WAKTU_MULAI = None

POLA_PELACAK = re.compile(
    r"(google-analytics\.com|googletagmanager\.com|doubleclick\.net|"
    r"googlesyndication\.com|adservice\.google\.com|facebook\.net|"
    r"hotjar\.com|clarity\.ms)"
)


# =====================================================
# 2. KONFIGURASI BROWSER PLAYWRIGHT
# =====================================================

@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "headless": HEADLESS
    }


# =====================================================
# 3. KONFIGURASI UKURAN BROWSER
# =====================================================

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {
            "width": 1366,
            "height": 768
        },
        "reduced_motion": "reduce"
    }


# =====================================================
# 4. KONFIGURASI HALAMAN PENGUJIAN
# =====================================================

@pytest.fixture
def configured_page(page):

    page.set_default_timeout(DEFAULT_TIMEOUT)

    page.set_default_navigation_timeout(
        NAVIGATION_TIMEOUT
    )

    page.context.route(
        POLA_PELACAK,
        lambda route: route.abort()
    )

    return page


# =====================================================
# 5. MENDETEKSI HASIL SETIAP PENGUJIAN
# =====================================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    setattr(
        item,
        f"rep_{report.when}",
        report
    )

    if report.when == "call" and report.failed:

        page = item.funcargs.get("page")

        if page and not page.is_closed():

            SCREENSHOT_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            nama = nama_file_aman(item.nodeid)

            screenshot_path = (
                SCREENSHOT_DIR / f"{nama}.png"
            )

            try:

                page.screenshot(
                    path=str(screenshot_path),
                    full_page=True
                )

                print(
                    f"\nTangkapan layar tersimpan: {screenshot_path}"
                )

            except Exception as error:

                print(
                    f"\nGagal mengambil tangkapan layar: {error}"
                )


# =====================================================
# 6. MENYIMPAN DATA HASIL PENGUJIAN
# =====================================================

def pytest_runtest_logreport(report):

    nama = report.nodeid

    if nama not in HASIL_PENGUJIAN:
        HASIL_PENGUJIAN[nama] = {
            "nama": nama,
            "status": None,
            "durasi": 0,
            "pesan": "",
            "fase": {}
        }

    data = HASIL_PENGUJIAN[nama]

    data["durasi"] += report.duration

    data["fase"][report.when] = report.outcome

    if report.outcome == "rerun":

        data["pernah_gagal"] = True

    elif report.failed:

        data["status"] = "Gagal"

        data["pesan"] = getattr(
            report,
            "longreprtext",
            str(report.longrepr)
        )

        data["pernah_gagal"] = True

    elif report.skipped and data["status"] != "Gagal":

        data["status"] = "Dilewati"

        data["pesan"] = getattr(
            report,
            "longreprtext",
            "Pengujian dilewati."
        )

    elif report.when == "call" and report.passed:

        data["status"] = "Berhasil"

        data["pesan"] = (
            "Berhasil setelah percobaan ulang."
            if data.get("pernah_gagal")
            else ""
        )


# =====================================================
# 7. MEMBUAT LAPORAN SETELAH PENGUJIAN SELESAI
# =====================================================

def pytest_sessionstart(session):
    global WAKTU_MULAI
    WAKTU_MULAI = time.perf_counter()

    if hasattr(session.config, "workerinput"):
        return

    if session.config.option.collectonly:
        return

    for folder in (SCREENSHOT_DIR, TEST_RESULTS_DIR):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True, exist_ok=True)


def pytest_sessionfinish(session, exitstatus):

    if hasattr(session.config, "workerinput"):
        return

    if session.config.option.collectonly:
        return

    durasi_sesi = (
        time.perf_counter() - WAKTU_MULAI
        if WAKTU_MULAI is not None
        else None
    )

    buat_laporan(
        list(HASIL_PENGUJIAN.values()),
        exitstatus,
        durasi_sesi=durasi_sesi,
        target=os.environ.get(
            "TARGET_PENGUJIAN",
            "Semua skenario"
        )
    )

    if exitstatus == 0:
        for folder in (SCREENSHOT_DIR, TEST_RESULTS_DIR):
            shutil.rmtree(folder, ignore_errors=True)


# =====================================================
# 8. FIXTURE AKUN UJI (DIBUAT SEKALI PER SESI)
# =====================================================

@pytest.fixture(scope="session")
def akun_terdaftar(browser):
    """Membuat satu akun uji per sesi lewat API, lalu menghapusnya."""

    from utils.api_helper import buat_akun, hapus_akun
    from utils.data_generator import data_akun_baru

    konteks = browser.new_context(
        viewport={"width": 1366, "height": 768}
    )

    halaman = konteks.new_page()

    data = data_akun_baru()

    buat_akun(halaman, data)

    yield data

    try:

        hapus_akun(halaman, data)

    except Exception as error:

        print(f"\nGagal membersihkan akun uji: {error}")

    finally:

        konteks.close()


@pytest.fixture
def akun_ui_baru(configured_page):
    """Data akun UI yang dihapus otomatis walau test gagal."""

    from utils.api_helper import hapus_akun
    from utils.data_generator import data_akun_baru

    data = data_akun_baru()

    yield data

    try:

        hapus_akun(configured_page, data)

    except Exception as error:

        print(f"\nGagal membersihkan akun UI: {error}")


# =====================================================
# 9. FIXTURE HALAMAN YANG SUDAH LOGIN
# =====================================================

@pytest.fixture
def halaman_login(configured_page, akun_terdaftar):
    """Login memakai akun uji sebelum test berjalan."""

    from pages.home_page import HalamanUtama
    from pages.login_page import HalamanLogin

    HalamanLogin(configured_page).login(
        akun_terdaftar["email"],
        akun_terdaftar["password"]
    )

    halaman_utama = HalamanUtama(configured_page)
    halaman_utama.pastikan_terlihat(
        halaman_utama.status_login
    )

    return configured_page
