
import os
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

# Lokasi utama project
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Membaca konfigurasi dari file .env
load_dotenv(PROJECT_ROOT / ".env")


def _angka_env(nama, bawaan, minimum=1):
    mentah = os.getenv(nama, str(bawaan)).strip()

    try:
        nilai = int(mentah)
    except ValueError as error:
        raise RuntimeError(
            f"{nama} harus berupa angka bulat, bukan {mentah!r}."
        ) from error

    if nilai < minimum:
        raise RuntimeError(
            f"{nama} minimal {minimum}, bukan {nilai}."
        )

    return nilai


def _url_env(nama, bawaan):
    nilai = os.getenv(nama, bawaan).strip().rstrip("/")
    alamat = urlparse(nilai)

    if alamat.scheme not in ("http", "https") or not alamat.netloc:
        raise RuntimeError(
            f"{nama} harus berupa URL http/https yang valid, "
            f"bukan {nilai!r}."
        )

    return nilai


def _boolean_env(nama, bawaan=False):
    nilai = os.getenv(nama, str(bawaan)).strip().lower()

    if nilai in ("true", "1", "yes", "on"):
        return True

    if nilai in ("false", "0", "no", "off"):
        return False

    raise RuntimeError(
        f"{nama} harus true/false, bukan {nilai!r}."
    )


# Konfigurasi website
BASE_URL = _url_env(
    "BASE_URL",
    "https://www.automationexercise.com"
)

# Konfigurasi browser
HEADLESS = _boolean_env("HEADLESS", False)

# Waktu tunggu maksimal (milidetik)
DEFAULT_TIMEOUT = _angka_env("DEFAULT_TIMEOUT", 15000)

# Waktu tunggu navigasi antar halaman (milidetik)
NAVIGATION_TIMEOUT = _angka_env("NAVIGATION_TIMEOUT", 45000)

# Lokasi penyimpanan hasil pengujian
REPORT_DIR = PROJECT_ROOT / "reports"
SCREENSHOT_DIR = PROJECT_ROOT / "screenshots"
TEST_RESULTS_DIR = PROJECT_ROOT / "test-results"

# Pastikan folder tersedia
REPORT_DIR.mkdir(parents=True, exist_ok=True)
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
