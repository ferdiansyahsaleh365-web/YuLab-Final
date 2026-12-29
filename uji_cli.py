"""Kasus uji main.py. Jalankan dari folder utama: python3 uji/uji_cli.py"""
import contextlib
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main  # noqa: E402


def diam(fungsi, *args):
    """Jalankan fungsi, kembalikan (hasil, teks yang dicetak)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        hasil = fungsi(*args)
    return hasil, buf.getvalue()


def uji(nama, lulus):
    print("LULUS" if lulus else "GAGAL", "-", nama)
    return lulus


daftar = main.baca_skenario(main.DATA)
benar = {s["id"]: s["jawaban"] for s in daftar}
aman = {s["id"]: "aman" for s in daftar}
kosong = os.path.join(tempfile.gettempdir(), "tidak-ada.csv")
rusak = os.path.join(tempfile.mkdtemp(), "rusak.csv")
with open(rusak, "w", encoding="utf-8") as f:
    f.write("id,judul,situasi,pesan,alamat,jawaban,bobot,alasan\n"
            "X1,a,b,c,d,aman,satu,e\nX2,a,b\n")

hasil = [
    uji("7 skenario terbaca", len(daftar) == 7),
    uji("kode P01 diterima", main.kode_valid("P01")),
    uji("nama, P00, P7 ditolak",
        not any(main.kode_valid(k) for k in ("BUDI", "P00", "P7", ""))),
    uji("nilai tepat=2, salah jenis=1, keliru=0",
        (main.nilai("aman", "aman"), main.nilai("phishing", "penipuan"),
         main.nilai("aman", "phishing")) == (2, 1, 0)),
    uji("semua benar = 100 BAIK",
        main.ringkas(main.hitung_skor(daftar, benar)) == (100, "BAIK", "-")),
    uji("semua 'aman' = 33",
        main.ringkas(main.hitung_skor(daftar, aman))[0] == 33),
    uji("baris rusak dilewati", diam(main.baca_skenario, rusak)[0] == []),
    uji("berkas hilang tidak crash", diam(main.baca_skenario, kosong)[0] == []),
]
teks = diam(main.beri_feedback, main.hitung_skor(daftar, aman), daftar, aman)[1]
hasil.append(uji("semua jawaban salah dijelaskan",
                 all(f"{s['id']}: kamu jawab" in teks
                     for s in daftar if s["jawaban"] != "aman")))
print(f"{sum(hasil)}/{len(hasil)} lulus")
