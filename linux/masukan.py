# linux/masukan.py
# Tim Spesialis Linux: penyimpanan masukan pengunjung (rating bintang, bagian, dan saran).
#
# Disimpan sebagai CSV di linux/data/masukan.csv (folder 700, file 600), sama seperti papan skor, supaya bisa
# diolah dengan perintah Linux:
#   cut -d, -f2 linux/data/masukan.csv | tail -n +2 | sort | uniq -c        (jumlah tiap bintang)
# Yang disimpan hanya: tanggal, bintang (1-5), bagian, dan saran (opsional, maksimal 500 karakter).
# Tidak ada nama, alamat IP, ID sesi, atau data pribadi lain. Email, nomor telepon, dan tautan di saran
# otomatis disamarkan sebelum disimpan. Saran hanya bisa dibaca admin; publik hanya melihat rata-rata.

import csv
import os
import re
from contextlib import contextmanager
from datetime import datetime

try:
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "linux", "data")
FILE = os.path.join(DATA_DIR, "masukan.csv")
FILE_KUNCI = os.path.join(DATA_DIR, "masukan.lock")
KOLOM = ["tanggal", "bintang", "bagian", "saran"]
BAGIAN = {
    "detektif": "Detektif Website",
    "firewall": "Human Firewall",
    "materi": "Materi",
    "tools": "Tools",
    "tampilan": "Tampilan website",
    "lainnya": "Lainnya",
}
MAKS_SARAN = 500
BATAS_BARIS = 5000   # kalau lebih, masukan paling lama dibuang


def bersihkan_saran(teks):
    """Rapikan saran: satu baris, maksimal 500 karakter, data pribadi disamarkan, aman dibuka di spreadsheet."""
    t = re.sub(r"[\x00-\x1f\x7f]+", " ", str(teks or ""))
    t = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[email disamarkan]", t)
    t = re.sub(r"(?:https?://|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|id|net|org|xyz|me|io|co|ly|site|online|top|info)(?:/\S*)?",
               "[tautan disamarkan]", t, flags=re.I)
    t = re.sub(r"\+?\d[\d\s.-]{7,}\d", "[nomor disamarkan]", t)   # nomor HP, rekening, NIK
    t = re.sub(r"\s+", " ", t).strip()[:MAKS_SARAN]
    if t[:1] in ("=", "+", "-", "@"):
        t = "'" + t   # cegah CSV injection (dianggap rumus saat dibuka di spreadsheet)
    return t


def siapkan():
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        os.chmod(DATA_DIR, 0o700)
    except OSError:
        pass
    if not os.path.exists(FILE):
        with open(FILE, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(KOLOM)
    try:
        os.chmod(FILE, 0o600)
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
        os.close(fd)


def _baca():
    hasil = []
    with open(FILE, "r", encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            try:
                bintang = int(r["bintang"])
                if 1 <= bintang <= 5 and r["bagian"] in BAGIAN:
                    hasil.append({"tanggal": r["tanggal"], "bintang": bintang, "bagian": r["bagian"],
                                  "saran": r.get("saran") or "", "baris": i})
            except (KeyError, TypeError, ValueError):
                continue   # baris rusak dilewati
    return hasil


def _tulis_ulang(baris):
    sementara = FILE + ".baru"
    fd = os.open(sementara, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(KOLOM)
        for r in baris:
            w.writerow([r[k] for k in KOLOM])
    os.replace(sementara, FILE)


def tambah(bintang, bagian, saran=""):
    """Simpan satu masukan. Mengembalikan dict yang tersimpan, atau None kalau isinya tidak sah."""
    try:
        bintang = int(bintang)
    except (TypeError, ValueError):
        return None
    if not 1 <= bintang <= 5 or bagian not in BAGIAN:
        return None
    data = {"tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"), "bintang": bintang, "bagian": bagian,
            "saran": bersihkan_saran(saran)}
    with _kunci(eksklusif=True):
        with open(FILE, "a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([data[k] for k in KOLOM])
        semua = _baca()
        if len(semua) > BATAS_BARIS:
            _tulis_ulang(semua[-BATAS_BARIS:])
    return data


def semua():
    """Semua masukan, yang paling baru di depan (khusus admin)."""
    with _kunci(eksklusif=False):
        return list(reversed(_baca()))


def ringkasan(daftar=None):
    """Untuk publik: jumlah, rata-rata, sebaran bintang, dan rata-rata per bagian. Tanpa isi saran."""
    daftar = semua() if daftar is None else daftar
    def rata(xs):
        return round(sum(xs) / len(xs), 1) if xs else None
    per_bintang = {b: sum(1 for m in daftar if m["bintang"] == b) for b in range(5, 0, -1)}
    per_bagian = []
    for kunci, nama in BAGIAN.items():
        xs = [m["bintang"] for m in daftar if m["bagian"] == kunci]
        if xs:
            per_bagian.append({"kunci": kunci, "nama": nama, "jumlah": len(xs), "rata": rata(xs)})
    return {"jumlah": len(daftar), "rata": rata([m["bintang"] for m in daftar]), "per_bintang": per_bintang,
            "per_bagian": per_bagian, "dengan_saran": sum(1 for m in daftar if m["saran"])}


def hapus(nomor_baris, tanggal):
    """Hapus satu masukan (misalnya spam). Tanggal ikut dicocokkan supaya baris yang salah tidak terhapus."""
    with _kunci(eksklusif=True):
        isi = _baca()
        if not any(m["baris"] == nomor_baris and m["tanggal"] == tanggal for m in isi):
            return False
        _tulis_ulang([m for m in isi if m["baris"] != nomor_baris])
    return True
