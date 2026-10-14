# backend/konfigurasi.py
# Membaca API key milik PENGELOLA situs dari FILE (bukan dari website): config/apikey.env
# Pengunjung tidak mengisi apa pun; mereka hanya menempelkan link yang mau diperiksa.
# Format file, satu baris satu key:
#     VT_API_KEY=isi_key_virustotal
#     WHOIS_API_KEY=isi_key_whoisxml
# File dibaca ulang setiap kali tool dipakai, jadi setelah mengisi key tidak perlu restart server.
# Cadangan: kalau file kosong, dipakai environment variable dengan nama yang sama.

import os
import stat

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_KEY = os.path.join(ROOT, "config", "apikey.env")
NAMA_VARIABEL = {"vt": "VT_API_KEY", "whois": "WHOIS_API_KEY"}


def _baca_file():
    nilai = {}
    try:
        with open(FILE_KEY, encoding="utf-8") as f:
            for baris in f:
                baris = baris.strip()
                if not baris or baris.startswith("#") or "=" not in baris:
                    continue
                k, _, v = baris.partition("=")
                nilai[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return nilai


def ambil(layanan):
    """Kembalikan API key untuk layanan 'vt' atau 'whois' (string kosong jika belum diisi)."""
    nama = NAMA_VARIABEL[layanan]
    return _baca_file().get(nama) or os.environ.get(nama, "")


def peringatan_izin():
    """Linux: file berisi rahasia sebaiknya hanya bisa dibaca pemilik (chmod 600)."""
    try:
        mode = stat.S_IMODE(os.stat(FILE_KEY).st_mode)
    except OSError:
        return None
    if mode & 0o077:
        return f"Izin config/apikey.env terlalu longgar ({oct(mode)[2:]}). Jalankan: chmod 600 config/apikey.env"
    return None


def status(layanan):
    """Ringkasan untuk ditampilkan di halaman (tanpa membocorkan isi key)."""
    nama = NAMA_VARIABEL[layanan]
    dari_file = bool(_baca_file().get(nama))
    dari_env = bool(os.environ.get(nama))
    return {"ada": dari_file or dari_env, "sumber": "file" if dari_file else ("env" if dari_env else None),
            "variabel": nama, "peringatan": peringatan_izin()}


def laporan_awal():
    """Ringkasan untuk PENGELOLA (ditampilkan di terminal saat server mulai), bukan untuk pengunjung."""
    baris = []
    nama = {"vt": "VirusTotal", "whois": "WHOIS"}
    for layanan in NAMA_VARIABEL:
        st = status(layanan)
        if st["ada"]:
            baris.append(f"[Tools] {nama[layanan]}: aktif (key dari {st['sumber']}).")
        else:
            baris.append(f"[Tools] {nama[layanan]}: BELUM AKTIF. Isi {st['variabel']} di config/apikey.env "
                         "(atau jalankan: bash linux/skrip/atur-apikey.sh).")
    izin = peringatan_izin()
    if izin:
        baris.append("[Tools] PERINGATAN: " + izin)
    return baris
