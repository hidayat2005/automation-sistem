# Automation Testing System

Sistem pengujian otomatis (automation testing) berbasis **Python + Pytest + Playwright**
untuk website [Automation Exercise](https://www.automationexercise.com). Proyek ini
menguji alur pengguna dari **registrasi, login, produk, keranjang, checkout, sampai
pembayaran**, dengan laporan hasil pengujian berbahasa Indonesia.

---

## Daftar Isi

1. [Teknologi](#teknologi)
2. [Struktur Folder](#struktur-folder)
3. [Instalasi](#instalasi)
4. [Konfigurasi](#konfigurasi)
5. [Cara Menjalankan](#cara-menjalankan)
6. [Pengujian API](#pengujian-api)
7. [Arsitektur Sistem](#arsitektur-sistem)
8. [Tabel Test Case](#tabel-test-case)
9. [Konsep Penting](#konsep-penting)
10. [Laporan Hasil Pengujian](#laporan-hasil-pengujian)
11. [Linting dan CI](#linting-dan-ci)
12. [Troubleshooting](#troubleshooting)
13. [Catatan dan Batasan](#catatan-dan-batasan)

---

## Teknologi

| Komponen | Versi | Fungsi |
|---|---|---|
| Python | 3.14 | Bahasa pemrograman |
| Pytest | 9.2.0 | Framework pengujian |
| Playwright | 1.65.3 | Otomasi browser |
| Playwright APIRequestContext | 1.65.3 | Klien HTTP untuk pengujian API |
| pytest-playwright | 0.10.0 | Integrasi Playwright dengan Pytest |
| pytest-xdist | 3.8.0 | Menjalankan test secara paralel |
| pytest-rerunfailures | 16.7 | Mengulang test yang gagal sementara |
| python-dotenv | 1.2.4 | Membaca konfigurasi `.env` |
| Ruff | 0.17.6 | Lint dan perapian import |
| GitHub Actions | - | CI lint + test otomatis |

Kontrol pengujian berbasis web memakai `http.server` bawaan Python, tanpa
dependensi tambahan.

---

## Struktur Folder

```text
AUTOMATION-TESTING-SYSTEM/
├── conftest.py              # Fixture global + hook pengumpulan hasil
├── pytest.ini               # Konfigurasi Pytest (marker, browser, testpaths)
├── ruff.toml                # Konfigurasi lint Ruff
├── requirements.txt         # Daftar dependensi
├── jalankan_test.bat        # Menu cepat menjalankan pengujian
├── buka_kontrol.bat         # Pintu masuk langsung ke Kontrol Pengujian
├── .env                     # Konfigurasi lokal (tidak di-commit)
├── .env.example             # Contoh konfigurasi yang aman di-commit
├── .python-version          # Versi Python proyek (3.14)
│
├── .github/
│   ├── dependabot.yml       # Update dependensi otomatis
│   └── workflows/
│       └── tests.yml        # CI: lint + test + unggah laporan
│
├── config/
│   └── settings.py          # Membaca .env dan path folder
│
├── core/
│   └── base_page.py         # Aksi dasar: buka, isi, klik, assert, retry
│
├── pages/                   # Page Object Model (POM)
│   ├── home_page.py         # Halaman utama
│   ├── login_page.py        # Halaman login
│   ├── register_page.py     # Halaman registrasi
│   ├── products_page.py     # Halaman produk & pencarian
│   ├── cart_page.py         # Halaman keranjang
│   ├── checkout_page.py     # Halaman checkout
│   └── payment_page.py      # Halaman pembayaran
│
├── utils/
│   ├── data_generator.py    # Generator email unik & data akun
│   ├── api_client.py        # Klien API + retry saat situs penuh
│   ├── api_helper.py        # Buat/hapus akun uji lewat API
│   ├── report.py            # Pembuat laporan HTML Bahasa Indonesia
│   ├── presentasi.py        # Mode presentasi terminal ringkas
│   └── kontrol_pengujian.py # Server web lokal untuk menjalankan test
│
├── templates/
│   ├── laporan.html         # Template dashboard laporan
│   └── kontrol.html         # Antarmuka Kontrol Pengujian
│
├── test_data/
│   └── data_pembayaran.json # Data kartu & pesan untuk checkout
│
├── tests/                   # Skenario pengujian
│   ├── api/                 # Pengujian endpoint API (tanpa browser)
│   │   ├── conftest.py      # Fixture klien API & akun uji
│   │   ├── test_produk_api.py
│   │   └── test_akun_api.py
│   ├── test_system.py
│   ├── test_login.py
│   ├── test_register.py
│   ├── test_products.py
│   ├── test_cart.py
│   └── test_checkout.py
│
├── docs/
│   └── screenshots/         # Pratinjau laporan dan Kontrol Pengujian
├── screenshots/             # Bukti screenshot saat test gagal (tidak di-commit)
├── test-results/            # Trace & video Playwright (tidak di-commit)
└── reports/                 # Laporan hasil generate (tidak di-commit)
```

---

## Instalasi

Jalankan dari dalam folder `AUTOMATION-TESTING-SYSTEM`.

```powershell
# 1. Buat virtual environment (sekali saja)
python -m venv .venv

# 2. Aktifkan virtual environment
.venv\Scripts\activate

# 3. Install dependensi
pip install -r requirements.txt

# 4. Install browser Playwright
playwright install chromium
```

---

## Konfigurasi

Semua konfigurasi ada di file `.env`. Salin contohnya lebih dulu:

```powershell
Copy-Item .env.example .env
```

```env
BASE_URL=https://www.automationexercise.com
HEADLESS=false
DEFAULT_TIMEOUT=15000
NAVIGATION_TIMEOUT=45000
```

| Variabel | Arti |
|---|---|
| `BASE_URL` | Alamat website yang diuji (wajib URL `http`/`https`) |
| `HEADLESS` | `true` = browser tanpa tampilan, `false` = browser tampil |
| `DEFAULT_TIMEOUT` | Batas waktu tunggu elemen (milidetik, minimal 1) |
| `NAVIGATION_TIMEOUT` | Batas waktu tunggu navigasi antar halaman (milidetik, minimal 1) |

Nilai yang tidak valid akan langsung menampilkan pesan kesalahan saat konfigurasi dibaca.

> Nilai `HEADLESS` di environment akan menimpa isi `.env`, sehingga bisa dijalankan
> headless tanpa mengubah file: `$env:HEADLESS="true"`.

---

## Cara Menjalankan

### Dua pintu masuk

| Pintu masuk | Fungsi |
|---|---|
| `jalankan_test.bat` | Menu lengkap untuk menjalankan test, lint, install, membuka laporan, dan Kontrol Pengujian. |
| `buka_kontrol.bat` | Langsung membuka Kontrol Pengujian di browser tanpa melewati menu. |

Gunakan `buka_kontrol.bat` saat presentasi agar cepat, dan `jalankan_test.bat`
sebagai jalur cadangan saat ingin memilih test tertentu atau melakukan debug.

### Cara paling mudah (menu)

Double-click `jalankan_test.bat`, lalu pilih:

| Pilihan | Fungsi |
|---|---|
| 1 | Semua test (headless, cepat) |
| 2 | Smoke test |
| 3 | Regression test |
| 4 | API test |
| 5 | Semua test dengan browser terlihat |
| 6 | Buka laporan hasil |
| 7 | Cek kualitas kode (lint) |
| 8 | Install / update dependensi |
| 9 | Demo cepat smoke (ringkas + buka laporan) |
| 10 | Presentasi semua test (ringkas + buka laporan) |
| 11 | Kontrol pengujian (web) |
| 0 | Keluar |

Setelah semua pilihan test selesai, laporan hasil otomatis dibuka di browser.
Gunakan pilihan **6** untuk membuka ulang laporan kapan saja.

Jika menjalankan `pytest` langsung dari terminal, buka laporan dengan pilihan
**6** atau jalankan:

```powershell
python utils/presentasi.py --target semua --buka-laporan
```

### Mode presentasi (terminal ringkas)

Mode ini menampilkan status berjalan dan ringkasan Bahasa Indonesia saja.
Output teknis Pytest disimpan di `reports/log_teknis.txt`, sedangkan rincian
hasil tetap tersedia di laporan HTML.

```powershell
# Semua skenario, lalu buka laporan
python utils/presentasi.py --target semua --buka-laporan

# Pilihan target: semua, smoke, regression, api
python utils/presentasi.py --target api

# Tampilkan jendela browser
python utils/presentasi.py --target smoke --terlihat

# Bersihkan screenshot/test-results lama sebelum menjalankan
python utils/presentasi.py --target semua --bersihkan --buka-laporan
```

### Kontrol pengujian lewat browser

Pilih menu **11** di `jalankan_test.bat`, double-click `buka_kontrol.bat`, atau
jalankan:

```powershell
.venv\Scripts\python.exe utils\kontrol_pengujian.py
```

`buka_kontrol.bat` meneruskan argumen tambahan, misalnya:

```powershell
buka_kontrol.bat --port 9000 --tanpa-buka
```

Server lokal akan membuka halaman kontrol di browser. Dari sana Anda bisa:

- memilih target: semua, smoke, regression, atau API;
- melihat log Pytest secara langsung;
- menghentikan pengujian yang sedang berjalan;
- membuka laporan hasil tanpa mencari file manual.
- watchdog menghentikan proses otomatis bila tidak ada output selama 5 menit
  atau total berjalan melewati 30 menit.

Server hanya mendengarkan di `127.0.0.1`. Gunakan `--port 9000` untuk mengganti
port, atau `--tanpa-buka` jika tidak ingin browser terbuka otomatis.

![Kontrol Pengujian](docs/screenshots/kontrol.png)

### Perintah manual

```powershell
# Semua test (default: 2 worker paralel, rerun 1x, video off)
pytest

# Semua test tanpa tampilan browser
$env:HEADLESS="true"; pytest

# Serial tanpa worker (lebih mudah dibaca saat debugging)
pytest -n 0

# Lebih cepat dengan 4 worker
pytest -n 4

# Aktifkan video saat test gagal
pytest --video=retain-on-failure

# Matikan rerun otomatis
pytest --reruns 0

# Satu file test
pytest tests/test_login.py -v

# Satu skenario
pytest "tests/test_login.py::test_login_dengan_akun_valid" -v

# Berdasarkan marker
pytest -m smoke -v
pytest -m regression -v
pytest -m api -v
```

---

## Pengujian API

Folder `tests/api/` menguji endpoint API tanpa membuka browser, memakai
`playwright.request` (`APIRequestContext`) melalui `utils/api_client.py`.
Klien ini mengulang permintaan bila situs mengembalikan 503 atau halaman
*heavy load*.

| File | Fokus |
|---|---|
| `tests/api/test_produk_api.py` | Daftar produk, pencarian, validasi parameter, metode HTTP |
| `tests/api/test_akun_api.py` | Verifikasi login valid/salah, validasi parameter |

```powershell
# Hanya pengujian API
pytest tests/api -v

# Berdasarkan marker api
pytest -m api -v
```

Akun uji untuk API dibuat lewat fixture `akun_api` dan dihapus otomatis
setelah sesi selesai.

---

## Arsitektur Sistem

Sistem memakai **Page Object Model (POM)**: file test tidak berisi selector,
semua interaksi elemen disembunyikan di page object.

```mermaid
flowchart LR
    T["File Test<br/>tests/*.py"] --> F["Fixture<br/>conftest.py"]
    T --> P["Page Object<br/>pages/*.py"]
    T --> A["API Client<br/>utils/api_client.py"]
    P --> B["BasePage<br/>core/base_page.py"]
    B --> PW["Playwright<br/>Browser"]
    A --> AR["Playwright<br/>APIRequestContext"]
    F --> API["API Helper<br/>setup akun uji"]
    PW --> S["Website<br/>automationexercise.com"]
    AR --> S
```

Alur satu skenario checkout:

```text
halaman_login (fixture)
   -> HalamanUtama.ke_produk()
   -> HalamanProduk.tambah_produk_ke_keranjang()
   -> HalamanKeranjang.checkout()
   -> HalamanCheckout.lanjut_ke_pembayaran()
   -> HalamanPembayaran.bayar()
   -> Assert: "Order Placed"
```

Pembagian tanggung jawab:

| Lapisan | Tanggung jawab |
|---|---|
| `tests/` | Menentukan skenario dan assertion |
| `tests/api/` | Skenario endpoint API tanpa browser |
| `pages/` | Selector dan aksi pada satu halaman |
| `core/base_page.py` | Aksi umum (buka, isi, klik, tunggu, retry) |
| `utils/` | Data uji, helper API, dan pembuat laporan |
| `utils/api_client.py` | Klien API + retry saat situs penuh |
| `utils/kontrol_pengujian.py` | Server lokal Kontrol Pengujian (hanya `127.0.0.1`) |
| `templates/` | Tampilan HTML laporan dan Kontrol Pengujian |
| `config/settings.py` | Validasi konfigurasi `.env` dan path output |
| `conftest.py` | Fixture bersama dan hook pengumpulan hasil |

---

## Tabel Test Case

Total: **27 skenario** (4 smoke, 13 regression, 10 api).

| ID | File | Skenario | Langkah Singkat | Hasil yang Diharapkan | Marker |
|---|---|---|---|---|---|
| TC-01 | `test_system.py` | Halaman utama dapat dibuka | Buka `BASE_URL` | Status < 400, judul tidak kosong, tautan login tampil | smoke |
| TC-02 | `test_login.py` | Login dengan akun valid | Isi email & password benar, klik Login | Status "Logged in as" tampil, logout berhasil | smoke |
| TC-03 | `test_login.py` | Login dengan password salah | Isi email benar, password salah | Pesan "incorrect" tampil | regression |
| TC-04 | `test_register.py` | Registrasi pengguna baru | Isi form signup & data akun, buat akun | "Account Created" tampil, otomatis login, akun terhapus | smoke |
| TC-05 | `test_products.py` | Daftar produk tampil | Buka halaman produk | Jumlah produk > 0 | smoke |
| TC-06 | `test_products.py` | Pencarian produk | Cari kata kunci "Dress" | Judul "Searched Products", hasil > 0 | regression |
| TC-07 | `test_cart.py` | Tambah produk ke keranjang | Klik "Add to cart", buka keranjang | Tabel keranjang tampil, jumlah produk ≥ 1 | regression |
| TC-08 | `test_cart.py` | Checkout tanpa login | Checkout saat belum login | Modal login tampil beserta tautannya | regression |
| TC-09 | `test_checkout.py` | Checkout sampai pembayaran | Login → produk → keranjang → checkout → bayar | Alamat sesuai akun, pesan "Order Placed" tampil | regression |
| TC-10 | `test_login.py` | Login dengan email tidak terdaftar | Isi email acak yang belum terdaftar | Pesan "incorrect" tampil | regression |
| TC-11 | `test_login.py` | Login dengan field kosong | Klik Login tanpa mengisi apa pun | Tetap di halaman login (validasi browser) | regression |
| TC-12 | `test_register.py` | Registrasi email sudah terdaftar | Signup memakai email yang sudah ada | Pesan "Email Address already exist!" tampil | regression |
| TC-13 | `test_register.py` | Registrasi field kosong | Klik Signup tanpa mengisi apa pun | Tetap di halaman login (validasi browser) | regression |
| TC-14 | `test_products.py` | Pencarian tanpa hasil | Cari kata kunci yang tidak ada | Judul "Searched Products", jumlah produk 0 | regression |
| TC-15 | `test_products.py` | Membuka detail produk | Klik "View Product" produk pertama | URL `product_details`, nama produk tampil | regression |
| TC-16 | `test_cart.py` | Hapus produk dari keranjang | Tambah produk lalu klik hapus di keranjang | Keranjang kosong, jumlah produk 0 | regression |
| TC-17 | `test_produk_api.py` | Daftar produk via API | GET `/api/productsList` | responseCode 200, produk > 0 | api |
| TC-18 | `test_produk_api.py` | Cari produk via API | POST `/api/searchProduct` dengan "dress" | responseCode 200, hasil > 0 | api |
| TC-19 | `test_produk_api.py` | Cari produk tanpa parameter | POST `/api/searchProduct` tanpa `search_product` | responseCode 400, pesan parameter hilang | api |
| TC-20 | `test_produk_api.py` | Metode HTTP tidak didukung | POST `/api/productsList` | responseCode 405, pesan tidak didukung | api |
| TC-21 | `test_akun_api.py` | Verifikasi login valid via API | POST `/api/verifyLogin` dengan kredensial benar | responseCode 200, "User exists!" | api |
| TC-22 | `test_akun_api.py` | Verifikasi login password salah | POST `/api/verifyLogin` dengan password salah | responseCode 404, "User not found!" | api |
| TC-23 | `test_akun_api.py` | Verifikasi login tanpa parameter | POST `/api/verifyLogin` tanpa email/password | responseCode 400, pesan parameter hilang | api |
| TC-24 | `test_cart.py` | Keranjang kosong | Buka keranjang tanpa menambah produk | Pesan keranjang kosong tampil, tombol checkout tidak ada | regression |
| TC-25 | `test_akun_api.py` | Verifikasi login tanpa email | POST `/api/verifyLogin` hanya dengan password | responseCode 400, pesan parameter hilang | api |
| TC-26 | `test_akun_api.py` | Verifikasi login tanpa password | POST `/api/verifyLogin` hanya dengan email | responseCode 400, pesan parameter hilang | api |
| TC-27 | `test_akun_api.py` | Hapus akun tanpa parameter | DELETE `/api/deleteAccount` tanpa data | responseCode 400, pesan parameter hilang | api |

Cara membaca tabel: satu baris = satu fungsi `test_*` di folder `tests/`.
Nama fungsi pada kode dibuat sama dengan "Skenario" agar mudah dicari.

---

## Konsep Penting

### 1. Page Object Model (POM)
Setiap halaman diwakili satu class di `pages/`. Contoh:

```python
halaman_login = HalamanLogin(page)
halaman_login.login("email@contoh.com", "password")
```

Manfaat: selector hanya diubah di satu tempat, test tetap bersih dan mudah dibaca.

### 2. Fixture
Fixture adalah penyiapan kondisi sebelum test berjalan.

- `akun_terdaftar` — scope **session**, membuat satu akun uji sekali lewat API
  (`utils/api_helper.py`) lalu menghapusnya setelah semua test selesai.
- `halaman_login` — scope **function**, membuka browser dan login memakai akun uji.
- `configured_page` — halaman Playwright dengan timeout dan viewport proyek.

Karena kondisi disiapkan fixture, **setiap test dapat dijalankan sendiri** tanpa
bergantung urutan.

### 3. Assertion
Hasil pengujian dibuktikan dengan `assert` di file test, bukan di page object.

```python
assert "account created" in teks_berhasil
```

### 4. Data Uji Dinamis
`utils/data_generator.py` membuat email unik setiap kali test dijalankan, sehingga
test bisa diulang tanpa bentrok data. Data pembayaran ada di
`test_data/data_pembayaran.json`. Akun uji dihapus otomatis lewat finalizer
fixture, termasuk saat test gagal sebelum langkah cleanup UI tercapai.

### 5. Marker
`pytest.ini` mendefinisikan tiga marker:

- `smoke` — pengujian dasar memastikan sistem berjalan.
- `regression` — pengujian ulang fitur secara lebih menyeluruh.
- `api` — pengujian endpoint API tanpa membuka browser.

### 6. Penanganan "Heavy Load"
Website publik kadang menampilkan halaman *"This website is under heavy load"*.
`BasePage` mendeteksi kondisi itu dan mengulang permintaan beberapa kali
(`retry`) agar hasil pengujian tidak gagal karena gangguan sementara.

### 7. Paralelisasi dan Rerun
Supaya lebih cepat dan tahan gangguan sementara:

- `pytest-xdist` menjalankan test di **2 worker** (`-n 2`,
  `--dist=loadscope`) sehingga file test yang sama tetap di worker yang sama.
- `pytest-rerunfailures` mengulang test yang gagal **1 kali**
  (`--reruns 1`) dengan jeda 2 detik.
- Video dimatikan secara default; trace tetap direkam saat test gagal.
- Request analytics/tracker diblokir dan animasi dikurangi agar halaman
  lebih cepat stabil.

---

## Laporan Hasil Pengujian

Setelah `pytest` selesai, laporan otomatis dibuat:

```text
reports/laporan_pengujian.html   # Laporan utama Bahasa Indonesia
```

Seluruh label laporan menggunakan Bahasa Indonesia. Laporan berisi:

- Ringkasan total, berhasil, gagal, dilewati, tingkat lulus, dan durasi sesi.
- Grafik sinyal durasi per skenario: tinggi batang menunjukkan durasi,
  warna menunjukkan status.
- Gauge tingkat lulus dan komposisi status berhasil, gagal, dan dilewati.
- Histogram sebaran durasi dan box plot rentang durasi (minimum, kuartil,
  median, rata-rata, P95, maksimum).
- Diagram durasi per modul, donut proporsi beban modul, dan lima skenario
  dengan durasi terlama.
- Grafik tren tingkat lulus dan durasi sesi dari 10 run terakhir, plus tabel
  5 run terbaru dengan penanda rerun/flaky.
- Delta hasil terhadap run pembanding (prioritas target sama): berhasil, gagal,
  dilewati, durasi, serta jumlah rerun/flaky.
- Flaky rate per run, kategori kegagalan, dan peringatan bila melewati ambang
  10%.
- Failure spotlight saat ada test gagal: screenshot, tautan trace Playwright,
  pesan error, dan perintah untuk menjalankan ulang skenario.
- Informasi lingkungan pengujian (versi Python, Pytest, Playwright,
  sistem operasi, peramban).
- Filter pencarian, modul, dan status; rincian teknis tiap skenario.
- Tautan bukti screenshot jika tersedia dan tombol cetak laporan.

![Laporan Pengujian](docs/screenshots/laporan.png)

Berkas pendukung:

- `reports/ringkasan.json` — ringkasan hasil untuk mode presentasi dan Kontrol
  Pengujian.
- `reports/riwayat.json` — riwayat 50 run terakhir untuk grafik tren.
- `reports/log_teknis.txt` — log Pytest lengkap (dibuat mode presentasi).

Bukti otomatis saat test gagal (diatur di `pytest.ini`):

| Bukti | Lokasi |
|---|---|
| Screenshot halaman penuh | `screenshots/<nama-test>.png` |
| Trace Playwright | `test-results/<nama-test>/trace.zip` |
| Video rekaman (opsional) | `test-results/<nama-test>/video.webm` |

Video **nonaktif secara default** agar pengujian lebih cepat. Aktifkan bila
diperlukan dengan `pytest --video=retain-on-failure`.

Membuka trace Playwright:

```powershell
playwright show-trace "test-results\<nama-test>\trace.zip"
```

### Artefak setiap run

- `reports/laporan_pengujian.html` dan `reports/ringkasan.json` **ditimpa** pada
  setiap run, bukan dibuat sebagai file baru.
- `reports/riwayat.json` ditambah satu entri per run dan dibatasi 50 entri.
- `screenshots/` dan `test-results/` dibersihkan otomatis di awal setiap run
  Pytest, lalu hanya diisi bukti dari run tersebut.
- Jika seluruh run lulus, kedua folder dihapus lagi di akhir run agar tidak
  menumpuk.
- Screenshot dan trace hanya dibuat saat ada kegagalan atau percobaan ulang.
- `reports/log_teknis.txt` ditimpa saat mode presentasi dijalankan.
- `.pytest_cache/`, `.ruff_cache/`, dan `__pycache__/` adalah cache tool dan
  tidak di-commit.

---

## Linting dan CI

### Lint lokal

Ruff memeriksa gaya penulisan dan urutan import. Konfigurasinya ada di
`ruff.toml` (target Python, panjang baris, aturan `E`, `F`, `W`, `I`, `B`, `UP`).

```powershell
# Periksa seluruh kode
ruff check .

# Perbaiki otomatis masalah yang aman (mis. urutan import)
ruff check . --fix
```

### GitHub Actions

Workflow `.github/workflows/tests.yml` berjalan otomatis saat:

- push ke branch `main` atau `master`,
- pull request,
- jadwal harian `0 18 * * *` UTC (01.00 WIB),
- dijalankan manual lewat `workflow_dispatch`.

Tahapan CI:

1. Install dependensi dan browser Chromium Playwright.
2. Lint dengan `ruff check .`.
3. Jalankan `pytest --junitxml=reports/junit.xml` dengan `HEADLESS=true`.
4. Unggah `reports/`, `screenshots/`, dan `test-results/` sebagai artifact
   (disimpan 14 hari), termasuk XML hasil test.

Karena situs target publik dan bisa lambat, job diberi batas waktu 45 menit.
Workflow memakai Python 3.14 dan Chromium headless. Konfigurasi paralel dan
rerun dari `pytest.ini` otomatis ikut dipakai di CI.

### Branch protection

Branch protection diatur di pengaturan GitHub, bukan lewat file repo:

1. Buka **Settings → Branches → Add branch protection rule**.
2. Isi pola branch `main`.
3. Aktifkan **Require a pull request before merging** (opsional untuk kerja solo).
4. Aktifkan **Require status checks to pass before merging**.
5. Pilih status check **Lint dan Pengujian** dari workflow CI.

### Audit dependensi

Dependabot memperbarui `requirements.txt` dan GitHub Actions setiap minggu.
Untuk audit manual:

```powershell
pip install pip-audit
pip-audit -r requirements.txt
```

---

## Troubleshooting

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| `Executable doesn't exist` | Browser Playwright belum terpasang | `playwright install chromium` |
| Timeout saat membuka halaman | Situs lambat atau koneksi bermasalah | Cek internet, naikkan `DEFAULT_TIMEOUT`/`NAVIGATION_TIMEOUT`, coba `pytest -m smoke` |
| `BASE_URL harus berupa URL...` | Nilai `.env` tidak valid | Salin `.env.example` menjadi `.env`, perbaiki nilainya |
| Port Kontrol Pengujian sudah dipakai | Server lain aktif di port yang sama | `buka_kontrol.bat --port 9000` |
| Test flaky atau gagal hanya saat paralel | Situs eksternal dan sesi browser saling memengaruhi | Debug dengan `pytest -n 0 --reruns 0`, lihat badge Flaky/Rerun |
| Laporan tidak terlihat di GitHub | `reports/` memang di-ignore | Buka laporan lokal atau artifact CI |
| Screenshot/trace tidak ada | File hanya dibuat saat test gagal | Periksa `screenshots/` dan `test-results/`, trace disimpan on-failure |
| Browser terbuka di CI | `HEADLESS` tidak diset | `$env:HEADLESS="true"` sebelum `pytest` |

---

## Catatan dan Batasan

- Website target adalah situs publik milik pihak lain, sehingga selector dapat
  berubah sewaktu-waktu. Perubahan selector cukup diperbaiki di `pages/`.
- Pengujian bergantung pada koneksi internet.
- Akun uji dibuat lewat API hanya untuk **persiapan** (fixture); skenario login dan
  registrasi tetap diuji melalui antarmuka (UI).
- `HEADLESS=false` membuka jendela browser. Untuk lingkungan CI, gunakan
  `HEADLESS=true`.
- Kontrol Pengujian tidak punya autentikasi dan hanya aman karena bind ke
  `127.0.0.1`. Jangan membukanya ke jaringan/LAN.
- File `reports/`, `screenshots/`, dan `test-results/` adalah artefak generate;
  ketiganya tidak di-commit. CI mengunggahnya sebagai artifact.
- Rerun otomatis bisa menutupi flakiness. Periksa kolom Rerun, badge Flaky, dan
  flaky rate pada laporan sebelum menyimpulkan hasil stabil.
- Situs eksternal dapat membatasi laju request. Jangan menjalankan suite terlalu
  sering secara paralel dari banyak mesin.
- Script `.bat` hanya untuk Windows; test Python tetap dapat dijalankan di
  Linux/macOS selama Chromium Playwright tersedia.
- Pengujian API memakai `playwright.request` sehingga tidak membuka browser
  dan tidak memerlukan screenshot.
- Request analytics/tracker diblokir untuk mempercepat pemuatan halaman.
- Dua worker paralel dipilih sebagai keseimbangan antara kecepatan dan beban
  ke situs publik; gunakan `-n 0` jika ingin serial.
- Kontrol Pengujian adalah server lokal untuk satu pengguna; jangan membuka
  port-nya ke jaringan publik.
- Data kartu pembayaran hanyalah data dummy untuk situs latihan, bukan kartu asli.
