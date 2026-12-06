from config.settings import BASE_URL


def _kirim_ulang(page, aksi, maksimal=6, status_berhasil=(200,)):
    """Mengirim request dan mengulang bila situs sedang penuh."""
    respons = None
    for _ in range(maksimal):
        respons = aksi()
        if (
            respons.status in status_berhasil
            and "under heavy load" not in respons.text()
        ):
            return respons
        page.wait_for_timeout(3000)
    return respons


def formulir_akun(data):
    """Menyusun payload form pembuatan akun dari data uji."""
    return {
        "name": data["nama"],
        "email": data["email"],
        "password": data["password"],
        "title": "Mr",
        "birth_date": "10",
        "birth_month": "5",
        "birth_year": "1995",
        "firstname": data["nama_depan"],
        "lastname": data["nama_belakang"],
        "company": "QA",
        "address1": data["alamat"],
        "address2": "",
        "country": data["negara"],
        "zipcode": data["kode_pos"],
        "state": data["provinsi"],
        "city": data["kota"],
        "mobile_number": data["nomor_hp"],
    }


def buat_akun(page, data):
    """Membuat akun uji lewat API sebelum test login/checkout dijalankan."""
    formulir = formulir_akun(data)

    respons = _kirim_ulang(
        page,
        lambda: page.request.post(
            f"{BASE_URL}/api/createAccount",
            form=formulir
        ),
    )

    if "User created" not in respons.text():
        raise RuntimeError(
            f"Gagal membuat akun uji: {respons.text()}"
        )

    return data


def hapus_akun(page, data):
    """Menghapus akun uji lewat API setelah sesi pengujian selesai."""
    return _kirim_ulang(
        page,
        lambda: page.request.delete(
            f"{BASE_URL}/api/deleteAccount",
            form={
                "email": data["email"],
                "password": data["password"],
            },
        ),
        status_berhasil=(200, 404),
    )
