import html
import json
import math
import os
import platform
import re
from collections import defaultdict
from datetime import datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pytest

from config.settings import (
    DEFAULT_TIMEOUT,
    HEADLESS,
    PROJECT_ROOT,
    REPORT_DIR,
    SCREENSHOT_DIR,
    TEST_RESULTS_DIR,
)

TEMPLATE = PROJECT_ROOT / "templates" / "laporan.html"

RIWAYAT = REPORT_DIR / "riwayat.json"
BATAS_RIWAYAT = 50
BATAS_FLAKY = 10.0

NAMA_MODUL = {
    "test_system": "Sistem",
    "test_login": "Login",
    "test_register": "Registrasi",
    "test_products": "Produk",
    "test_cart": "Keranjang",
    "test_checkout": "Checkout",
    "test_produk_api": "API Produk",
    "test_akun_api": "API Akun",
}


def nama_file_aman(nama):
    return re.sub(
        r"[^A-Za-z0-9_.-]+",
        "_",
        nama
    )


def pecah_nama(nama_pengujian):
    bersih = re.sub(r"\[[^\]]*\]$", "", nama_pengujian)

    if "::" in bersih:
        berkas, fungsi = bersih.split("::", 1)
    else:
        berkas, fungsi = bersih, ""

    nama_berkas = berkas.replace("\\", "/").split("/")[-1]
    modul = nama_berkas.removesuffix(".py")

    return modul, fungsi


def nama_modul(nama_pengujian):
    modul, _ = pecah_nama(nama_pengujian)

    return NAMA_MODUL.get(
        modul,
        modul.replace("_", " ").title()
    )


def nama_tampilan(nama_pengujian):
    _, fungsi = pecah_nama(nama_pengujian)
    label_modul = nama_modul(nama_pengujian)

    label_fungsi = (
        fungsi
        .removeprefix("test_")
        .replace("_", " ")
        .strip()
    )

    if label_modul.startswith("API "):
        label_fungsi = re.sub(
            r"\s+api$",
            "",
            label_fungsi,
            flags=re.IGNORECASE
        )

    if not label_fungsi:
        return label_modul

    label_fungsi = label_fungsi[0].upper() + label_fungsi[1:]

    return f"{label_modul}: {label_fungsi}"


def kelompokkan_kegagalan(daftar_hasil):
    urutan = ("Timeout", "API/HTTP", "Browser", "Assertion", "Lainnya")
    hitung = defaultdict(int)

    for item in daftar_hasil:
        if item["status"] != "Gagal":
            continue

        pesan = (item.get("pesan") or "").lower()
        modul = nama_modul(item["nama"])

        if "timeout" in pesan or "timed out" in pesan:
            kategori = "Timeout"
        elif modul.startswith("API "):
            kategori = "API/HTTP"
        elif (
            "playwright" in pesan
            or "browser" in pesan
            or "target page" in pesan
        ):
            kategori = "Browser"
        elif "assert" in pesan or "expect" in pesan:
            kategori = "Assertion"
        else:
            kategori = "Lainnya"

        hitung[kategori] += 1

    return {
        kategori: hitung[kategori]
        for kategori in urutan
        if hitung[kategori]
    }


def nama_sistem_operasi():
    sistem = platform.system()

    return {
        "Windows": "Windows",
        "Linux": "Linux",
        "Darwin": "macOS",
    }.get(sistem, sistem)


def ambil_versi(paket):
    try:
        return version(paket)
    except PackageNotFoundError:
        return "Tidak tersedia"


def tanggal_indonesia(sekarang=None):
    sekarang = sekarang or datetime.now().astimezone()

    bulan = [
        "Januari",
        "Februari",
        "Maret",
        "April",
        "Mei",
        "Juni",
        "Juli",
        "Agustus",
        "September",
        "Oktober",
        "November",
        "Desember"
    ]

    return (
        f"{sekarang.day} "
        f"{bulan[sekarang.month - 1]} "
        f"{sekarang.year}, pukul "
        f"{sekarang.strftime('%H:%M:%S')}"
    )


def id_sesi(sekarang=None):
    sekarang = sekarang or datetime.now().astimezone()

    return sekarang.strftime("RUN-%Y%m%d-%H%M%S")


def format_angka(nilai, desimal=2):
    return f"{nilai:.{desimal}f}".replace(".", ",")


def format_bulat(nilai):
    return f"{nilai:,}".replace(",", ".")


def kelas_status(status):
    return {
        "Berhasil": "berhasil",
        "Gagal": "gagal",
        "Dilewati": "dilewati",
    }.get(status, "lainnya")


def kuantil(nilai, posisi):
    urut = sorted(nilai)

    if not urut:
        return 0.0

    if len(urut) == 1:
        return urut[0]

    letak = (len(urut) - 1) * posisi
    bawah = math.floor(letak)
    atas = math.ceil(letak)

    if bawah == atas:
        return urut[bawah]

    bobot = letak - bawah

    return urut[bawah] + (urut[atas] - urut[bawah]) * bobot


def statistik_durasi(daftar_hasil):
    nilai = [item["durasi"] for item in daftar_hasil]

    if not nilai:
        return {
            "jumlah": 0,
            "min": 0.0,
            "q1": 0.0,
            "median": 0.0,
            "mean": 0.0,
            "q3": 0.0,
            "p95": 0.0,
            "max": 0.0,
        }

    return {
        "jumlah": len(nilai),
        "min": min(nilai),
        "q1": kuantil(nilai, 0.25),
        "median": kuantil(nilai, 0.50),
        "mean": sum(nilai) / len(nilai),
        "q3": kuantil(nilai, 0.75),
        "p95": kuantil(nilai, 0.95),
        "max": max(nilai),
    }


def posisi_relatif(nilai, minimum, maksimum):
    if maksimum <= minimum:
        return 50.0

    posisi = (nilai - minimum) / (maksimum - minimum) * 100

    return max(0.0, min(100.0, posisi))


def buat_kesehatan(total, berhasil, gagal, dilewati, persentase):
    if total == 0:
        kelas_gauge = "kosong"
    elif persentase >= 100:
        kelas_gauge = "berhasil"
    elif persentase > 0:
        kelas_gauge = "dilewati"
    else:
        kelas_gauge = "gagal"

    angka = format_angka(persentase, 1)
    angka_svg = f"{persentase:.1f}"

    gauge = (
        f'<div class="gauge" role="img" '
        f'aria-label="Tingkat lulus {angka} persen">'
        '<svg viewBox="0 0 120 120" aria-hidden="true">'
        '<circle class="gauge-latar" cx="60" cy="60" r="48"></circle>'
        f'<circle class="gauge-isi {kelas_gauge}" cx="60" cy="60" '
        f'r="48" pathLength="100" '
        f'stroke-dasharray="{angka_svg} 100"></circle>'
        '</svg>'
        f'<div class="gauge-teks"><strong>{angka}%</strong>'
        '<span>tingkat lulus</span></div>'
        '</div>'
    )

    persen_berhasil = berhasil / total * 100 if total else 0.0
    persen_gagal = gagal / total * 100 if total else 0.0
    persen_dilewati = dilewati / total * 100 if total else 0.0

    komposisi = (
        '<div class="komposisi">'
        '<div class="komposisi-judul">Komposisi status</div>'
        f'<div class="komposisi-batang" role="img" '
        f'aria-label="Komposisi status: {berhasil} berhasil, '
        f'{gagal} gagal, {dilewati} dilewati">'
        f'<span class="komposisi-segmen berhasil" '
        f'style="width: {persen_berhasil:.2f}%"></span>'
        f'<span class="komposisi-segmen gagal" '
        f'style="width: {persen_gagal:.2f}%"></span>'
        f'<span class="komposisi-segmen dilewati" '
        f'style="width: {persen_dilewati:.2f}%"></span>'
        '</div>'
        '<div class="komposisi-legenda">'
        f'<span><i class="titik"></i><span>Berhasil</span>'
        f'<strong>{berhasil}</strong>'
        f'<em>{format_angka(persen_berhasil, 1)}%</em></span>'
        f'<span><i class="titik gagal"></i><span>Gagal</span>'
        f'<strong>{gagal}</strong>'
        f'<em>{format_angka(persen_gagal, 1)}%</em></span>'
        f'<span><i class="titik dilewati"></i><span>Dilewati</span>'
        f'<strong>{dilewati}</strong>'
        f'<em>{format_angka(persen_dilewati, 1)}%</em></span>'
        '</div>'
        '</div>'
    )

    return (
        '<div class="kesehatan-isi">'
        + gauge
        + komposisi
        + '</div>'
    )


def buat_histogram(daftar_hasil, jumlah_bin=5):
    if not daftar_hasil:
        return '<p class="kosong">Belum ada data durasi.</p>'

    durasi = [item["durasi"] for item in daftar_hasil]
    batas = max(durasi) or 1.0
    lebar = batas / jumlah_bin

    bins = [
        {
            "mulai": indeks * lebar,
            "selesai": (indeks + 1) * lebar,
            "berhasil": 0,
            "gagal": 0,
            "dilewati": 0,
            "lainnya": 0,
        }
        for indeks in range(jumlah_bin)
    ]

    for item in daftar_hasil:
        indeks = int(item["durasi"] / lebar)
        indeks = min(max(indeks, 0), jumlah_bin - 1)
        bins[indeks][kelas_status(item["status"])] += 1

    for data in bins:
        data["jumlah"] = sum(
            data[kunci]
            for kunci in ("berhasil", "gagal", "dilewati", "lainnya")
        )

    maks_bin = max(data["jumlah"] for data in bins) or 1
    kolom = []

    for data in bins:
        tinggi = data["jumlah"] / maks_bin * 100
        label = (
            f'{format_angka(data["mulai"], 1)}'
            f'–{format_angka(data["selesai"], 1)}'
        )
        aria = (
            f'{label} detik: {data["berhasil"]} berhasil, '
            f'{data["gagal"]} gagal, {data["dilewati"]} dilewati'
        )

        segmen = []

        for kelas in ("berhasil", "dilewati", "gagal", "lainnya"):
            if data[kelas]:
                segmen.append(
                    f'<span class="histogram-segmen {kelas}" '
                    f'style="flex: {data[kelas]} 1 0"></span>'
                )

        batang = ""

        if data["jumlah"]:
            batang = (
                f'<div class="histogram-batang" '
                f'style="height: {tinggi:.1f}%;" '
                f'title="{html.escape(aria, quote=True)}">'
                + "".join(segmen)
                + '</div>'
            )

        kolom.append(
            '<div class="histogram-kolom">'
            f'<div class="histogram-nilai">{data["jumlah"]}</div>'
            f'<div class="histogram-track">{batang}</div>'
            f'<div class="histogram-label">{label}</div>'
            '</div>'
        )

    return (
        '<div class="histogram" role="group" '
        'aria-label="Sebaran durasi per rentang">'
        + "".join(kolom)
        + '</div>'
    )


def buat_rentang(statistik):
    if not statistik["jumlah"]:
        return '<p class="kosong">Belum ada data durasi.</p>'

    minimum = statistik["min"]
    maksimum = statistik["max"]

    if maksimum == minimum:
        q1_pos = q3_pos = median_pos = 50.0
        mean_pos = p95_pos = 50.0
        lebar_kotak = 2.0
    else:
        q1_pos = posisi_relatif(statistik["q1"], minimum, maksimum)
        q3_pos = posisi_relatif(statistik["q3"], minimum, maksimum)
        median_pos = posisi_relatif(
            statistik["median"],
            minimum,
            maksimum,
        )
        mean_pos = posisi_relatif(
            statistik["mean"],
            minimum,
            maksimum,
        )
        p95_pos = posisi_relatif(
            statistik["p95"],
            minimum,
            maksimum,
        )
        lebar_kotak = max(2.0, q3_pos - q1_pos)

    if q1_pos + lebar_kotak > 100:
        q1_pos = max(0.0, 100.0 - lebar_kotak)

    aria = (
        f'Rentang durasi: minimum {format_angka(minimum)} detik, '
        f'kuartil pertama {format_angka(statistik["q1"])} detik, '
        f'median {format_angka(statistik["median"])} detik, '
        f'rata-rata {format_angka(statistik["mean"])} detik, '
        f'kuartil ketiga {format_angka(statistik["q3"])} detik, '
        f'persentil 95 {format_angka(statistik["p95"])} detik, '
        f'maksimum {format_angka(maksimum)} detik.'
    )

    track = (
        '<div class="rentang-rel">'
        '<span class="rentang-garis"></span>'
        f'<span class="rentang-kotak" '
        f'style="left: {q1_pos:.1f}%; width: {lebar_kotak:.1f}%" '
        f'title="Kuartil 1–3: {format_angka(statistik["q1"])}–'
        f'{format_angka(statistik["q3"])} detik"></span>'
        f'<span class="rentang-median" '
        f'style="left: {median_pos:.1f}%" '
        f'title="Median: {format_angka(statistik["median"])} detik">'
        '</span>'
        '<span class="rentang-titik min" style="left: 0%" '
        f'title="Minimum: {format_angka(minimum)} detik"></span>'
        '<span class="rentang-titik max" style="left: 100%" '
        f'title="Maksimum: {format_angka(maksimum)} detik"></span>'
        f'<span class="rentang-titik rata" '
        f'style="left: {mean_pos:.1f}%" '
        f'title="Rata-rata: {format_angka(statistik["mean"])} detik">'
        '</span>'
        f'<span class="rentang-titik p95" '
        f'style="left: {p95_pos:.1f}%" '
        f'title="P95: {format_angka(statistik["p95"])} detik"></span>'
        '</div>'
    )

    nilai_stat = [
        ("Minimum", statistik["min"], "dtk"),
        ("Kuartil 1", statistik["q1"], "dtk"),
        ("Median", statistik["median"], "dtk"),
        ("Rata-rata", statistik["mean"], "dtk"),
        ("Kuartil 3", statistik["q3"], "dtk"),
        ("P95", statistik["p95"], "dtk"),
        ("Maksimum", statistik["max"], "dtk"),
        ("Jumlah", statistik["jumlah"], "skenario"),
    ]

    stat_html = "".join(
        f'<div><span>{nama}</span>'
        f'<strong>{format_angka(nilai)} {satuan}</strong></div>'
        if satuan == "dtk"
        else
        f'<div><span>{nama}</span>'
        f'<strong>{format_bulat(nilai)} {satuan}</strong></div>'
        for nama, nilai, satuan in nilai_stat
    )

    return (
        f'<div class="rentang" role="img" '
        f'aria-label="{html.escape(aria, quote=True)}">'
        + track
        + '<div class="rentang-sumbu">'
        f'<span>{format_angka(minimum)} dtk</span>'
        f'<span>{format_angka(maksimum)} dtk</span>'
        '</div>'
        '</div>'
        f'<div class="rentang-stat">{stat_html}</div>'
        '<p class="rentang-legenda">'
        'Kotak = Q1–Q3 · garis = median · '
        'titik oranye = rata-rata · titik gelap = P95'
        '</p>'
    )


def buat_donat(modul_items, total_durasi):
    if not modul_items or total_durasi <= 0:
        return '<p class="kosong">Belum ada data durasi modul.</p>'

    segmen = []
    legenda = []
    kumulatif = 0.0

    for indeks, (label, data) in enumerate(modul_items):
        persen = data["durasi"] / total_durasi * 100

        if persen <= 0:
            continue

        kelas = f"donat-{indeks % 8}"

        segmen.append(
            f'<circle class="donat-segmen {kelas}" '
            f'cx="60" cy="60" r="48" pathLength="100" '
            f'stroke-dasharray="{persen:.2f} {100 - persen:.2f}" '
            f'stroke-dashoffset="{-kumulatif:.2f}"></circle>'
        )

        legenda.append(
            f'<li><span class="donat-chip {kelas}"></span>'
            f'<span class="donat-nama">{html.escape(label)}</span>'
            f'<span class="donat-nilai">'
            f'{format_angka(persen, 0)}% · '
            f'{format_angka(data["durasi"])} dtk</span></li>'
        )

        kumulatif += persen

    if not segmen:
        return '<p class="kosong">Belum ada data durasi modul.</p>'

    return (
        '<div class="donat-layout">'
        '<div class="donat" role="img" '
        'aria-label="Proporsi durasi per modul">'
        '<svg viewBox="0 0 120 120" aria-hidden="true">'
        '<circle class="donat-latar" cx="60" cy="60" r="48"></circle>'
        + "".join(segmen)
        + '</svg>'
        f'<div class="donat-teks"><strong>'
        f'{format_angka(total_durasi)}</strong>'
        '<span>dtk total</span></div>'
        '</div>'
        '<ul class="donat-legenda">'
        + "".join(legenda)
        + '</ul>'
        '</div>'
    )


def label_waktu(entri):
    sesi = str(entri.get("id_sesi", ""))
    cocok = re.search(r"RUN-(\d{8})-(\d{6})", sesi)

    if cocok:
        tanggal, jam = cocok.groups()

        return (
            f"{tanggal[6:8]}/{tanggal[4:6]} "
            f"{jam[:2]}:{jam[2:4]}"
        )

    waktu = str(entri.get("waktu", ""))

    return waktu[-5:] if waktu else "—"


def baca_riwayat():
    if not RIWAYAT.exists():
        return []

    try:
        isi = json.loads(
            RIWAYAT.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(isi, list):
        return []

    return [
        item for item in isi
        if isinstance(item, dict)
    ]


def catat_riwayat(entri):
    riwayat = [
        item for item in baca_riwayat()
        if item.get("id_sesi") != entri.get("id_sesi")
    ]

    riwayat.append(entri)
    riwayat = riwayat[-BATAS_RIWAYAT:]

    try:
        RIWAYAT.write_text(
            json.dumps(
                riwayat,
                ensure_ascii=False,
                indent=2
            ),
            encoding="utf-8"
        )
    except OSError as error:
        print(
            f"Peringatan: riwayat tidak dapat disimpan ({error})."
        )

    return riwayat


def format_delta(nilai, satuan="", desimal=2):
    if abs(nilai) < 0.005:
        teks = "0"
    else:
        tanda = "+" if nilai > 0 else "-"
        teks = tanda + format_angka(abs(nilai), desimal)

    if satuan:
        teks += f" {satuan}"

    return teks


def kelas_delta(nilai, arah="naik"):
    if abs(nilai) < 0.005:
        return "netral"

    if arah == "naik":
        return "membaik" if nilai > 0 else "memburuk"

    return "membaik" if nilai < 0 else "memburuk"


def buat_kartu_delta(
    label,
    sekarang,
    sebelumnya,
    arah="naik",
    satuan="",
    desimal=0,
    catatan="",
):
    sekarang = float(sekarang or 0)
    sebelumnya = float(sebelumnya or 0)
    delta = sekarang - sebelumnya
    nilai = format_angka(sekarang, desimal)
    pembanding = format_angka(sebelumnya, desimal)
    satuan_html = (
        f' <span>{html.escape(satuan)}</span>'
        if satuan
        else ""
    )
    satuan_teks = f" {html.escape(satuan)}" if satuan else ""
    catatan_html = (
        f" · {html.escape(catatan)}"
        if catatan
        else ""
    )

    return (
        '<div class="delta-item">'
        f'<span class="delta-label">{html.escape(label)}</span>'
        '<div class="delta-baris">'
        f'<strong class="delta-nilai">{nilai}{satuan_html}</strong>'
        f'<span class="delta-tag {kelas_delta(delta, arah)}">'
        f'{format_delta(delta, satuan, desimal)}</span>'
        '</div>'
        f'<span class="delta-pembanding">sebelumnya '
        f'{pembanding}{satuan_teks}{catatan_html}</span>'
        '</div>'
    )


def cari_pembanding(riwayat, sesi_aktif, target):
    kandidat = [
        item for item in riwayat
        if item.get("id_sesi") != sesi_aktif
    ]

    if not kandidat:
        return None, ""

    for item in reversed(kandidat):
        if str(item.get("target", "Semua skenario")) == str(target):
            return item, "sama"

    return kandidat[-1], "beda"


def buat_perbandingan(riwayat, sesi_aktif, target, ringkasan):
    pembanding, jenis = cari_pembanding(
        riwayat,
        sesi_aktif,
        target
    )

    if pembanding is None:
        return ""

    durasi_sekarang = float(ringkasan.get("durasi", 0) or 0)
    durasi_sebelum = float(pembanding.get("durasi", 0) or 0)
    delta_durasi = durasi_sekarang - durasi_sebelum

    if durasi_sebelum > 0 and abs(delta_durasi) >= 0.005:
        persen = abs(delta_durasi) / durasi_sebelum * 100
        arah = "lebih cepat" if delta_durasi < 0 else "lebih lambat"
        catatan_durasi = f"{format_angka(persen, 1)}% {arah}"
    elif durasi_sebelum > 0:
        catatan_durasi = "sama dengan run pembanding"
    else:
        catatan_durasi = ""

    flaky = int(ringkasan.get("jumlah_flaky", 0) or 0)

    kartu = [
        buat_kartu_delta(
            "Berhasil",
            ringkasan.get("berhasil", 0),
            pembanding.get("berhasil", 0),
            arah="naik",
        ),
        buat_kartu_delta(
            "Gagal",
            ringkasan.get("gagal", 0),
            pembanding.get("gagal", 0),
            arah="turun",
        ),
        buat_kartu_delta(
            "Dilewati",
            ringkasan.get("dilewati", 0),
            pembanding.get("dilewati", 0),
            arah="turun",
        ),
        buat_kartu_delta(
            "Durasi",
            durasi_sekarang,
            durasi_sebelum,
            arah="turun",
            satuan="dtk",
            desimal=2,
            catatan=catatan_durasi,
        ),
        buat_kartu_delta(
            "Rerun / flaky",
            ringkasan.get("jumlah_ulang", 0),
            pembanding.get("jumlah_ulang", 0),
            arah="turun",
            catatan=f"{flaky} flaky pada run ini",
        ),
    ]

    if jenis == "sama":
        deskripsi = (
            "Selisih hasil run ini terhadap run terakhir "
            "dengan target yang sama."
        )
        peringatan = ""
    else:
        deskripsi = (
            "Selisih hasil run ini terhadap run terakhir "
            "yang tersedia; target kedua run berbeda."
        )
        peringatan = (
            '<p class="perbandingan-catatan">Target run pembanding '
            'berbeda; delta hanya indikatif.</p>'
        )

    waktu_pembanding = str(
        pembanding.get("waktu")
        or label_waktu(pembanding)
    )

    return (
        '<section class="bagian perbandingan" id="perbandingan">'
        '<div class="bagian-kepala">'
        '<div><p class="eyebrow">Perbandingan</p>'
        '<h2>Delta run sebelumnya</h2></div>'
        f'<p class="bagian-deskripsi">{deskripsi}</p>'
        '</div>'
        '<div class="panel perbandingan-panel">'
        '<div class="perbandingan-kepala">'
        '<div><span class="perbandingan-label">Run pembanding</span>'
        f'<strong>{html.escape(str(pembanding.get("id_sesi", "—")))}</strong>'
        '</div>'
        '<div class="perbandingan-meta">'
        f'<span>{html.escape(str(pembanding.get("target", "Semua skenario")))}</span>'
        f'<span>{html.escape(waktu_pembanding)}</span>'
        '</div></div>'
        + peringatan
        + '<div class="perbandingan-grid">'
        + "".join(kartu)
        + '</div></div></section>'
    )


def buat_kualitas_section(
    persentase_flaky,
    jumlah_ulang,
    jumlah_flaky,
    total,
    kategori,
):
    if persentase_flaky > BATAS_FLAKY:
        kelas = "bahaya"
    elif persentase_flaky > 0:
        kelas = "waspada"
    else:
        kelas = "aman"

    chip = "".join(
        f'<span class="kualitas-chip">{html.escape(label)} '
        f'<strong>{jumlah}</strong></span>'
        for label, jumlah in kategori.items()
    )

    if not chip:
        chip = '<span class="kualitas-chip netral">Tidak ada kegagalan</span>'

    peringatan = ""

    if persentase_flaky > BATAS_FLAKY:
        peringatan = (
            '<p class="kualitas-peringatan">'
            f'Flaky rate {format_angka(persentase_flaky, 1)}% melewati '
            f'ambang {format_angka(BATAS_FLAKY, 0)}%. '
            'Periksa skenario dengan badge Flaky.</p>'
        )

    return (
        '<div class="metrik-kualitas">'
        '<div class="kualitas-item">'
        '<span class="kualitas-label">Flaky rate</span>'
        f'<strong class="kualitas-nilai {kelas}">'
        f'{format_angka(persentase_flaky, 1)}%</strong>'
        f'<span class="kualitas-catatan">'
        f'{jumlah_flaky} dari {total} skenario</span>'
        '</div>'
        '<div class="kualitas-item">'
        '<span class="kualitas-label">Rerun</span>'
        f'<strong class="kualitas-nilai">{jumlah_ulang}</strong>'
        '<span class="kualitas-catatan">percobaan ulang</span>'
        '</div>'
        '<div class="kualitas-item">'
        '<span class="kualitas-label">Kategori kegagalan</span>'
        f'<div class="kualitas-chip-baris">{chip}</div>'
        '</div>'
        + peringatan
        + '</div>'
    )


def buat_grafik_tren(
    riwayat,
    kunci,
    label,
    satuan,
    maksimum=None,
    warna="teal",
):
    data = riwayat[-10:]

    if not data:
        return '<p class="kosong">Belum ada riwayat.</p>'

    lebar = 640
    tinggi = 190
    kiri = 48
    kanan = 16
    atas = 18
    bawah = 34
    area_lebar = lebar - kiri - kanan
    area_tinggi = tinggi - atas - bawah

    nilai = [
        float(item.get(kunci, 0) or 0)
        for item in data
    ]

    maks = maksimum if maksimum is not None else max(nilai)

    if maks <= 0:
        maks = 1

    if maksimum is None:
        maks *= 1.12

    def posisi_x(indeks):
        if len(data) == 1:
            return kiri + area_lebar / 2

        return kiri + area_lebar * indeks / (len(data) - 1)

    def posisi_y(nilai_item):
        porsi = min(max(nilai_item, 0), maks) / maks

        return atas + area_tinggi - porsi * area_tinggi

    if maksimum == 100:
        nilai_grid = [0, 50, 100]
    else:
        nilai_grid = [0, maks / 2, maks]

    garis_grid = []
    label_grid = []

    for nilai_item in nilai_grid:
        y = posisi_y(nilai_item)

        garis_grid.append(
            f'<line class="tren-grid" x1="{kiri}" y1="{y:.1f}" '
            f'x2="{lebar - kanan}" y2="{y:.1f}"></line>'
        )

        label_grid.append(
            f'<text class="tren-sumbu" x="{kiri - 8}" '
            f'y="{y + 4:.1f}" text-anchor="end">'
            f'{format_angka(nilai_item, 0)}</text>'
        )

    titik = []

    for indeks, item in enumerate(data):
        if kunci == "persentase":
            if nilai[indeks] >= 100:
                kelas = "titik-berhasil"
            elif nilai[indeks] > 0:
                kelas = "titik-dilewati"
            else:
                kelas = "titik-gagal"
        else:
            kelas = "titik-durasi"

        judul = (
            f'{item.get("waktu", label_waktu(item))} — '
            f'{format_angka(nilai[indeks])} {satuan}'
        )

        titik.append(
            f'<circle class="tren-titik {kelas}" '
            f'cx="{posisi_x(indeks):.1f}" '
            f'cy="{posisi_y(nilai[indeks]):.1f}" r="4.5">'
            f'<title>{html.escape(judul)}</title></circle>'
        )

    polyline = " ".join(
        f"{posisi_x(indeks):.1f},{posisi_y(nilai[indeks]):.1f}"
        for indeks in range(len(data))
    )

    area = ""

    if len(data) > 1:
        titik_area = (
            f"{posisi_x(0):.1f},{atas + area_tinggi:.1f} "
            f"{polyline} "
            f"{posisi_x(len(data) - 1):.1f},"
            f"{atas + area_tinggi:.1f}"
        )

        area = (
            f'<polygon class="tren-area {warna}" '
            f'points="{titik_area}"></polygon>'
        )

    label_x = [
        f'<text class="tren-sumbu" x="{posisi_x(0):.1f}" '
        f'y="{tinggi - 10}" text-anchor="start">'
        f'{html.escape(label_waktu(data[0]))}</text>'
    ]

    if len(data) > 1:
        label_x.append(
            f'<text class="tren-sumbu" '
            f'x="{posisi_x(len(data) - 1):.1f}" '
            f'y="{tinggi - 10}" text-anchor="end">'
            f'{html.escape(label_waktu(data[-1]))}</text>'
        )

    aria = (
        f"Grafik {label}: "
        + ", ".join(
            f"{label_waktu(item)} "
            f"{format_angka(nilai[indeks])} {satuan}"
            for indeks, item in enumerate(data)
        )
    )

    return (
        '<div class="tren-grafik">'
        f'<svg viewBox="0 0 {lebar} {tinggi}" role="img" '
        f'aria-label="{html.escape(aria, quote=True)}">'
        + "".join(garis_grid)
        + "".join(label_grid)
        + area
        + f'<polyline class="tren-garis {warna}" '
        f'points="{polyline}"></polyline>'
        + "".join(titik)
        + "".join(label_x)
        + '</svg></div>'
    )


def buat_tren_section(riwayat, sesi_aktif):
    if not riwayat:
        return ""

    terbaru = list(reversed(riwayat[-5:]))
    baris = []

    for entri in terbaru:
        gagal = int(entri.get("gagal", 0) or 0)
        rerun = int(entri.get("jumlah_ulang", 0) or 0)
        flaky = int(entri.get("jumlah_flaky", 0) or 0)
        kelas = "gagal" if gagal else "berhasil"
        status = "Gagal" if gagal else "Lulus"
        kelas_baris = (
            "baris-sekarang"
            if entri.get("id_sesi") == sesi_aktif
            else ""
        )

        if rerun:
            isi_rerun = str(rerun)
            if flaky:
                isi_rerun += (
                    ' <span class="badge-ulang">flaky</span>'
                )
        else:
            isi_rerun = '<span class="redup">—</span>'

        baris.append(
            f'<tr class="{kelas_baris}">'
            f'<td>{html.escape(label_waktu(entri))}</td>'
            f'<td>{html.escape(str(entri.get("target", "Semua skenario")))}</td>'
            f'<td>{entri.get("total", 0)}</td>'
            f'<td>{entri.get("berhasil", 0)}</td>'
            f'<td>{gagal}</td>'
            f'<td>{entri.get("dilewati", 0)}</td>'
            f'<td>{format_angka(float(entri.get("durasi", 0) or 0))} dtk</td>'
            f'<td>{isi_rerun}</td>'
            f'<td><span class="status {kelas}">{status}</span></td>'
            f'</tr>'
        )

    catatan = ""

    if len(riwayat) == 1:
        catatan = (
            '<p class="tren-catatan">Jalankan suite beberapa kali '
            'untuk melihat tren yang lebih bermakna.</p>'
        )

    return (
        '<section class="bagian" id="tren">'
        '<div class="bagian-kepala">'
        '<div><p class="eyebrow">Riwayat</p>'
        '<h2>Tren pengujian</h2></div>'
        '<p class="bagian-deskripsi">Perbandingan tingkat lulus '
        'dan durasi dari 10 run terakhir. Arahkan kursor ke titik '
        'untuk melihat detail.</p>'
        '</div>'
        '<div class="grid-dua tren-grid-dua">'
        '<div class="panel">'
        '<div class="panel-kepala"><span>Tingkat lulus</span>'
        '<span>10 run terakhir</span></div>'
        + buat_grafik_tren(
            riwayat,
            "persentase",
            "tingkat lulus",
            "%",
            maksimum=100,
            warna="lulus",
        )
        + '</div>'
        '<div class="panel">'
        '<div class="panel-kepala"><span>Durasi sesi</span>'
        '<span>10 run terakhir</span></div>'
        + buat_grafik_tren(
            riwayat,
            "durasi",
            "durasi sesi",
            "dtk",
            warna="teal",
        )
        + '</div></div>'
        + catatan
        + '<div class="tren-riwayat">'
        '<div class="panel-kepala"><span>Run terbaru</span>'
        '<span>5 terakhir</span></div>'
        '<div class="tabel-wrapper">'
        '<table class="tabel tren-tabel"><thead><tr>'
        '<th>Waktu</th><th>Target</th><th>Total</th>'
        '<th>Lulus</th><th>Gagal</th><th>Lewat</th>'
        '<th>Durasi</th><th>Rerun</th><th>Status</th>'
        '</tr></thead><tbody>'
        + "".join(baris)
        + '</tbody></table></div></div>'
        '<p class="tren-legenda">Titik hijau = 100%, '
        'kuning = sebagian, merah = gagal. '
        'Badge flaky = lulus setelah rerun.</p>'
        '</section>'
    )


def cari_trace(nama_teknis):
    if not TEST_RESULTS_DIR.exists():
        return None

    _, fungsi = pecah_nama(nama_teknis)
    fungsi = fungsi.lower()

    if not fungsi:
        return None

    kandidat = []

    for berkas in TEST_RESULTS_DIR.rglob("trace.zip"):
        kandidat.append(berkas)

        if fungsi in str(berkas.parent).lower():
            return berkas

    if len(kandidat) == 1:
        return kandidat[0]

    return None


def tautan_relatif(berkas):
    try:
        return Path(
            os.path.relpath(berkas, REPORT_DIR)
        ).as_posix()
    except ValueError:
        return Path(berkas).as_posix()


def buat_sorotan_section(daftar_hasil):
    gagal = [
        item for item in daftar_hasil
        if item["status"] == "Gagal"
    ]

    if not gagal:
        return ""

    kartu = []

    for item in gagal[:6]:
        nama_teknis = item["nama"]
        nama_ramah = nama_tampilan(nama_teknis)
        label_modul = nama_modul(nama_teknis)
        pesan = item.get("pesan") or "Tidak ada pesan tambahan."
        nama_screenshot = nama_file_aman(nama_teknis) + ".png"
        file_screenshot = SCREENSHOT_DIR / nama_screenshot

        if file_screenshot.exists():
            sumber = html.escape(
                tautan_relatif(file_screenshot),
                quote=True
            )

            bukti = (
                f'<a class="sorotan-gambar" href="{sumber}" '
                f'target="_blank" rel="noopener">'
                f'<img src="{sumber}" alt="Tangkapan layar '
                f'{html.escape(nama_ramah, quote=True)}" '
                f'loading="lazy"></a>'
            )
        else:
            bukti = (
                '<div class="sorotan-gambar sorotan-kosong">'
                'Tidak ada tangkapan layar</div>'
            )

        trace = cari_trace(nama_teknis)

        if trace:
            tautan_trace = html.escape(
                tautan_relatif(trace),
                quote=True
            )

            aksi_trace = (
                f'<a class="tombol-garis" href="{tautan_trace}" '
                f'target="_blank" rel="noopener">Buka trace</a>'
            )
            catatan_trace = "Trace memuat console dan network log."
        else:
            aksi_trace = ""
            catatan_trace = (
                "Trace tidak ditemukan. Periksa folder test-results."
            )

        perintah = (
            f'python -m pytest "{nama_teknis}" -v'
        )

        kartu.append(
            f'<article class="sorotan-kartu">'
            f'<div class="sorotan-bukti">{bukti}</div>'
            f'<div class="sorotan-isi">'
            f'<div class="sorotan-kepala">'
            f'<span class="status gagal">Gagal</span>'
            f'<span class="sorotan-modul">'
            f'{html.escape(label_modul)} · '
            f'{format_angka(item["durasi"])} dtk</span>'
            f'</div>'
            f'<h3>{html.escape(nama_ramah)}</h3>'
            f'<pre class="sorotan-pesan">{html.escape(pesan)}</pre>'
            f'<div class="sorotan-aksi">'
            f'{aksi_trace}'
            f'<button type="button" class="tombol-salin" '
            f'data-salin="{html.escape(perintah, quote=True)}">'
            f'Salin perintah</button>'
            f'</div>'
            f'<code class="sorotan-perintah">'
            f'{html.escape(perintah)}</code>'
            f'<p class="sorotan-catatan">'
            f'{html.escape(catatan_trace)}</p>'
            f'</div></article>'
        )

    sisa = ""

    if len(gagal) > 6:
        sisa = (
            f'<p class="sorotan-sisa">+{len(gagal) - 6} '
            'kegagalan lainnya tersedia di tabel skenario.</p>'
        )

    return (
        '<section class="bagian" id="kegagalan">'
        '<div class="bagian-kepala">'
        '<div><p class="eyebrow">Failure spotlight</p>'
        '<h2>Sorotan kegagalan</h2></div>'
        '<p class="bagian-deskripsi">Bukti visual dan langkah '
        'reproduksi untuk skenario yang gagal.</p>'
        '</div>'
        '<div class="sorotan-grid">'
        + "".join(kartu)
        + '</div>'
        + sisa
        + '</section>'
    )


def render_template(**kwargs):
    isi = TEMPLATE.read_text(encoding="utf-8")

    for kunci, nilai in kwargs.items():
        isi = isi.replace(
            "{{" + kunci + "}}",
            str(nilai)
        )

    return isi


def buat_laporan(
    daftar_hasil,
    exitstatus,
    durasi_sesi=None,
    target=None,
    simpan_riwayat=True,
):
    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    SCREENSHOT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    sekarang = datetime.now().astimezone()
    tanggal = tanggal_indonesia(sekarang)
    sesi = id_sesi(sekarang)
    target = (
        target
        or os.environ.get(
            "TARGET_PENGUJIAN",
            "Semua skenario"
        )
    )

    total = len(daftar_hasil)

    berhasil = sum(
        1 for item in daftar_hasil
        if item["status"] == "Berhasil"
    )

    gagal = sum(
        1 for item in daftar_hasil
        if item["status"] == "Gagal"
    )

    dilewati = sum(
        1 for item in daftar_hasil
        if item["status"] == "Dilewati"
    )

    jumlah_ulang = sum(
        1 for item in daftar_hasil
        if item.get("pernah_gagal")
    )

    jumlah_flaky = sum(
        1 for item in daftar_hasil
        if item.get("pernah_gagal")
        and item["status"] == "Berhasil"
    )

    persentase_flaky = (
        jumlah_flaky / total * 100
        if total
        else 0
    )

    kategori_kegagalan = kelompokkan_kegagalan(daftar_hasil)

    total_durasi = sum(
        item["durasi"]
        for item in daftar_hasil
    )

    if durasi_sesi is None:
        durasi_sesi = total_durasi

    persentase = (
        berhasil / total * 100
        if total
        else 0
    )

    status_sesi = {
        0: "Seluruh proses pengujian selesai.",
        1: "Terdapat skenario pengujian yang gagal.",
        2: "Proses pengujian dihentikan.",
        3: "Terjadi kesalahan internal pada Pytest.",
        4: "Terdapat kesalahan konfigurasi atau perintah.",
        5: "Tidak ditemukan skenario pengujian."
    }

    keterangan_sesi = status_sesi.get(
        exitstatus,
        "Proses pengujian selesai."
    )

    if total == 0:
        status_kelas = "kosong"
        status_label = "TIDAK ADA DATA"
        status_keterangan = "Belum ada skenario pengujian yang dijalankan."
    elif gagal > 0:
        status_kelas = "gagal"
        status_label = "GAGAL"
        status_keterangan = (
            f"{gagal} skenario gagal. "
            "Periksa rincian teknis di bawah."
        )
    elif dilewati > 0:
        status_kelas = "lulus"
        status_label = "LULUS"
        status_keterangan = (
            f"Seluruh skenario selesai; "
            f"{dilewati} skenario dilewati."
        )
    else:
        status_kelas = "lulus"
        status_label = "LULUS"
        status_keterangan = "Seluruh skenario selesai sesuai harapan."

    if jumlah_ulang:
        if jumlah_flaky:
            catatan_ulang = (
                f"{jumlah_ulang} skenario dijalankan ulang; "
                f"{jumlah_flaky} flaky (lulus setelah rerun)."
            )
        else:
            catatan_ulang = (
                f"{jumlah_ulang} skenario dijalankan ulang; "
                "tidak ada yang flaky."
            )
    else:
        catatan_ulang = "Tidak ada percobaan ulang atau skenario flaky."

    if persentase == 100:
        kelas_persentase = "warna-berhasil"
    elif persentase > 0:
        kelas_persentase = "warna-dilewati"
    else:
        kelas_persentase = "warna-gagal"

    durasi_maks = max(
        (item["durasi"] for item in daftar_hasil),
        default=0
    )

    skala_durasi = durasi_maks or 1

    lingkungan = [
        ("ID sesi", sesi),
        ("Waktu eksekusi", tanggal),
        ("Versi Python", platform.python_version()),
        ("Versi Pytest", pytest.__version__),
        ("Versi Playwright", ambil_versi("playwright")),
        ("Peramban", "Chromium"),
        ("Sistem operasi", nama_sistem_operasi()),
        (
            "Mode peramban",
            "Tanpa tampilan" if HEADLESS else "Dengan tampilan"
        ),
        ("Batas waktu", f"{format_bulat(DEFAULT_TIMEOUT)} md"),
    ]

    lingkungan_html = "".join(
        f'<div class="spec-item">'
        f'<dt>{html.escape(str(nama))}</dt>'
        f'<dd>{html.escape(str(nilai))}</dd>'
        f'</div>'
        for nama, nilai in lingkungan
    )

    modul = defaultdict(
        lambda: {
            "total": 0,
            "berhasil": 0,
            "gagal": 0,
            "dilewati": 0,
            "durasi": 0.0,
        }
    )

    for item in daftar_hasil:
        label = nama_modul(item["nama"])
        data = modul[label]

        data["total"] += 1
        data["durasi"] += item["durasi"]

        if item["status"] == "Berhasil":
            data["berhasil"] += 1
        elif item["status"] == "Gagal":
            data["gagal"] += 1
        elif item["status"] == "Dilewati":
            data["dilewati"] += 1

    modul_items = sorted(
        modul.items(),
        key=lambda pasangan: pasangan[1]["durasi"],
        reverse=True
    )

    modul_maks = max(
        (data["durasi"] for _, data in modul_items),
        default=0
    ) or 1

    baris_modul = []

    for label, data in modul_items:
        persen = data["durasi"] / modul_maks * 100
        persen_lulus = (
            data["berhasil"] / data["total"] * 100
            if data["total"]
            else 0
        )

        if persen_lulus == 100:
            kelas_lulus = "lulus-penuh"
        elif persen_lulus == 0:
            kelas_lulus = "lulus-nol"
        else:
            kelas_lulus = "lulus-sebagian"

        baris_modul.append(
            f'<div class="modul-baris">'
            f'<div class="modul-identitas">'
            f'<strong>{html.escape(label)}</strong>'
            f'<span>{data["total"]} skenario · '
            f'{data["berhasil"]} lulus</span>'
            f'</div>'
            f'<div class="modul-track" role="img" '
            f'aria-label="Durasi modul {html.escape(label, quote=True)}: '
            f'{format_angka(data["durasi"])} detik">'
            f'<span class="modul-isi" '
            f'style="width: {persen:.1f}%"></span>'
            f'</div>'
            f'<div class="modul-durasi">'
            f'{format_angka(data["durasi"])} dtk</div>'
            f'<div class="modul-lulus {kelas_lulus}">'
            f'{format_angka(persen_lulus, 0)}%</div>'
            f'</div>'
        )

    modul_html = "".join(baris_modul) or (
        '<p class="kosong">Belum ada data modul.</p>'
    )

    statistik = statistik_durasi(daftar_hasil)
    kesehatan_html = buat_kesehatan(
        total,
        berhasil,
        gagal,
        dilewati,
        persentase,
    )
    histogram_html = buat_histogram(daftar_hasil)
    rentang_html = buat_rentang(statistik)
    donat_html = buat_donat(modul_items, total_durasi)

    opsi_modul_html = "".join(
        f'<option value="{html.escape(label, quote=True)}">'
        f'{html.escape(label)}</option>'
        for label, _ in modul_items
    )

    skenario_terlama = sorted(
        daftar_hasil,
        key=lambda item: item["durasi"],
        reverse=True
    )[:5]

    baris_terlama = []

    for item in skenario_terlama:
        persen = item["durasi"] / skala_durasi * 100
        nama = nama_tampilan(item["nama"])
        kelas = kelas_status(item["status"])

        baris_terlama.append(
            f'<div class="lama-baris">'
            f'<div class="lama-nama" '
            f'title="{html.escape(nama, quote=True)}">'
            f'{html.escape(nama)}</div>'
            f'<div class="lama-track" role="img" '
            f'aria-label="Durasi {html.escape(nama, quote=True)}: '
            f'{format_angka(item["durasi"])} detik">'
            f'<span class="lama-isi {kelas}" '
            f'style="width: {persen:.1f}%"></span>'
            f'</div>'
            f'<div class="lama-durasi">'
            f'{format_angka(item["durasi"])} dtk</div>'
            f'</div>'
        )

    terlama_html = "".join(baris_terlama) or (
        '<p class="kosong">Belum ada data durasi.</p>'
    )

    baris_sinyal = []

    for nomor, item in enumerate(daftar_hasil, start=1):
        status = item["status"] or "Tidak diketahui"
        kelas = kelas_status(status)
        nama = nama_tampilan(item["nama"])
        durasi = format_angka(item["durasi"])
        tinggi = max(7.0, item["durasi"] / skala_durasi * 100)
        aria = f"{nama} — {status}, {durasi} detik"

        baris_sinyal.append(
            f'<span class="sinyal" tabindex="0" role="img" '
            f'aria-label="{html.escape(aria, quote=True)}" '
            f'style="--tinggi: {tinggi:.1f}%; --i: {nomor};" '
            f'data-nama="{html.escape(nama, quote=True)}" '
            f'data-status="{html.escape(status, quote=True)}" '
            f'data-durasi="{durasi}">'
            f'<span class="sinyal-batang {kelas}"></span>'
            f'</span>'
        )

    sinyal_html = "".join(baris_sinyal)

    baris_tabel = []

    for nomor, item in enumerate(daftar_hasil, start=1):
        status = item["status"] or "Tidak diketahui"
        kelas = kelas_status(status)
        label_modul = nama_modul(item["nama"])
        nama_ramah = nama_tampilan(item["nama"])
        nama_teknis = item["nama"]
        durasi = format_angka(item["durasi"])
        persen = max(3.0, item["durasi"] / skala_durasi * 100)
        pesan = item["pesan"] or "Tidak ada pesan tambahan."

        badge_ulang = ""

        if item.get("pernah_gagal"):
            label_ulang = (
                "Flaky"
                if status == "Berhasil"
                else "Rerun"
            )
            badge_ulang = (
                f'<span class="badge-ulang">{label_ulang}</span>'
            )

        nama_screenshot = (
            nama_file_aman(nama_teknis) + ".png"
        )

        file_screenshot = (
            SCREENSHOT_DIR / nama_screenshot
        )

        if file_screenshot.exists():
            bukti = (
                f'<a class="tautan-bukti" '
                f'href="../screenshots/'
                f'{html.escape(nama_screenshot, quote=True)}" '
                f'target="_blank" rel="noopener">Lihat</a>'
            )
        else:
            bukti = '<span class="redup">—</span>'

        baris_tabel.append(
            f'<tr data-status="{kelas}" '
            f'data-modul="{html.escape(label_modul, quote=True)}">'
            f'<td class="nomor">{nomor}</td>'
            f'<td>'
            f'<div class="nama-skenario">'
            f'{html.escape(nama_ramah)}</div>'
            f'<div class="meta-skenario">'
            f'<span>{html.escape(label_modul)}</span>'
            f'{badge_ulang}'
            f'</div>'
            f'<details class="rincian">'
            f'<summary>Lihat rincian teknis</summary>'
            f'<dl>'
            f'<dt>Nama teknis</dt>'
            f'<dd><code>{html.escape(nama_teknis)}</code></dd>'
            f'<dt>Pesan</dt>'
            f'<dd><pre>{html.escape(pesan)}</pre></dd>'
            f'</dl>'
            f'</details>'
            f'</td>'
            f'<td><span class="status {kelas}">'
            f'{html.escape(status)}</span></td>'
            f'<td class="sel-durasi">'
            f'<div class="durasi-angka">{durasi} dtk</div>'
            f'<div class="durasi-track" aria-hidden="true">'
            f'<span class="durasi-isi" '
            f'style="width: {persen:.1f}%"></span>'
            f'</div>'
            f'</td>'
            f'<td>{bukti}</td>'
            f'</tr>'
        )

    baris_tabel_html = "".join(baris_tabel)

    if not baris_tabel_html:
        baris_tabel_html = (
            '<tr class="baris-kosong">'
            '<td colspan="5">Belum ada skenario pengujian '
            'yang dijalankan.</td>'
            '</tr>'
        )

    lokasi_laporan = (
        REPORT_DIR / "laporan_pengujian.html"
    )

    ringkasan = {
        "total": total,
        "berhasil": berhasil,
        "gagal": gagal,
        "dilewati": dilewati,
        "durasi": round(durasi_sesi, 2),
        "total_durasi_test": round(total_durasi, 2),
        "persentase": round(persentase, 2),
        "jumlah_ulang": jumlah_ulang,
        "jumlah_flaky": jumlah_flaky,
        "persentase_flaky": round(persentase_flaky, 2),
        "kategori_kegagalan": kategori_kegagalan,
        "status_sesi": keterangan_sesi,
        "exitstatus": exitstatus,
        "id_sesi": sesi,
        "laporan": str(lokasi_laporan),
        "waktu": tanggal,
        "target": target,
    }

    entri_riwayat = {
        kunci: ringkasan[kunci]
        for kunci in (
            "total",
            "berhasil",
            "gagal",
            "dilewati",
            "durasi",
            "total_durasi_test",
            "persentase",
            "jumlah_ulang",
            "jumlah_flaky",
            "persentase_flaky",
            "status_sesi",
            "exitstatus",
            "id_sesi",
            "waktu",
            "target",
        )
    }

    riwayat = [
        item for item in baca_riwayat()
        if item.get("id_sesi") != sesi
    ]

    riwayat.append(entri_riwayat)
    riwayat = riwayat[-BATAS_RIWAYAT:]

    tren_html = buat_tren_section(riwayat, sesi)
    perbandingan_html = buat_perbandingan(
        riwayat,
        sesi,
        target,
        ringkasan,
    )
    kualitas_html = buat_kualitas_section(
        persentase_flaky,
        jumlah_ulang,
        jumlah_flaky,
        total,
        kategori_kegagalan,
    )
    sorotan_html = buat_sorotan_section(daftar_hasil)

    laporan_html = render_template(
        ID_SESI=sesi,
        TANGGAL=tanggal,
        STATUS_KELAS=status_kelas,
        STATUS_LABEL=status_label,
        STATUS_KETERANGAN=html.escape(status_keterangan),
        TOTAL=total,
        BERHASIL=berhasil,
        GAGAL=gagal,
        DILEWATI=dilewati,
        PERSENTASE=format_angka(persentase, 1) + "%",
        KELAS_PERSENTASE=kelas_persentase,
        DURASI=format_angka(durasi_sesi),
        DURASI_MAKS=format_angka(durasi_maks),
        TOTAL_DURASI=format_angka(total_durasi),
        CATATAN_ULANG=html.escape(catatan_ulang),
        KUALITAS=kualitas_html,
        SINYAL=sinyal_html,
        KESEHATAN=kesehatan_html,
        HISTOGRAM=histogram_html,
        RENTANG=rentang_html,
        DONAT=donat_html,
        PERBANDINGAN=perbandingan_html,
        TREN_SECTION=tren_html,
        SOROTAN_SECTION=sorotan_html,
        MODUL=modul_html,
        TERLAMA=terlama_html,
        OPSI_MODUL=opsi_modul_html,
        LINGKUNGAN=lingkungan_html,
        BARIS_TABEL=baris_tabel_html,
    )

    lokasi_laporan.write_text(
        laporan_html,
        encoding="utf-8"
    )

    (REPORT_DIR / "ringkasan.json").write_text(
        json.dumps(
            ringkasan,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    if simpan_riwayat:
        catat_riwayat(entri_riwayat)

    print("\n======================================")
    print("LAPORAN PENGUJIAN BERHASIL DIBUAT")
    print("======================================")
    print(f"ID sesi         : {sesi}")
    print(f"Total pengujian : {total}")
    print(f"Berhasil        : {berhasil}")
    print(f"Gagal           : {gagal}")
    print(f"Dilewati        : {dilewati}")
    print(f"Durasi sesi     : {format_angka(durasi_sesi)} detik")
    print(f"Lokasi laporan  : {lokasi_laporan}")
    print("======================================\n")
