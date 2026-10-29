# backend/statistik.py
# Tim Back End: ringkasan statistik stand untuk halaman admin.
# Datanya dari log aktivitas anonim (linux/logs/aktivitas.log), dengan format baris:
#     waktu | id-acak | aksi | detail          contoh detail: "skor=72 lemah=imp durasi=301s"
# Hitungannya sama dengan skrip Linux: bash linux/skrip/analisis-stand.sh

import re
from collections import Counter

_PASANGAN = re.compile(r"(\w+)=(-?\d+|[^\s]+)")


def _urai(baris):
    bagian = baris.split(" | ", 3)
    if len(bagian) < 3:
        return None
    waktu, pid, aksi = bagian[0], bagian[1], bagian[2].strip()
    detail = bagian[3] if len(bagian) > 3 else ""
    return {"waktu": waktu, "pid": pid, "aksi": aksi, "isi": dict(_PASANGAN.findall(detail)), "detail": detail}


def _angka(nilai):
    try:
        return int(str(nilai).rstrip("s"))
    except (TypeError, ValueError):
        return None


def _rata(daftar):
    daftar = [d for d in daftar if d is not None]
    return round(sum(daftar) / len(daftar), 1) if daftar else None


def ringkas(baris_log):
    data = [d for d in (_urai(b) for b in baris_log) if d]
    per_aksi = Counter(d["aksi"] for d in data)

    def nilai(aksi, kunci, syarat=None):
        return [_angka(d["isi"].get(kunci)) for d in data if d["aksi"] == aksi and (syarat is None or syarat(d))]

    selisih = [s for s in nilai("kuis-bab", "selisih") if s is not None]
    tokoh = Counter(d["isi"].get("tokoh") for d in data if d["aksi"] == "fw-mulai" and d["isi"].get("tokoh"))
    fw_selesai = [d for d in data if d["aksi"] == "fw-selesai"]
    # bab yang paling sering lemah di kuis awal (detail log: lemah=scam,qr atau lemah=-)
    bab_lemah = Counter(b for d in data if d["aksi"] == "kuis-awal"
                        for b in d["isi"].get("lemah", "-").split(",") if b and b != "-")
    return {
        "baris": len(data),
        "mulai": data[0]["waktu"] if data else None,
        "akhir": data[-1]["waktu"] if data else None,
        "pengunjung": len({d["pid"] for d in data}),
        "kuis_awal": per_aksi["kuis-awal"],
        "rata_awal": _rata(nilai("kuis-awal", "skor")),
        "rata_durasi": _rata(nilai("kuis-awal", "durasi")),
        "kuis_ulang": len(selisih),
        "rata_selisih": _rata(selisih),
        "naik": sum(1 for s in selisih if s > 0),
        "penilaian": per_aksi["penilaian"],
        "rata_kejelasan": _rata(nilai("penilaian", "kejelasan")),
        "detektif_mulai": per_aksi["game-mulai"],
        "detektif_selesai": per_aksi["game-selesai"],
        "detektif_rata": _rata(nilai("game-selesai", "skor")),
        "fw_mulai": per_aksi["fw-mulai"],
        "fw_lulus": sum(1 for d in fw_selesai if d["isi"].get("lulus") == "1"),
        "fw_bos": sum(1 for d in fw_selesai if d["isi"].get("lulus") == "1" and d["isi"].get("level") == "bos"),
        "fw_tokoh": tokoh.most_common(),
        "bab_lemah": bab_lemah.most_common(),
        "tools": per_aksi["virustotal"] + per_aksi["whois"] + per_aksi["analisis-pesan"],
        "dibatasi": sum(1 for d in data if d["detail"].strip() == "dibatasi"),
    }
