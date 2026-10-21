# backend/game.py
# Tim Back End: mesin game "Detektif Website".
#
# Alur (sesuai flowchart di laporan):
#   pilih level -> tampil website tiruan -> buka petunjuk (biaya poin) -> pilih keputusan
#   -> tepat: flag + poin  |  keliru: penjelasan + nyawa berkurang
#   -> masih ada teka-teki dan nyawa? ya: teka-teki berikutnya  |  tidak: skor akhir dan papan skor
#
# Semua fungsi di sini menerima dan mengembalikan dict "state" biasa, supaya mudah dites.
# State disimpan di session dan hanya berisi angka dan id teka-teki. Kunci jawaban TIDAK pernah
# disimpan di session (session bisa dibaca pemain), jadi pengecekan jawaban selalu di server.

import time

from ide.game import KEPUTUSAN, LEVEL, TEKA_TEKI

URUTAN_LEVEL = ["mudah", "menengah", "sulit"]
NYAWA_AWAL = 3
BONUS_CEPAT = [(45, 20), (90, 10)]  # dijawab dalam 45 detik: +20% poin dasar, dalam 90 detik: +10%
POIN_MINIMAL = 20                    # jawaban tepat selalu dapat minimal 20% poin dasar

_PER_ID = {t["id"]: t for t in TEKA_TEKI}


def cari(teka_id):
    return _PER_ID.get(teka_id)


def daftar_mulai_dari(level):
    """Teka-teki dari level yang dipilih sampai level tersulit, urut Mudah ke Sulit."""
    mulai = URUTAN_LEVEL.index(level)
    return [t["id"] for lv in URUTAN_LEVEL[mulai:] for t in TEKA_TEKI if t["level"] == lv]


def ringkasan_level():
    """Info tiap pilihan level untuk halaman awal game: jumlah teka-teki dan skor maksimal."""
    hasil = []
    for lv in URUTAN_LEVEL:
        ids = daftar_mulai_dari(lv)
        maks = sum(LEVEL[cari(i)["level"]]["poin"] * (100 + BONUS_CEPAT[0][1]) // 100 for i in ids)
        hasil.append({"id": lv, "nama": LEVEL[lv]["nama"], "desk": LEVEL[lv]["desk"], "jumlah": len(ids), "maks": maks})
    return hasil


def mulai(level, sekarang=None):
    """Buat state game baru. Mengembalikan None kalau level tidak dikenal."""
    if level not in LEVEL:
        return None
    return {
        "level": level,
        "urutan": daftar_mulai_dari(level),
        "ke": 0,               # nomor teka-teki yang sedang dimainkan (mulai 0)
        "fase": "main",        # main: sedang menyelidiki, hasil: sudah menjawab, selesai: game berakhir
        "skor": 0,
        "nyawa": NYAWA_AWAL,
        "buka": [],            # nomor petunjuk yang sudah dibuka di teka-teki ini
        "t0": sekarang if sekarang is not None else time.time(),
        "riwayat": [],         # [id, tepat (1/0), poin, jumlah petunjuk, detik]
        "terakhir": None,      # ringkasan jawaban terakhir untuk halaman hasil
        "dikirim": False,      # sudah masuk papan skor?
    }


def teka_sekarang(state):
    if not state or state["ke"] >= len(state["urutan"]):
        return None
    return cari(state["urutan"][state["ke"]])


def biaya_dibuka(state):
    teka = teka_sekarang(state)
    return sum(teka["petunjuk"][i]["biaya"] for i in state["buka"]) if teka else 0


def buka_petunjuk(state, nomor):
    """Buka satu petunjuk tambahan. Hanya boleh saat fase main dan untuk nomor yang ada."""
    teka = teka_sekarang(state)
    if not teka or state["fase"] != "main":
        return False
    if not isinstance(nomor, int) or not 0 <= nomor < len(teka["petunjuk"]) or nomor in state["buka"]:
        return False
    state["buka"].append(nomor)
    return True


def hitung_poin(dasar, biaya, detik):
    """Poin jawaban tepat = poin dasar - biaya petunjuk (minimal 20% poin dasar) + bonus kecepatan."""
    poin = max(dasar - biaya, dasar * POIN_MINIMAL // 100)
    bonus = 0
    for batas, persen in BONUS_CEPAT:
        if detik <= batas:
            bonus = dasar * persen // 100
            break
    return poin + bonus, bonus


def jawab(state, keputusan, sekarang=None):
    """Periksa keputusan pemain. Mengembalikan ringkasan hasil, atau None kalau tidak sah."""
    teka = teka_sekarang(state)
    if not teka or state["fase"] != "main" or keputusan not in KEPUTUSAN:
        return None
    sekarang = sekarang if sekarang is not None else time.time()
    detik = int(min(max(sekarang - state["t0"], 0), 3600))
    dasar = LEVEL[teka["level"]]["poin"]
    biaya = biaya_dibuka(state)
    tepat = keputusan == teka["jawaban"]
    if tepat:
        poin, bonus = hitung_poin(dasar, biaya, detik)
        state["skor"] += poin
    else:
        poin, bonus = 0, 0
        state["nyawa"] -= 1
    state["riwayat"].append([teka["id"], 1 if tepat else 0, poin, len(state["buka"]), detik])
    state["terakhir"] = {"id": teka["id"], "pilihan": keputusan, "tepat": tepat, "dasar": dasar,
                         "biaya": biaya, "bonus": bonus, "poin": poin, "detik": detik}
    state["fase"] = "hasil"
    return state["terakhir"]


def masih_lanjut(state):
    """Masih ada teka-teki dan nyawa?"""
    return state["nyawa"] > 0 and state["ke"] + 1 < len(state["urutan"])


def lanjut(state, sekarang=None):
    """Pindah ke teka-teki berikutnya, atau akhiri game. Hanya boleh setelah menjawab."""
    if state["fase"] != "hasil":
        return False
    if masih_lanjut(state):
        state["ke"] += 1
        state["fase"] = "main"
        state["buka"] = []
        state["t0"] = sekarang if sekarang is not None else time.time()
        state["terakhir"] = None
    else:
        state["fase"] = "selesai"
    return True


def flag_didapat(state):
    return [cari(r[0])["flag"] for r in state["riwayat"] if r[1]]


def rekap(state):
    """Ringkasan akhir untuk halaman skor akhir."""
    baris = []
    for teka_id, tepat, poin, petunjuk, detik in state["riwayat"]:
        teka = cari(teka_id)
        baris.append({"judul": teka["judul"], "level": LEVEL[teka["level"]]["nama"], "tepat": bool(tepat),
                      "poin": poin, "petunjuk": petunjuk, "detik": detik,
                      "jawaban": KEPUTUSAN[teka["jawaban"]]["nama"], "flag": teka["flag"] if tepat else None})
    benar = sum(1 for r in state["riwayat"] if r[1])
    return {"skor": state["skor"], "benar": benar, "dimainkan": len(state["riwayat"]), "total": len(state["urutan"]),
            "nyawa": state["nyawa"], "kalah": state["nyawa"] <= 0, "baris": baris,
            "level": LEVEL[state["level"]]["nama"]}
