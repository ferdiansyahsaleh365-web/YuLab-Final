# backend/statistik.py
# Tim Back End: ringkasan statistik stand untuk halaman admin dan layar stand.
# Datanya dari log aktivitas anonim (linux/logs/aktivitas.log), dengan format baris:
#     waktu | id-acak | aksi | detail          contoh detail: "id=toko-diskon tepat=1 nyaris=0 poin=160 alat=1 bukti=3/6 alasan=2"
# Hitungannya sama dengan skrip Linux: bash linux/skrip/analisis-stand.sh

import re
from collections import Counter

_PASANGAN = re.compile(r"(\w+)=(\S+)")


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


def _pecahan(nilai):
    """'3/6' -> (3, 6). Nilai yang rusak -> (0, 0)."""
    a, _, b = str(nilai or "").partition("/")
    return (int(a), int(b)) if a.isdigit() and b.isdigit() else (0, 0)


def ringkas(baris_log):
    data = [d for d in (_urai(b) for b in baris_log) if d]
    per_aksi = Counter(d["aksi"] for d in data)

    def nilai(aksi, kunci, syarat=None):
        return [_angka(d["isi"].get(kunci)) for d in data if d["aksi"] == aksi and (syarat is None or syarat(d))]

    jawab = [d for d in data if d["aksi"] == "game-jawab"]
    bukti = [_pecahan(d["isi"].get("bukti")) for d in jawab]
    ketemu, total_bukti = sum(b[0] for b in bukti), sum(b[1] for b in bukti)
    alasan_tepat = sum(_angka(d["isi"].get("alasan")) or 0 for d in jawab)
    # kasus yang paling sering membuat pemain tertipu (keputusan keliru, bukan sekadar salah jenis)
    kasus_keliru = Counter(d["isi"].get("id") for d in jawab
                           if d["isi"].get("tepat") == "0" and d["isi"].get("nyaris") != "1" and d["isi"].get("id"))
    tokoh = Counter(d["isi"].get("tokoh") for d in data if d["aksi"] == "fw-mulai" and d["isi"].get("tokoh"))
    fw_selesai = [d for d in data if d["aksi"] == "fw-selesai"]
    return {
        "baris": len(data),
        "mulai": data[0]["waktu"] if data else None,
        "akhir": data[-1]["waktu"] if data else None,
        "pengunjung": len({d["pid"] for d in data}),
        "penilaian": per_aksi["penilaian"],
        "rata_kejelasan": _rata(nilai("penilaian", "kejelasan")),
        "masukan": per_aksi["masukan"],                       # menu Masukan (isi sarannya tidak ada di log)
        "rata_masukan": _rata(nilai("masukan", "bintang")),
        "detektif_mulai": per_aksi["game-mulai"],
        "detektif_selesai": per_aksi["game-selesai"],
        "detektif_rata": _rata(nilai("game-selesai", "skor")),
        "kasus_dijawab": len(jawab),
        "persen_tepat": round(100 * sum(1 for d in jawab if d["isi"].get("tepat") == "1") / len(jawab)) if jawab else None,
        "persen_bukti": round(100 * ketemu / total_bukti) if total_bukti else None,
        "persen_alasan": round(100 * alasan_tepat / ketemu) if ketemu else None,
        "persen_alat": round(100 * sum(1 for d in jawab if d["isi"].get("alat") == "1") / len(jawab)) if jawab else None,
        "kasus_keliru": kasus_keliru.most_common(),
        "fw_mulai": per_aksi["fw-mulai"],
        "fw_lulus": sum(1 for d in fw_selesai if d["isi"].get("lulus") == "1"),
        "fw_bos": sum(1 for d in fw_selesai if d["isi"].get("lulus") == "1" and d["isi"].get("level") == "bos"),
        "fw_tokoh": tokoh.most_common(),
        "tools": per_aksi["virustotal"] + per_aksi["whois"] + per_aksi["analisis-pesan"],
        "dibatasi": sum(1 for d in data if d["detail"].strip() == "dibatasi"),
    }
