from playwright.sync_api import Page, expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config.settings import DEFAULT_TIMEOUT, NAVIGATION_TIMEOUT


class BasePage:
    """Aksi dasar yang dipakai ulang oleh semua page object."""

    def __init__(self, page: Page):
        self.page = page

    def halaman_penuh(self):
        """Mengembalikan True jika muncul halaman 'website under heavy load'."""
        return self.page.get_by_text(
            "under heavy load"
        ).count() > 0

    def buka(self, url, maksimal=5):
        """Membuka URL dan mengulang bila timeout atau situs sedang penuh."""
        respons = None
        for _ in range(maksimal):
            try:
                respons = self.page.goto(
                    url,
                    wait_until="domcontentloaded"
                )
            except PlaywrightTimeoutError:
                self.page.wait_for_timeout(2000)
                continue
            if not self.halaman_penuh():
                return respons
            self.page.wait_for_timeout(3000)
        return respons

    def tunggu_muat(self):
        """Menunggu halaman selesai dimuat tanpa menggagalkan test."""
        try:
            self.page.wait_for_load_state(
                "domcontentloaded",
                timeout=NAVIGATION_TIMEOUT
            )
        except PlaywrightTimeoutError:
            pass

    def isi(self, locator, nilai):
        """Mengisi kolom input dengan nilai tertentu."""
        locator.fill(str(nilai))

    def klik(self, locator):
        """Mengklik elemen."""
        locator.click()

    def klik_navigasi(self, locator):
        """Mengklik elemen yang memicu perpindahan halaman."""
        locator.click(timeout=NAVIGATION_TIMEOUT)
        self.tunggu_muat()

    def ambil_teks(self, locator):
        """Mengambil teks yang tampil pada elemen."""
        return locator.inner_text()

    def pastikan_terlihat(self, locator):
        """Memastikan elemen tampil di halaman."""
        expect(locator).to_be_visible(timeout=DEFAULT_TIMEOUT)

    def pastikan_berisi_teks(self, locator, teks):
        """Memastikan elemen memuat teks yang diharapkan."""
        expect(locator).to_contain_text(
            teks,
            timeout=DEFAULT_TIMEOUT
        )

    def ambil_judul(self):
        """Mengambil judul (title) halaman."""
        return self.page.title()

    def url_sekarang(self):
        """Mengambil URL halaman yang sedang dibuka."""
        return self.page.url
