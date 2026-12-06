from config.settings import BASE_URL
from core.base_page import BasePage


class HalamanKeranjang(BasePage):
    """Page object untuk halaman keranjang belanja."""

    def __init__(self, page):
        super().__init__(page)
        self.tabel_keranjang = page.locator("#cart_info_table")
        self.baris_produk = page.locator("#cart_info_table tbody tr")
        self.tombol_checkout = page.locator("a.check_out")
        self.modal_checkout = page.locator("#checkoutModal")
        self.tautan_login_modal = page.locator(
            '#checkoutModal a[href="/login"]'
        )
        self.tombol_hapus = page.locator("a.cart_quantity_delete")
        self.pesan_keranjang_kosong = page.locator("#empty_cart")

    def buka_halaman(self):
        self.buka(f"{BASE_URL}/view_cart")

    def jumlah_produk(self):
        return self.baris_produk.count()

    def checkout(self, maksimal=5):
        for _ in range(maksimal):
            self.klik_navigasi(self.tombol_checkout)
            if not self.halaman_penuh():
                return
            self.buka_halaman()
            self.page.wait_for_timeout(3000)

    def hapus_produk(self, indeks=0, maksimal=5):
        for _ in range(maksimal):
            self.klik(self.tombol_hapus.nth(indeks))
            if not self.halaman_penuh():
                return
            self.buka_halaman()
            self.page.wait_for_timeout(3000)
