import pytest

pytestmark = pytest.mark.api


def test_verifikasi_login_valid(api, akun_api):
    respons = api.post(
        "/api/verifyLogin",
        form={
            "email": akun_api["email"],
            "password": akun_api["password"],
        },
    )
    hasil = api.json(respons)

    assert hasil["responseCode"] == 200
    assert hasil["message"] == "User exists!"


def test_verifikasi_login_password_salah(api, akun_api):
    respons = api.post(
        "/api/verifyLogin",
        form={
            "email": akun_api["email"],
            "password": "PasswordSalah123!",
        },
    )
    hasil = api.json(respons)

    assert hasil["responseCode"] == 404
    assert hasil["message"] == "User not found!"


def test_verifikasi_login_tanpa_parameter(api):
    respons = api.post("/api/verifyLogin")
    hasil = api.json(respons)

    assert hasil["responseCode"] == 400
    assert "email or password parameter is missing" in hasil["message"]


def test_verifikasi_login_email_kosong(api):
    respons = api.post(
        "/api/verifyLogin",
        form={"password": "Rahasia123!"},
    )
    hasil = api.json(respons)

    assert hasil["responseCode"] == 400
    assert "email or password parameter is missing" in hasil["message"]


def test_verifikasi_login_password_kosong(api):
    respons = api.post(
        "/api/verifyLogin",
        form={"email": "qa@mailinator.com"},
    )
    hasil = api.json(respons)

    assert hasil["responseCode"] == 400
    assert "email or password parameter is missing" in hasil["message"]


def test_hapus_akun_tanpa_parameter(api):
    respons = api.delete("/api/deleteAccount")
    hasil = api.json(respons)

    assert hasil["responseCode"] == 400
    assert "email parameter is missing" in hasil["message"]
