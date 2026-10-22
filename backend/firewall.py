# backend/firewall.py
# Tim Back End: mesin game "Human Firewall Challenge".
#
# Alur:
#   buka gerbang -> peta level (level berikutnya terbuka setelah level sebelumnya lulus)
#   -> pilih tokoh -> tantangan satu per satu (pakai kemampuan tokoh kalau perlu) -> jawab
#   -> tepat: poin  |  keliru: nyawa berkurang (kecuali ditahan Perisai MFA)
#   -> semua tantangan selesai dengan nyawa tersisa: LULUS, dapat flag dan bonus nyawa
#   Di level bos, serangan yang lolos (dijawab keliru) datang lagi di akhir, jadi bos baru kalah
#   kalau semua topengnya terbongkar.
#
# Timer: tiap tantangan punya batas waktu (field "waktu" di level). Waktu dihitung di SERVER dari saat
# tantangan tampil (state["t0"]), jadi tidak bisa dicurangi dengan mengubah jam di browser.
#   menjawab tepat sebelum waktu habis : poin dasar + bonus (makin cepat makin besar, maksimal +20%)
#   menjawab tepat setelah waktu habis : hanya 25% poin dasar
#
# Sama seperti backend/game.py: semua fungsi menerima dan mengembalikan dict "state" biasa supaya mudah dites.
# State hanya berisi angka dan id. Kunci jawaban tetap di ide/game/firewall.py dan diperiksa di server,
# karena session bisa dibaca pemain.

import random
import time

from ide.game.firewall import LEVEL, TOKOH

NYAWA_AWAL = 3
BONUS_NYAWA = 50     # bonus per nyawa tersisa saat lulus level
BONUS_WAKTU = 20     # persen bonus maksimal kalau menjawab seketika
POIN_TELAT = 25      # persen poin dasar kalau menjawab setelah waktu habis
TOLERANSI = 1        # detik kelonggaran untuk jeda jaringan

_PER_ID = {lv["id"]: lv for lv in LEVEL}
URUTAN = [lv["id"] for lv in LEVEL]


def cari_level(level_id):
    return _PER_ID.get(level_id)


# ---------- Peta dan progres ----------
# Progres disimpan di session sebagai {id_level: skor_terbaik}, hanya untuk level yang sudah lulus.

def terbuka(progres, level_id):
    """Level pertama selalu terbuka. Level lain terbuka kalau level sebelumnya sudah lulus."""
    if level_id not in URUTAN:
        return False
    i = URUTAN.index(level_id)
    return i == 0 or URUTAN[i - 1] in progres


def peta(progres):
    """Data tiap simpul di peta: status terkunci/terbuka/lulus dan skor terbaik."""
    hasil = []
    for i, lv in enumerate(LEVEL):
        status = "lulus" if lv["id"] in progres else ("terbuka" if terbuka(progres, lv["id"]) else "terkunci")
        hasil.append({"no": i + 1, "id": lv["id"], "nama": lv["nama"], "tingkat": lv["tingkat"], "desk": lv["desk"],
                      "jumlah": len(lv["tantangan"]), "bos": lv.get("bos", False), "status": status,
                      "skor": progres.get(lv["id"])})
    return hasil


def skor_maksimal(level_id):
    lv = cari_level(level_id)
    return lv["poin"] * (100 + BONUS_WAKTU) // 100 * len(lv["tantangan"]) + NYAWA_AWAL * BONUS_NYAWA


def waktu_level(level_id):
    return cari_level(level_id).get("waktu", 30)


def _jam(sekarang):
    return time.time() if sekarang is None else sekarang


def detik_berjalan(state, sekarang=None):
    return max(_jam(sekarang) - state["t0"], 0)


def sisa_waktu(state, sekarang=None):
    """Sisa detik untuk tantangan sekarang (0 kalau sudah habis). Dipakai timer di halaman."""
    return max(waktu_level(state["lv"]) - detik_berjalan(state, sekarang), 0)


def hitung_poin(dasar, waktu, detik):
    """Poin jawaban tepat. Mengembalikan (poin, bonus, telat).

    Contoh level Mudah (dasar 100, waktu 30 detik):
      dijawab di detik 6  -> sisa 24 dari 30 -> bonus 100 x 20% x 24/30 = 16 -> 116 poin
      dijawab di detik 40 -> waktu habis     -> 100 x 25% = 25 poin
    """
    if detik > waktu + TOLERANSI:
        return dasar * POIN_TELAT // 100, 0, True
    sisa = max(waktu - detik, 0)
    bonus = int(dasar * BONUS_WAKTU * sisa // (100 * waktu))
    return dasar + bonus, bonus, False


def jatah_kemampuan(tokoh_id, level_id):
    """Berapa kali kemampuan tokoh bisa dipakai di level ini: 2 kali di level unggulannya, selain itu 1 kali."""
    return 2 if TOKOH[tokoh_id]["unggul"] == level_id else 1


# ---------- Satu permainan level ----------

def mulai(level_id, tokoh_id, progres, sekarang=None):
    """Buat state level baru. None kalau level/tokoh tidak dikenal atau levelnya masih terkunci."""
    lv = cari_level(level_id)
    if not lv or tokoh_id not in TOKOH or not terbuka(progres, level_id):
        return None
    return {
        "lv": level_id,
        "tk": tokoh_id,
        "urutan": list(range(len(lv["tantangan"]))),  # nomor tantangan yang akan dihadapi
        "ke": 0,              # posisi di urutan
        "fase": "main",       # main: belum menjawab, hasil: sudah menjawab, selesai: level berakhir
        "skor": 0,
        "nyawa": NYAWA_AWAL,
        "sisa": jatah_kemampuan(tokoh_id, level_id),  # sisa pemakaian kemampuan tokoh
        "hapus": None,        # pilihan yang disaring Penjaga Kunci di tantangan ini
        "sorot": False,       # tanda bahaya sudah disorot Mata Elang di tantangan ini?
        "tumbang": [],        # tantangan yang sudah berhasil dihadapi (di level bos: topeng yang terbongkar)
        "riwayat": [],        # [nomor tantangan, hasil] hasil: 1 tepat, 0 keliru, 2 dilaporkan, 3 keliru tapi ditahan perisai
        "terakhir": None,
        "bonus": 0,
        "t0": _jam(sekarang),  # kapan tantangan sekarang mulai tampil (untuk timer)
    }


def nomor_sekarang(state):
    if not state or state["ke"] >= len(state["urutan"]):
        return None
    return state["urutan"][state["ke"]]


def tantangan_sekarang(state):
    no = nomor_sekarang(state)
    return None if no is None else cari_level(state["lv"])["tantangan"][no]


def bisa_pakai_kemampuan(state):
    """Kemampuan aktif (bukan Perisai yang otomatis) hanya bisa dipakai sebelum menjawab dan sekali per tantangan."""
    if not state or state["fase"] != "main" or state["sisa"] <= 0:
        return False
    tk = state["tk"]
    if tk == "perisai":
        return False
    if tk == "kunci":
        return state["hapus"] is None
    if tk == "elang":
        return not state["sorot"]
    return True  # pelapor


def pakai_kemampuan(state, acak=random, sekarang=None):
    """Jalankan kemampuan tokoh. Mengembalikan nama efeknya, atau None kalau tidak bisa dipakai."""
    if not bisa_pakai_kemampuan(state):
        return None
    lv = cari_level(state["lv"])
    t = tantangan_sekarang(state)
    no = nomor_sekarang(state)
    state["sisa"] -= 1
    if state["tk"] == "kunci":
        salah = [i for i in range(len(t["pilihan"])) if i != t["benar"]]
        state["hapus"] = acak.choice(salah)
        return "saring"
    if state["tk"] == "elang":
        state["sorot"] = True
        return "sorot"
    # Pelapor: serangan dilaporkan, dilewati dengan setengah poin, dihitung berhasil dihadapi
    poin = lv["poin"] // 2
    state["skor"] += poin
    if no not in state["tumbang"]:
        state["tumbang"].append(no)
    detik = int(detik_berjalan(state, sekarang))
    state["riwayat"].append([no, 2, detik])
    state["terakhir"] = {"no": no, "pilihan": None, "tepat": True, "lapor": True, "perisai": False, "poin": poin,
                         "bonus": 0, "telat": False, "detik": detik, "skor_lama": state["skor"] - poin}
    state["fase"] = "hasil"
    return "lapor"


def jawab(state, pilihan, sekarang=None):
    """Periksa pilihan pemain. Mengembalikan ringkasan hasil, atau None kalau tidak sah."""
    t = tantangan_sekarang(state)
    if not t or state["fase"] != "main":
        return None
    if not isinstance(pilihan, int) or not 0 <= pilihan < len(t["pilihan"]) or pilihan == state["hapus"]:
        return None
    lv = cari_level(state["lv"])
    no = nomor_sekarang(state)
    detik = int(detik_berjalan(state, sekarang))
    skor_lama = state["skor"]
    tepat = pilihan == t["benar"]
    perisai = False
    poin, bonus, telat = 0, 0, False
    if tepat:
        poin, bonus, telat = hitung_poin(lv["poin"], waktu_level(state["lv"]), detik)
        state["skor"] += poin
        if no not in state["tumbang"]:
            state["tumbang"].append(no)
        state["riwayat"].append([no, 1, detik])
    else:
        if state["tk"] == "perisai" and state["sisa"] > 0:
            state["sisa"] -= 1
            perisai = True
            state["riwayat"].append([no, 3, detik])
        else:
            state["nyawa"] -= 1
            state["riwayat"].append([no, 0, detik])
        if lv.get("bos"):
            state["urutan"].append(no)  # serangan yang lolos datang lagi di akhir
    state["terakhir"] = {"no": no, "pilihan": pilihan, "tepat": tepat, "lapor": False, "perisai": perisai, "poin": poin,
                         "bonus": bonus, "telat": telat, "detik": detik, "skor_lama": skor_lama}
    state["fase"] = "hasil"
    return state["terakhir"]


def masih_lanjut(state):
    return state["nyawa"] > 0 and state["ke"] + 1 < len(state["urutan"])


def lanjut(state, sekarang=None):
    """Pindah ke tantangan berikutnya, atau akhiri level. Hanya boleh setelah menjawab."""
    if not state or state["fase"] != "hasil":
        return False
    if masih_lanjut(state):
        state["ke"] += 1
        state["fase"] = "main"
        state["hapus"] = None
        state["sorot"] = False
        state["terakhir"] = None
        state["t0"] = _jam(sekarang)
    else:
        state["fase"] = "selesai"
        state["bonus"] = state["nyawa"] * BONUS_NYAWA if lulus(state) else 0
    return True


def lulus(state):
    """Lulus kalau level selesai dengan nyawa tersisa. Di level bos, semua topeng juga harus terbongkar."""
    lv = cari_level(state["lv"])
    if state["fase"] != "selesai" or state["nyawa"] <= 0:
        return False
    return not lv.get("bos") or len(state["tumbang"]) == len(lv["tantangan"])


def skor_akhir(state):
    return state["skor"] + state["bonus"]


def simpan_progres(progres, state):
    """Catat skor terbaik level yang lulus. Mengembalikan True kalau ini pertama kali lulus level tersebut."""
    if state["fase"] != "selesai" or not lulus(state):
        return False
    baru = state["lv"] not in progres
    progres[state["lv"]] = max(progres.get(state["lv"], 0), skor_akhir(state))
    return baru


def level_berikutnya(level_id):
    i = URUTAN.index(level_id)
    return URUTAN[i + 1] if i + 1 < len(URUTAN) else None


def rekap(state):
    """Ringkasan untuk halaman hasil level."""
    lv = cari_level(state["lv"])
    label = {1: "Tepat", 0: "Keliru", 2: "Dilaporkan", 3: "Keliru, ditahan perisai"}
    baris = [{"judul": lv["tantangan"][r[0]]["judul"], "hasil": label[r[1]], "kode": r[1], "detik": r[2] if len(r) > 2 else None}
             for r in state["riwayat"]]
    return {"level": lv, "lulus": lulus(state), "skor": state["skor"], "bonus": state["bonus"], "nyawa": state["nyawa"],
            "total": skor_akhir(state), "maks": skor_maksimal(state["lv"]), "baris": baris,
            "flag": lv["flag"] if lulus(state) else None}


def total_progres(progres):
    return sum(progres.values())


def tamat(progres):
    return all(i in progres for i in URUTAN)
