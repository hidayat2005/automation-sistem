from config.settings import BASE_URL
from core.base_page import BasePage


class HalamanCheckout(BasePage):
    """Page object untuk halaman checkout."""

    def __init__(self, page):
        super().__init__(page)
        self.alamat_pengiriman = page.locator("#address_delivery")
        self.alamat_penagihan = page.locator("#address_invoice")
        self.textarea_pesan = page.locator('textarea[name="message"]')
        self.tombol_pesan = page.locator('a[href="/payment"]')

    def isi_pesan(self, pesan):
        self.isi(self.textarea_pesan, pesan)

    def lanjut_ke_pembayaran(self, maksimal=5):
        for _ in range(maksimal):
            self.klik_navigasi(self.tombol_pesan)
            if not self.halaman_penuh():
                return
            self.buka(f"{BASE_URL}/payment")
            self.page.wait_for_timeout(3000)
