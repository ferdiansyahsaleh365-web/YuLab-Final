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
kunci = {x["id"]: x["kunci"] for x in daftar}
nihil = {x["id"]: set() for x in daftar}
teks = "".join(diam(main.feedback_soal, s, "aman", set())[1] for s in daftar)
hasil += [
    uji("tiap soal punya pembahasan",
        teks.count("BELUM TEPAT") == 5 and teks.count("Kenapa:") == 7),
    uji("ringkasan menghitung keputusan tepat", "2 dari 7" in diam(
        main.beri_feedback, main.hitung_skor(daftar, aman), daftar,
        aman, nihil)[1]),
    uji("batas risiko 2/3/6",
        [main.risiko(k)[1] for k in ({"1"}, {"3"}, {"1", "2"})]
        == ["RENDAH", "SEDANG", "TINGGI"]),
    uji("aman skor RENDAH, ancaman minimal 3",
        all((main.risiko(x["kunci"])[0] < 3) == (x["jawaban"] == "aman")
            for x in daftar)),
    uji("tanda ganda dihitung sekali", main.baca_tanda("1,1") == {"1"}),
    uji("tanda 7 dan 'dua' ditolak",
        main.baca_tanda("7") is None and main.baca_tanda("dua") is None),
    uji("semua tanda benar = 100%", main.deteksi(daftar, kunci) == (100, [])),
    uji("tanpa tanda = 0%", main.deteksi(daftar, nihil)[0] == 0),
]
main.LOG = os.path.join(tempfile.mkdtemp(), "log.csv")
hasil.append(uji("log belum ada: kode P01", main.buat_kode() == "P01"))
with open(main.LOG, "w", encoding="utf-8") as f:
    f.write("kode,skor,kategori,terlemah\nP07,50,CUKUP,aman\nP02,9,x,y\n")
hasil.append(uji("kode lanjut dari nomor terbesar", main.buat_kode() == "P08"))
ketikan = iter(["b", "c", "9", "1,3", "2"])
main.input = lambda pesan="": next(ketikan)
jawab, layar = diam(main.minta_jawaban, daftar[1])
hasil.append(uji("b dan c tampil, lalu jawaban diterima",
                 jawab == ("phishing", {"1", "3"}) and "BROWSER SIMULASI" in layar
                 and "DETAIL" in layar))
print(f"{sum(hasil)}/{len(hasil)} lulus")
