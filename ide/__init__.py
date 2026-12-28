# ide/__init__.py
# Tim Pengembangan Ide: seluruh materi, isi game, dan karakter ada di folder ini.
# Menambah bab baru: buat file di ide/materi/, lalu daftarkan namanya di ID_BAB di bawah.

from importlib import import_module

from .karakter import KARAKTER
from .materi.awam import AWAM
from .materi.interaktif import COBA

# Urutan bab sama dengan urutan tampil di website.
ID_BAB = ['scam', 'qr', 'imp', 'firewall']


def _muat(nama):
    return import_module(f"ide.materi.{nama}").MATERI


BAB = [_muat(n) for n in ID_BAB]

for _bab in BAB:
    for _s in _bab["sub"]:
        _no = _s["judul"].split()[0]
        _s["inti"], _s["cerita"], _s["lakukan"] = AWAM[_no]
        _s["coba"] = COBA.get(_no)
