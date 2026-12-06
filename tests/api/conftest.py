import pytest

from utils.api_client import ApiClient
from utils.api_helper import formulir_akun
from utils.data_generator import data_akun_baru


@pytest.fixture(scope="session")
def api(playwright):
    """Membuat klien API tanpa membuka browser."""
    konteks = playwright.request.new_context()

    yield ApiClient(konteks)

    konteks.dispose()


@pytest.fixture(scope="session")
def akun_api(api):
    """Membuat akun uji lewat API dan menghapusnya setelah sesi."""
    data = data_akun_baru()

    respons = api.post(
        "/api/createAccount",
        form=formulir_akun(data),
    )
    hasil = api.json(respons)

    assert hasil.get("responseCode") == 201, hasil

    yield data

    try:
        api.delete(
            "/api/deleteAccount",
            form={
                "email": data["email"],
                "password": data["password"],
            },
        )
    except Exception as error:
        print(f"\nGagal membersihkan akun API: {error}")
