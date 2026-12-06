import pytest

from pages.cart_page import HalamanKeranjang
from pages.products_page import HalamanProduk


@pytest.mark.regression
def test_tambah_produk_ke_keranjang(configured_page):

    halaman_produk = HalamanProduk(configured_page)
    halaman_produk.buka_halaman()
    halaman_produk.tambah_produk_ke_keranjang(0)
    halaman_produk.lihat_keranjang()

    halaman_keranjang = HalamanKeranjang(configured_page)
    halaman_keranjang.pastikan_terlihat(
        halaman_keranjang.tabel_keranjang
    )

    assert halaman_keranjang.jumlah_produk() >= 1, (
        "Produk tidak masuk ke keranjang"
    )


@pytest.mark.regression
def test_checkout_tanpa_login_meminta_login(configured_page):

    halaman_produk = HalamanProduk(configured_page)
    halaman_produk.buka_halaman()
    halaman_produk.tambah_produk_ke_keranjang(0)
    halaman_produk.lihat_keranjang()

    halaman_keranjang = HalamanKeranjang(configured_page)
    halaman_keranjang.checkout()

    halaman_keranjang.pastikan_terlihat(
        halaman_keranjang.modal_checkout
    )

    halaman_keranjang.pastikan_terlihat(
        halaman_keranjang.tautan_login_modal
    )


@pytest.mark.regression
def test_keranjang_kosong_tidak_menampilkan_checkout(configured_page):

    halaman_keranjang = HalamanKeranjang(configured_page)
    halaman_keranjang.buka_halaman()

    halaman_keranjang.pastikan_terlihat(
        halaman_keranjang.pesan_keranjang_kosong
    )

    assert halaman_keranjang.jumlah_produk() == 0, (
        "Keranjang awal seharusnya kosong"
    )

    assert halaman_keranjang.tombol_checkout.count() == 0, (
        "Tombol checkout tidak boleh tampil pada keranjang kosong"
    )


@pytest.mark.regression
def test_hapus_produk_dari_keranjang(configured_page):

    halaman_produk = HalamanProduk(configured_page)
    halaman_produk.buka_halaman()
    halaman_produk.tambah_produk_ke_keranjang(0)
    halaman_produk.lihat_keranjang()

    halaman_keranjang = HalamanKeranjang(configured_page)

    assert halaman_keranjang.jumlah_produk() >= 1, (
        "Produk tidak masuk ke keranjang"
    )

    halaman_keranjang.hapus_produk(0)

    halaman_keranjang.pastikan_terlihat(
        halaman_keranjang.pesan_keranjang_kosong
    )

    assert halaman_keranjang.jumlah_produk() == 0, (
        "Produk masih ada setelah dihapus"
    )
