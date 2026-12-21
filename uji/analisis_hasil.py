# uji/analisis_hasil.py: rata-rata dan pola kesalahan dari log interaksi anonim.
# Pemakaian: python3 uji/analisis_hasil.py [berkas_log] [tanggal YYYY-MM-DD] [id_dikeluarkan,id2,...]
#   contoh : python3 uji/analisis_hasil.py linux/logs/aktivitas.log 2026-12-19 user-6f8a9e,user-292b96
# ID tim/admin dikeluarkan lewat argumen ketiga (daftarnya ada di laporan bagian 7.1).
import os
import re
import sys

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
berkas = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AKAR, "linux", "logs", "aktivitas.log")
tanggal = sys.argv[2] if len(sys.argv) > 2 else ""
keluar = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else set()


def baca():
    with open(berkas, encoding="utf-8") as f:
        for baris in f:
            bagian = baris.rstrip("\n").split(" | ", 3)
            if len(bagian) < 3:
                continue   # baris rusak dilewati
            waktu, uid, aksi = bagian[0], bagian[1], bagian[2]
            data = dict(re.findall(r"(\w+)=(\S+)", bagian[3] if len(bagian) > 3 else ""))
            yield waktu, uid, aksi, data


def bagi(a, b):
    return a / b if b else 0


peserta, jawab, percobaan, tidak_tepat = set(), [], {}, {}
selesai, level_selesai, skor_selesai, bukti, detik, kejelasan = set(), {}, [], [], [], []
for waktu, uid, aksi, d in baca():
    if tanggal and not waktu.startswith(tanggal):
        continue
    if uid in keluar or aksi.startswith("admin"):
        continue
    peserta.add(uid)
    if aksi == "game-jawab":
        kasus = d.get("id", "?")
        jawab.append(d)
        percobaan[kasus] = percobaan.get(kasus, 0) + 1                    # pola pencacahan get(k, 0) + 1
        if d.get("tepat") != "1":
            tidak_tepat[kasus] = tidak_tepat.get(kasus, 0) + 1
        try:
            a, b = d["bukti"].split("/")
            bukti.append(bagi(int(a), int(b)))
            detik.append(int(d["detik"]))
        except (KeyError, ValueError):
            pass
    elif aksi == "game-selesai":
        selesai.add(uid)
        level_selesai[d.get("level", "?")] = level_selesai.get(d.get("level", "?"), 0) + 1
        try:
            skor_selesai.append(int(d["skor"]))
        except (KeyError, ValueError):
            pass
    elif aksi == "penilaian":
        try:
            kejelasan.append(int(d["kejelasan"]))
        except (KeyError, ValueError):
            pass

n = len(jawab)
tepat = sum(1 for d in jawab if d.get("tepat") == "1")
nyaris = sum(1 for d in jawab if d.get("nyaris") == "1")
print("ID peserta (setelah dikeluarkan):", len(peserta), "| selesai minimal 1 game:", len(selesai))
print("Jawaban kasus:", n, "| tepat", tepat, f"({bagi(tepat, n):.0%})", "| nyaris", nyaris, f"({bagi(nyaris, n):.0%})",
      "| keliru", n - tepat - nyaris)
print("Game selesai per level:", level_selesai, "| total", sum(level_selesai.values()))
print("Skor rata-rata per game selesai:", round(bagi(sum(skor_selesai), len(skor_selesai))))
print(f"Bukti ditandai (rata-rata per kasus): {bagi(sum(bukti), len(bukti)):.0%}")
print("Lama menjawab per kasus (rata-rata):", round(bagi(sum(detik), len(detik))), "detik")
print("Penilaian kejelasan:", kejelasan, "rata-rata", round(bagi(sum(kejelasan), len(kejelasan)), 2))
print("Kesalahan per kasus (tidak tepat / percobaan):")
for k in sorted(percobaan, key=lambda x: -tidak_tepat.get(x, 0)):
    print(f"  {k:20s} {tidak_tepat.get(k, 0)} / {percobaan[k]}  ({bagi(tidak_tepat.get(k, 0), percobaan[k]):.0%})")
if tidak_tepat:
    t = max(tidak_tepat, key=tidak_tepat.get)
    print("Terbanyak tidak tepat:", t, tidak_tepat[t], "dari", percobaan[t], "percobaan")
