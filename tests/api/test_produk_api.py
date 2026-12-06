import pytest

pytestmark = pytest.mark.api


def test_daftar_produk_api(api):
    respons = api.get("/api/productsList")
    hasil = api.json(respons)

    assert respons.status == 200
    assert hasil["responseCode"] == 200
    assert len(hasil["products"]) > 0

    produk = hasil["products"][0]

    for kunci in ("id", "name", "price", "brand", "category"):
        assert kunci in produk, f"Field produk tidak lengkap: {kunci}"

    assert isinstance(produk["category"], dict)
    assert "category" in produk["category"]


def test_cari_produk_api(api):
    respons = api.post(
        "/api/searchProduct",
        form={"search_product": "dress"},
    )
    hasil = api.json(respons)

    assert respons.status == 200
    assert hasil["responseCode"] == 200
    assert len(hasil["products"]) > 0

    nama_produk = [produk["name"].lower() for produk in hasil["products"]]
    assert any("dress" in nama for nama in nama_produk)


def test_cari_produk_tanpa_parameter(api):
    respons = api.post("/api/searchProduct")
    hasil = api.json(respons)

    assert hasil["responseCode"] == 400
    assert "search_product parameter is missing" in hasil["message"]


def test_metode_tidak_didukung(api):
    respons = api.post("/api/productsList")
    hasil = api.json(respons)

    assert hasil["responseCode"] == 405
    assert "not supported" in hasil["message"]
