# backend/game.py
# Tim Back End: mesin game "Detektif Website".
#
# Alur satu kasus:
#   baca pesan tiruan -> buka tautannya -> periksa bagian-bagian pesan dan website
#   -> tandai bagian yang mencurigakan -> (boleh) buka petunjuk tersembunyi, poin dipotong
#   -> pilih keputusan: aman, phishing, atau penipuan
#   -> tepat: flag + poin | jenisnya keliru (phishing <-> penipuan): setengah poin, nyawa aman
#      | keliru: simulasi akibat + nyawa berkurang
#   -> masih ada kasus dan nyawa? ya: kasus berikutnya | tidak: skor akhir, pangkat, papan skor
#
# Semua fungsi di sini menerima dan mengembalikan dict "state" biasa, supaya mudah dites.
# State disimpan di session dan hanya berisi angka dan id. Kunci jawaban dan daftar bukti TIDAK pernah
# disimpan di session (session bisa dibaca pemain), jadi pengecekan jawaban selalu di server.

import time

from ide.game import KEPUTUSAN, LEVEL, TEKA_TEKI

VERSI = 2                            # naikkan kalau isi state berubah, supaya permainan lama di session dibuang
URUTAN_LEVEL = ["mudah", "menengah", "sulit"]
NYAWA_AWAL = 3
BONUS_CEPAT = [(90, 20), (150, 10)]  # dijawab dalam 90 detik: +20% poin dasar, dalam 150 detik: +10%
POIN_MINIMAL = 20                    # keputusan tepat selalu dapat minimal 20% poin dasar
BONUS_TELITI = 2                     # semua bukti ketemu tanpa salah tandai: bonus 2x nilai satu bukti

# Nama tiap jenis bagian, untuk kotak periksa dan daftar bukti
JENIS = {"pengirim": "Pengirim", "subjek": "Judul pesan", "pesan": "Isi pesan", "tautan": "Tautan di pesan",
         "url": "Alamat situs", "merek": "Nama situs", "lencana": "Label di situs", "judul": "Judul halaman",
         "teks": "Teks halaman", "daftar": "Poin di halaman", "isian": "Kolom isian", "tombol": "Tombol", "kaki": "Bagian bawah situs"}

# Pangkat di akhir permainan, dari persentase skor terhadap skor maksimal.
# Batasnya dibuat tinggi supaya pangkat atas hanya didapat kalau buktinya juga ditandai, bukan cuma menebak keputusan.
PANGKAT = [
    (85, "Detektif Legenda", "Hampir semua tipu daya kamu bongkar, lengkap dengan buktinya."),
    (65, "Detektif Senior", "Matamu sudah terlatih. Tinggal lebih teliti di tanda yang halus."),
    (40, "Detektif Junior", "Kamu mulai curiga di saat yang tepat. Perbanyak memeriksa sebelum memutuskan."),
    (0, "Detektif Magang", "Penipu masih bisa mengecohmu. Baca penjelasan tiap kasus, lalu coba lagi."),
]

_PER_ID = {t["id"]: t for t in TEKA_TEKI}


def cari(teka_id):
    return _PER_ID.get(teka_id)


# ---------- Bagian yang bisa diperiksa dan ditandai ----------

def _bagian(bid, nilai, bisa_ditandai=True):
    """Ubah teks biasa atau dict {teks, bukti, periksa} menjadi satu bagian yang seragam."""
    if isinstance(nilai, dict):
        teks, bukti, periksa = nilai.get("teks", ""), nilai.get("bukti"), nilai.get("periksa")
    else:
        teks, bukti, periksa = nilai or "", None, None
    return {"id": bid, "jenis": JENIS[bid.split("-")[0]], "teks": teks, "bukti": bukti, "periksa": periksa,
            "tandai": bisa_ditandai}


def tampilan(teka):
    """Susun pesan dan website tiruan menjadi bagian-bagian untuk template.
    Hasilnya berisi kunci bukti, jadi template hanya boleh menampilkan bukti SETELAH pemain menjawab."""
    p = teka.get("pesan")
    pesan = None
    if p:
        pesan = {"aplikasi": p["aplikasi"], "nama": p["nama"], "waktu": p.get("waktu", ""), "diteruskan": p.get("diteruskan", False),
                 "pengirim": _bagian("pengirim", p["pengirim"]),
                 "subjek": _bagian("subjek", p["subjek"]) if p.get("subjek") else None,
                 "isi": [_bagian(f"pesan-{i}", x) for i, x in enumerate(p["isi"])],
                 "tautan": _bagian("tautan", p["tautan"], bisa_ditandai=False)}
    h = teka["halaman"]
    url = _bagian("url", teka["url"])
    halaman = {"tema": h["tema"], "merek": _bagian("merek", h["merek"]),
               "lencana": _bagian("lencana", h["lencana"]) if h.get("lencana") else None,
               "judul": _bagian("judul", h["judul"]),
               "teks": [_bagian(f"teks-{i}", x) for i, x in enumerate(h.get("teks", []))],
               "daftar": [_bagian(f"daftar-{i}", x) for i, x in enumerate(h.get("daftar", []))],
               "isian": [_bagian(f"isian-{i}", x) for i, x in enumerate(h.get("isian", []))],
               "tombol": _bagian("tombol", h["tombol"]) if h.get("tombol") else None,
               "kaki": _bagian("kaki", h["kaki"]) if h.get("kaki") else None}
    return {"pesan": pesan, "url": url, "https": url["teks"].startswith("https://"), "halaman": halaman}


def semua_bagian(teka):
    """Daftar datar semua bagian, urut dari atas ke bawah (pesan dulu, lalu website)."""
    t = tampilan(teka)
    hasil = []
    if t["pesan"]:
        p = t["pesan"]
        hasil += [p["pengirim"]] + ([p["subjek"]] if p["subjek"] else []) + p["isi"] + [p["tautan"]]
    h = t["halaman"]
    hasil.append(t["url"])
    for kunci in ("merek", "lencana", "judul"):
        if h[kunci]:
            hasil.append(h[kunci])
    hasil += h["teks"] + h["daftar"] + h["isian"]
    for kunci in ("tombol", "kaki"):
        if h[kunci]:
            hasil.append(h[kunci])
    return hasil


def id_bukti(teka):
    return {b["id"] for b in semua_bagian(teka) if b["bukti"]}


def id_bisa_ditandai(teka):
    return {b["id"] for b in semua_bagian(teka) if b["tandai"]}


def petunjuk_per_bagian(teka):
    """{id bagian: [nomor petunjuk]}: tempat petunjuk tersembunyi."""
    hasil = {}
    for i, p in enumerate(teka["petunjuk"]):
        hasil.setdefault(p["di"], []).append(i)
    return hasil


# ---------- Level dan skor maksimal ----------

def daftar_mulai_dari(level):
    """Kasus dari level yang dipilih sampai level tersulit, urut Mudah ke Sulit."""
    mulai = URUTAN_LEVEL.index(level)
    return [t["id"] for lv in URUTAN_LEVEL[mulai:] for t in TEKA_TEKI if t["level"] == lv]


def maks_kasus(teka):
    """Poin terbesar satu kasus: keputusan tepat + semua bukti + bonus teliti + bonus cepat, tanpa petunjuk."""
    lv = LEVEL[teka["level"]]
    return lv["poin"] + len(id_bukti(teka)) * lv["bukti"] + BONUS_TELITI * lv["bukti"] + lv["poin"] * BONUS_CEPAT[0][1] // 100


def maks_level(level):
    return sum(maks_kasus(cari(i)) for i in daftar_mulai_dari(level))


def ringkasan_level():
    """Info tiap pilihan level untuk halaman awal game: jumlah kasus dan skor maksimal."""
    return [{"id": lv, "nama": LEVEL[lv]["nama"], "desk": LEVEL[lv]["desk"], "jumlah": len(daftar_mulai_dari(lv)),
             "maks": maks_level(lv)} for lv in URUTAN_LEVEL]


# ---------- Jalannya permainan ----------

def mulai(level, sekarang=None):
    """Buat state game baru. Mengembalikan None kalau level tidak dikenal."""
    if level not in LEVEL:
        return None
    return {
        "v": VERSI,
        "level": level,
        "urutan": daftar_mulai_dari(level),
        "ke": 0,               # nomor kasus yang sedang dimainkan (mulai 0)
        "fase": "main",        # main: sedang menyelidiki, hasil: sudah menjawab, selesai: game berakhir
        "skor": 0,
        "nyawa": NYAWA_AWAL,
        "buka": [],            # nomor petunjuk tersembunyi yang sudah dibuka di kasus ini
        "t0": sekarang if sekarang is not None else time.time(),
        # riwayat tiap kasus: [id, tepat (1/0), poin, petunjuk dibuka, detik, bukti ketemu, jumlah bukti, salah tandai, nyaris (1/0)]
        "riwayat": [],
        "terakhir": None,      # ringkasan jawaban terakhir untuk tampilan vonis
        "dikirim": False,      # sudah masuk papan skor?
    }


def sah(state):
    """State dari session masih cocok dengan versi game ini?"""
    return isinstance(state, dict) and state.get("v") == VERSI and all(cari(i) for i in state.get("urutan", []))


def teka_sekarang(state):
    if not state or state["ke"] >= len(state["urutan"]):
        return None
    return cari(state["urutan"][state["ke"]])


def biaya_dibuka(state):
    teka = teka_sekarang(state)
    return sum(teka["petunjuk"][i]["biaya"] for i in state["buka"]) if teka else 0


def buka_petunjuk(state, nomor):
    """Buka satu petunjuk tersembunyi. Hanya boleh saat fase main dan untuk nomor yang ada."""
    teka = teka_sekarang(state)
    if not teka or state["fase"] != "main":
        return False
    if not isinstance(nomor, int) or not 0 <= nomor < len(teka["petunjuk"]) or nomor in state["buka"]:
        return False
    state["buka"].append(nomor)
    return True


def hitung_poin(level, tepat, nyaris, bukti_ketemu, salah_tanda, jumlah_bukti, biaya, detik):
    """Rincian poin satu kasus.
      keputusan : poin dasar kalau tepat, setengahnya kalau nyaris (phishing tertukar dengan penipuan), 0 kalau keliru
      bukti     : + nilai bukti untuk tiap bukti yang ditandai, - nilai bukti untuk tiap tanda yang salah
      teliti    : bonus kalau tepat, semua bukti ketemu, dan tidak ada salah tandai
      cepat     : bonus kecepatan, hanya kalau tepat
      petunjuk  : biaya petunjuk tersembunyi yang dibuka
    Total tidak pernah di bawah 0. Keputusan tepat selalu dapat minimal 20% poin dasar."""
    lv = LEVEL[level]
    dasar = lv["poin"]
    r = {"keputusan": dasar if tepat else (dasar // 2 if nyaris else 0),
         "bukti": lv["bukti"] * (bukti_ketemu - salah_tanda),
         "teliti": BONUS_TELITI * lv["bukti"] if tepat and bukti_ketemu == jumlah_bukti and salah_tanda == 0 else 0,
         "cepat": 0, "petunjuk": -biaya}
    if tepat:
        for batas, persen in BONUS_CEPAT:
            if detik <= batas:
                r["cepat"] = dasar * persen // 100
                break
    total = sum(r.values())
    r["total"] = max(total, dasar * POIN_MINIMAL // 100) if tepat else max(total, 0)
    return r


def jawab(state, keputusan, tanda=(), telur=None, sekarang=None):
    """Periksa keputusan dan bagian yang ditandai pemain. Mengembalikan ringkasan hasil, atau None kalau tidak sah.
    tanda: id bagian yang ditandai mencurigakan (id yang tidak dikenal diabaikan).
    telur: jumlah petunjuk tersembunyi yang sempat ditemukan (dikirim JavaScript, hanya untuk tampilan)."""
    teka = teka_sekarang(state)
    if not teka or state["fase"] != "main" or keputusan not in KEPUTUSAN:
        return None
    sekarang = sekarang if sekarang is not None else time.time()
    detik = int(min(max(sekarang - state["t0"], 0), 3600))
    tanda = sorted(set(tanda) & id_bisa_ditandai(teka))
    bukti = id_bukti(teka)
    ketemu = len(bukti.intersection(tanda))
    salah = len(tanda) - ketemu
    tepat = keputusan == teka["jawaban"]
    nyaris = not tepat and "aman" not in (keputusan, teka["jawaban"])
    rincian = hitung_poin(teka["level"], tepat, nyaris, ketemu, salah, len(bukti), biaya_dibuka(state), detik)
    state["skor"] += rincian["total"]
    if not tepat and not nyaris:
        state["nyawa"] -= 1
    jumlah_telur = len(teka["petunjuk"])
    if isinstance(telur, int):
        telur = min(max(telur, len(state["buka"])), jumlah_telur)
    state["riwayat"].append([teka["id"], 1 if tepat else 0, rincian["total"], len(state["buka"]), detik,
                             ketemu, len(bukti), salah, 1 if nyaris else 0])
    state["terakhir"] = {"id": teka["id"], "pilihan": keputusan, "tepat": tepat, "nyaris": nyaris, "rincian": rincian,
                         "poin": rincian["total"], "detik": detik, "tanda": tanda, "ketemu": ketemu, "salah": salah,
                         "jumlah_bukti": len(bukti), "telur": telur}
    state["fase"] = "hasil"
    return state["terakhir"]


def status_bagian(bagian, tanda):
    """Setelah menjawab: ketemu (bukti ditandai), terlewat (bukti tidak ditandai), salah (bukan bukti tapi ditandai)."""
    ditandai = bagian["id"] in tanda
    if bagian["bukti"]:
        return "ketemu" if ditandai else "terlewat"
    return "salah" if ditandai else ""


def masih_lanjut(state):
    """Masih ada kasus dan nyawa?"""
    return state["nyawa"] > 0 and state["ke"] + 1 < len(state["urutan"])


def lanjut(state, sekarang=None):
    """Pindah ke kasus berikutnya, atau akhiri game. Hanya boleh setelah menjawab."""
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


def pangkat(persen):
    for batas, nama, desk in PANGKAT:
        if persen >= batas:
            return {"nama": nama, "desk": desk}


def rekap(state):
    """Ringkasan akhir untuk halaman skor akhir dan kartu story."""
    baris = []
    for teka_id, tepat, poin, petunjuk, detik, ketemu, jml_bukti, salah, nyaris in state["riwayat"]:
        teka = cari(teka_id)
        baris.append({"judul": teka["judul"], "level": LEVEL[teka["level"]]["nama"], "tepat": bool(tepat), "nyaris": bool(nyaris),
                      "poin": poin, "petunjuk": petunjuk, "detik": detik, "ketemu": ketemu, "jumlah_bukti": jml_bukti,
                      "salah": salah, "jawaban": KEPUTUSAN[teka["jawaban"]]["nama"], "flag": teka["flag"] if tepat else None})
    maks = maks_level(state["level"])
    persen = min(100, state["skor"] * 100 // maks) if maks else 0
    return {"skor": state["skor"], "benar": sum(1 for b in baris if b["tepat"]), "dimainkan": len(baris),
            "total": len(state["urutan"]), "nyawa": state["nyawa"], "kalah": state["nyawa"] <= 0, "baris": baris,
            "level": LEVEL[state["level"]]["nama"], "maks": maks, "persen": persen, "pangkat": pangkat(persen),
            "bukti_ketemu": sum(b["ketemu"] for b in baris), "bukti_total": sum(b["jumlah_bukti"] for b in baris),
            "petunjuk": sum(b["petunjuk"] for b in baris)}
