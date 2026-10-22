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
#   - salah password maksimal 5 kali dalam 15 menit per alamat, setelah itu login dikunci sementara
#   - admin keluar otomatis setelah 30 menit tidak aktif
#   - setiap halaman admin diperiksa di server (lihat perlu_admin di app.py), bukan hanya tombolnya yang disembunyikan

import os
import stat
import threading
import time
from collections import defaultdict, deque

from werkzeug.security import check_password_hash

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_ADMIN = os.path.join(ROOT, "config", "admin.env")
BATAS_GAGAL = 5           # salah password maksimal 5 kali...
JENDELA_GAGAL = 15 * 60   # ...dalam 15 menit
MASA_AKTIF = 30 * 60      # keluar otomatis setelah 30 menit tidak aktif

_kunci = threading.Lock()
_gagal = defaultdict(deque)   # alamat -> waktu percobaan yang salah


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


def _bersihkan(antrean, t):
    while antrean and t - antrean[0] > JENDELA_GAGAL:
        antrean.popleft()


def terkunci(alamat, sekarang=None):
    """Berapa detik lagi login dikunci untuk alamat ini (0 = boleh mencoba)."""
    t = _jam(sekarang)
    with _kunci:
        antrean = _gagal[alamat]
        _bersihkan(antrean, t)
        if len(antrean) >= BATAS_GAGAL:
            return int(JENDELA_GAGAL - (t - antrean[0])) + 1
    return 0


def catat_gagal(alamat, sekarang=None):
    with _kunci:
        if len(_gagal) > 5000:  # jaga memori
            _gagal.clear()
        _gagal[alamat].append(_jam(sekarang))


def bersihkan_gagal(alamat):
    with _kunci:
        _gagal.pop(alamat, None)


def reset():
    with _kunci:
        _gagal.clear()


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
