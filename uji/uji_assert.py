# uji/uji_assert.py: pengujian otomatis dengan assert. Jalankan dari folder utama: python3 uji/uji_assert.py
import os
import sys

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AKAR)

from backend import analisis                 # noqa: E402
from linux import masukan, papan_skor        # noqa: E402


def uji_level():
    nilai = lambda s: analisis.level_risiko(s, 40, 70)
    assert nilai(85) == "TINGGI"
    assert nilai(100) == "TINGGI", "batas 100 gagal"
    assert nilai(70) == "TINGGI", "batas 70 gagal"
    assert nilai(69) == "SEDANG", "batas 69 gagal"
    assert nilai(40) == "SEDANG", "batas 40 gagal"
    assert nilai(39) == "RENDAH", "batas 39 gagal"
    assert nilai(0) == "RENDAH" and nilai(-5) == "RENDAH", "skor 0/negatif gagal"
    print("uji_level lulus")


def uji_pesan():
    for aneh in ("", " ", "\n\t", "\U0001F600", "a" * 5000, None, 12345):
        assert analisis.analisis_pesan(aneh)["level"] == "RENDAH", f"pesan aneh gagal: {aneh!r:.20}"
    assert analisis.analisis_pesan("Segera transfer biaya admin Rp500.000 dan kirim kode OTP, hadiah undian menunggu!")["level"] != "RENDAH"
    print("uji_pesan lulus")


def uji_url():
    assert analisis.cek_url("")[1] == "RENDAH", "URL kosong gagal"
    assert analisis.cek_url(None)[1] == "RENDAH", "URL None gagal"
    assert analisis.cek_url("http://bank-verifikasi.xyz/login")[1] == "TINGGI", "URL mencurigakan gagal"
    assert analisis.cek_url("https://www.wikipedia.org")[1] == "RENDAH", "URL wajar gagal"
    assert analisis.cek_url("halo dunia")[1] == "SEDANG", "masukan tanpa skema harus diperlakukan sebagai http://"
    print("uji_url lulus")


def uji_masukan():
    assert masukan.bersihkan_saran("=1+1") == "'=1+1", "awalan rumus gagal"
    assert len(masukan.bersihkan_saran("x" * 600)) == 500, "potong 500 gagal"
    assert "[email disamarkan]" in masukan.bersihkan_saran("hubungi budi@mail.com")
    assert "[nomor disamarkan]" in masukan.bersihkan_saran("wa 081234567890")
    assert not papan_skor.bersihkan_nama("=SUM(A1)").startswith("="), "nama rumus gagal"
    assert len(papan_skor.bersihkan_nama("A" * 25)) == 20, "potong 20 gagal"
    print("uji_masukan lulus")


def uji_id_papan():
    for _ in range(200):
        assert papan_skor.kode_valid(papan_skor.kode_baru()), "format ID salah"
    for salah in ("", None, "Budi", "YL-123", "yl-ABCDEF", "YL-ABCDEFG", "YL-OOOOOO", "=1+1"):
        assert not papan_skor.kode_valid(salah), f"ID palsu lolos: {salah!r}"
    print("uji_id_papan lulus")


if __name__ == "__main__":
    uji_level()
    uji_pesan()
    uji_url()
    uji_masukan()
    uji_id_papan()
    print("Semua uji assert lulus")
