import pytest

from pages.cart_page import HalamanKeranjang
from pages.checkout_page import HalamanCheckout
from pages.home_page import HalamanUtama
from pages.payment_page import HalamanPembayaran
from pages.products_page import HalamanProduk
from utils.data_generator import data_pembayaran


@pytest.mark.regression
def test_alur_checkout_sampai_pembayaran(
    halaman_login,
    akun_terdaftar
):

    data = data_pembayaran()

    halaman_utama = HalamanUtama(halaman_login)
    halaman_utama.ke_produk()

    halaman_produk = HalamanProduk(halaman_login)
    halaman_produk.tambah_produk_ke_keranjang(0)
    halaman_produk.lihat_keranjang()

    halaman_keranjang = HalamanKeranjang(halaman_login)
    halaman_keranjang.pastikan_terlihat(
        halaman_keranjang.tabel_keranjang
    )
    halaman_keranjang.checkout()

    halaman_checkout = HalamanCheckout(halaman_login)
    halaman_checkout.pastikan_terlihat(
        halaman_checkout.alamat_pengiriman
    )

    teks_alamat = halaman_checkout.ambil_teks(
        halaman_checkout.alamat_pengiriman
    )

    assert akun_terdaftar["nama_depan"] in teks_alamat, (
        "Alamat pengiriman tidak sesuai dengan akun"
    )

    halaman_checkout.isi_pesan(data["pesan"])
    halaman_checkout.lanjut_ke_pembayaran()

    halaman_pembayaran = HalamanPembayaran(halaman_login)
    halaman_pembayaran.bayar(data)

    teks_pesanan = halaman_pembayaran.ambil_teks(
        halaman_pembayaran.judul_pesanan
    ).lower()

    assert "order placed" in teks_pesanan, (
        "Pesanan tidak berhasil dibuat"
    )
