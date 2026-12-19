#!/usr/bin/env python3
"""Periksa SEMUA kasus di bank soal lewat website sungguhan (bukan hanya data). Jalankan dari folder utama:
    python3 uji/periksa_bank.py            # semua kasus
    python3 uji/periksa_bank.py id-kasus   # satu kasus saja

Untuk tiap kasus: halaman game tampil (HTTP 200) tanpa error template, lalu kasus dijawab dengan keputusan yang benar
dan SEMUA bukti ditandai, dan halaman hasil juga tampil. Dicetak juga skor maksimal dan jumlah bukti supaya mudah
membandingkan tingkat kesulitan antar kasus di satu tempat susunan level. Data uji ditulis ke folder sementara.
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from linux import logger   # noqa: E402

_tmp = tempfile.mkdtemp()
logger.LOG_DIR, logger.LOG_FILE = _tmp, os.path.join(_tmp, "aktivitas.log")
from backend import game   # noqa: E402
from backend.app import app   # noqa: E402


def periksa(teka):
    c = app.test_client()
    c.get("/")
    with c.session_transaction() as s:
        token = s["csrf"]
        state = game.mulai(teka["level"])
        state["urutan"] = [teka["id"]]
        s["game"] = state
    r = c.get("/game/main")
    if r.status_code != 200:
        return f"/game/main HTTP {r.status_code}"
    html = r.get_data(as_text=True)
    if "Traceback" in html or "UndefinedError" in html:
        return "halaman game berisi error template"
    tanda = sorted(game.id_bukti(teka))
    r = c.post("/game/jawab", data={"_t": token, "keputusan": teka["jawaban"], "tanda": tanda})
    if r.status_code not in (200, 302):
        return f"/game/jawab HTTP {r.status_code}"
    r = c.get("/game/main")
    if r.status_code != 200 or "Traceback" in r.get_data(as_text=True):
        return f"halaman hasil HTTP {r.status_code}"
    with c.session_transaction() as s:
        riwayat = s["game"]["riwayat"]
    if not riwayat or riwayat[0][1] != 1:
        return f"jawaban yang benar tidak dinilai tepat: {riwayat}"
    return None


if __name__ == "__main__":
    pilih = sys.argv[1:]
    kasus = [t for t in game.TEKA_TEKI if not pilih or t["id"] in pilih]
    gagal = 0
    print(f"{'level':9} {'jenis':9} {'id':24} bukti  maks  hasil")
    for t in kasus:
        galat = periksa(t)
        gagal += bool(galat)
        print(f"{t['level']:9} {t['jawaban']:9} {t['id']:24} {len(game.id_bukti(t)):>5} {game.maks_kasus(t):>5}  {'OK' if not galat else 'GAGAL: ' + galat}")
    print(f"\n{len(kasus)} kasus diperiksa, {gagal} gagal")
    sys.exit(1 if gagal else 0)
