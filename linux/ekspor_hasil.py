#!/usr/bin/env python3
"""Ekspor hasil interaksi pengguna dari log aktivitas ke CSV dengan pseudonim P01, P02, ... (untuk laporan user testing).

Jalankan dari folder utama:
    python3 linux/ekspor_hasil.py                       # baca linux/logs/aktivitas.log, tulis ke uji/
    python3 linux/ekspor_hasil.py --kecualikan user-ab12cd,user-34ef56   # sesi anggota kelompok tidak dihitung peserta

Yang dibuat (default di folder uji/):
    hasil-interaksi.csv   satu baris per aksi: peserta, waktu, aksi, detail
    ringkasan-peserta.csv satu baris per peserta: kasus dijawab, tepat, skor akhir, penilaian

Privasi:
  - Log aslinya sudah memakai ID acak per pengunjung (user-xxxxxx), tanpa nama, IP, atau password.
  - P01, P02, ... diberikan berdasarkan urutan kemunculan pertama di log. Tabel pemetaan P01 <-> user-xxxxxx
    tidak disimpan. Catatan: waktu aksi di CSV sama dengan log aslinya, jadi yang memegang kedua berkas masih bisa
    mencocokkannya. ID di log sendiri acak dan tidak berisi identitas, tapi jangan sebarkan log mentahnya.
  - Aksi admin (admin-*) tidak diekspor: itu bukan interaksi peserta.
  - Nama di papan skor dan isi saran dari halaman Masukan tidak ada di log, jadi tidak ikut terekspor.
"""
import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_ASLI = os.path.join(ROOT, "linux", "logs", "aktivitas.log")
KELUAR_ASLI = os.path.join(ROOT, "uji")


def baca_log(jalur):
    """Baris log yang rapi sebagai (waktu, pid, aksi, detail). Baris rusak dilewati."""
    hasil = []
    with open(jalur, encoding="utf-8") as f:
        for baris in f:
            bagian = [b.strip() for b in baris.rstrip("\n").split(" | ", 3)]
            if len(bagian) >= 3 and bagian[1]:
                hasil.append((bagian[0], bagian[1], bagian[2], bagian[3] if len(bagian) > 3 else ""))
    return hasil


def _pasangan(detail):
    """'a=1 b=2' -> {'a': '1', 'b': '2'}"""
    return dict(p.split("=", 1) for p in detail.split() if "=" in p)


def ekspor(jalur_log, folder_keluar, kecualikan=()):
    """Tulis dua CSV. Mengembalikan (jumlah peserta, jumlah aksi)."""
    kecualikan = set(kecualikan)
    nomor = {}   # pid -> "P01"
    baris_hasil, ringkas = [], {}
    for waktu, pid, aksi, detail in baca_log(jalur_log):
        if aksi.startswith("admin-") or pid in kecualikan:
            continue
        p = nomor.setdefault(pid, "P%02d" % (len(nomor) + 1))
        baris_hasil.append((p, waktu, aksi, detail))
        r = ringkas.setdefault(p, {"peserta": p, "mulai": waktu, "jumlah_aksi": 0, "kasus_dijawab": 0, "kasus_tepat": 0,
                                   "selesai_game": 0, "skor_akhir": "", "level": "", "kejelasan_1_5": "", "bintang_1_5": ""})
        r["jumlah_aksi"] += 1
        d = _pasangan(detail)
        if aksi == "game-jawab":
            r["kasus_dijawab"] += 1
            r["kasus_tepat"] += d.get("tepat") == "1"
        elif aksi == "game-selesai":
            r["selesai_game"] += 1
            r["skor_akhir"], r["level"] = d.get("skor", ""), d.get("level", "")
        elif aksi == "penilaian":
            r["kejelasan_1_5"] = d.get("kejelasan", "")
        elif aksi == "masukan":
            r["bintang_1_5"] = d.get("bintang", "")
    os.makedirs(folder_keluar, exist_ok=True)
    with open(os.path.join(folder_keluar, "hasil-interaksi.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["peserta", "waktu", "aksi", "detail"])
        w.writerows(baris_hasil)
    kolom = ["peserta", "mulai", "jumlah_aksi", "kasus_dijawab", "kasus_tepat", "selesai_game", "skor_akhir", "level", "kejelasan_1_5", "bintang_1_5"]
    with open(os.path.join(folder_keluar, "ringkasan-peserta.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        w.writerows(ringkas.values())
    return len(nomor), len(baris_hasil)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--log", default=LOG_ASLI)
    ap.add_argument("--keluar", default=KELUAR_ASLI, help="folder tujuan CSV (default: uji/)")
    ap.add_argument("--kecualikan", default="", help="ID asli (user-xxxxxx) anggota kelompok, dipisah koma, tidak dihitung sebagai peserta")
    a = ap.parse_args()
    if not os.path.exists(a.log):
        sys.exit(f"Log tidak ditemukan: {a.log}")
    n_peserta, n_aksi = ekspor(a.log, a.keluar, [x.strip() for x in a.kecualikan.split(",") if x.strip()])
    print(f"{n_peserta} peserta, {n_aksi} aksi -> {a.keluar}/hasil-interaksi.csv dan ringkasan-peserta.csv")
