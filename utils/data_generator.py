import json
import random
import string
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "test_data"


def email_unik():
    """Membuat alamat email unik agar test dapat dijalankan berulang."""
    acak = "".join(
        random.choices(string.ascii_lowercase + string.digits, k=8)
    )
    return f"qa.{acak}@mailinator.com"


def data_akun_baru():
    """Mengembalikan satu set data akun baru yang siap dipakai test."""
    return {
        "nama": "QA Tester",
        "email": email_unik(),
        "password": "Rahasia123!",
        "nama_depan": "QA",
        "nama_belakang": "Tester",
        "alamat": "Jalan Pengujian No. 1",
        "negara": "India",
        "provinsi": "Jawa Barat",
        "kota": "Bandung",
        "kode_pos": "40111",
        "nomor_hp": "081234567890",
    }


def data_pembayaran():
    """Membaca data pembayaran dummy dari folder test_data."""
    with open(DATA_DIR / "data_pembayaran.json", encoding="utf-8") as file:
        return json.load(file)
