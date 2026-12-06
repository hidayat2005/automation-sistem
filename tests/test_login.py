import pytest

from pages.home_page import HalamanUtama
from pages.login_page import HalamanLogin
from utils.data_generator import email_unik


@pytest.mark.smoke
def test_login_dengan_akun_valid(configured_page, akun_terdaftar):

    halaman_login = HalamanLogin(configured_page)
    halaman_login.login(
        akun_terdaftar["email"],
        akun_terdaftar["password"]
    )

    halaman_utama = HalamanUtama(configured_page)

    halaman_utama.pastikan_terlihat(
        halaman_utama.status_login
    )

    teks_status = halaman_utama.ambil_teks(
        halaman_utama.status_login
    )

    assert akun_terdaftar["nama"] in teks_status, (
        "Nama pengguna tidak tampil setelah login"
    )

    halaman_utama.logout()
    halaman_utama.pastikan_terlihat(
        halaman_utama.tautan_login
    )


@pytest.mark.regression
def test_login_dengan_password_salah(configured_page, akun_terdaftar):

    halaman_login = HalamanLogin(configured_page)
    halaman_login.login(
        akun_terdaftar["email"],
        "password-salah"
    )

    halaman_login.pastikan_terlihat(
        halaman_login.pesan_error
    )

    pesan = halaman_login.ambil_teks(
        halaman_login.pesan_error
    ).lower()

    assert "incorrect" in pesan, (
        f"Pesan kesalahan tidak sesuai: {pesan}"
    )


@pytest.mark.regression
def test_login_dengan_email_tidak_terdaftar(configured_page):

    halaman_login = HalamanLogin(configured_page)
    halaman_login.login(
        email_unik(),
        "Rahasia123!"
    )

    halaman_login.pastikan_terlihat(
        halaman_login.pesan_error
    )

    pesan = halaman_login.ambil_teks(
        halaman_login.pesan_error
    ).lower()

    assert "incorrect" in pesan, (
        f"Pesan kesalahan tidak sesuai: {pesan}"
    )


@pytest.mark.regression
def test_login_dengan_field_kosong(configured_page):

    halaman_login = HalamanLogin(configured_page)
    halaman_login.buka_halaman()
    halaman_login.klik_tombol_login()

    assert halaman_login.url_sekarang().endswith("/login"), (
        "Form login kosong seharusnya tidak dikirim"
    )

    halaman_login.pastikan_terlihat(
        halaman_login.input_email
    )
