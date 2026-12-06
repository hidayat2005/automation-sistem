from config.settings import BASE_URL, DEFAULT_TIMEOUT, NAVIGATION_TIMEOUT
from core.base_page import BasePage


class HalamanProduk(BasePage):
    """Page object untuk halaman produk dan pencarian."""

    def __init__(self, page):
        super().__init__(page)
        self.kartu_produk = page.locator(
            ".features_items .product-image-wrapper"
        )
        self.input_pencarian = page.locator("#search_product")
        self.tombol_cari = page.locator("#submit_search")
        self.judul_halaman = page.locator("h2.title").first
        self.modal_keranjang = page.locator("#cartModal")
        self.tautan_lihat_keranjang = page.locator(
            '#cartModal a[href="/view_cart"]'
        )
        self.tautan_detail = page.locator(
            'a[href*="product_details"]'
        )
        self.nama_detail = page.locator(".product-information h2")
        self.harga_detail = page.locator(
            ".product-information span span"
        ).first

    def buka_halaman(self):
        self.buka(f"{BASE_URL}/products")

    def jumlah_produk(self):
        return self.kartu_produk.count()

    def cari(self, kata_kunci, maksimal=5):
        for _ in range(maksimal):
            self.buka_halaman()
            self.isi(self.input_pencarian, kata_kunci)
            self.klik_navigasi(self.tombol_cari)
            if not self.halaman_penuh():
                return
            self.page.wait_for_timeout(3000)

    def nama_produk(self, indeks=0):
        return self.kartu_produk.nth(indeks).locator(
            ".productinfo p"
        ).inner_text()

    def buka_detail_produk(self, indeks=0, maksimal=5):
        tautan = self.tautan_detail.nth(indeks)
        for _ in range(maksimal):
            self.klik_navigasi(tautan)
            if not self.halaman_penuh():
                return
            self.buka_halaman()
            self.page.wait_for_timeout(3000)

    def tambah_produk_ke_keranjang(self, indeks=0, maksimal=5):
        tombol = self.kartu_produk.nth(indeks).locator(
            "a.add-to-cart"
        ).first

        for _ in range(maksimal):

            if not self.modal_keranjang.is_visible():
                try:
                    self.klik(tombol)
                except Exception:
                    pass

            try:

                self.modal_keranjang.wait_for(
                    state="visible",
                    timeout=NAVIGATION_TIMEOUT
                )
                self.tautan_lihat_keranjang.wait_for(
                    state="visible",
                    timeout=DEFAULT_TIMEOUT
                )
                return

            except Exception:

                if self.modal_keranjang.is_visible():
                    self.page.keyboard.press("Escape")

                self.page.wait_for_timeout(3000)

        self.pastikan_terlihat(self.modal_keranjang)
        self.pastikan_terlihat(self.tautan_lihat_keranjang)

    def lihat_keranjang(self, maksimal=5):
        tautan = self.tautan_lihat_keranjang

        for _ in range(maksimal):

            if tautan.count() > 0 and tautan.first.is_visible():
                self.klik_navigasi(tautan.first)
            else:
                self.buka(f"{BASE_URL}/view_cart")

            if not self.halaman_penuh():
                return

            self.buka(f"{BASE_URL}/view_cart")
            self.page.wait_for_timeout(3000)
