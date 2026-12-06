import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "reports"
SCREENSHOT_DIR = ROOT / "screenshots"
TEST_RESULTS_DIR = ROOT / "test-results"
LAPORAN = REPORT_DIR / "laporan_pengujian.html"
RINGKASAN = REPORT_DIR / "ringkasan.json"
LOG_TEKNIS = REPORT_DIR / "log_teknis.txt"

TARGET = {
    "semua": [],
    "smoke": ["-m", "smoke"],
    "regression": ["-m", "regression"],
    "api": ["tests/api"],
}

LABEL_TARGET = {
    "semua": "Semua skenario",
    "smoke": "Smoke test",
    "regression": "Regression test",
    "api": "API test",
}


def tampilkan_path(path):
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def bersihkan_artefak():
    if SCREENSHOT_DIR.exists():
        for berkas in SCREENSHOT_DIR.glob("*"):
            if berkas.is_file():
                berkas.unlink()

    if TEST_RESULTS_DIR.exists():
        shutil.rmtree(TEST_RESULTS_DIR)


def baca_ringkasan():
    if not RINGKASAN.exists():
        return None

    try:
        data = json.loads(
            RINGKASAN.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError):
        return None

    return data if isinstance(data, dict) else None


def cetak_ringkasan(ringkasan, durasi):
    total = ringkasan.get("total", 0)
    berhasil = ringkasan.get("berhasil", 0)
    gagal = ringkasan.get("gagal", 0)
    dilewati = ringkasan.get("dilewati", 0)
    status = ringkasan.get(
        "status_sesi",
        "Proses pengujian selesai."
    )
    laporan = tampilkan_path(
        ringkasan.get("laporan", str(LAPORAN))
    )

    print()
    print("=" * 46)
    print("  HASIL AKHIR PENGUJIAN")
    print("=" * 46)
    print(f"  Total pengujian : {total}")
    print(f"  Berhasil        : {berhasil}")
    print(f"  Gagal           : {gagal}")
    print(f"  Dilewati        : {dilewati}")
    print(f"  Durasi proses   : {durasi:.1f} detik")
    print(f"  Status          : {status}")
    print(f"  Laporan         : {laporan}")
    print("=" * 46)

    if gagal:
        print("  Periksa rincian kegagalan pada laporan HTML.")
        print(f"  Log teknis      : {tampilkan_path(LOG_TEKNIS)}")
        print("=" * 46)


def buka_laporan():
    if LAPORAN.exists():
        webbrowser.open(LAPORAN.resolve().as_uri())


def jalankan(target, buka, bersih, terlihat):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    if bersih:
        bersihkan_artefak()

    for berkas in (RINGKASAN, LOG_TEKNIS):
        if berkas.exists():
            berkas.unlink()

    perintah = [
        sys.executable,
        "-m",
        "pytest",
        *TARGET[target]
    ]

    lingkungan = os.environ.copy()
    lingkungan["TARGET_PENGUJIAN"] = LABEL_TARGET[target]

    mode = "Dengan tampilan" if terlihat else "Tanpa tampilan"

    print("=" * 46)
    print("  MODE PRESENTASI PENGUJIAN")
    print("=" * 46)
    print(f"  Target          : {LABEL_TARGET[target]}")
    print(f"  Mode            : {mode}")
    print("=" * 46)
    print("  Mohon tunggu, pengujian sedang berjalan...")
    print()

    mulai = time.perf_counter()
    proses = None
    tampilkan_progres = sys.stdout.isatty()

    try:
        with LOG_TEKNIS.open(
            "w",
            encoding="utf-8",
            errors="replace"
        ) as log:

            proses = subprocess.Popen(
                perintah,
                cwd=ROOT,
                stdout=log,
                stderr=subprocess.STDOUT,
                env=lingkungan,
            )

            while proses.poll() is None:
                if tampilkan_progres:
                    durasi = time.perf_counter() - mulai
                    print(
                        f"\r  Sedang menjalankan pengujian... "
                        f"{durasi:5.1f} detik",
                        end="",
                        flush=True,
                    )
                time.sleep(0.5)

        durasi = time.perf_counter() - mulai
        akhir = (
            f"  Pengujian selesai dalam "
            f"{durasi:.1f} detik."
        )

        if tampilkan_progres:
            print(f"\r{akhir}          ")
        else:
            print(akhir)

    except KeyboardInterrupt:
        print("\n\n  Pengujian dihentikan oleh pengguna.")

        if proses and proses.poll() is None:
            proses.terminate()

            try:
                proses.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proses.kill()

        return 130

    except OSError as error:
        print(f"\n  Gagal menjalankan pengujian: {error}")
        return 1

    kode = proses.returncode if proses else 1
    ringkasan = baca_ringkasan()

    if ringkasan is None:
        print()
        print("=" * 46)
        print("  RINGKASAN TIDAK TERSEDIA")
        print("=" * 46)
        print(f"  Kode keluar     : {kode}")
        print(f"  Log teknis      : {tampilkan_path(LOG_TEKNIS)}")
        print("=" * 46)
        return kode

    cetak_ringkasan(ringkasan, durasi)

    if buka:
        buka_laporan()

    return kode


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Menjalankan pengujian dengan ringkasan "
            "terminal Bahasa Indonesia."
        )
    )

    parser.add_argument(
        "--target",
        choices=TARGET,
        default="semua",
        help="Skenario yang dijalankan."
    )

    parser.add_argument(
        "--buka-laporan",
        action="store_true",
        help="Buka laporan HTML setelah pengujian selesai."
    )

    parser.add_argument(
        "--bersihkan",
        action="store_true",
        help="Hapus screenshot dan test-results lama."
    )

    parser.add_argument(
        "--terlihat",
        action="store_true",
        help="Tampilkan jendela browser."
    )

    args = parser.parse_args()

    os.environ["HEADLESS"] = (
        "false" if args.terlihat else "true"
    )

    return jalankan(
        args.target,
        args.buka_laporan,
        args.bersihkan,
        args.terlihat
    )


if __name__ == "__main__":
    raise SystemExit(main())
