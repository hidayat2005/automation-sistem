from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config.settings import BASE_URL
from core.base_page import BasePage


class HalamanPembayaran(BasePage):
    """Page object untuk halaman pembayaran."""

    def __init__(self, page):
        super().__init__(page)
        self.input_nama_kartu = page.locator(
            'input[data-qa="name-on-card"]'
        )
        self.input_nomor_kartu = page.locator(
            'input[data-qa="card-number"]'
        )
        self.input_cvc = page.locator('input[data-qa="cvc"]')
        self.input_bulan = page.locator(
            'input[data-qa="expiry-month"]'
        )
        self.input_tahun = page.locator(
            'input[data-qa="expiry-year"]'
        )
        self.tombol_bayar = page.locator('button[data-qa="pay-button"]')
        self.judul_pesanan = page.locator('[data-qa="order-placed"]')

    def isi_data_pembayaran(self, data):
        self.isi(self.input_nama_kartu, data["nama_kartu"])
        self.isi(self.input_nomor_kartu, data["nomor_kartu"])
        self.isi(self.input_cvc, data["cvc"])
        self.isi(self.input_bulan, data["bulan_kadaluarsa"])
        self.isi(self.input_tahun, data["tahun_kadaluarsa"])

    def buka_pembayaran(self):
        self.buka(f"{BASE_URL}/payment")

    def bayar(self, data, maksimal=5):
        for _ in range(maksimal):

            if (
                self.halaman_penuh()
                or self.input_nama_kartu.count() == 0
            ):
                self.buka_pembayaran()

            try:

                self.isi_data_pembayaran(data)
                self.klik_navigasi(self.tombol_bayar)

            except PlaywrightTimeoutError:

                self.page.wait_for_timeout(3000)
                continue

            if not self.halaman_penuh():
                break

            self.page.wait_for_timeout(3000)

        self.pastikan_terlihat(self.judul_pesanan)
