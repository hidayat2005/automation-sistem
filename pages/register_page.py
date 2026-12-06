from config.settings import BASE_URL
from core.base_page import BasePage


class HalamanDaftar(BasePage):
    """Page object untuk halaman registrasi (signup)."""

    def __init__(self, page):
        super().__init__(page)
        self.input_nama_awal = page.locator('input[data-qa="signup-name"]')
        self.input_email_awal = page.locator('input[data-qa="signup-email"]')
        self.tombol_daftar = page.locator('button[data-qa="signup-button"]')

        self.input_nama = page.locator('input[data-qa="name"]')
        self.input_email = page.locator('input[data-qa="email"]')
        self.input_password = page.locator('input[data-qa="password"]')
        self.pilihan_hari = page.locator('select[data-qa="days"]')
        self.pilihan_bulan = page.locator('select[data-qa="months"]')
        self.pilihan_tahun = page.locator('select[data-qa="years"]')
        self.input_nama_depan = page.locator('input[data-qa="first_name"]')
        self.input_nama_belakang = page.locator('input[data-qa="last_name"]')
        self.input_alamat = page.locator('input[data-qa="address"]')
        self.pilihan_negara = page.locator('select[data-qa="country"]')
        self.input_provinsi = page.locator('input[data-qa="state"]')
        self.input_kota = page.locator('input[data-qa="city"]')
        self.input_kode_pos = page.locator('input[data-qa="zipcode"]')
        self.input_nomor_hp = page.locator('input[data-qa="mobile_number"]')
        self.tombol_buat_akun = page.locator('button[data-qa="create-account"]')

        self.judul_informasi_akun = page.locator(
            "h2.title b"
        ).first

        self.judul_akun_dibuat = page.locator('[data-qa="account-created"]')
        self.tombol_lanjut = page.locator('[data-qa="continue-button"]')
        self.pesan_error = page.locator(".signup-form p")

    def buka_halaman(self):
        self.buka(f"{BASE_URL}/login")

    def klik_tombol_daftar(self):
        self.klik_navigasi(self.tombol_daftar)

    def kirim_signup(self, nama, email):
        self.isi(self.input_nama_awal, nama)
        self.isi(self.input_email_awal, email)
        self.klik_navigasi(self.tombol_daftar)

    def daftar_awal(self, nama, email, maksimal=5):
        for _ in range(maksimal):
            if "/login" not in self.url_sekarang():
                self.buka_halaman()
            self.kirim_signup(nama, email)
            if not self.halaman_penuh():
                break
            self.page.wait_for_timeout(3000)
        self.pastikan_berisi_teks(
            self.judul_informasi_akun,
            "Enter Account Information",
        )

    def lengkapi_data(self, data):
        self.isi(self.input_password, data["password"])
        self.pilihan_hari.select_option("10")
        self.pilihan_bulan.select_option("5")
        self.pilihan_tahun.select_option("1995")
        self.isi(self.input_nama_depan, data["nama_depan"])
        self.isi(self.input_nama_belakang, data["nama_belakang"])
        self.isi(self.input_alamat, data["alamat"])
        self.pilihan_negara.select_option(label=data["negara"])
        self.isi(self.input_provinsi, data["provinsi"])
        self.isi(self.input_kota, data["kota"])
        self.isi(self.input_kode_pos, data["kode_pos"])
        self.isi(self.input_nomor_hp, data["nomor_hp"])

    def buat_akun(self, data, maksimal=5):
        for _ in range(maksimal):
            self.daftar_awal(data["nama"], data["email"])
            self.lengkapi_data(data)
            self.klik_navigasi(self.tombol_buat_akun)
            if not self.halaman_penuh():
                break
            self.page.wait_for_timeout(3000)
        self.pastikan_terlihat(self.judul_akun_dibuat)
