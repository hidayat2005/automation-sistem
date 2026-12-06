from config.settings import BASE_URL
from core.base_page import BasePage


class HalamanLogin(BasePage):
    """Page object untuk halaman login."""

    def __init__(self, page):
        super().__init__(page)
        self.input_email = page.locator('input[data-qa="login-email"]')
        self.input_password = page.locator('input[data-qa="login-password"]')
        self.tombol_login = page.locator('button[data-qa="login-button"]')
        self.pesan_error = page.locator(".login-form p")

    def buka_halaman(self):
        self.buka(f"{BASE_URL}/login")

    def klik_tombol_login(self):
        self.klik_navigasi(self.tombol_login)

    def login(self, email, password, maksimal=5):
        for _ in range(maksimal):
            if "/login" not in self.url_sekarang():
                self.buka_halaman()
            self.isi(self.input_email, email)
            self.isi(self.input_password, password)
            self.klik_navigasi(self.tombol_login)
            if not self.halaman_penuh():
                return
            self.page.wait_for_timeout(3000)
