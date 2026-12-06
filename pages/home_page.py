from config.settings import BASE_URL
from core.base_page import BasePage


class HalamanUtama(BasePage):
    """Page object untuk halaman utama (Home)."""

    def __init__(self, page):
        super().__init__(page)
        self.tautan_login = page.locator('a[href="/login"]')
        self.tautan_produk = page.locator('a[href="/products"]')
        self.tautan_keranjang = page.locator('a[href="/view_cart"]')
        self.tautan_logout = page.locator('a[href="/logout"]')
        self.tautan_hapus_akun = page.locator('a[href="/delete_account"]')
        self.status_login = page.locator('a:has-text("Logged in as")')

    def buka_halaman(self):
        return self.buka(BASE_URL)

    def ke_login(self):
        self.klik_navigasi(self.tautan_login)

    def ke_produk(self):
        self.klik_navigasi(self.tautan_produk)

    def ke_keranjang(self):
        self.klik_navigasi(self.tautan_keranjang)

    def logout(self):
        self.klik_navigasi(self.tautan_logout)

    def hapus_akun(self):
        self.klik_navigasi(self.tautan_hapus_akun)
