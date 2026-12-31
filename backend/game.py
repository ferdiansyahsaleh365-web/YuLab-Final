# backend/game.py
# Tim Back End: mesin game "Detektif Website".
#
# Alur satu kasus:
#   baca pesan tiruan -> buka tautannya -> periksa bagian-bagian pesan, website, dan (kalau ada) profil sosmed
#   -> tandai bagian yang mencurigakan BESERTA alasannya (atau tandai "kelihatan wajar" sebagai catatan)
#   -> (boleh) temukan kotak alat tersembunyi dan pakai SATU dari 3 alat, gratis
#   -> pilih keputusan: aman, phishing, atau penipuan
#   -> tepat: flag + poin | jenisnya keliru (phishing <-> penipuan): setengah poin, nyawa aman
#      | keliru: simulasi akibat + nyawa berkurang
#   -> masih ada kasus dan nyawa? ya: kasus berikutnya | tidak: skor akhir, pangkat, papan skor
#   -> level selesai dengan nyawa tersisa: tombol "Lanjut ke level berikutnya" (permainan baru di level itu)
#
# Tiap level hanya berisi kasus level itu sendiri (Mudah 2, Menengah 2, Sulit 3), supaya memilih level
# yang berbeda memang memberi kasus yang berbeda.
#
# Semua fungsi di sini menerima dan mengembalikan dict "state" biasa, supaya mudah dites.
# State disimpan di session dan hanya berisi angka dan id. Kunci jawaban dan daftar bukti TIDAK pernah
# disimpan di session (session bisa dibaca pemain), jadi pengecekan jawaban selalu di server.

import random
import time

from ide.game import JENIS_TANDA, KEPUTUSAN, LEVEL, TEKA_TEKI

VERSI = 4                            # naikkan kalau isi state berubah, supaya permainan lama di session dibuang
URUTAN_LEVEL = ["mudah", "menengah", "sulit"]
NYAWA_AWAL = 3
BONUS_CEPAT = [(90, 20), (150, 10)]  # dijawab dalam 90 detik: +20% poin dasar, dalam 150 detik: +10%
POIN_MINIMAL = 20                    # keputusan tepat selalu dapat minimal 20% poin dasar
BONUS_TELITI = 2                     # semua bukti ketemu dengan alasan tepat, tanpa salah tandai: bonus 2x nilai satu bukti
WAJAR = "wajar"                      # tanda "kelihatan wajar": hanya catatan pemain, tidak memberi atau memotong poin

# Nama tiap jenis bagian, untuk kotak periksa dan daftar bukti
JENIS = {"pengirim": "Pengirim", "subjek": "Judul pesan", "pesan": "Isi pesan", "tautan": "Tautan di pesan",
         "tautanprofil": "Tautan profil", "url": "Alamat situs", "merek": "Nama situs", "lencana": "Label di situs",
         "judul": "Judul halaman", "teks": "Teks halaman", "daftar": "Poin di halaman", "isian": "Kolom isian",
         "tombol": "Tombol", "kaki": "Bagian bawah situs", "akun": "Nama akun", "angka": "Angka akun", "bio": "Bio profil",
         "tentang": "Tentang akun ini", "post": "Postingan", "komentar": "Komentar postingan"}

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
    """Ubah teks biasa atau dict {teks, bukti, jenis, periksa} menjadi satu bagian yang seragam.
    alasan: daftar alasan yang dianggap tepat (kunci JENIS_TANDA), kosong kalau bagian ini bukan bukti."""
    if isinstance(nilai, dict):
        teks, bukti, periksa = nilai.get("teks", ""), nilai.get("bukti"), nilai.get("periksa")
        alasan = nilai.get("jenis") or []
        alasan = [alasan] if isinstance(alasan, str) else list(alasan)
    else:
        teks, bukti, periksa, alasan = nilai or "", None, None, []
    return {"id": bid, "jenis": JENIS[bid.split("-")[0]], "teks": teks, "bukti": bukti, "periksa": periksa,
            "alasan": alasan if bukti else [], "tandai": bisa_ditandai}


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
                 "tautan": _bagian("tautan", p["tautan"], bisa_ditandai=False),
                 "tautan_profil": _bagian("tautanprofil", p["tautan_profil"], bisa_ditandai=False) if p.get("tautan_profil") else None}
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
    pr = teka.get("profil")
    profil = None
    if pr:
        profil = {"aplikasi": pr["aplikasi"], "nama": pr["nama"], "inisial": pr["inisial"],
                  "akun": _bagian("akun", pr["akun"]), "angka": _bagian("angka", pr["angka"]),
                  "bio": _bagian("bio", pr["bio"]), "tentang": _bagian("tentang", pr["tentang"]),
                  "post": [{"gambar": x["gambar"], "warna": x["warna"], "suka": x["suka"],
                            "teks": _bagian(f"post-{i}", x["teks"]), "komentar": _bagian(f"komentar-{i}", x["komentar"])}
                           for i, x in enumerate(pr["post"])]}
    return {"pesan": pesan, "url": url, "https": url["teks"].startswith("https://"), "halaman": halaman, "profil": profil}


def semua_bagian(teka):
    """Daftar datar semua bagian, urut dari atas ke bawah (pesan, website, lalu profil sosmed)."""
    t = tampilan(teka)
    hasil = []
    if t["pesan"]:
        p = t["pesan"]
        hasil += [p["pengirim"]] + ([p["subjek"]] if p["subjek"] else []) + p["isi"] + [p["tautan"]]
        if p["tautan_profil"]:
            hasil.append(p["tautan_profil"])
    h = t["halaman"]
    hasil.append(t["url"])
    for kunci in ("merek", "lencana", "judul"):
        if h[kunci]:
            hasil.append(h[kunci])
    hasil += h["teks"] + h["daftar"] + h["isian"]
    for kunci in ("tombol", "kaki"):
        if h[kunci]:
            hasil.append(h[kunci])
    if t["profil"]:
        pr = t["profil"]
        hasil += [pr["akun"], pr["angka"], pr["bio"], pr["tentang"]]
        for x in pr["post"]:
            hasil += [x["teks"], x["komentar"]]
    return hasil


def id_bukti(teka):
    return {b["id"] for b in semua_bagian(teka) if b["bukti"]}


def alasan_bukti(teka):
    """{id bagian bukti: daftar alasan yang tepat}"""
    return {b["id"]: b["alasan"] for b in semua_bagian(teka) if b["bukti"]}


def id_bisa_ditandai(teka):
    return {b["id"] for b in semua_bagian(teka) if b["tandai"]}




# ---------- Level dan skor maksimal ----------

# Susunan tiap level: jenis kasus apa saja yang dimainkan. Kasus yang mengisi tiap tempat DIPILIH ACAK dari bank
# (semua kasus di ide/game/teka_teki.py), dan urutan mainnya juga diacak. Susunannya tetap, jadi tiap pemain
# tetap mendapat kombinasi yang seimbang (mis. Menengah selalu satu situs palsu dan satu situs asli),
# dan skor antar pemain di level yang sama tetap bisa dibandingkan.
SUSUNAN = {"mudah": ("penipuan", "phishing"),
           "menengah": ("phishing", "aman"),
           "sulit": ("phishing", "penipuan", "aman")}


def daftar_level(level):
    """BANK kasus milik satu level (semua kasus yang mungkin keluar), urut sesuai TEKA_TEKI."""
    return [t["id"] for t in TEKA_TEKI if t["level"] == level]


def jumlah_main(level):
    """Berapa kasus yang dimainkan di satu level (bukan ukuran bank)."""
    return len(SUSUNAN[level])


def pilih_kasus(level, rng=random, hindari=()):
    """Pilih kasus untuk satu permainan: satu kasus acak untuk tiap tempat di SUSUNAN, lalu urutannya diacak.
    hindari = id kasus yang sudah pernah dimainkan pemain ini; dipakai kalau masih ada pilihan lain,
    kalau tidak ada pilihan lain kasus lama boleh keluar lagi. Tidak pernah ada kasus ganda dalam satu permainan."""
    hindari, terpilih = set(hindari), []
    for jenis in SUSUNAN[level]:
        calon = [t["id"] for t in TEKA_TEKI if t["level"] == level and t["jawaban"] == jenis and t["id"] not in terpilih]
        baru = [i for i in calon if i not in hindari]
        if baru or calon:
            terpilih.append(rng.choice(baru or calon))
    rng.shuffle(terpilih)
    return terpilih


def _jenis_di_bank(level, jenis):
    return [t for t in TEKA_TEKI if t["level"] == level and t["jawaban"] == jenis]


def maks_sesi(state):
    """Skor maksimal untuk kasus yang benar-benar keluar di permainan ini."""
    return sum(maks_kasus(cari(i)) for i in state["urutan"])


def level_berikutnya(level):
    """Id level sesudah level ini (mudah -> menengah -> sulit), atau None kalau sudah level terakhir."""
    i = URUTAN_LEVEL.index(level)
    return URUTAN_LEVEL[i + 1] if i + 1 < len(URUTAN_LEVEL) else None


def maks_kasus(teka):
    """Poin terbesar satu kasus: keputusan tepat + semua bukti dengan alasan tepat + bonus teliti + bonus cepat."""
    lv = LEVEL[teka["level"]]
    return lv["poin"] + len(id_bukti(teka)) * lv["bukti"] + BONUS_TELITI * lv["bukti"] + lv["poin"] * BONUS_CEPAT[0][1] // 100


def rentang_maks(level):
    """(terkecil, terbesar) skor maksimal yang mungkin untuk satu level, tergantung kasus yang keluar."""
    kecil = sum(min(maks_kasus(t) for t in _jenis_di_bank(level, j)) for j in SUSUNAN[level])
    besar = sum(max(maks_kasus(t) for t in _jenis_di_bank(level, j)) for j in SUSUNAN[level])
    return kecil, besar


def maks_level(level):
    """Skor maksimal tertinggi yang mungkin di level ini (untuk tampilan awal; skor sebenarnya tergantung kasus yang keluar)."""
    return rentang_maks(level)[1]


def ringkasan_level():
    """Info tiap pilihan level untuk halaman awal game: jumlah kasus, skor maksimal, dan level sesudahnya."""
    hasil = []
    for lv in URUTAN_LEVEL:
        berikut = level_berikutnya(lv)
        kecil, besar = rentang_maks(lv)
        hasil.append({"id": lv, "nama": LEVEL[lv]["nama"], "desk": LEVEL[lv]["desk"], "jumlah": jumlah_main(lv),
                      "maks": besar, "maks_min": kecil, "berikut": LEVEL[berikut]["nama"] if berikut else None})
    return hasil


# ---------- Jalannya permainan ----------

def mulai(level, sekarang=None, rng=random, hindari=()):
    """Buat state game baru dengan kasus acak (lihat pilih_kasus). Mengembalikan None kalau level tidak dikenal."""
    if level not in LEVEL:
        return None
    return {
        "v": VERSI,
        "level": level,
        "urutan": pilih_kasus(level, rng, hindari),
        "ke": 0,               # nomor kasus yang sedang dimainkan (mulai 0)
        "fase": "main",        # main: sedang menyelidiki, hasil: sudah menjawab, selesai: game berakhir
        "skor": 0,
        "nyawa": NYAWA_AWAL,
        "alat": None,          # nomor alat dari kotak alat yang sudah dipakai di kasus ini (hanya boleh satu)
        "t0": sekarang if sekarang is not None else time.time(),
        # riwayat tiap kasus: [id, tepat (1/0), poin, alat dipakai (1/0), detik, bukti ketemu, jumlah bukti,
        #                      salah tandai, nyaris (1/0), bukti dengan alasan tepat]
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


def pakai_alat(state, nomor):
    """Pakai satu alat dari kotak alat tersembunyi. Gratis, tetapi hanya SATU alat per kasus.
    Memakai lagi alat yang sama boleh (hasilnya ditampilkan ulang), alat lain ditolak."""
    teka = teka_sekarang(state)
    if not teka or state["fase"] != "main" or not isinstance(nomor, int) or not 0 <= nomor < len(teka["alat"]):
        return False
    if state["alat"] is None:
        state["alat"] = nomor
    return state["alat"] == nomor


def baca_tanda(kiriman, teka):
    """Ubah kiriman form ["url:identitas", "merek:wajar", ...] menjadi (tanda, wajar).
    tanda: {id bagian: alasan} untuk bagian yang ditandai mencurigakan. wajar: id bagian yang ditandai wajar.
    Id atau alasan yang tidak dikenal diabaikan. Kalau satu bagian dikirim dua kali, yang terakhir yang sah dipakai."""
    boleh = id_bisa_ditandai(teka)
    tanda, wajar = {}, set()
    for isi in kiriman:
        bid, _, alasan = str(isi).partition(":")
        if bid not in boleh or (alasan != WAJAR and alasan not in JENIS_TANDA):
            continue
        tanda.pop(bid, None)
        wajar.discard(bid)
        if alasan == WAJAR:
            wajar.add(bid)
        elif alasan in JENIS_TANDA:
            tanda[bid] = alasan
    return tanda, sorted(wajar)


def detik_berjalan(state, sekarang=None):
    """Lama kasus yang sedang dimainkan, dalam detik (untuk timer di bilah status)."""
    sekarang = sekarang if sekarang is not None else time.time()
    return int(min(max(sekarang - state["t0"], 0), 3600))


def info_bonus(detik):
    """Bonus cepat yang masih bisa didapat: {persen, sisa (detik), lebar (detik)} atau None kalau sudah lewat."""
    awal = 0
    for batas, persen in BONUS_CEPAT:
        if detik <= batas:
            return {"persen": persen, "sisa": batas - detik, "lebar": batas - awal}
        awal = batas
    return None


def hitung_poin(level, tepat, nyaris, penuh, setengah, salah_tanda, jumlah_bukti, detik):
    """Rincian poin satu kasus.
      keputusan : poin dasar kalau tepat, setengahnya kalau nyaris (phishing tertukar dengan penipuan), 0 kalau keliru
      bukti     : + nilai bukti untuk tiap bukti dengan alasan tepat (penuh), + setengahnya kalau alasannya lain,
                  - nilai bukti untuk tiap tanda di bagian yang wajar
      teliti    : bonus kalau tepat, semua bukti ketemu dengan alasan tepat, dan tidak ada salah tandai
      cepat     : bonus kecepatan, hanya kalau tepat
    Kotak alat gratis, jadi tidak ada potongan. Total tidak pernah di bawah 0.
    Keputusan tepat selalu dapat minimal 20% poin dasar."""
    lv = LEVEL[level]
    dasar = lv["poin"]
    r = {"keputusan": dasar if tepat else (dasar // 2 if nyaris else 0),
         "bukti": lv["bukti"] * penuh + lv["bukti"] // 2 * setengah - lv["bukti"] * salah_tanda,
         "teliti": BONUS_TELITI * lv["bukti"] if tepat and penuh == jumlah_bukti and salah_tanda == 0 else 0,
         "cepat": 0}
    if tepat:
        for batas, persen in BONUS_CEPAT:
            if detik <= batas:
                r["cepat"] = dasar * persen // 100
                break
    total = sum(r.values())
    r["total"] = max(total, dasar * POIN_MINIMAL // 100) if tepat else max(total, 0)
    return r


def jawab(state, keputusan, kiriman=(), telur=None, sekarang=None):
    """Periksa keputusan dan tanda pemain. Mengembalikan ringkasan hasil, atau None kalau tidak sah.
    kiriman: isi form "id:alasan" untuk tiap bagian yang ditandai (lihat baca_tanda).
    telur  : 1 kalau kotak alat tersembunyi sempat ditemukan (dikirim JavaScript, hanya untuk tampilan)."""
    teka = teka_sekarang(state)
    if not teka or state["fase"] != "main" or keputusan not in KEPUTUSAN:
        return None
    sekarang = sekarang if sekarang is not None else time.time()
    detik = detik_berjalan(state, sekarang)
    tanda, wajar = baca_tanda(kiriman, teka)
    alasan = alasan_bukti(teka)
    penuh = sum(1 for bid, a in tanda.items() if bid in alasan and a in alasan[bid])
    ketemu = sum(1 for bid in tanda if bid in alasan)
    salah = len(tanda) - ketemu
    tepat = keputusan == teka["jawaban"]
    nyaris = not tepat and "aman" not in (keputusan, teka["jawaban"])
    rincian = hitung_poin(teka["level"], tepat, nyaris, penuh, ketemu - penuh, salah, len(alasan), detik)
    state["skor"] += rincian["total"]
    if not tepat and not nyaris:
        state["nyawa"] -= 1
    if isinstance(telur, int):
        telur = 1 if telur or state["alat"] is not None else 0
    state["riwayat"].append([teka["id"], 1 if tepat else 0, rincian["total"], 0 if state["alat"] is None else 1, detik,
                             ketemu, len(alasan), salah, 1 if nyaris else 0, penuh])
    state["terakhir"] = {"id": teka["id"], "pilihan": keputusan, "tepat": tepat, "nyaris": nyaris, "rincian": rincian,
                         "poin": rincian["total"], "detik": detik, "tanda": sorted(tanda.items()), "wajar": wajar,
                         "ketemu": ketemu, "penuh": penuh, "salah": salah, "jumlah_bukti": len(alasan), "telur": telur}
    # untuk Profil Detektif: {jenis tanda: [ketemu, muncul]}. Bukti dengan dua jenis dihitung pada jenis pertamanya.
    per_jenis = state.setdefault("jenis", {})
    for bid, daftar in alasan.items():
        if daftar:
            angka = per_jenis.setdefault(daftar[0], [0, 0])
            angka[0] += 1 if bid in tanda else 0
            angka[1] += 1
    state["fase"] = "hasil"
    return state["terakhir"]


def status_bagian(bagian, tanda, wajar=()):
    """Setelah menjawab, status satu bagian:
      ketemu   : bukti, ditandai dengan alasan tepat       setengah : bukti, ditandai tapi alasannya lain
      terlewat : bukti, tidak ditandai (atau dibilang wajar)
      salah    : bukan bukti, tapi ditandai mencurigakan   wajar    : bukan bukti dan memang ditandai wajar
    tanda: {id bagian: alasan}."""
    pilihan = tanda.get(bagian["id"])
    if bagian["bukti"]:
        if pilihan is None:
            return "terlewat"
        return "ketemu" if pilihan in bagian["alasan"] else "setengah"
    if pilihan is not None:
        return "salah"
    return "wajar" if bagian["id"] in wajar else ""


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
        state["alat"] = None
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
    for teka_id, tepat, poin, alat, detik, ketemu, jml_bukti, salah, nyaris, penuh in state["riwayat"]:
        teka = cari(teka_id)
        baris.append({"judul": teka["judul"], "level": LEVEL[teka["level"]]["nama"], "tepat": bool(tepat), "nyaris": bool(nyaris),
                      "poin": poin, "alat": alat, "detik": detik, "ketemu": ketemu, "penuh": penuh, "jumlah_bukti": jml_bukti,
                      "salah": salah, "jawaban": KEPUTUSAN[teka["jawaban"]]["nama"], "flag": teka["flag"] if tepat else None})
    maks = maks_sesi(state)
    persen = min(100, state["skor"] * 100 // maks) if maks else 0
    kalah = state["nyawa"] <= 0
    lanjut = None if kalah else level_berikutnya(state["level"])
    return {"skor": state["skor"], "benar": sum(1 for b in baris if b["tepat"]), "dimainkan": len(baris),
            "total": len(state["urutan"]), "nyawa": state["nyawa"], "kalah": kalah, "baris": baris,
            "berikut": {"id": lanjut, "nama": LEVEL[lanjut]["nama"], "jumlah": jumlah_main(lanjut)} if lanjut else None,
            "level": LEVEL[state["level"]]["nama"], "maks": maks, "persen": persen, "pangkat": pangkat(persen),
            "bukti_ketemu": sum(b["ketemu"] for b in baris), "bukti_total": sum(b["jumlah_bukti"] for b in baris),
            "alasan_tepat": sum(b["penuh"] for b in baris), "alat": sum(b["alat"] for b in baris),
            "waktu": sum(b["detik"] for b in baris)}   # total detik mengerjakan semua kasus (untuk urutan papan skor)
