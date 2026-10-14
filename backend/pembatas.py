# backend/pembatas.py
# Tim Back End: pembatas permintaan untuk menu Tools.
#
# API key VirusTotal dan WHOIS milik pengelola situs dan dipakai bersama oleh semua pengunjung.
# Supaya kuota tidak habis (atau disalahgunakan satu orang), permintaan dibatasi dua lapis:
#   1. per pengunjung : ada jeda antar permintaan dan batas jumlah per jam
#   2. keseluruhan    : batas permintaan per menit untuk tiap layanan (pelindung kuota API)
# Sesuaikan angkanya dengan paket API yang kamu pakai. Hitungan disimpan di memori satu proses,
# jadi kalau server memakai beberapa worker, batas keseluruhan berlaku per worker.

import math
import threading
import time
from collections import defaultdict, deque

from backend.tools_api import ApiError

# (jumlah permintaan, dalam berapa detik). VirusTotal gratis: sekitar 4 permintaan per menit.
BATAS_KESELURUHAN = {"vt": (4, 60), "whois": (10, 60)}
BATAS_PENGUNJUNG = {"jeda": 5, "per_jam": 20}   # detik antar permintaan, maksimal per jam

_kunci = threading.Lock()
_keseluruhan = defaultdict(deque)
_pengunjung = defaultdict(deque)


class Dibatasi(ApiError):
    """Pesan aman untuk ditampilkan ke pengunjung."""


def reset():
    with _kunci:
        _keseluruhan.clear()
        _pengunjung.clear()


def _bersihkan(antrean, sekarang, rentang):
    while antrean and sekarang - antrean[0] > rentang:
        antrean.popleft()


def periksa(layanan, pengunjung, biaya=1, sekarang=None):
    """Panggil tepat sebelum menghubungi API luar. Melempar Dibatasi jika melewati batas.

    biaya: berapa permintaan API yang akan dipakai (mis. 2 untuk URL baru di VirusTotal).
    """
    t = time.monotonic() if sekarang is None else sekarang
    with _kunci:
        if len(_pengunjung) > 5000:  # jaga memori
            for k in [k for k, v in _pengunjung.items() if not v or t - v[-1] > 3600]:
                del _pengunjung[k]
        pv = _pengunjung[(layanan, pengunjung)]
        _bersihkan(pv, t, 3600)
        jeda = BATAS_PENGUNJUNG["jeda"]
        if pv and t - pv[-1] < jeda:
            raise Dibatasi(f"Terlalu cepat. Tunggu {math.ceil(jeda - (t - pv[-1]))} detik lalu coba lagi.")
        if len(pv) >= BATAS_PENGUNJUNG["per_jam"]:
            raise Dibatasi("Batas pemeriksaan per jam dari perangkatmu sudah tercapai. Coba lagi nanti.")
        jumlah, rentang = BATAS_KESELURUHAN[layanan]
        kk = _keseluruhan[layanan]
        _bersihkan(kk, t, rentang)
        if len(kk) + biaya > jumlah:
            raise Dibatasi("Layanan sedang ramai. Coba lagi sekitar 1 menit.")
        pv.append(t)
        kk.extend([t] * biaya)
