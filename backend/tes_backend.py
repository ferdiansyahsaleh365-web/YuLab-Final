#!/usr/bin/env python3
"""Tes otomatis back end. Jalankan dari folder utama:  python3 backend/tes_backend.py
Layanan luar (VirusTotal, WHOIS) dipalsukan, jadi tidak butuh internet dan tidak memakai key asli."""
import base64
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import ide
from backend import konfigurasi, tools_api
from backend.app import app

KEY_VT, KEY_WHOIS = "a" * 64, "at_" + "b" * 30
tmp = tempfile.NamedTemporaryFile("w", suffix=".env", delete=False)
tmp.write(f"VT_API_KEY={KEY_VT}\nWHOIS_API_KEY={KEY_WHOIS}\n"); tmp.close()
konfigurasi.FILE_KEY = tmp.name
os.chmod(tmp.name, 0o600)

c = app.test_client()
gagal = []
def cek(nama, kondisi):
    print(("OK    " if kondisi else "GAGAL ") + nama)
    if not kondisi: gagal.append(nama)

def ambil(u):
    r = c.get(u); return r.status_code, r.get_data(as_text=True)

# halaman dan isi
for u in ["/", "/tools", "/tools/virustotal", "/tools/whois", "/tools/analisis-pesan", "/tim", "/tentang", "/cli"]:
    cek(f"GET {u} = 200", ambil(u)[0] == 200)
cek("bab = 7 dan tiap bab 10 soal", len(ide.BAB) == 7 and all(len(b["kuis"]) == 10 for b in ide.BAB))
cek("anggota tim = 4", ambil("/tim")[1].count('class="kartu diam"') == 4)
cek("menu Tools ada, CLI Tool tidak", ">Tools</a>" in ambil("/")[1] and "CLI Tool</a>" not in ambil("/")[1])
for b in ide.BAB:
    st, h = ambil(f"/materi/{b['id']}")
    cek(f"materi {b['id']} memuat gambar", st == 200 and h.count("<svg") >= 1)

# kuis dan tombol
for i, b in enumerate(ide.BAB):
    benar = {f"q{k}": s["benar"] for k, s in enumerate(b["kuis"])}
    h = c.post(f"/kuis/{b['id']}", data=benar).get_data(as_text=True)
    cek(f"kuis {b['id']}: tombol Ulangi Soal, Selesai, lanjut", "Ulangi Soal" in h and "Selesai</a>" in h and ("Materi Selanjutnya" in h or "Kuis Akhir" in h))
salah = {f"q{k}": (s["benar"] + 1) % 4 for k, s in enumerate(ide.BAB[0]["kuis"])}
cek("skor rendah: saran mengulang", "disarankan" in c.post("/kuis/dasar", data=salah).get_data(as_text=True))
fa = {f"q{k}": s["benar"] for k, s in enumerate(ide.KUIS_AKHIR)}
cek("kuis akhir selesai 100", "Human Firewall Sejati" in c.post("/kuis-akhir", data=fa).get_data(as_text=True))

# CSRF dan XSS
cek("POST tools tanpa token ditolak", c.post("/tools/analisis-pesan", data={"pesan": "x"}).status_code == 400)
with c.session_transaction() as s: tok = s["csrf"]
h = c.post("/tools/analisis-pesan", data={"_t": tok, "pesan": "Menang hadiah <script>alert(1)</script> segera transfer http://bit.ly/x"}).get_data(as_text=True)
cek("analisis pesan: sorot dan XSS aman", "<mark>" in h and "<script>alert(1)" not in h)

# API key dari file
cek("status VT terhubung dari file", konfigurasi.status("vt")["sumber"] == "file")
cek("halaman VT tidak membocorkan key", KEY_VT not in ambil("/tools/virustotal")[1])
os.chmod(tmp.name, 0o644)
cek("peringatan izin longgar", "chmod 600" in (konfigurasi.peringatan_izin() or ""))
os.chmod(tmp.name, 0o600)

# VirusTotal (dipalsukan)
panggilan = []
def vt_palsu(url, header=None, data=None):
    panggilan.append((url, header))
    if "/domains/" in url:
        return 200, {"data": {"id": "contoh.com", "attributes": {"last_analysis_stats": {"malicious": 4, "suspicious": 1, "harmless": 60, "undetected": 20},
            "last_analysis_results": {"MesinA": {"category": "malicious", "result": "phishing"}}}}}
    if "/urls/" in url: return 404, {}
    if url.endswith("/urls"): return 200, {"data": {"id": "u1"}}
    return 404, {}
tools_api._minta = vt_palsu
vt = lambda t: c.post("/tools/virustotal", data={"_t": tok, "target": t}).get_data(as_text=True)
h = vt("contoh.com")
cek("VT domain: TINGGI dan header x-apikey dari file", "Penilaian: TINGGI" in h and panggilan[-1][1].get("x-apikey") == KEY_VT)
cek("VT URL baru dikirim untuk dianalisis", "sudah dikirim" in vt("http://evil.example/login"))
cek("VT hash tidak ditemukan", "Belum ada datanya" in vt("d41d8cd98f00b204e9800998ecf8427e"))
cek("VT input salah", "Format tidak dikenali" in vt("bukan valid!!"))
for kode, teks in [(401, "ditolak"), (429, "Batas permintaan")]:
    tools_api._minta = lambda *a, k=kode, **kw: (k, {})
    cek(f"VT kode {kode}", teks in vt("contoh.com"))
def putus(*a, **kw): raise tools_api.ApiError("Tidak bisa terhubung ke layanan.")
tools_api._minta = putus
cek("VT jaringan putus", "Tidak bisa terhubung" in vt("contoh.com"))

# WHOIS (dipalsukan)
baru = (datetime.now(timezone.utc) - timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
tools_api._minta = lambda *a, **kw: (200, {"WhoisRecord": {"createdDate": baru, "registrarName": "Reg Contoh", "nameServers": {"hostNames": ["ns1.contoh.net"]}}})
h = c.post("/tools/whois", data={"_t": tok, "target": "https://toko-resmi.top/promo"}).get_data(as_text=True)
cek("WHOIS domain baru: TINGGI", "TINGGI" in h and "5 hari" in h and "Reg Contoh" in h)
tools_api._minta = lambda *a, **kw: (200, {"ErrorMessage": {"msg": "Access restricted"}})
cek("WHOIS error layanan", "Access restricted" in c.post("/tools/whois", data={"_t": tok, "target": "a.com"}).get_data(as_text=True))

# log tidak berisi key
from linux import logger
log = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log tidak memuat API key atau target", KEY_VT not in log and KEY_WHOIS not in log and "contoh.com" not in log)
os.unlink(tmp.name)
print("\nSEMUA TES LULUS" if not gagal else f"\n{len(gagal)} TES GAGAL: {gagal}")
sys.exit(1 if gagal else 0)
