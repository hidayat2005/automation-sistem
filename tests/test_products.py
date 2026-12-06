import pytest

from pages.products_page import HalamanProduk


@pytest.mark.smoke
def test_daftar_produk_tampil(configured_page):

    halaman_produk = HalamanProduk(configured_page)
    halaman_produk.buka_halaman()

    jumlah = halaman_produk.jumlah_produk()

    assert jumlah > 0, (
        "Tidak ada produk yang ditampilkan"
    )

    print(f"\nJumlah produk yang tampil: {jumlah}")


@pytest.mark.regression
def test_pencarian_produk(configured_page):

    halaman_produk = HalamanProduk(configured_page)
    halaman_produk.buka_halaman()
    halaman_produk.cari("Dress")

    halaman_produk.pastikan_berisi_teks(
        halaman_produk.judul_halaman,
        "Searched Products"
    )

    assert halaman_produk.jumlah_produk() > 0, (
        "Hasil pencarian produk kosong"
    )


@pytest.mark.regression
def test_pencarian_produk_tanpa_hasil(configured_page):

    halaman_produk = HalamanProduk(configured_page)
    halaman_produk.buka_halaman()
    halaman_produk.cari("zzzzproduktidakada")

    halaman_produk.pastikan_berisi_teks(
        halaman_produk.judul_halaman,
        "Searched Products"
    )

    assert halaman_produk.jumlah_produk() == 0, (
        "Pencarian seharusnya tidak menemukan produk"
    )


@pytest.mark.regression
def test_membuka_detail_produk(configured_page):

    halaman_produk = HalamanProduk(configured_page)
    halaman_produk.buka_halaman()
    halaman_produk.buka_detail_produk(0)

    assert "product_details" in halaman_produk.url_sekarang(), (
        "Halaman detail produk tidak terbuka"
    )

    halaman_produk.pastikan_terlihat(
        halaman_produk.nama_detail
    )

    nama = halaman_produk.ambil_teks(
        halaman_produk.nama_detail
    ).strip()

    assert nama != "", (
        "Nama produk pada halaman detail kosong"
    )
