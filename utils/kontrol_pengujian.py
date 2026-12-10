import argparse
import json
import mimetypes
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.settings import (  # noqa: E402
    REPORT_DIR,
    SCREENSHOT_DIR,
    TEST_RESULTS_DIR,
)

HTML_KONTROL = ROOT / "templates" / "kontrol.html"
LAPORAN = REPORT_DIR / "laporan_pengujian.html"
RINGKASAN = REPORT_DIR / "ringkasan.json"
RIWAYAT = REPORT_DIR / "riwayat.json"

BATAS_DIAM = 300
BATAS_TOTAL = 1800

TARGET = {
    "semua": {
        "label": "Semua skenario",
        "argumen": [],
        "jumlah": 27,
    },
    "smoke": {
        "label": "Smoke test",
        "argumen": ["-m", "smoke"],
        "jumlah": 4,
    },
    "regression": {
        "label": "Regression test",
        "argumen": ["-m", "regression"],
        "jumlah": 13,
    },
    "api": {
        "label": "API test",
        "argumen": ["tests/api"],
        "jumlah": 10,
    },
}


def baca_json(berkas):
    if not berkas.exists():
        return None

    try:
        return json.loads(
            berkas.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError):
        return None


def baca_riwayat_ringkas():
    data = baca_json(RIWAYAT)

    if not isinstance(data, list):
        return []

    return [
        item for item in data[-5:][::-1]
        if isinstance(item, dict)
    ]


def bersihkan_artefak():
    for folder in (SCREENSHOT_DIR, TEST_RESULTS_DIR):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True, exist_ok=True)


class Runner:
    def __init__(self):
        self.lock = threading.Lock()
        self.proses = None
        self.utas = None
        self.target = "semua"
        self.label = TARGET["semua"]["label"]
        self.log = deque(maxlen=3000)
        self.mulai = None
        self.selesai = None
        self.kode = None
        self.lulus = 0
        self.gagal = 0
        self.dilewati = 0
        self.ringkasan = None
        self.buka = True
        self.port = 0

    def jalankan(self, target, bersih=True, buka=True):
        if target not in TARGET:
            return False, "Target pengujian tidak dikenal."

        with self.lock:
            if self.proses and self.proses.poll() is None:
                return False, "Pengujian sedang berjalan."

            if bersih:
                bersihkan_artefak()

            if RINGKASAN.exists():
                try:
                    RINGKASAN.unlink()
                except OSError:
                    pass

            self.log.clear()
            self.target = target
            self.label = TARGET[target]["label"]
            self.mulai = time.perf_counter()
            self.selesai = None
            self.kode = None
            self.lulus = 0
            self.gagal = 0
            self.dilewati = 0
            self.ringkasan = None
            self.buka = bool(buka)

            lingkungan = os.environ.copy()
            lingkungan["TARGET_PENGUJIAN"] = self.label
            lingkungan["PYTHONUNBUFFERED"] = "1"

            perintah = [
                sys.executable,
                "-m",
                "pytest",
                *TARGET[target]["argumen"],
            ]

            try:
                self.proses = subprocess.Popen(
                    perintah,
                    cwd=ROOT,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    env=lingkungan,
                    creationflags=getattr(
                        subprocess,
                        "CREATE_NEW_PROCESS_GROUP",
                        0,
                    ),
                )
            except OSError as error:
                self.log.append(
                    f"Gagal menjalankan pengujian: {error}"
                )
                self.kode = -1
                self.selesai = time.perf_counter()

                return False, f"Gagal menjalankan pengujian: {error}"

            self.utas = threading.Thread(
                target=self._pantau,
                args=(self.proses,),
                daemon=True,
            )
            self.utas.start()

            return True, "Pengujian dimulai."

    def _catat_baris(self, baris):
        baris = baris.rstrip()

        with self.lock:
            self.log.append(baris)

            if "::" in baris:
                if " PASSED" in baris:
                    self.lulus += 1
                elif " FAILED" in baris:
                    self.gagal += 1
                elif " SKIPPED" in baris:
                    self.dilewati += 1

    def _kuras_antrian(self, antrian):
        while True:
            try:
                baris = antrian.get_nowait()
            except queue.Empty:
                return

            if baris is None:
                return

            self._catat_baris(baris)

    @staticmethod
    def _kill_tree(proses):
        if proses.poll() is not None:
            return

        if os.name == "nt":
            subprocess.run(
                [
                    "taskkill",
                    "/F",
                    "/T",
                    "/PID",
                    str(proses.pid),
                ],
                capture_output=True,
                check=False,
            )
        else:
            proses.terminate()

        try:
            proses.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proses.kill()

    def _pantau(self, proses):
        antrian = queue.Queue()

        def baca_output():
            try:
                for baris in proses.stdout:
                    antrian.put(baris)
            except (OSError, ValueError):
                pass
            finally:
                antrian.put(None)

        threading.Thread(
            target=baca_output,
            daemon=True,
        ).start()

        batas_total = time.perf_counter() + BATAS_TOTAL
        terakhir_output = time.perf_counter()
        alasan_henti = ""
        selesai_baca = False

        try:
            while True:
                if proses.poll() is not None:
                    self._kuras_antrian(antrian)
                    break

                try:
                    baris = antrian.get(timeout=0.5)
                except queue.Empty:
                    sekarang = time.perf_counter()

                    if sekarang - terakhir_output >= BATAS_DIAM:
                        alasan_henti = (
                            f"tidak ada output selama {BATAS_DIAM} detik"
                        )
                    elif sekarang >= batas_total:
                        alasan_henti = (
                            f"batas total {BATAS_TOTAL} detik terlampaui"
                        )

                    if alasan_henti:
                        self._kill_tree(proses)

                        with self.lock:
                            self.log.append(
                                "Pengujian dihentikan otomatis: "
                                f"{alasan_henti}."
                            )

                        break

                    continue

                if baris is None:
                    selesai_baca = True
                    continue

                if selesai_baca:
                    continue

                terakhir_output = time.perf_counter()
                self._catat_baris(baris)

            proses.wait()

            with self.lock:
                self.kode = proses.returncode
                self.selesai = time.perf_counter()
                self.ringkasan = baca_json(RINGKASAN)

                if isinstance(self.ringkasan, dict):
                    self.lulus = int(
                        self.ringkasan.get(
                            "berhasil",
                            self.lulus,
                        )
                    )
                    self.gagal = int(
                        self.ringkasan.get(
                            "gagal",
                            self.gagal,
                        )
                    )
                    self.dilewati = int(
                        self.ringkasan.get(
                            "dilewati",
                            self.dilewati,
                        )
                    )

                if alasan_henti:
                    self.log.append(
                        "Proses dihentikan otomatis "
                        f"(kode {self.kode})."
                    )
                else:
                    self.log.append(
                        f"Proses selesai dengan kode {self.kode}."
                    )

            if self.buka and LAPORAN.exists():
                webbrowser.open(
                    f"http://127.0.0.1:{self.port}/laporan"
                )
        except Exception as error:  # noqa: BLE001
            with self.lock:
                self.log.append(
                    f"Kesalahan pemantauan: {error}"
                )
                self.kode = -1
                self.selesai = time.perf_counter()

    def hentikan(self):
        with self.lock:
            if not self.proses or self.proses.poll() is not None:
                return False, "Tidak ada pengujian yang berjalan."

            self._kill_tree(self.proses)

            self.kode = self.proses.returncode
            self.selesai = time.perf_counter()
            self.log.append("Pengujian dihentikan oleh pengguna.")

            return True, "Pengujian dihentikan."

    def status(self):
        with self.lock:
            berjalan = (
                self.proses is not None
                and self.proses.poll() is None
            )

            if self.mulai is None:
                durasi = 0.0
            elif berjalan:
                durasi = time.perf_counter() - self.mulai
            elif self.selesai is not None:
                durasi = self.selesai - self.mulai
            else:
                durasi = 0.0

            ringkasan = self.ringkasan
            jumlah_target = TARGET[self.target]["jumlah"]
            total = jumlah_target

            if isinstance(ringkasan, dict):
                total = int(ringkasan.get("total", total))

            return {
                "berjalan": berjalan,
                "kode": self.kode,
                "target": self.target,
                "target_label": self.label,
                "durasi": round(durasi, 2),
                "lulus": self.lulus,
                "gagal": self.gagal,
                "dilewati": self.dilewati,
                "selesai": (
                    self.lulus
                    + self.gagal
                    + self.dilewati
                ),
                "total": total,
                "ringkasan": ringkasan,
                "log": "\n".join(self.log),
                "laporan_url": (
                    "/laporan" if LAPORAN.exists() else None
                ),
                "riwayat": baca_riwayat_ringkas(),
            }


class Handler(BaseHTTPRequestHandler):
    server_version = "KontrolPengujian/1.0"

    @property
    def runner(self):
        return self.server.runner

    def log_message(self, format, *args):
        return

    def _kirim_bytes(self, isi, tipe, kode=200):
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)

    def _kirim_json(self, data, kode=200):
        isi = json.dumps(
            data,
            ensure_ascii=False,
        ).encode("utf-8")

        self._kirim_bytes(
            isi,
            "application/json; charset=utf-8",
            kode,
        )

    def _kirim_berkas(self, berkas, tipe):
        if not berkas.exists() or not berkas.is_file():
            self._kirim_json(
                {"pesan": "Berkas tidak ditemukan."},
                404,
            )
            return

        try:
            isi = berkas.read_bytes()
        except OSError as error:
            self._kirim_json(
                {"pesan": f"Berkas tidak dapat dibaca: {error}"},
                500,
            )
            return

        self._kirim_bytes(isi, tipe)

    def _kirim_statis(self, dasar, relatif):
        relatif = unquote(relatif)
        dasar = dasar.resolve()
        kandidat = (dasar / relatif).resolve()

        try:
            kandidat.relative_to(dasar)
        except ValueError:
            self._kirim_json(
                {"pesan": "Jalur tidak valid."},
                404,
            )
            return

        if not kandidat.exists() or not kandidat.is_file():
            self._kirim_json(
                {"pesan": "Berkas tidak ditemukan."},
                404,
            )
            return

        tipe = (
            mimetypes.guess_type(str(kandidat))[0]
            or "application/octet-stream"
        )

        self._kirim_berkas(kandidat, tipe)

    def do_GET(self):
        jalur = urlparse(self.path).path

        if jalur in ("/", "/index.html"):
            self._kirim_berkas(
                HTML_KONTROL,
                "text/html; charset=utf-8",
            )
        elif jalur == "/api/status":
            self._kirim_json(self.runner.status())
        elif jalur == "/api/riwayat":
            self._kirim_json(
                {"riwayat": baca_riwayat_ringkas()}
            )
        elif jalur == "/laporan":
            self._kirim_berkas(
                LAPORAN,
                "text/html; charset=utf-8",
            )
        elif jalur.startswith("/screenshots/"):
            self._kirim_statis(
                SCREENSHOT_DIR,
                jalur.removeprefix("/screenshots/"),
            )
        elif jalur.startswith("/test-results/"):
            self._kirim_statis(
                TEST_RESULTS_DIR,
                jalur.removeprefix("/test-results/"),
            )
        else:
            self._kirim_json(
                {"pesan": "Halaman tidak ditemukan."},
                404,
            )

    def do_POST(self):
        jalur = urlparse(self.path).path

        if jalur not in ("/api/run", "/api/stop"):
            self._kirim_json(
                {"pesan": "Endpoint tidak ditemukan."},
                404,
            )
            return

        if jalur == "/api/stop":
            berhasil, pesan = self.runner.hentikan()
            self._kirim_json(
                {
                    "berhasil": berhasil,
                    "pesan": pesan,
                    "status": self.runner.status(),
                },
                200 if berhasil else 409,
            )
            return

        panjang = int(self.headers.get("Content-Length", 0) or 0)

        try:
            mentah = self.rfile.read(panjang)
            data = json.loads(
                mentah.decode("utf-8") or "{}"
            )
        except (ValueError, json.JSONDecodeError):
            self._kirim_json(
                {"pesan": "Data permintaan tidak valid."},
                400,
            )
            return

        target = data.get("target", "semua")

        if target not in TARGET:
            self._kirim_json(
                {"pesan": "Target pengujian tidak dikenal."},
                400,
            )
            return

        berhasil, pesan = self.runner.jalankan(
            target,
            bersih=bool(data.get("bersih", True)),
            buka=bool(data.get("buka", True)),
        )

        self._kirim_json(
            {
                "berhasil": berhasil,
                "pesan": pesan,
                "status": self.runner.status(),
            },
            200 if berhasil else 409,
        )


def main():
    parser = argparse.ArgumentParser(
        description="Kontrol pengujian otomasi berbasis web lokal."
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Port server lokal (default: 8765).",
    )
    parser.add_argument(
        "--tanpa-buka",
        action="store_true",
        help="Jangan buka peramban otomatis.",
    )
    argumen = parser.parse_args()

    runner = Runner()

    try:
        server = ThreadingHTTPServer(
            ("127.0.0.1", argumen.port),
            Handler,
        )
    except OSError:
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            Handler,
        )

    server.runner = runner
    port = server.server_address[1]
    runner.port = port
    alamat = f"http://127.0.0.1:{port}/"

    print("=" * 46)
    print("  KONTROL PENGUJIAN")
    print("=" * 46)
    print(f"  Alamat  : {alamat}")
    print("  Server  : aktif di localhost")
    print("  Berhenti: Ctrl+C")
    print("=" * 46)

    if not argumen.tanpa_buka:
        threading.Timer(
            0.6,
            lambda: webbrowser.open(alamat),
        ).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server dihentikan.")
    finally:
        runner.hentikan()
        server.server_close()


if __name__ == "__main__":
    main()
