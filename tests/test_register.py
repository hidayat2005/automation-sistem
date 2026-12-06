import pytest

from pages.home_page import HalamanUtama
from pages.register_page import HalamanDaftar
from utils.data_generator import data_akun_baru


@pytest.mark.smoke
def test_registrasi_pengguna_baru(configured_page):

    data = data_akun_baru()

    pendaftar = HalamanDaftar(configured_page)
    pendaftar.buat_akun(data)

    teks_berhasil = pendaftar.ambil_teks(
        pendaftar.judul_akun_dibuat
    ).lower()

    assert "account created" in teks_berhasil, (
        "Akun baru tidak berhasil dibuat"
    )

    pendaftar.klik(pendaftar.tombol_lanjut)

    halaman_utama = HalamanUtama(configured_page)

    halaman_utama.pastikan_terlihat(
        halaman_utama.status_login
    )

    assert data["nama"] in halaman_utama.ambil_teks(
        halaman_utama.status_login
    ), "Pengguna baru tidak otomatis login"

    halaman_utama.hapus_akun()

    halaman_utama.pastikan_berisi_teks(
        configured_page.locator('[data-qa="account-deleted"]'),
        "Account Deleted"
    )


@pytest.mark.regression
def test_registrasi_email_sudah_terdaftar(
    configured_page,
    akun_terdaftar
):

    pendaftar = HalamanDaftar(configured_page)
    pendaftar.buka_halaman()
    pendaftar.kirim_signup(
        "QA Duplikat",
        akun_terdaftar["email"]
    )

    pendaftar.pastikan_terlihat(
        pendaftar.pesan_error
    )

    pesan = pendaftar.ambil_teks(
        pendaftar.pesan_error
    ).lower()

    assert "already exist" in pesan, (
        f"Pesan kesalahan tidak sesuai: {pesan}"
    )


@pytest.mark.regression
def test_registrasi_field_kosong(configured_page):

    pendaftar = HalamanDaftar(configured_page)
    pendaftar.buka_halaman()
    pendaftar.klik_tombol_daftar()

    assert pendaftar.url_sekarang().endswith("/login"), (
        "Form pendaftaran kosong seharusnya tidak dikirim"
    )

    pendaftar.pastikan_terlihat(
        pendaftar.input_nama_awal
    )
