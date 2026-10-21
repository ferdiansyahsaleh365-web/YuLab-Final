# backend/diagnostik.py
# Tim Back End: logika kuis awal (diagnostik): skor per bab, status, letak kesalahan, dan jalur belajar.
#
# Alur: kuis awal -> skor per bab -> status (lemah/sedang/cukup) -> bab diurutkan dari terlemah
#       -> materi sesuai kekurangan -> kuis ulang per bab -> bandingkan skor awal dan ulang.
# Yang disimpan di session hanya angka kecil (skor per bab dan nomor soal yang salah), bukan teks soal.

import ide

BATAS_LEMAH = 50    # di bawah ini: lemah
BATAS_CUKUP = 70    # sejak ini: cukup (tuntas)


def status(persen):
    if persen < BATAS_LEMAH:
        return "lemah"
    if persen < BATAS_CUKUP:
        return "sedang"
    return "cukup"


def _persen(benar, total):
    return 100 * benar // total if total else 0


def nilai_diagnostik(form):
    """Periksa jawaban kuis awal. Mengembalikan dict kecil yang aman disimpan di session."""
    per_bab = {b["id"]: [0, 0] for b in ide.BAB}
    salah = []
    benar_total = 0
    for i, soal in enumerate(ide.DIAGNOSTIK):
        pilih = form.get(f"q{i}")
        pilih = int(pilih) if pilih and pilih.isdigit() and int(pilih) < len(soal["opsi"]) else None
        per_bab[soal["bab"]][1] += 1
        if pilih == soal["benar"]:
            per_bab[soal["bab"]][0] += 1
            benar_total += 1
        else:
            salah.append([i, -1 if pilih is None else pilih])
    n = len(ide.DIAGNOSTIK)
    return {"benar": benar_total, "n": n, "total": _persen(benar_total, n), "bab": per_bab, "salah": salah}


def persen_awal(diag):
    return {bid: _persen(*v) for bid, v in diag["bab"].items()}


def persen_sekarang(diag, skor_bab):
    """Skor terbaru tiap bab: hasil kuis ulang bila sudah dikerjakan, kalau belum pakai skor awal."""
    awal = persen_awal(diag)
    return {bid: (_persen(skor_bab[bid]["benar"], skor_bab[bid]["total"]) if bid in skor_bab else p)
            for bid, p in awal.items()}


def letak_kesalahan(diag):
    """Daftar soal yang salah lengkap dengan jawaban pengguna, jawaban benar, dan materi yang disarankan."""
    hasil = []
    for i, pilih in diag["salah"]:
        soal = ide.DIAGNOSTIK[i]
        bab_materi, sub = soal["ke"]
        bab = next(b for b in ide.BAB if b["id"] == bab_materi)
        hasil.append({
            "bab": soal["bab"], "tanya": soal["tanya"], "kesalahan": soal["kesalahan"],
            "jawabanmu": soal["opsi"][pilih] if pilih >= 0 else None,
            "jawaban_benar": soal["opsi"][soal["benar"]], "jelas": soal["jelas"],
            "materi": {"bab": bab_materi, "judul_bab": bab["judul"], "sub": sub, "judul_sub": bab["sub"][sub]["judul"]},
        })
    return hasil


def jalur_belajar(diag, skor_bab):
    """Bab yang awalnya belum cukup (di bawah 70%), diurutkan dari skor terbaru terendah.

    Mengembalikan (daftar bab yang belum tuntas dengan prioritas, daftar bab yang sudah tuntas,
    daftar bab yang sejak awal cukup).
    """
    awal = persen_awal(diag)
    kini = persen_sekarang(diag, skor_bab)
    urutan = [b["id"] for b in ide.BAB]
    saran = {}
    for k in letak_kesalahan(diag):
        saran.setdefault(k["bab"], {})[(k["materi"]["bab"], k["materi"]["sub"])] = k["materi"]["judul_sub"]
    belum, tuntas, cukup = [], [], []
    for bid in sorted(urutan, key=lambda x: (kini[x], urutan.index(x))):
        bab = next(b for b in ide.BAB if b["id"] == bid)
        info = {"id": bid, "judul": bab["judul"], "awal": awal[bid], "sekarang": kini[bid],
                "status": status(kini[bid]), "sudah_kuis_ulang": bid in skor_bab,
                "sub": [{"bab": b, "idx": s, "judul": j} for (b, s), j in sorted(saran.get(bid, {}).items())]}
        if awal[bid] >= BATAS_CUKUP:
            cukup.append(info)
        elif kini[bid] >= BATAS_CUKUP:
            tuntas.append(info)
        else:
            belum.append(info)
    for n, info in enumerate(belum, 1):
        info["prioritas"] = n
    return belum, tuntas, cukup


def perkembangan(diag, skor_bab):
    """Bab yang sudah dikerjakan ulang: skor awal, skor ulang, dan selisihnya."""
    awal = persen_awal(diag)
    baris = []
    for b in ide.BAB:
        if b["id"] in skor_bab:
            kini = _persen(skor_bab[b["id"]]["benar"], skor_bab[b["id"]]["total"])
            baris.append({"id": b["id"], "judul": b["judul"], "awal": awal[b["id"]], "ulang": kini, "selisih": kini - awal[b["id"]]})
    return baris


def sub_disarankan(diag, bab_id):
    """Nomor sub-bab di bab ini yang disarankan karena soal terkait salah dijawab."""
    return {k["materi"]["sub"] for k in letak_kesalahan(diag) if k["materi"]["bab"] == bab_id}
