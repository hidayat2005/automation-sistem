
import os
from pathlib import Path

from dotenv import load_dotenv

# Lokasi utama project
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Membaca konfigurasi dari file .env
load_dotenv(PROJECT_ROOT / ".env")

# Konfigurasi website
BASE_URL = os.getenv(
    "BASE_URL",
    "https://www.automationexercise.com"
)

# Konfigurasi browser
HEADLESS = os.getenv("HEADLESS", "false").lower() in (
    "true", "1", "yes", "on"
)

# Waktu tunggu maksimal (milidetik)
DEFAULT_TIMEOUT = int(
    os.getenv("DEFAULT_TIMEOUT", "15000")
)

# Waktu tunggu navigasi antar halaman (milidetik)
NAVIGATION_TIMEOUT = int(
    os.getenv("NAVIGATION_TIMEOUT", "45000")
)

# Lokasi penyimpanan hasil pengujian
REPORT_DIR = PROJECT_ROOT / "reports"
SCREENSHOT_DIR = PROJECT_ROOT / "screenshots"
TEST_RESULTS_DIR = PROJECT_ROOT / "test-results"

# Pastikan folder tersedia
REPORT_DIR.mkdir(exist_ok=True)
SCREENSHOT_DIR.mkdir(exist_ok=True)
