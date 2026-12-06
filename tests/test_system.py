import pytest

from config.settings import BASE_URL
from pages.home_page import HalamanUtama


@pytest.mark.smoke
def test_halaman_utama_dapat_dibuka(configured_page):

    halaman_utama = HalamanUtama(configured_page)

    respons = halaman_utama.buka_halaman()

    assert respons is not None, (
        "Website tidak memberikan respons"
    )

    assert respons.status < 400, (
        f"Website gagal dibuka. Status: {respons.status}"
    )

    halaman_utama.pastikan_terlihat(
        halaman_utama.tautan_login
    )

    judul = halaman_utama.ambil_judul()

    assert judul.strip() != "", (
        "Judul halaman website kosong"
    )

    print(f"\nWebsite berhasil dibuka: {BASE_URL}")
    print(f"Judul halaman: {judul}")
