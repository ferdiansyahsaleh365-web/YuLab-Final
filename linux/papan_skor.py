# linux/papan_skor.py
# Tim Spesialis Linux: penyimpanan papan skor game "Detektif Website".
#
# Disimpan sebagai file CSV supaya bisa diolah dengan perintah Linux:
#   sort -t, -k3,3nr linux/data/papan-skor.csv | head      (skor tertinggi)
# Folder linux/data berizin 700 dan file berizin 600 (hanya pemilik, yaitu user aplikasi, yang bisa membaca).
# Yang disimpan hanya: tanggal, nama tampilan pilihan pemain (atau Anonim-xxxx), skor, jumlah benar,
# jumlah teka-teki, dan level awal. Tidak ada alamat IP, ID sesi, atau data pribadi lain.

import csv
import os
import re
import secrets
from contextlib import contextmanager
from datetime import datetime

try:
    import fcntl  # penguncian file di Linux (tidak tersedia di Windows)
except ImportError:  # pragma: no cover
    fcntl = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "linux", "data")
FILE = os.path.join(DATA_DIR, "papan-skor.csv")
FILE_KUNCI = os.path.join(DATA_DIR, "papan-skor.lock")
KOLOM = ["tanggal", "nama", "skor", "benar", "total", "level"]
BATAS_BARIS = 1000   # kalau lebih dari ini, file dirapikan
SISA_RAPI = 500      # saat dirapikan, simpan 500 skor tertinggi


def bersihkan_nama(nama):
    """Nama tampilan: huruf, angka, spasi, titik, tanda hubung; maksimal 20 karakter.

    Karakter awal '-', '.', '=' , '+', '@' dibuang supaya tidak dianggap rumus saat CSV dibuka di spreadsheet.
    Kosong berarti anonim.
    """
    nama = re.sub(r"[^\w .\-]", "", str(nama or ""))[:20]
    nama = re.sub(r"\s+", " ", nama).strip().lstrip("-.=+@ ")
    return nama or "Anonim-" + secrets.token_hex(2)


def siapkan():
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        os.chmod(DATA_DIR, 0o700)   # sama seperti: chmod 700 linux/data
    except OSError:
        pass
    if not os.path.exists(FILE):
        with open(FILE, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(KOLOM)
    try:
        os.chmod(FILE, 0o600)       # sama seperti: chmod 600 linux/data/papan-skor.csv
    except OSError:
        pass


@contextmanager
def _kunci(eksklusif):
    """Kunci file terpisah supaya beberapa proses (worker gunicorn) tidak menulis bersamaan."""
    siapkan()
    fd = os.open(FILE_KUNCI, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        if fcntl:
            fcntl.flock(fd, fcntl.LOCK_EX if eksklusif else fcntl.LOCK_SH)
        yield
    finally:
        os.close(fd)  # menutup file juga melepas kunci


def _baca():
    baris = []
    with open(FILE, "r", encoding="utf-8", newline="") as f:
        isi = list(csv.DictReader(f))
    for r in isi:
        try:
            baris.append({"tanggal": r["tanggal"], "nama": r["nama"], "skor": int(r["skor"]),
                          "benar": int(r["benar"]), "total": int(r["total"]), "level": r["level"]})
        except (KeyError, TypeError, ValueError):
            continue  # baris rusak dilewati
    return baris


def _urut(baris):
    return sorted(baris, key=lambda r: (-r["skor"], -r["benar"], r["tanggal"]))


def tambah(nama, skor, benar, total, level):
    """Tambahkan satu skor. Mengembalikan (nama yang tersimpan, peringkat)."""
    nama = bersihkan_nama(nama)
    data = {"tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"), "nama": nama, "skor": int(skor),
            "benar": int(benar), "total": int(total), "level": str(level)[:10]}
    with _kunci(eksklusif=True):           # satu penulis dalam satu waktu
        semua = _baca()
        with open(FILE, "a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([data[k] for k in KOLOM])
        semua.append(data)
        if len(semua) > BATAS_BARIS:
            _rapikan(_urut(semua)[:SISA_RAPI])
    peringkat = 1 + sum(1 for r in semua if (r["skor"], r["benar"]) > (data["skor"], data["benar"]))
    return nama, peringkat


def _rapikan(baris):
    """Tulis ulang file dengan baris yang tersisa (lewat file sementara, lalu os.replace)."""
    sementara = FILE + ".baru"
    fd = os.open(sementara, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(KOLOM)
        for r in baris:
            w.writerow([r[k] for k in KOLOM])
    os.replace(sementara, FILE)


def teratas(n=10):
    with _kunci(eksklusif=False):
        baris = _urut(_baca())[:n]
    for i, r in enumerate(baris, 1):
        r["peringkat"] = i
    return baris
