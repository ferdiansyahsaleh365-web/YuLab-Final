# ide/__init__.py
# Tim Pengembangan Ide: seluruh materi, kuis, dan profil ada di folder ini.
# Menambah bab baru: buat file di ide/materi/ dan ide/kuis/, lalu daftarkan namanya di ID_BAB di bawah.

from importlib import import_module

from .karakter import KARAKTER
from .profil import PROFIL
from .kuis.akhir import KUIS_AKHIR
from .kuis.diagnostik import susun

# Urutan bab sama dengan urutan tampil di website.
ID_BAB = ['dasar', 'scam', 'qr', 'imp', 'firewall', 'perangkat', 'investigasi']


def _muat(nama):
    materi = import_module(f"ide.materi.{nama}").MATERI
    kuis = import_module(f"ide.kuis.{nama}").KUIS
    return {**materi, "kuis": kuis}


BAB = [_muat(n) for n in ID_BAB]

# Soal kuis awal (diagnostik): 21 soal, 3 per bab, masing-masing punya label kesalahan dan materi yang disarankan.
DIAGNOSTIK = susun(KUIS_AKHIR, {b["id"]: b["kuis"] for b in BAB}, ID_BAB)
