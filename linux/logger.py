# linux/logger.py
# Tim Spesialis Linux: log aktivitas dengan izin file terbatas (chmod 600), hash sha256, dan cek izin.

import hashlib
import os
import re
import stat
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(ROOT, "linux", "logs")
LOG_FILE = os.path.join(LOG_DIR, "aktivitas.log")


def siapkan_log():
    """Buat folder dan file log, lalu batasi izinnya (hanya pemilik yang boleh baca/tulis)."""
    os.makedirs(LOG_DIR, exist_ok=True)
    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, "a").close()
    try:
        os.chmod(LOG_FILE, 0o600)  # sama seperti: chmod 600 linux/logs/aktivitas.log
    except OSError:
        pass


def tulis_log(pid, aksi, detail=""):
    """Catat aktivitas. Yang dicatat hanya hasil (skor/level), BUKAN teks atau URL yang diketik pengguna."""
    siapkan_log()
    detail = re.sub(r"[\r\n|]", " ", str(detail))[:100]  # cegah log injection
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{waktu} | {pid} | {aksi} | {detail}\n")


def baca_log():
    siapkan_log()
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return f.read().splitlines()


def hash_log():
    """SHA-256 file log (sama seperti: sha256sum linux/logs/aktivitas.log)."""
    siapkan_log()
    with open(LOG_FILE, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def izin_log():
    """Izin file log (sama seperti: ls -l)."""
    siapkan_log()
    info = os.stat(LOG_FILE)
    return f"{stat.filemode(info.st_mode)}  ({oct(stat.S_IMODE(info.st_mode))[2:]})  {info.st_size} byte  linux/logs/aktivitas.log"


def arsipkan_log():
    """Pindahkan log sekarang ke linux/logs/arsip/aktivitas-<waktu>.log (izin 600), lalu mulai log baru yang kosong.
    Sama seperti: mkdir -p linux/logs/arsip && mv linux/logs/aktivitas.log linux/logs/arsip/aktivitas-<waktu>.log
    Mengembalikan nama file arsip."""
    siapkan_log()
    folder = os.path.join(LOG_DIR, "arsip")
    os.makedirs(folder, exist_ok=True)
    os.chmod(folder, 0o700)
    nama = f"aktivitas-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.log"
    tujuan = os.path.join(folder, nama)
    os.replace(LOG_FILE, tujuan)   # pindah dalam satu langkah, tulisan baru masuk ke file baru
    os.chmod(tujuan, 0o600)
    siapkan_log()
    return nama


def jumlah_baris_log():
    return len(baca_log())
