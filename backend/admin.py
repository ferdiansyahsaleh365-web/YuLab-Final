# backend/admin.py
# Tim Back End: login admin.
#
# Pengunjung (pengguna) tidak punya akun dan tetap anonim. Hanya ada SATU admin, yaitu pengelola stand.
# Password admin TIDAK ditulis di kode. Yang disimpan hanya hash-nya, di file config/admin.env
# (izin 600, tidak ikut Git), dibuat dengan:   bash linux/skrip/atur-admin.sh
#   Isi file:  ADMIN_HASH=pbkdf2:sha256:600000$garam$hash
#
# Pengamanan:
#   - password dicek dengan check_password_hash (PBKDF2, 600.000 putaran), bukan dibandingkan teks biasa
#   - salah password maksimal 5 kali dalam 15 menit per alamat, setelah itu login dikunci sementara.
#     Hitungan salahnya disimpan di file (linux/data/admin-gagal.json, dikunci dengan flock), BUKAN di memori,
#     supaya semua worker gunicorn memakai hitungan yang sama. Kalau disimpan di memori, tiap worker punya hitungan
#     sendiri dan batas 5 kali jadi 5 x jumlah worker.
#   - admin keluar otomatis setelah 30 menit tidak aktif
#   - setiap halaman admin diperiksa di server (lihat perlu_admin di app.py), bukan hanya tombolnya yang disembunyikan

import json
import logging
import os
import stat
import threading
import time
from contextlib import contextmanager

try:
    import fcntl  # penguncian file di Linux (tidak tersedia di Windows)
except ImportError:  # pragma: no cover
    fcntl = None

from werkzeug.security import check_password_hash

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_ADMIN = os.path.join(ROOT, "config", "admin.env")
FILE_GAGAL = os.path.join(ROOT, "linux", "data", "admin-gagal.json")   # alamat -> daftar waktu percobaan yang salah
BATAS_GAGAL = 5           # salah password maksimal 5 kali...
JENDELA_GAGAL = 15 * 60   # ...dalam 15 menit
MASA_AKTIF = 30 * 60      # keluar otomatis setelah 30 menit tidak aktif

_kunci = threading.Lock()   # antar thread dalam satu proses (antar proses: flock di _akses)
_memori = {}                # cadangan kalau file tidak bisa dipakai: hanya berlaku di proses ini
_catat = logging.getLogger(__name__)


def _jam(sekarang):
    return time.time() if sekarang is None else sekarang


def ambil_hash():
    """Hash password admin dari config/admin.env (cadangan: environment variable ADMIN_HASH)."""
    try:
        with open(FILE_ADMIN, encoding="utf-8") as f:
            for baris in f:
                k, _, v = baris.strip().partition("=")
                if k.strip() == "ADMIN_HASH" and v.strip():
                    return v.strip()
    except OSError:
        pass
    return os.environ.get("ADMIN_HASH", "")


def sudah_diatur():
    return bool(ambil_hash())


def peringatan_izin():
    try:
        mode = stat.S_IMODE(os.stat(FILE_ADMIN).st_mode)
    except OSError:
        return None
    if mode & 0o077:
        return f"Izin config/admin.env terlalu longgar ({oct(mode)[2:]}). Jalankan: chmod 600 config/admin.env"
    return None


def _baca_file():
    try:
        with open(FILE_GAGAL, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):   # isi file rusak: mulai dari kosong, jangan sampai admin terkunci selamanya
        return {}
    return data if isinstance(data, dict) else {}


def _tulis_file(data):
    sementara = FILE_GAGAL + ".baru"
    fd = os.open(sementara, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(sementara, FILE_GAGAL)


@contextmanager
def _akses():
    """Buka hitungan percobaan salah ({alamat: [waktu, ...]}). Perubahan disimpan saat blok selesai.
    File dikunci (flock) selama dipakai, jadi dua worker tidak saling menimpa. Kalau file tidak bisa
    dipakai (izin salah, disk penuh), hitungan jatuh ke memori proses ini dan dicatat di log server."""
    with _kunci:
        fd = None
        try:
            os.makedirs(os.path.dirname(FILE_GAGAL), mode=0o700, exist_ok=True)
            fd = os.open(FILE_GAGAL + ".lock", os.O_RDWR | os.O_CREAT, 0o600)
            if fcntl:
                fcntl.flock(fd, fcntl.LOCK_EX)
            data = _baca_file()
        except OSError as e:
            if fd is not None:
                os.close(fd)
            fd = None
            _catat.warning("Hitungan login admin tidak bisa disimpan ke file (%s). Dipakai memori proses ini; "
                           "dengan beberapa worker, batas percobaan jadi longgar.", e)
            data = _memori
        try:
            yield data
            if fd is not None:
                try:
                    _tulis_file(data)
                except OSError as e:
                    _catat.warning("Hitungan login admin gagal ditulis ke file (%s). Dipakai memori proses ini.", e)
                    _memori.clear()
                    _memori.update(data)
        finally:
            if fd is not None:
                os.close(fd)   # menutup file juga melepas kunci


def _bersihkan(data, alamat, t):
    """Buang percobaan yang sudah lewat dari jendela 15 menit. Mengembalikan daftar yang masih berlaku."""
    antrean = [w for w in data.get(alamat, []) if t - w <= JENDELA_GAGAL]
    if antrean:
        data[alamat] = antrean
    else:
        data.pop(alamat, None)
    return antrean


def terkunci(alamat, sekarang=None):
    """Berapa detik lagi login dikunci untuk alamat ini (0 = boleh mencoba)."""
    t = _jam(sekarang)
    with _akses() as data:
        antrean = _bersihkan(data, alamat, t)
        if len(antrean) >= BATAS_GAGAL:
            return int(JENDELA_GAGAL - (t - antrean[0])) + 1
    return 0


def catat_gagal(alamat, sekarang=None):
    t = _jam(sekarang)
    with _akses() as data:
        if len(data) > 5000:  # jaga ukuran file
            data.clear()
        data[alamat] = _bersihkan(data, alamat, t) + [t]


def bersihkan_gagal(alamat):
    with _akses() as data:
        data.pop(alamat, None)


def reset():
    with _akses() as data:
        data.clear()
    _memori.clear()


def cek_password(password):
    h = ambil_hash()
    if not h or not password:
        return False
    try:
        return check_password_hash(h, password)
    except (ValueError, TypeError):  # isi file rusak
        return False


def masuk(session, sekarang=None):
    session["admin"] = int(_jam(sekarang) + MASA_AKTIF)


def aktif(session, sekarang=None):
    """True kalau sesi ini sedang login admin. Setiap dipakai, batas waktunya diperpanjang."""
    t = _jam(sekarang)
    sampai = session.get("admin", 0)
    if isinstance(sampai, (int, float)) and sampai > t:
        session["admin"] = int(t + MASA_AKTIF)
        return True
    if "admin" in session:
        session.pop("admin")
    return False


def keluar(session):
    if "admin" in session:
        session.pop("admin")
