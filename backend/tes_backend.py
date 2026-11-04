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
from linux import logger, masukan, papan_skor
from backend import admin, game, konfigurasi, pembatas, tools_api
from backend.app import app
import backend.app as app_modul
from backend import statistik

KEY_VT, KEY_WHOIS = "a" * 64, "at_" + "b" * 30
tmp = tempfile.NamedTemporaryFile("w", suffix=".env", delete=False)
tmp.write(f"VT_API_KEY={KEY_VT}\nWHOIS_API_KEY={KEY_WHOIS}\n"); tmp.close()
konfigurasi.FILE_KEY = tmp.name
_data_tes = tempfile.mkdtemp()
papan_skor.DATA_DIR = _data_tes
papan_skor.FILE = os.path.join(_data_tes, "papan-skor.csv")
papan_skor.FILE_KUNCI = os.path.join(_data_tes, "papan-skor.lock")
masukan.DATA_DIR = _data_tes   # masukan tes juga di folder sementara
masukan.FILE = os.path.join(_data_tes, "masukan.csv")
masukan.FILE_KUNCI = os.path.join(_data_tes, "masukan.lock")
# log tes juga di folder sementara, supaya log aktivitas asli (data user testing) tidak tercampur entri uji
_log_tes = tempfile.mkdtemp()
logger.LOG_DIR = _log_tes
logger.LOG_FILE = os.path.join(_log_tes, "aktivitas.log")
SKRIP_ANALISIS = os.path.join(logger.ROOT, "linux", "skrip", "analisis-stand.sh")
os.chmod(tmp.name, 0o600)
# password admin tes juga di folder sementara, supaya config/admin.env asli tidak tersentuh
admin.FILE_ADMIN = os.path.join(tempfile.mkdtemp(), "admin.env")

# pembatas dilonggarkan dulu supaya tes lain tidak terganggu; tes pembatas ada di bagian bawah
BATAS_ASLI = (dict(pembatas.BATAS_KESELURUHAN), dict(pembatas.BATAS_PENGUNJUNG))
pembatas.BATAS_KESELURUHAN = {"vt": (10**6, 60), "whois": (10**6, 60)}
pembatas.BATAS_PENGUNJUNG = {"jeda": 0, "per_jam": 10**6}

c = app.test_client()
gagal = []
def cek(nama, kondisi):
    print(("OK    " if kondisi else "GAGAL ") + nama)
    if not kondisi: gagal.append(nama)

def ambil(u):
    r = c.get(u); return r.status_code, r.get_data(as_text=True)

c.get("/")  # membuat session dan token CSRF
with c.session_transaction() as s: tok = s["csrf"]

# halaman dan isi
for u in ["/", "/tools", "/tools/virustotal", "/tools/whois", "/tools/analisis-pesan", "/tim", "/tentang", "/cli"]:
    cek(f"GET {u} = 200", ambil(u)[0] == 200)
cek("bab = 7, tiap bab punya sub-bab", len(ide.BAB) == 7 and all(b["sub"] for b in ide.BAB))
cek("anggota tim = 4", ambil("/tim")[1].count('class="kartu diam"') == 4)
cek("menu Tools ada, CLI Tool tidak", ">Tools</a>" in ambil("/")[1] and "CLI Tool</a>" not in ambil("/")[1])

# logo Jalur YL dan favicon
_b = ambil("/")[1]
cek("logo: SVG Jalur YL di menu dan footer, logo lama tidak dipakai", _b.count('class="logo-yulab"') == 2 and "yulab.png" not in _b and 'aria-label="YuLab"' in _b)
cek("logo: halaman Tim memuat logo besar", ambil("/tim")[1].count('class="logo-yulab"') == 3)
_r = c.get("/static/img/rks.png")
cek("logo prodi RKS: ada di footer semua halaman, halaman Tim, dan layar stand", _r.status_code == 200 and _r.data[:4] == b"\x89PNG"
    and all('img/rks.png' in ambil(u)[1] for u in ("/", "/tentang", "/game", "/tim", "/stand")) and 'alt="Program Studi Rekayasa Keamanan Siber"' in _b)
_r.close()
cek("logo: favicon SVG, PNG, dan apple-touch-icon ditautkan", 'rel="icon" href="/static/img/logo/yulab-ikon.svg"' in _b and "favicon-32.png" in _b and 'rel="apple-touch-icon"' in _b)
_r = c.get("/favicon.ico")
cek("logo: /favicon.ico terkirim sebagai ikon", _r.status_code == 200 and _r.mimetype == "image/vnd.microsoft.icon" and _r.data[:4] == b"\x00\x00\x01\x00")
_r.close()
_berkas_logo = ["yulab-ikon.svg", "favicon-32.png", "apple-touch-icon.png", "yulab-latar-gelap.svg", "yulab-latar-terang.svg",
                "yulab-hitam.svg", "yulab-putih.svg", "yulab-simbol.svg", "yulab-ikon-1024.png", "yulab-latar-gelap.png"]
_ok = True
for _f in _berkas_logo:
    _r = c.get(f"/static/img/logo/{_f}"); _ok = _ok and _r.status_code == 200; _r.close()
cek("logo: semua file logo di static/img/logo bisa diunduh", _ok)

# versi aplikasi (PWA)
import json as _json, re as _re, struct as _struct
_r = c.get("/manifest.webmanifest"); _m = _json.loads(_r.get_data(as_text=True))
cek("pwa: manifest JSON dengan nama, tampilan standalone, dan warna", _r.status_code == 200 and _r.mimetype == "application/manifest+json"
    and _m["short_name"] == "YuLab" and _m["display"] == "standalone" and _m["start_url"] == "/" and _m["scope"] == "/" and _m["lang"] == "id"
    and _m["theme_color"] == _m["background_color"] == "#081416")
def _ukuran_png(data):
    return _struct.unpack(">II", data[16:24]) if data[:8] == b"\x89PNG\r\n\x1a\n" else None
_ikon_ok = True
for _ik in _m["icons"]:
    _r = c.get(_ik["src"]); _w, _h = map(int, _ik["sizes"].split("x"))
    _ikon_ok = _ikon_ok and _r.status_code == 200 and _ukuran_png(_r.data) == (_w, _h); _r.close()
cek("pwa: ikon 192, 512, dan maskable ada dan ukurannya sesuai", _ikon_ok and {i["sizes"] for i in _m["icons"]} == {"192x192", "512x512"}
    and any(i["purpose"] == "maskable" for i in _m["icons"]))
cek("pwa: pintasan aplikasi menunjuk halaman yang ada", len(_m["shortcuts"]) == 2 and all(c.get(s["url"]).status_code == 200 for s in _m["shortcuts"]))
_r = c.get("/sw.js"); _sw = _r.get_data(as_text=True)
cek("pwa: service worker disajikan dari akar website dan tidak di-cache lama", _r.status_code == 200 and "javascript" in _r.mimetype
    and _r.headers.get("Cache-Control") == "no-cache" and 'caches.match("/offline")' in _sw)
_r.close()
_siapkan = _re.findall(r'"(/[^"]+)"', _sw[_sw.index("SIAPKAN"):_sw.index("];")])
_ok = bool(_siapkan)
for _u in _siapkan:
    _r = c.get(_u); _ok = _ok and _r.status_code == 200; _r.close()
cek("pwa: semua file yang disimpan service worker bisa diunduh", _ok and "/offline" in _siapkan)
cek("pwa: service worker tidak menyimpan kiriman form dan foto upload", "req.method !== \"GET\"" in _sw and "/static/uploads/" in _sw)
_h = c.get("/offline").get_data(as_text=True)
cek("pwa: halaman offline mandiri, tanpa token atau data pengunjung", "Tidak bisa terhubung ke YuLab" in _h and 'name="_t"' not in _h
    and "avatar" not in _h and "/static/css/style.css" in _h)
_b = c.get("/").get_data(as_text=True)
cek("pwa: manifest ditautkan, kartu dan tombol instal ada di beranda (tombol disembunyikan sampai browser menawarkan)",
    'rel="manifest" href="/manifest.webmanifest"' in _b and "data-kartu-pasang" in _b and _b.count("data-pasang hidden") == 2)
cek("pwa: tombol instal ada di footer semua halaman", "data-pasang hidden" in c.get("/tentang").get_data(as_text=True))
from frontend.alat import buat_logo
cek("logo: buat_logo.py menghasilkan SVG yang sama dengan file di folder", all(
    open(os.path.join(buat_logo.KELUAR, n), encoding="utf-8").read() == isi for n, isi in buat_logo.FILE.items()))
for b in ide.BAB:
    st, h = ambil(f"/materi/{b['id']}")
    cek(f"materi {b['id']} memuat gambar", st == 200 and h.count("<svg") >= 1)

# ===== Fitur kuis sudah dihapus permanen (saran dosen: belajar lewat game simulasi) =====
import re, subprocess, io
from linux import logger as _lg
c2 = app.test_client(); c2.get("/")
with c2.session_transaction() as s2: t2 = s2["csrf"]
_ada = lambda *jalur: os.path.exists(os.path.join(logger.ROOT, *jalur))
cek("kuis dihapus: file kuis, hasil, dan diagnostik tidak ada lagi", not any(_ada(*j) for j in [
    ("ide", "kuis"), ("ide", "profil.py"), ("backend", "diagnostik.py"), ("frontend", "static", "js", "kuis.js"),
    ("frontend", "templates", "kuis.html"), ("frontend", "templates", "hasil.html"), ("frontend", "templates", "terkunci.html")]))
cek("kuis dihapus: alamat lama diarahkan ke game", all(c2.get(u).status_code == 302 and c2.get(u).headers["Location"].endswith("/game")
    for u in ("/kuis-awal", "/kuis-akhir", "/hasil", "/kuis/dasar")))
cek("kuis dihapus: menu dan halaman tidak menyebut kuis lagi", all("kuis" not in c2.get(u).get_data(as_text=True).lower()
    for u in ("/", "/game", "/tentang", "/materi/scam", "/materi/firewall", "/stand")))
cek("kuis dihapus: bab materi tanpa soal, tidak ada data kuis awal", all("kuis" not in b for b in ide.BAB) and not hasattr(ide, "DIAGNOSTIK"))
with c2.session_transaction() as s2:
    s2["diag"] = {"total": 50}; s2["skor"] = {"dasar": {"benar": 1, "total": 10}}; s2["kuis_kunci"] = {"awal": {}}
c2.get("/")
with c2.session_transaction() as s2: _sisa = [k for k in ("diag", "skor", "kuis_kunci", "mulai") if k in s2]
cek("kuis dihapus: data kuis lama di session pengunjung dibuang", _sisa == [])
m = c2.get("/materi/imp").get_data(as_text=True)
cek("materi: kotak praktik mengarah ke game, menyebut kasus terkait", 'id="praktik"' in m and 'href="/game"' in m and "Klaim kuota gratis" in m)
cek("materi firewall: kotak praktik mengarah ke Human Firewall", 'href="/firewall"' in c2.get("/materi/firewall").get_data(as_text=True))
cek("materi tetap terbuka bebas (tidak ada kunci)", all(c2.get(f"/materi/{b['id']}").status_code == 200 for b in ide.BAB))

# mulai ulang untuk pengunjung berikutnya (stand)
png = b"\x89PNG\r\n\x1a\n" + b"0" * 40
c2.post("/karakter", data={"_t": t2, "pilihan": "upload", "foto": (io.BytesIO(png), "a.png")}, content_type="multipart/form-data")
with c2.session_transaction() as s2: nama_foto = s2["karakter"]["nilai"]
c2.post("/game/mulai", data={"_t": t2, "level": "sulit"})
cek("mulai ulang tanpa token ditolak", c2.post("/mulai-ulang", data={}).status_code == 400)
c2.post("/mulai-ulang", data={"_t": t2})
with c2.session_transaction() as s2: _bersih = "game" not in s2 and "karakter" not in s2
cek("mulai ulang: sesi bersih, permainan dan foto dihapus", _bersih and c2.get("/game/main").status_code == 302
    and not os.path.exists(os.path.join(app.static_folder, "uploads", nama_foto)))
cek("log mencatat mulai-ulang", "| mulai-ulang |" in open(_lg.LOG_FILE, encoding="utf-8").read())

# CSRF dan XSS
cek("POST tools tanpa token ditolak", c.post("/tools/analisis-pesan", data={"pesan": "x"}).status_code == 400)
with c.session_transaction() as s: tok = s["csrf"]
h = c.post("/tools/analisis-pesan", data={"_t": tok, "pesan": "Menang hadiah <script>alert(1)</script> segera transfer http://bit.ly/x"}).get_data(as_text=True)
cek("analisis pesan: sorot dan XSS aman", "<mark title=" in h and "<script>alert(1)" not in h)

# Analisis Pesan Scam: akurasi pada contoh pesan (backend/korpus_pesan.py)
from backend import analisis, korpus_pesan
_lolos = [t[:50] for t in korpus_pesan.PENIPUAN if analisis.analisis_pesan(t)["level"] != "TINGGI"]
cek(f"analisis pesan: {len(korpus_pesan.PENIPUAN)} contoh penipuan semuanya TINGGI", not _lolos)
if _lolos: print("   lolos:", _lolos)
_keliru = [t[:50] for t in korpus_pesan.AMAN if analisis.analisis_pesan(t)["level"] != "RENDAH"]
cek(f"analisis pesan: {len(korpus_pesan.AMAN)} contoh pesan wajar semuanya RENDAH", not _keliru)
if _keliru: print("   keliru:", _keliru)
cek("analisis pesan: sorotan tidak mengubah atau menghilangkan teks", all("".join(x[0] for x in analisis.analisis_pesan(t)["segmen"]) == t.strip()
    for t in korpus_pesan.PENIPUAN + korpus_pesan.AMAN))
cek("analisis pesan: sorotan yang bertumpuk tetap tampil", any("kodenya" in x[0] and x[1] for x in
    analisis.analisis_pesan("aku salah kirim. Tolong kasih tau kodenya ya")["segmen"]))
cek("analisis pesan: angka penyamar huruf dan huruf berspasi dikenali", analisis.rapikan("k4mu m3n4ng, kirim O T P") == "kamu menang, kirim otp  ")
cek("analisis pesan: 'jangan berikan kode' tidak dianggap permintaan", analisis.analisis_pesan("Jangan berikan kode OTP kepada siapa pun")["skor"] == 0)
_h = analisis.analisis_pesan("Kamu menang hadiah! Transfer biaya admin 100rb, klik bit.ly/x")
cek("analisis pesan: kelompok, pola gabungan, dan tautan ikut dinilai",
    {k["kunci"] for k in _h["kelompok"]} >= {"umpan", "uang", "tautan"} and _h["pola"] and _h["tautan"] and _h["skor"] == 100)
_s, _lv, _tm = analisis.cek_teks("kirim kode otp sekarang")
cek("terminal cek-teks: format hasil tetap jalan", _lv == "TINGGI" and "Skor risiko : " in analisis.format_hasil(_s, _lv, _tm))
_mulai = __import__("time").perf_counter()
for _x in ["kirim " * 400, "a" * 2000, "k1r1m " * 300]:
    analisis.analisis_pesan(_x)
cek("analisis pesan: teks 2000 karakter selesai di bawah 1 detik", __import__("time").perf_counter() - _mulai < 1)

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


# ===== API key milik pengelola: pengunjung hanya menempelkan link =====
BOCOR = ["apikey.env", "API key", "environment variable", "config/", KEY_VT, KEY_WHOIS]
for u in ["/tools", "/tools/virustotal", "/tools/whois"]:
    h = ambil(u)[1]
    cek(f"{u}: tidak ada istilah pengaturan key untuk pengunjung", not any(x in h for x in BOCOR if x != "API key") and 'type="password"' not in h and 'name="kunci"' not in h)
cek("tools: badge Siap dipakai", ambil("/tools")[1].count("Siap dipakai") == 3)
cek("VT: form hanya satu kolom tempel link", 'name="target"' in ambil("/tools/virustotal")[1] and "belum diaktifkan" not in ambil("/tools/virustotal")[1])
cek("route pengisian key lewat website tidak ada", c.post("/tools/kunci", data={"_t": tok, "kunci": "x" * 20}).status_code in (404, 405))
lap = "\n".join(konfigurasi.laporan_awal())
cek("laporan awal (untuk pengelola): aktif", "VirusTotal: aktif" in lap and "WHOIS: aktif" in lap and KEY_VT not in lap)

# tanpa key: pesan netral, tombol mati, tidak menghubungi layanan luar
file_asli = konfigurasi.FILE_KEY
env_lama = {k: os.environ.pop(k, None) for k in ("VT_API_KEY", "WHOIS_API_KEY")}
konfigurasi.FILE_KEY = "/tidak/ada/apikey.env"
tools_api._minta = lambda *a, **kw: panggilan.append("DIPANGGIL") or (200, {})
n_panggilan = len(panggilan)
h = ambil("/tools/virustotal")[1]
cek("tanpa key: pesan netral untuk pengunjung", "belum diaktifkan oleh pengelola" in h and "apikey.env" not in h and "disabled" in h)
cek("tanpa key: badge Belum aktif", "Belum aktif" in ambil("/tools")[1])
h = c.post("/tools/virustotal", data={"_t": tok, "target": "contoh.com"}).get_data(as_text=True)
cek("tanpa key: POST ditolak ramah dan tidak memanggil layanan", "belum diaktifkan oleh pengelola" in h and len(panggilan) == n_panggilan)
cek("tanpa key: Analisis Pesan tetap jalan", "Risiko:" in c.post("/tools/analisis-pesan", data={"_t": tok, "pesan": "menang hadiah segera"}).get_data(as_text=True))
cek("laporan awal: pengelola diberi tahu cara mengisi", "BELUM AKTIF" in "\n".join(konfigurasi.laporan_awal()) and "VT_API_KEY" in "\n".join(konfigurasi.laporan_awal()))
konfigurasi.FILE_KEY = file_asli
for k, v in env_lama.items():
    if v: os.environ[k] = v

# pembatas pemakaian (key dipakai bersama)
pembatas.BATAS_KESELURUHAN, pembatas.BATAS_PENGUNJUNG = dict(BATAS_ASLI[0]), dict(BATAS_ASLI[1])
def dibatasi(*a, **kw):
    try: pembatas.periksa(*a, **kw); return None
    except pembatas.Dibatasi as e: return str(e)
pembatas.reset()
cek("pembatas: permintaan pertama lolos", dibatasi("vt", "a", sekarang=1000.0) is None)
cek("pembatas: jeda antar permintaan", "Tunggu" in (dibatasi("vt", "a", sekarang=1002.0) or ""))
cek("pembatas: pengunjung lain tidak terpengaruh jeda", dibatasi("vt", "b", sekarang=1002.0) is None)
cek("pembatas: setelah jeda lolos lagi", dibatasi("vt", "a", sekarang=1006.0) is None)
cek("pembatas: batas keseluruhan VT (4 per menit)", dibatasi("vt", "c", sekarang=1007.0) is None and "ramai" in (dibatasi("vt", "d", sekarang=1008.0) or ""))
cek("pembatas: jendela menit berlalu, lolos lagi", dibatasi("vt", "d", sekarang=1070.0) is None)
pembatas.reset()
cek("pembatas: URL baru berbiaya 2", dibatasi("vt", "x", 2, sekarang=2000.0) is None and dibatasi("vt", "y", 2, sekarang=2000.0) is None and "ramai" in (dibatasi("vt", "z", 1, sekarang=2000.0) or ""))
pembatas.reset()
hasil = [dibatasi("whois", "w", sekarang=3000.0 + 7 * i) for i in range(21)]
cek("pembatas: 20 per jam per pengunjung", all(x is None for x in hasil[:20]) and "per jam" in (hasil[20] or ""))

# integrasi lewat halaman, dengan batas asli
pembatas.reset()
tools_api._minta = lambda *a, **kw: (200, {"data": {"id": "c", "attributes": {"last_analysis_stats": {"malicious": 0, "suspicious": 0, "harmless": 50, "undetected": 10}}}})
vt2 = lambda t, ip="10.0.0.1": c.post("/tools/virustotal", data={"_t": tok, "target": t}, environ_overrides={"REMOTE_ADDR": ip}).get_data(as_text=True)
cek("halaman: input salah tidak memakai jatah", "Format tidak dikenali" in vt2("bukan valid!!") and "RENDAH" in vt2("contoh.com"))
cek("halaman: permintaan beruntun ditahan dengan pesan ramah", "Terlalu cepat" in vt2("contoh.org"))
cek("halaman: pengunjung lain (IP lain) tetap dilayani", "RENDAH" in vt2("contoh.net", "10.0.0.2"))
log_dibatasi = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log mencatat 'dibatasi' tanpa target", "| dibatasi" in log_dibatasi and "contoh.org" not in log_dibatasi)

# ===== Tampilan interaktif =====
import re as _r2
t = app.test_client(); t.get("/")
with t.session_transaction() as s_: tt = s_["csrf"]
h = t.get("/").get_data(as_text=True)
cek("beranda: latihan baca alamat dengan 4 bagian dan jawaban cadangan tanpa JS", "data-periksa" in h and h.count('class="bagian"') == 4
    and 'data-bagian="domain"' in h and "jawaban-statis" in h)
_css = open(os.path.join(logger.ROOT, "frontend", "static", "css", "style.css"), encoding="utf-8").read()
cek("css: aturan simpul peta Human Firewall tidak bocor ke cara main beranda",
    not __import__("re").search(r"(^|\n)\s*\.simpul(?![\w-])", _css) and ".peta-simpul .simpul {" in _css)
cek("beranda: cara main 4 langkah bernomor, tombol utama ke kedua game", "jalur-langkah" in h and h.count('class="simpul"') == 4
    and 'class="selesai"' not in h and '<a class="btn" href="/game">Main Detektif Website</a>' in h and '<a class="btn ghost" href="/firewall">' in h)
cek("JavaScript dan CSS terpasang", t.get("/static/js/yulab.js").status_code == 200 and b"aturPeriksaLink" in t.get("/static/js/yulab.js").data
    and b"aturKuis" not in t.get("/static/js/yulab.js").data and 'js/yulab.js' in h and t.get("/static/css/style.css").status_code == 200)
cek("tombol tema memakai ikon SVG, bukan emoji", 'id="tema"' in h and "ikon-matahari" in h)
cek("pembuka: satu layar animasi logo, tersembunyi tanpa JS dan tidak dibaca pembaca layar",
    h.count('class="layar-pembuka"') == 1 and '<div class="layar-pembuka" aria-hidden="true" hidden>' in h and h.count('pathLength="1"') == 6)
cek("pembuka: sekali per sesi dan menghormati kurangi gerak", 'sessionStorage.getItem("pembuka")' in h and "prefers-reduced-motion: reduce" in h)
cek("pembuka: bisa dilewati dan dibuang dari halaman", b"aturPembuka" in t.get("/static/js/yulab.js").data and b"pembuka-lewat" in t.get("/static/css/style.css").data)
cek("pembuka: ada juga di halaman lain", 'class="layar-pembuka"' in t.get("/game").get_data(as_text=True))
hm = t.get("/materi/qr").get_data(as_text=True)
cek("materi: daftar isi samping, versi HP, dan progres baca", 'class="samping"' in hm and "toc-hp" in hm and "progres-baca" in hm and hm.count('href="#sub') >= 8)
cek("css: bagian kuis dan hasil kuis sudah dibuang", all(x not in _css for x in (".kuis-", ".soal ", ".cincin", "salah-item", ".mini-bar")))

# ===== Game "Detektif Website" =====
import re as _re, stat as _stat, subprocess as _sp
from ide.game import TEKA_TEKI, KEPUTUSAN, LEVEL, JENIS_TANDA

cek("game: 7 kasus, 2 mudah, 2 menengah, 3 sulit", len(TEKA_TEKI) == 7 and [sum(1 for t in TEKA_TEKI if t["level"] == lv) for lv in game.URUTAN_LEVEL] == [2, 2, 3])
cek("game: minimal 2 jawaban aman, semua jenis keputusan terpakai", sum(1 for t in TEKA_TEKI if t["jawaban"] == "aman") >= 2 and {t["jawaban"] for t in TEKA_TEKI} == set(KEPUTUSAN))
cek("game: id dan flag unik, format YULAB{...}", len({t["id"] for t in TEKA_TEKI}) == 7 and len({t["flag"] for t in TEKA_TEKI}) == 7
    and all(_re.fullmatch(r"YULAB\{[a-z0-9_]+\}", t["flag"]) for t in TEKA_TEKI))
cek("game: 6 alasan tanda, termasuk 'Kata-kata yang mendesak'", len(JENIS_TANDA) == 6 and JENIS_TANDA["desak"]["nama"] == "Kata-kata yang mendesak"
    and all(j["ikon"] and j["nama"] and j["arti"] for j in JENIS_TANDA.values()))
cek("game: tiap kasus punya kotak alat berisi tepat 3 alat (tanpa biaya), akibat, dan materi yang valid", all(
    len(t["alat"]) == 3 and all(set(a) == {"nama", "isi"} and a["isi"] for a in t["alat"])
    and t["akibat"]["judul"] and len(t["akibat"]["notif"]) >= 3 and t["materi"]
    and all(0 <= sub < len(next(b for b in ide.BAB if b["id"] == bab)["sub"]) for bab, sub in t["materi"]) for t in TEKA_TEKI))
cek("game: kotak alat disembunyikan di bagian wajar yang bisa diperiksa (tempatnya tidak membocorkan jawaban)",
    all(t["alat_di"] in game.id_bisa_ditandai(t) and t["alat_di"] not in game.id_bukti(t) for t in TEKA_TEKI))
cek("game: kasus phishing/penipuan punya minimal 3 bukti, kasus aman tanpa bukti", all((len(game.id_bukti(t)) >= 3) == (t["jawaban"] != "aman") for t in TEKA_TEKI))
cek("game: tiap bukti punya alasan teks dan alasan tanda yang dikenal, tautan tidak bisa ditandai", all(
    all(b["bukti"].strip() and b["alasan"] and set(b["alasan"]) <= set(JENIS_TANDA) for b in game.semua_bagian(t) if b["bukti"])
    and not {"tautan", "tautanprofil"} & game.id_bisa_ditandai(t) for t in TEKA_TEKI))
cek("game: semua alasan tanda terpakai di minimal satu bukti", {a for t in TEKA_TEKI for b in game.semua_bagian(t) for a in b["alasan"]} == set(JENIS_TANDA))
cek("game: URL teks biasa dengan http/https", all(_re.fullmatch(r"https?://[a-z0-9.\-]+(/[\w.\-/]*)?", game.tampilan(t)["url"]["teks"]) for t in TEKA_TEKI))
cek("game: semua teks bagian tanpa tag HTML", all("<" not in b["teks"] + (b["bukti"] or "") + (b["periksa"] or "")
    for t in TEKA_TEKI for b in game.semua_bagian(t)))
cek("game: checksum contoh berupa 64 karakter hex", all(len(b["teks"].split(": ")[1]) == 64
    for t in TEKA_TEKI for b in game.semua_bagian(t) if b["teks"].startswith("SHA-256:")))
cek("game: pesan pembuka memakai aplikasi yang dikenal, minimal 5 kasus dimulai dari pesan",
    all(t["pesan"] is None or t["pesan"]["aplikasi"] in {"email", "chat", "sms", "dm", "iklan", "notif"} for t in TEKA_TEKI)
    and sum(1 for t in TEKA_TEKI if t["pesan"]) >= 5)
cek("game: saldo di simulasi akibat selalu turun", all(t["akibat"]["saldo"][0] > t["akibat"]["saldo"][1] for t in TEKA_TEKI if t["akibat"].get("saldo")))
_low = game.cari("lowongan-kerja")
_bag_low = {b["id"]: b for b in game.semua_bagian(_low)}
cek("game: kasus tersulit punya profil sosmed tiruan dengan komentar dinonaktifkan dan tentang akun", _low["level"] == "sulit" and _low.get("profil")
    and "dinonaktifkan" in _bag_low["komentar-0"]["teks"] and _bag_low["komentar-0"]["alasan"] == ["jejak"]
    and "Nama sebelumnya" in _bag_low["tentang"]["periksa"] and "tautanprofil" in _bag_low and not _bag_low["akun"]["bukti"]
    and sum(1 for t in TEKA_TEKI if t.get("profil")) == 1)

# logika murni (tanpa web)
teka1 = game.cari("toko-diskon")
bukti1 = game.alasan_bukti(teka1)
st = game.mulai("mudah", sekarang=0)
cek("mulai: level salah ditolak", game.mulai("ekstrem") is None)
cek("level Mudah hanya berisi 2 kasus mudah", [game.cari(i)["level"] for i in st["urutan"]] == ["mudah"] * 2)
cek("level Menengah dan Sulit hanya berisi kasusnya sendiri (2 dan 3), tidak ada kasus yang sama antar level",
    [game.cari(i)["level"] for i in game.mulai("menengah")["urutan"]] == ["menengah"] * 2
    and [game.cari(i)["level"] for i in game.mulai("sulit")["urutan"]] == ["sulit"] * 3
    and len({i for lv in ("mudah", "menengah", "sulit") for i in game.daftar_level(lv)}) == len(TEKA_TEKI))
cek("level berikutnya: mudah -> menengah -> sulit -> tidak ada",
    game.level_berikutnya("mudah") == "menengah" and game.level_berikutnya("menengah") == "sulit" and game.level_berikutnya("sulit") is None)
cek("kotak alat: satu alat saja, memakai lagi alat yang sama boleh, alat lain dan nomor asing ditolak",
    game.pakai_alat(st, 0) and game.pakai_alat(st, 0) and not game.pakai_alat(st, 1) and not game.pakai_alat(st, 99)
    and not game.pakai_alat(st, -1) and st["alat"] == 0)
cek("baca tanda: id asing, tautan, dan alasan asing diabaikan; yang terakhir sah dipakai",
    game.baca_tanda(["url:identitas", "url:ngawur", "tautan:uang", "x:desak", "merek:wajar", "judul:umpan", "judul:uang"], teka1)
    == ({"url": "identitas", "judul": "uang"}, ["merek"]))
cek("jawab: keputusan tidak dikenal ditolak", game.jawab(st, "mungkin", sekarang=10) is None and st["fase"] == "main")
_kirim = [f"{b}:{a[0]}" for b, a in bukti1.items() if b != "lencana"] + ["lencana:uang", "merek:desak", "kaki:wajar", "tautan:identitas", "tidak-ada:uang"]
h = game.jawab(st, "penipuan", _kirim, telur=9, sekarang=30)
cek("jawab tepat: 100 + 5 alasan tepat x20 + 1 alasan lain x10 - 1 salah tandai x20 + cepat 20 = 210", len(bukti1) == 6 and h["tepat"]
    and h["ketemu"] == 6 and h["penuh"] == 5 and h["salah"] == 1 and h["poin"] == 210 and st["skor"] == 210 and st["nyawa"] == 3)
cek("jawab: tanda wajar dicatat tanpa poin, kotak alat tercatat ditemukan", h["wajar"] == ["kaki"] and h["telur"] == 1
    and dict(h["tanda"]) == {**{b: a[0] for b, a in bukti1.items()}, "lencana": "uang", "merek": "desak"})
cek("tidak bisa menjawab dua kali", game.jawab(st, "penipuan", sekarang=31) is None and st["skor"] == 210)
cek("kotak alat tidak bisa dipakai setelah menjawab", not game.pakai_alat(st, 0))
cek("status bagian: ketemu, setengah, salah, wajar, terlewat", [game.status_bagian(b, {"url": "identitas", "judul": "uang", "merek": "desak"}, ["kaki", "daftar-0"])
    for b in game.semua_bagian(teka1) if b["id"] in ("url", "merek", "lencana", "judul", "daftar-0", "kaki")]
    == ["ketemu", "salah", "terlewat", "setengah", "wajar", "wajar"])
cek("hitung poin: semua bukti dengan alasan tepat tanpa salah tandai dapat bonus teliti", game.hitung_poin("mudah", True, False, 6, 0, 0, 6, 30)["total"] == 100 + 120 + 40 + 20)
cek("hitung poin: alasan kurang tepat setengah poin dan tanpa bonus teliti", game.hitung_poin("mudah", True, False, 5, 1, 0, 6, 30)["total"] == 100 + 100 + 10 + 20)
cek("hitung poin: bonus 10% sampai 150 detik, tanpa bonus setelahnya", game.hitung_poin("menengah", True, False, 0, 0, 0, 3, 120)["cepat"] == 20
    and game.hitung_poin("menengah", True, False, 0, 0, 0, 3, 151)["cepat"] == 0)
cek("hitung poin: tepat minimal 20% poin dasar walau banyak salah tandai", game.hitung_poin("mudah", True, False, 0, 0, 9, 3, 999)["total"] == 20)
cek("hitung poin: keliru tidak pernah minus, salah jenis dapat setengah poin keputusan, tidak ada potongan alat",
    game.hitung_poin("mudah", False, False, 0, 0, 5, 3, 10)["total"] == 0 and game.hitung_poin("sulit", False, True, 2, 0, 0, 5, 10)["total"] == 150 + 80
    and "petunjuk" not in game.hitung_poin("mudah", True, False, 0, 0, 0, 0, 0))
game.lanjut(st, sekarang=40)                                   # kuota-gratis (phishing)
cek("kasus baru: jatah kotak alat kembali", st["alat"] is None)
h = game.jawab(st, "penipuan", sekarang=60)
cek("salah jenis: phishing dijawab penipuan, setengah poin, nyawa aman", not h["tepat"] and h["nyaris"] and h["poin"] == 50 and st["nyawa"] == 3)
cek("level Mudah selesai setelah 2 kasus", not game.masih_lanjut(st) and game.lanjut(st, sekarang=70) and st["fase"] == "selesai")
rk = game.rekap(st)
cek("rekap level Mudah: lulus, 1 tepat dari 2, 6 bukti (5 alasan tepat), 1 alat, flag pertama, tawaran lanjut ke Menengah", not rk["kalah"]
    and rk["benar"] == 1 and rk["dimainkan"] == 2 and rk["total"] == 2 and rk["bukti_ketemu"] == 6 and rk["alasan_tepat"] == 5
    and rk["alat"] == 1 and rk["skor"] == 260 and game.flag_didapat(st) == ["YULAB{diskon_90_persen_itu_umpan}"]
    and rk["pangkat"] == game.pangkat(rk["persen"]) and rk["berikut"] == {"id": "menengah", "nama": "Menengah", "jumlah": 2})
st = game.mulai("menengah", sekarang=200)                      # portal-palsu (phishing)
h = game.jawab(st, "aman", ["pengirim:identitas"], sekarang=230)
cek("jawab keliru: hanya poin bukti, nyawa berkurang", not h["tepat"] and not h["nyaris"] and h["poin"] == 30 and st["nyawa"] == 2)
game.lanjut(st, sekarang=240)                                  # portal-resmi (aman)
h = game.jawab(st, "phishing", ["lencana:desak"], sekarang=250)
cek("kasus aman dicurigai: keliru (bukan salah jenis), salah tandai, poin tidak minus", not h["tepat"] and not h["nyaris"] and h["salah"] == 1
    and h["poin"] == 0 and st["nyawa"] == 1)
game.lanjut(st, sekarang=260)
cek("level Menengah selesai dengan nyawa tersisa: tetap boleh lanjut ke Sulit", st["fase"] == "selesai"
    and game.rekap(st)["berikut"] == {"id": "sulit", "nama": "Sulit", "jumlah": 3})
st = game.mulai("sulit", sekarang=300)
for _i in range(3):                                            # semua keliru (bukan salah jenis)
    game.jawab(st, "phishing" if game.teka_sekarang(st)["jawaban"] == "aman" else "aman", sekarang=310 + _i * 20)
    game.lanjut(st, sekarang=315 + _i * 20)
rk = game.rekap(st)
cek("nyawa habis di level Sulit: kalah, tidak ada tawaran level berikutnya", st["nyawa"] == 0 and st["fase"] == "selesai"
    and rk["kalah"] and rk["berikut"] is None and rk["benar"] == 0 and rk["dimainkan"] == 3)
cek("pangkat: batas 85, 65, 40", [game.pangkat(x)["nama"] for x in (100, 85, 84, 65, 40, 39, 0)]
    == ["Detektif Legenda"] * 2 + ["Detektif Senior"] * 2 + ["Detektif Junior"] + ["Detektif Magang"] * 2)
_baru = str(game.mulai("mudah"))
cek("state game tidak menyimpan kunci jawaban, bukti, alasan, atau flag", "YULAB{" not in _baru and not any(k in _baru for k in KEPUTUSAN)
    and "bukti" not in _baru and not any(k in _baru for k in JENIS_TANDA))
cek("ringkasan level: skor maksimal = jumlah skor maksimal kasus di level itu, jumlah kasus semua level = semua kasus",
    game.maks_kasus(teka1) == 280
    and game.ringkasan_level()[0]["maks"] == sum(game.maks_kasus(game.cari(i)) for i in game.daftar_level("mudah"))
    and sum(lv["jumlah"] for lv in game.ringkasan_level()) == len(TEKA_TEKI))

# alur lewat halaman
g = app.test_client(); g.get("/")
with g.session_transaction() as s_: tg = s_["csrf"]
_b = g.get("/").get_data(as_text=True)
cek("game: menu Detektif Website dan Human Firewall ada, halaman awal tampil", '>Detektif Website</a>' in _b and '>Human Firewall</a>' in _b
    and "Mulai Permainan" in g.get("/game").get_data(as_text=True))
cek("game: /game/main dan /game/selesai tanpa permainan diarahkan ke /game", g.get("/game/main").headers.get("Location", "").endswith("/game") and g.get("/game/selesai").headers.get("Location", "").endswith("/game"))
cek("game: POST tanpa token ditolak", g.post("/game/mulai", data={"level": "mudah"}).status_code == 400 and g.post("/game/jawab", data={"keputusan": "aman"}).status_code == 400
    and g.post("/game/alat", data={"nomor": "0"}, headers={"X-Game": "1"}).status_code == 400)
g.post("/game/mulai", data={"_t": tg, "level": "tidak-ada"})
cek("game: level tidak dikenal tidak memulai permainan", g.get("/game/main").status_code == 302)

# alur Mulai Permainan: halaman depan -> pilih level -> cara bermain dan aturan poin -> main
_dep = g.get("/game").get_data(as_text=True)
cek("mulai permainan: halaman depan hanya tombol ke pilih level (tanpa form level)", 'href="/game/level"' in _dep and 'name="level"' not in _dep and "Hitungan poin" not in _dep)
_lv = g.get("/game/level").get_data(as_text=True)
cek("mulai permainan langkah 1: tiga pilihan level, mudah terpilih bawaan", _lv.count('name="level"') == 3 and "Pilih level" in _lv
    and 'value="mudah" checked' in _lv and "Langkah 1 dari 2" in _lv)
cek("mulai permainan langkah 1: tidak ada cara bermain atau aturan poin di sini", "Cara bermain" not in _lv and "Aturan poin" not in _lv)
cek("mulai permainan langkah 1: pilihan dikirim lewat GET ke langkah 2 (tidak menyimpan apa pun)", 'method="get" action="/game/panduan"' in _lv)
with g.session_transaction() as s_: cek("mulai permainan: membuka langkah 1 tidak memulai game", "game" not in s_)
for lid, nama, jml in [("mudah", "Mudah", 2), ("menengah", "Menengah", 2), ("sulit", "Sulit", 3)]:
    _pd = g.get(f"/game/panduan?level={lid}").get_data(as_text=True)
    cek(f"mulai permainan langkah 2 ({lid}): level, cara bermain, aturan poin, tombol mulai", f'dt-nama">{nama}</strong>' in _pd and f"{jml} kasus" in _pd
        and "Cara bermain" in _pd and "Aturan poin" in _pd and "Langkah 2 dari 2" in _pd
        and f'name="level" value="{lid}"' in _pd and 'action="/game/mulai"' in _pd and "Mulai main" in _pd)
cek("mulai permainan langkah 2: aturan nyawa dan pangkat tampil", "3 nyawa" in _pd and "Detektif Legenda" in _pd and "mulai 85%" in _pd)
_r = g.get("/game/panduan?level=dewa"); _r2 = g.get("/game/panduan")
cek("mulai permainan langkah 2: level tidak sah atau kosong kembali ke pilih level", _r.status_code == 302 and _r.headers["Location"].endswith("/game/level")
    and _r2.status_code == 302 and _r2.headers["Location"].endswith("/game/level"))
cek("mulai permainan: POST level tidak sah kembali ke pilih level", g.post("/game/mulai", data={"_t": tg, "level": "dewa"}).headers["Location"].endswith("/game/level"))
g.post("/game/mulai", data={"_t": tg, "level": "menengah"})
with g.session_transaction() as s_: cek("mulai permainan: tombol Mulai main memulai game di level yang dipilih", s_.get("game", {}).get("level") == "menengah")
_pd = g.get("/game/panduan?level=mudah").get_data(as_text=True)
cek("mulai permainan: saat ada game berjalan, tombol jadi Mulai permainan baru dan game lama belum terganggu", "Mulai permainan baru" in _pd
    and "Mulai permainan baru" in g.get("/game").get_data(as_text=True) and "Lanjutkan permainan" in g.get("/game").get_data(as_text=True))
g.post("/game/mulai", data={"_t": tg, "level": "mudah"})
h = g.get("/game/main").get_data(as_text=True)
cek("game: bilah status punya timer naik dan sisa bonus cepat", 'data-stopwatch' in h and 'data-detik="0"' in h
    and "bonus +20%: 90 dtk lagi" in h and "0:00" in h)
cek("game: info bonus cepat sesuai batas waktu", game.info_bonus(0) == {"persen": 20, "sisa": 90, "lebar": 90}
    and game.info_bonus(100) == {"persen": 10, "sisa": 50, "lebar": 60} and game.info_bonus(151) is None
    and game.detik_berjalan({"t0": 1000}, sekarang=1045.7) == 45)
_jendela = _re.search(r'<section class="peramban".*?</section>', h, _re.S).group(0)
_sel = _re.findall(r"<select[^>]*>", _jendela)
cek("game: website tiruan tampil sebagai simulasi, tanpa form, input, atau tautan sungguhan; satu-satunya kontrol adalah pilihan tanda",
    "Simulasi YuLab" in _jendela and not _re.search(r"<(form|textarea|input|a)\b", _jendela) and "Tidak aman" in _jendela and _sel
    and all('name="tanda"' in x and 'form="form-putusan"' in x for x in _sel))
cek("game: semua bagian yang bisa ditandai punya pilihan 6 alasan dan 'kelihatan wajar'", h.count('name="tanda"') == len(game.id_bisa_ditandai(teka1))
    and 'value="url:identitas"' in h and 'value="url:desak"' in h and 'value="url:wajar"' in h and h.count("<option") == 8 * len(game.id_bisa_ditandai(teka1)))
cek("game: pesan tiruan (DM) tampil dengan tautan yang hanya bisa diperiksa", 'class="kotak-masuk app-dm"' in h
    and 'data-bag="tautan" data-jenis="Tautan di pesan" data-tanpa-tanda' in h and "data-tab-bar hidden" in h and 'id="panel-profil"' not in h)
cek("game: kunci jawaban, alasan bukti, dan flag tidak ada di halaman sebelum menjawab", "YULAB{" not in h and "Bukti di kasus ini" not in h
    and all(b["bukti"] not in h for b in game.semua_bagian(teka1) if b["bukti"]) and "data-alasan" not in h)
cek("game: hasil alat tidak ada di halaman, hanya tempat kotak dan nama alatnya", all(a["isi"] not in h for a in teka1["alat"])
    and 'data-bag="daftar-1" data-jenis="Poin di halaman" data-telur' in h and h.count("data-telur>") + h.count("data-telur ") == 1
    and "Cek WHOIS (simulasi)" in h and 'data-alat-dipakai=""' in h)
cek("game: tanpa JavaScript kotak alat tampil sebagai tiga tombol di <noscript>", "<noscript>" in h and h.count('name="nomor"') == 3)
cek("game: detektif.js dan efek.js dimuat di halaman main", "js/detektif.js" in h and "js/efek.js" in h and "data-suara" in h)
with g.session_transaction() as s_: isi_sesi = str(dict(s_))
cek("game: session tidak berisi jawaban, bukti, atau flag", "YULAB{" not in isi_sesi and "penipuan" not in isi_sesi and "Akun toko yang baru" not in isi_sesi)
_j = g.post("/game/alat", data={"_t": tg, "nomor": "1"}, headers={"X-Game": "1"}).get_json()
cek("game: alat dipakai lewat fetch, dibalas JSON berisi hasilnya, gratis", _j["ok"] and "satu hari" in _j["isi"] and "biaya" not in _j)
_r = g.post("/game/alat", data={"_t": tg, "nomor": "2"}, headers={"X-Game": "1"})
cek("game: alat kedua ditolak (400), alat yang sama boleh dibuka lagi", _r.status_code == 400 and _r.get_json()["dipakai"] == 1
    and g.post("/game/alat", data={"_t": tg, "nomor": "1"}, headers={"X-Game": "1"}).get_json()["ok"])
cek("game: nomor alat tidak sah ditolak (400)", g.post("/game/alat", data={"_t": tg, "nomor": "9"}, headers={"X-Game": "1"}).status_code == 400)
g.post("/game/alat", data={"_t": tg, "nomor": "abc"})
h = g.get("/game/main").get_data(as_text=True)
cek("game: hasil alat tampil di catatan, jatahnya terpakai", "250 ulasan bintang 5 ditulis dalam satu hari" in h and "Jatah alat di kasus ini sudah terpakai" in h
    and 'data-alat-dipakai="1"' in h and "<noscript>" not in h)
g.post("/game/lanjut", data={"_t": tg})
cek("game: tidak bisa lompat ke kasus berikutnya sebelum menjawab", "Toko HP super murah" in g.get("/game/main").get_data(as_text=True))
g.post("/game/jawab", data={"_t": tg, "keputusan": "penipuan", "tanda": ["pengirim:identitas", "url:desak", "merek:uang", "kaki:wajar", ""], "telur": "1"})
h = g.get("/game/main").get_data(as_text=True)
cek("game: vonis tepat dengan flag, rincian poin dengan alasan, daftar bukti, dan tautan materi", "Tepat, ini penipuan." in h and "YULAB{diskon_90_persen_itu_umpan}" in h
    and "Poin kasus ini</td><td>130</td>" in h and "Bukti: 2 dari 6 ditemukan (1 alasannya tepat), 1 salah tandai" in h and "Bukti di kasus ini" in h
    and "/materi/scam#sub2" in h)
cek("game: website tiruan diberi tanda ketemu, setengah, terlewat, salah, dan wajar beserta alasannya", all(f"bag-{x}" in h for x in ("ketemu", "setengah", "terlewat", "salah", "wajar"))
    and "Bukti ditemukan, alasannya tepat (🎭 Identitas meragukan): Akun toko yang baru" in h
    and "Kamu pilih ⏰ Kata-kata yang mendesak, yang tepat 🎭 Identitas meragukan" in h
    and "Bukan tanda bahaya. Kamu pilih 💸 Minta uang." in h and "Betul, bagian ini wajar." in h and "Simulasi akibat" not in h)
cek("game: setelah menjawab ketiga alat terlihat, yang dipakai ditandai, tempat kotaknya disebut", h.count("tidak dipakai") == 2 and "kamu pakai" in h
    and "Tersembunyi di poin di halaman" in h and "kamu menemukannya dan memakai Baca ulasan pembeli" in h and "Kamu menandai 1 bagian sebagai wajar" in h)
cek("game: tidak ada pilihan tanda atau tab setelah menjawab", 'name="tanda"' not in h and "data-tab-bar" not in h)
urutan_jawaban = ["phishing"]                                 # level Mudah: sisa kuota-gratis
for kep in urutan_jawaban:
    g.post("/game/lanjut", data={"_t": tg})
    with g.session_transaction() as s_: _id = s_["game"]["urutan"][s_["game"]["ke"]]
    g.post("/game/jawab", data={"_t": tg, "keputusan": kep, "tanda": [f"{b}:{a[0]}" for b, a in game.alasan_bukti(game.cari(_id)).items()]})
h = g.get("/game/main").get_data(as_text=True)
cek("game: semua bukti dengan alasan tepat dapat bonus teliti, kasus terakhir menawarkan skor akhir", "Bonus teliti" in h and "Lihat skor akhir" in h)
with g.session_transaction() as s_: _ukuran = len(app.session_interface.get_signing_serializer(app).dumps(dict(s_)))
cek("game: session tetap kecil (di bawah 3 KB)", _ukuran < 3000)
r_ = g.post("/game/lanjut", data={"_t": tg})
h = g.get("/game/selesai").get_data(as_text=True)
with g.session_transaction() as s_: _rk = game.rekap(s_["game"])
cek("game selesai: skor akhir level Mudah, 2/2 tepat, 2 flag, pangkat, alasan tepat", r_.headers["Location"].endswith("/game/selesai")
    and "Level Mudah selesai" in h and "<strong>2/2</strong>" in h
    and h.count("<code>YULAB{") == 2 and f'<p class="nama-pangkat">{_rk["pangkat"]["nama"]}</p>' in h
    and f'<strong>{_rk["alasan_tepat"]}/{_rk["bukti_ketemu"]}</strong><span>bukti dengan alasan tepat' in h)
cek("game selesai: tombol lanjut ke level Menengah (form POST dengan token)", "Lanjut ke level Menengah" in h
    and '<input type="hidden" name="level" value="menengah">' in h and "2 kasus baru menunggu" in h)
cek("game selesai: /game/main diarahkan ke skor akhir", g.get("/game/main").headers["Location"].endswith("/game/selesai"))
cek("kartu story Detektif: data kartu ada, kartu.js dimuat, kolom nama tidak pernah dikirim ke server",
    "data-kartu-hasil hidden" in h and 'data-label="HASIL DETEKTIF WEBSITE"' in h and f'data-judul="{_rk["pangkat"]["nama"]}"' in h
    and """data-baris='[["Keputusan tepat", "2/2"]""" in h and '["Alasannya tepat",' in h and "js/kartu.js" in h and "data-qr=" in h
    and "data-nama-kartu" in h and not _re.search(r"<input[^>]*data-nama-kartu[^>]*\bname=", h))
cek("penilaian: form 1-5 ada di akhir Detektif Website", 'name="asal" value="detektif"' in h and h.count('name="kejelasan"') == 5)
cek("penilaian: tanpa token ditolak, asal tidak dikenal diabaikan", g.post("/nilai", data={"kejelasan": "5", "asal": "detektif"}).status_code == 400
    and g.post("/nilai", data={"_t": tg, "kejelasan": "5", "asal": "kuis"}).headers["Location"].endswith("/game"))
g.post("/nilai", data={"_t": tg, "kejelasan": "9", "asal": "detektif"})
cek("penilaian: angka tidak valid diabaikan", "Kirim penilaian" in g.get("/game/selesai").get_data(as_text=True))
r_ = g.post("/nilai", data={"_t": tg, "kejelasan": "4", "asal": "detektif"}); g.post("/nilai", data={"_t": tg, "kejelasan": "1", "asal": "detektif"})
cek("penilaian: dicatat sekali, kembali ke bagian penilaian", r_.headers["Location"].endswith("/game/selesai#nilai")
    and "penilaianmu sudah tercatat" in g.get("/game/selesai").get_data(as_text=True))
g.post("/game/papan", data={"_t": tg, "nama": "<b>Rubah</b>; =1+1"})
h = g.get("/game/selesai").get_data(as_text=True)
cek("papan skor: nama disaring, peringkat tampil, nama dipakai lagi di kartu story", "bRubahb 11" in h and "<b>Rubah" not in h and "peringkat 1" in h
    and 'data-nama-kartu maxlength="20" value="bRubahb 11"' in h)
g.post("/game/papan", data={"_t": tg, "nama": "Kedua kali"})
baris_csv = open(papan_skor.FILE, encoding="utf-8").read().splitlines()
cek("papan skor: satu permainan hanya bisa masuk sekali", len(baris_csv) == 2 and "Kedua kali" not in baris_csv[1])
cek("papan skor: file berizin 600 dan folder 700", _stat.S_IMODE(os.stat(papan_skor.FILE).st_mode) == 0o600 and _stat.S_IMODE(os.stat(papan_skor.DATA_DIR).st_mode) == 0o700)
h = g.get("/game/papan-skor").get_data(as_text=True)
cek("papan skor: halaman menampilkan skor", "bRubahb 11" in h and "refresh" not in h)
cek("papan skor layar stand: muat ulang otomatis", 'http-equiv="refresh"' in g.get("/game/papan-skor?layar=1").get_data(as_text=True))
g.post("/game/mulai", data={"_t": tg, "level": "sulit"}); g.post("/game/papan", data={"_t": tg, "nama": "curang"})
cek("papan skor: permainan yang belum selesai tidak bisa masuk", len(open(papan_skor.FILE, encoding="utf-8").read().splitlines()) == 2)
# lanjut level lewat tombol di halaman akhir (permainan baru, kasus level Menengah saja)
# log dimatikan sementara supaya tes statistik stand di bawah tidak ikut berubah
_tulis_asli = logger.tulis_log
logger.tulis_log = lambda *a, **k: None
_l = app.test_client(); _l.get("/")
with _l.session_transaction() as s_: _tl = s_["csrf"]
_l.post("/game/mulai", data={"_t": _tl, "level": "menengah"})
h = _l.get("/game/main").get_data(as_text=True)
cek("lanjut level: level Menengah mulai dari kasus menengah pertama, 2 kasus", "Verifikasi akun mahasiswa" in h and "Kasus 1 dari 2" in h)
for _kep in ["aman", "aman"]:                                   # dua-duanya dijawab aman: 1 keliru, 1 tepat
    _l.post("/game/jawab", data={"_t": _tl, "keputusan": _kep}); _l.post("/game/lanjut", data={"_t": _tl})
h = _l.get("/game/selesai").get_data(as_text=True)
cek("lanjut level: selesai Menengah dengan nyawa tersisa menawarkan level Sulit", "Level Menengah selesai" in h and "Lanjut ke level Sulit" in h
    and '<input type="hidden" name="level" value="sulit">' in h)
_l.post("/game/mulai", data={"_t": _tl, "level": "sulit"})
for _kep in ["aman", "aman", "phishing"]:                        # semua keliru: nyawa habis
    _l.post("/game/jawab", data={"_t": _tl, "keputusan": _kep}); _l.post("/game/lanjut", data={"_t": _tl})
h = _l.get("/game/selesai").get_data(as_text=True)
cek("lanjut level: nyawa habis menawarkan ulangi level, level terakhir tanpa tombol lanjut", "Nyawa habis" in h and "Ulangi level Sulit" in h
    and "Lanjut ke level" not in h)
logger.tulis_log = _tulis_asli
# kasus tersulit dengan profil sosmed (level Sulit: bank-mirip, lalu lowongan-kerja)
g.post("/game/jawab", data={"_t": tg, "keputusan": "phishing"}); g.post("/game/lanjut", data={"_t": tg})
h = g.get("/game/main").get_data(as_text=True)
cek("profil sosmed: tab ketiga, panel profil, tautan profil di pesan yang hanya bisa diperiksa", 'data-tab="profil"' in h and 'id="panel-profil"' in h
    and 'data-bag="tautanprofil" data-jenis="Tautan profil" data-tanpa-tanda' in h and "Komentar untuk postingan ini dinonaktifkan." in h
    and "Tentang akun ini" in h and "Nama sebelumnya: @promo.hp.murah88" in h and "Komentar dimatikan supaya" not in h)
cek("profil sosmed: kotak alat tersembunyi di postingan foto kantor, alat 'Cari gambar serupa'", 'data-bag="post-2" data-jenis="Postingan" data-telur' in h
    and "Cari gambar serupa (simulasi)" in h)
g.post("/game/jawab", data={"_t": tg, "keputusan": "penipuan", "tanda": ["komentar-0:jejak", "tentang:identitas", "angka:uang", "akun:wajar"]})
h = g.get("/game/main").get_data(as_text=True)
cek("profil sosmed: bukti di profil dinilai (alasan tepat, alasan lain, wajar)", "Bukti ditemukan, alasannya tepat (🙈 Menutupi jejak)" in h
    and "Kamu pilih 💸 Minta uang, yang tepat 🎭 Identitas meragukan" in h and "Bukti: 3 dari 14 ditemukan (2 alasannya tepat)" in h and "Betul, bagian ini wajar." in h)
# pemain kedua tertipu di kasus pertama (dipakai statistik stand)
k = app.test_client(); k.get("/")
with k.session_transaction() as s_: tk = s_["csrf"]
k.post("/game/mulai", data={"_t": tk, "level": "mudah"}); k.post("/game/jawab", data={"_t": tk, "keputusan": "aman", "tanda": ["merek:umpan"]})
h = k.get("/game/main").get_data(as_text=True)
cek("game keliru: simulasi akibat dengan saldo dan notifikasi, satu nyawa hilang", "Simulasi akibat" in h and 'data-saldo="1650000 151000"' in h
    and "Rp151.000" in h and h.count('<li style="--urut:') == 4 and "Belum tepat. Ini penipuan, bukan aman." in h and "baru-hilang" in h
    and "tidak ketemu. Letaknya di poin di halaman" in h)
k.post("/game/lanjut", data={"_t": tk}); k.post("/game/jawab", data={"_t": tk, "keputusan": "penipuan"})
h = k.get("/game/main").get_data(as_text=True)
cek("game salah jenis: tanpa simulasi akibat, penjelasan beda phishing dan penipuan", "Hampir! Ini phishing, bukan penipuan." in h
    and "Simulasi akibat" not in h and "setengah poin" in h and "baru-hilang" not in h)
with k.session_transaction() as s_:
    s_["game"] = {"v": 2, "level": "mudah", "urutan": ["toko-diskon"], "ke": 0, "fase": "hasil", "skor": 0, "nyawa": 3, "buka": [], "t0": 0,
                  "riwayat": [["toko-diskon", 1, 100, 0, 5, 1, 6, 0, 0]], "terakhir": {"id": "toko-diskon"}, "dikirim": False}
cek("game: permainan versi lama di session dibuang tanpa error", k.get("/game/main").status_code == 302 and k.get("/game").status_code == 200
    and k.get("/game/selesai").status_code == 302)
log_game = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log game: mulai, jawab, selesai, papan, penilaian tercatat", all(f"| {a} |" in log_game for a in ("game-mulai", "game-jawab", "game-selesai", "game-papan", "penilaian")))
cek("log game: alat, bukti, alasan, salah jenis, dan penilaian hanya angka",
    _re.search(r"\| game-jawab \| id=toko-diskon tepat=1 nyaris=0 poin=130 alat=1 bukti=2/6 alasan=1 salah=1 detik=\d+", log_game)
    and "tepat=0 nyaris=1" in log_game and "kejelasan=4 game=detektif" in log_game and log_game.count("kejelasan=") == 1
    and max(len(b.split(" | ")[3]) for b in log_game.splitlines() if "| game-jawab |" in b) < 100)
cek("log game: tanpa nama pemain dan tanpa isi tanda", "Rubah" not in log_game and "curang" not in log_game and "identitas" not in log_game)
for i in range(3):
    papan_skor.tambah(f"Pemain {i}", 100 * i, i, 7, "mudah")
atas = papan_skor.teratas(10)
cek("papan skor: urut dari skor tertinggi", [r_["skor"] for r_ in atas] == sorted([r_["skor"] for r_ in atas], reverse=True) and atas[0]["peringkat"] == 1)
_sk = _sp.run(["bash", SKRIP_ANALISIS, logger.LOG_FILE], capture_output=True, text=True).stdout
_st_g = statistik.ringkas(logger.baca_log())
cek("analisis-stand.sh: bagian game ikut dihitung, sama dengan statistik admin", "Permainan selesai        : 1" in _sk
    and "Kasus yang paling sering bikin tertipu:" in _sk and "toko-diskon" in _sk.split("bikin tertipu:")[1]
    and f"Rata-rata kejelasan      : {_st_g['rata_kejelasan']}" in _sk and f"({_st_g['persen_bukti']}%)" in _sk
    and f"({_st_g['persen_alasan']}%)" in _sk and f"Pengunjung (ID unik)     : {_st_g['pengunjung']}" in _sk)
# ===== Game Human Firewall Challenge =====
import random as _acak
from backend import firewall as fw
from ide.game.firewall import LEVEL as FW_LEVEL, TOKOH as FW_TOKOH
cek("firewall isi: 4 level, 4 tokoh, tiap tantangan 4 pilihan dan jawaban sah",
    len(FW_LEVEL) == 4 and len(FW_TOKOH) == 4 and FW_LEVEL[-1].get("bos")
    and all(len(t["pilihan"]) == 4 and 0 <= t["benar"] < 4 and t["sorotan"] and t["penjelasan"] for lv in FW_LEVEL for t in lv["tantangan"]))
cek("firewall isi: tiap tokoh unggul di level yang berbeda", sorted(t["unggul"] for t in FW_TOKOH.values()) == sorted(fw.URUTAN))
cek("firewall isi: tautan materi menunjuk sub-bab yang ada",
    all(0 <= s < len(next(b for b in ide.BAB if b["id"] == bab)["sub"]) for lv in FW_LEVEL for t in lv["tantangan"] for bab, s in t["materi"]))
cek("firewall isi: jawaban tepat tidak selalu di posisi yang sama", len({t["benar"] for lv in FW_LEVEL for t in lv["tantangan"]}) == 4)
cek("firewall: hanya level pertama terbuka di awal", fw.terbuka({}, "gerbang") and not fw.terbuka({}, "lapis") and not fw.terbuka({}, "bos"))
cek("firewall: level terkunci, level atau tokoh asing tidak bisa dimulai",
    fw.mulai("lapis", "kunci", {}) is None and fw.mulai("x", "kunci", {}) is None and fw.mulai("gerbang", "x", {}) is None)
cek("firewall timer: makin cepat makin besar bonusnya (maksimal +20%)", fw.hitung_poin(100, 30, 0) == (120, 20, False)
    and fw.hitung_poin(100, 30, 6) == (116, 16, False) and fw.hitung_poin(250, 40, 10) == (287, 37, False))
cek("firewall timer: kelonggaran 1 detik, setelah itu hanya 25% poin", fw.hitung_poin(100, 30, 31) == (100, 0, False)
    and fw.hitung_poin(100, 30, 32) == (25, 0, True) and fw.hitung_poin(250, 40, 99) == (62, 0, True))
cek("firewall timer: tiap level punya batas waktu, skor maksimal ikut bonus waktu",
    all(lv.get("waktu", 0) >= 20 for lv in FW_LEVEL) and fw.skor_maksimal("gerbang") == 120 * 3 + 150)
st = fw.mulai("gerbang", "kunci", {}, sekarang=1000)
cek("firewall timer: sisa waktu dihitung dari jam server", fw.sisa_waktu(st, 1010) == 20 and fw.sisa_waktu(st, 1100) == 0 and fw.detik_berjalan(st, 990) == 0)
cek("firewall: kemampuan 2 kali di level unggulan, 1 kali di level lain", st["sisa"] == 2 and fw.jatah_kemampuan("kunci", "lapis") == 1)
t0 = fw.tantangan_sekarang(st)
cek("firewall kunci: menyaring satu pilihan yang salah, sekali per tantangan",
    fw.pakai_kemampuan(st, _acak.Random(1)) == "saring" and st["hapus"] != t0["benar"] and fw.pakai_kemampuan(st) is None and st["sisa"] == 1)
cek("firewall: pilihan yang disaring atau di luar jangkauan ditolak",
    fw.jawab(st, st["hapus"]) is None and fw.jawab(st, 9) is None and fw.jawab(st, -1) is None and st["fase"] == "main")
h_ = fw.jawab(st, t0["benar"], sekarang=1006)
cek("firewall: jawaban tepat di detik ke-6 = 100 + bonus waktu 16, tidak bisa menjawab dua kali",
    h_["tepat"] and h_["poin"] == 116 and h_["bonus"] == 16 and h_["detik"] == 6 and st["skor"] == 116
    and fw.jawab(st, t0["benar"], sekarang=1007) is None and st["riwayat"] == [[0, 1, 6]])
fw.lanjut(st, sekarang=1020)
cek("firewall timer: tantangan berikutnya mulai dengan waktu penuh", st["t0"] == 1020 and fw.sisa_waktu(st, 1020) == 30)
salah = [i for i in range(4) if i != fw.tantangan_sekarang(st)["benar"]][0]
fw.jawab(st, salah, sekarang=1025)
cek("firewall: jawaban keliru mengurangi nyawa", st["nyawa"] == 2 and st["skor"] == 116)
fw.lanjut(st, sekarang=1030); h_ = fw.jawab(st, fw.tantangan_sekarang(st)["benar"], sekarang=1075)
cek("firewall timer: jawaban tepat setelah waktu habis tetap dihitung, tapi hanya 25 poin", h_["tepat"] and h_["telat"] and h_["poin"] == 25 and st["skor"] == 141)
fw.lanjut(st)
progres_ = {}
cek("firewall: lulus dengan nyawa tersisa walau ada yang keliru, bonus 50 per nyawa",
    st["fase"] == "selesai" and fw.lulus(st) and st["bonus"] == 100 and fw.skor_akhir(st) == 241 and fw.simpan_progres(progres_, st)
    and fw.terbuka(progres_, "lapis") and not fw.terbuka(progres_, "jejak"))
cek("firewall hasil: rekap mencatat waktu tiap tantangan", [b["detik"] for b in fw.rekap(st)["baris"]] == [6, 5, 45])
sp = fw.mulai("lapis", "perisai", progres_)
fw.jawab(sp, [i for i in range(4) if i != fw.tantangan_sekarang(sp)["benar"]][0])
cek("firewall perisai: jawaban keliru pertama ditahan, nyawa utuh", sp["terakhir"]["perisai"] and sp["nyawa"] == 3 and sp["sisa"] == 1)
cek("firewall perisai: tidak punya tombol kemampuan", not fw.bisa_pakai_kemampuan(sp) and fw.pakai_kemampuan(sp) is None)
se = fw.mulai("gerbang", "elang", {})
cek("firewall mata elang: menyorot tanda bahaya", fw.pakai_kemampuan(se) == "sorot" and se["sorot"] and fw.pakai_kemampuan(se) is None)
sl = fw.mulai("gerbang", "pelapor", {})
cek("firewall pelapor: melewati serangan dengan setengah poin", fw.pakai_kemampuan(sl) == "lapor" and sl["skor"] == 50 and sl["fase"] == "hasil" and sl["nyawa"] == 3)
sb = fw.mulai("bos", "kunci", {"gerbang": 1, "lapis": 1, "jejak": 1})
tb = fw.tantangan_sekarang(sb)
fw.jawab(sb, [i for i in range(4) if i != tb["benar"]][0])
cek("firewall bos: serangan yang lolos datang lagi di akhir", sb["urutan"] == [0, 1, 2, 3, 0] and sb["nyawa"] == 2)
for _ in range(4):
    fw.lanjut(sb); fw.jawab(sb, fw.tantangan_sekarang(sb)["benar"])
fw.lanjut(sb)
cek("firewall bos: kalah setelah semua topeng terbongkar", sb["fase"] == "selesai" and fw.lulus(sb) and len(sb["tumbang"]) == 4)
sh = fw.mulai("gerbang", "kunci", {})
for _ in range(3):
    fw.jawab(sh, [i for i in range(4) if i != fw.tantangan_sekarang(sh)["benar"]][0]); fw.lanjut(sh)
cek("firewall: nyawa habis berarti gagal, tanpa flag dan progres", sh["fase"] == "selesai" and not fw.lulus(sh) and sh["bonus"] == 0
    and fw.rekap(sh)["flag"] is None and not fw.simpan_progres({}, sh))

f = app.test_client(); f.get("/")
with f.session_transaction() as s_: tf = s_["csrf"]
h = f.get("/firewall").get_data(as_text=True)
cek("firewall halaman: gerbang berupa tautan biasa ke peta (tetap jalan tanpa JS)", 'data-gerbang' in h and 'href="/firewall/peta"' in h and "gerbang-daun kiri" in h)
h = f.get("/firewall/peta").get_data(as_text=True)
cek("firewall halaman: peta 4 simpul, hanya level pertama yang bisa diklik", h.count('class="simpul s') == 4 and h.count('href="/firewall/tokoh/') == 1
    and h.count('class="ruas"') == 3)
cek("firewall halaman: level terkunci diarahkan kembali ke peta", f.get("/firewall/tokoh/bos").headers.get("Location", "").endswith("/firewall/peta")
    and f.get("/firewall/tokoh/tidak-ada").status_code == 404)
h = f.get("/firewall/tokoh/gerbang").get_data(as_text=True)
cek("firewall halaman: pilih 4 tokoh, tokoh unggulan level ini terpilih", h.count('name="tokoh"') == 4 and 'value="kunci" required checked' in h)
cek("firewall: POST tanpa token ditolak", f.post("/firewall/mulai", data={"level": "gerbang", "tokoh": "kunci"}).status_code == 400
    and f.post("/firewall/jawab", data={"pilihan": "0"}).status_code == 400)
cek("firewall: memulai level terkunci lewat POST ditolak", f.post("/firewall/mulai", data={"_t": tf, "level": "bos", "tokoh": "kunci"}).headers["Location"].endswith("/firewall/peta"))
f.post("/firewall/mulai", data={"_t": tf, "level": "gerbang", "tokoh": "elang"})
h = f.get("/firewall/main").get_data(as_text=True)
t1 = FW_LEVEL[0]["tantangan"][0]
cek("firewall main: tantangan tampil, kunci jawaban dan sorotan belum terlihat", t1["judul"] in h and h.count('class="btn-pilihan') == 4 and "Tindakan tepat" not in h
    and t1["sorotan"][:40] not in h and t1["penjelasan"][:40] not in h)
with f.session_transaction() as s_: isi_fw = repr(s_.get("fwm"))
cek("firewall: session tidak berisi kunci jawaban atau flag", "YULAB{" not in isi_fw and "benar" not in isi_fw and t1["pilihan"][t1["benar"]] not in isi_fw)
cek("firewall main: timer 30 detik tampil, arena robot dan monster ada", 'data-timer' in h and 'data-waktu="30"' in h and 'class="robot' in h
    and 'class="musuh"' in h and 'data-bos3d' not in h and 'data-fw' in h)
cek("firewall main: fw.js dan tombol suara hanya dimuat di halaman game", "js/fw.js" in h and "data-suara" in h
    and "js/fw.js" not in f.get("/").get_data(as_text=True))
FW_JSON = {"X-Fw": "1"}
j_ = f.post("/firewall/kemampuan", data={"_t": tf}, headers=FW_JSON).get_json()
cek("firewall fetch: kemampuan dibalas JSON dengan efek dan potongan HTML", j_["ok"] and j_["efek"]["jenis"] == "sorot"
    and t1["sorotan"] in j_["isi"] and "data-timer" in j_["hud"])
cek("firewall main: Mata Elang menampilkan sorotan", t1["sorotan"] in f.get("/firewall/main").get_data(as_text=True))
j_ = f.post("/firewall/jawab", data={"_t": tf, "pilihan": "9"}, headers=FW_JSON).get_json()
cek("firewall fetch: jawaban tidak sah dibalas ok=false tanpa efek", j_["ok"] is False and j_["efek"] is None)
j_ = f.post("/firewall/jawab", data={"_t": tf, "pilihan": str(t1["benar"])}, headers=FW_JSON).get_json()
cek("firewall fetch: jawaban tepat dengan bonus waktu, kunci jawaban baru terlihat setelah menjawab",
    j_["ok"] and j_["efek"]["jenis"] == "jawab" and j_["efek"]["tepat"] and 100 < j_["efek"]["poin"] <= 120 and not j_["efek"]["telat"]
    and j_["efek"]["skor"] == j_["efek"]["poin"] and t1["penjelasan"][:40] in j_["isi"] and "timer selesai" in j_["hud"])
h = f.get("/firewall/main").get_data(as_text=True)
cek("firewall main: setelah menjawab ada penjelasan, tindakan tepat, dan tautan materi", t1["penjelasan"][:40] in h and "Tindakan tepat" in h and "/materi/firewall#sub2" in h)
j_ = f.post("/firewall/lanjut", data={"_t": tf}, headers=FW_JSON).get_json()
cek("firewall fetch: lanjut membawa tantangan berikutnya dengan timer baru", j_["ok"] and j_["efek"]["jenis"] == "lanjut"
    and FW_LEVEL[0]["tantangan"][1]["judul"][:30] in j_["isi"] and "data-timer" in j_["hud"] and 'data-sisa="30.0"' in j_["hud"])
with f.session_transaction() as s_:
    st_ = s_["fwm"]; st_["t0"] -= 90; s_["fwm"] = st_  # pura-pura pemain diam 90 detik
cek("firewall timer: waktu habis tampil di halaman", "Waktu habis, poin tinggal 25%" in f.get("/firewall/main").get_data(as_text=True))
j_ = f.post("/firewall/jawab", data={"_t": tf, "pilihan": str(fw.tantangan_sekarang(st_)["benar"])}, headers=FW_JSON).get_json()
cek("firewall timer: dicek di server, jawaban telat hanya 25 poin", j_["efek"]["telat"] and j_["efek"]["poin"] == 25 and "(telat)" in j_["hud"])
f.post("/firewall/lanjut", data={"_t": tf})
with f.session_transaction() as s_: st_ = s_["fwm"]
f.post("/firewall/jawab", data={"_t": tf, "pilihan": str(fw.tantangan_sekarang(st_)["benar"])})
j_ = f.post("/firewall/lanjut", data={"_t": tf}, headers=FW_JSON).get_json()
cek("firewall fetch: tantangan terakhir mengarahkan ke halaman hasil", j_["selesai"].endswith("/firewall/hasil") and j_["lulus"] is True)
r_ = f.post("/firewall/lanjut", data={"_t": tf})
h = f.get("/firewall/hasil").get_data(as_text=True)
cek("firewall hasil: level lulus, flag, dan level berikutnya terbuka", r_.headers["Location"].endswith("/firewall/hasil") and "Level lulus!" in h and "dtk" in h
    and FW_LEVEL[0]["flag"] in h and 'href="/firewall/tokoh/lapis"' in h)
h = f.get("/firewall/peta").get_data(as_text=True)
cek("firewall peta: level kedua terbuka dan ruas pertama menyala", 'class="ruas menyala"' in h and f.get("/firewall/tokoh/lapis").status_code == 200)
cek("firewall peta: bidak tokoh berjalan ke level baru sekali saja", 'data-baru="1"' in h and 'data-bidak' in h and "tk-elang" in h
    and 'data-baru' not in f.get("/firewall/peta").get_data(as_text=True))
with f.session_transaction() as s_: s_["fw"] = {"gerbang": 300, "lapis": 400, "jejak": 500}
f.post("/firewall/mulai", data={"_t": tf, "level": "bos", "tokoh": "pelapor"})
h = f.get("/firewall/main").get_data(as_text=True)
from backend.app import TIM as _TIM
cek("firewall bos: hologram 3D memakai foto anggota tim, bar topeng, timer 40 detik", "data-bos3d" in h and h.count('class="meridian"') == 8
    and h.count('class="paralel"') == 5 and "--foto: url('/static/img/tim/" + _TIM[0]["foto"] in h and 'class="musuh"' not in h
    and 'aria-label="Topeng bos tersisa 4 dari 4"' in h and "Deepfake YuLab" in h and 'data-waktu="40"' in h)
with f.session_transaction() as s_: st_ = s_["fwm"]
j_ = f.post("/firewall/jawab", data={"_t": tf, "pilihan": str(fw.tantangan_sekarang(st_)["benar"])}, headers=FW_JSON).get_json()
cek("firewall fetch bos: data wajah anggota tim ikut dikirim", j_["bos"]["foto"].endswith(_TIM[0]["foto"]) and j_["bos"]["nama"] == _TIM[0]["nama"])
for _ in range(4):
    with f.session_transaction() as s_: st_ = s_["fwm"]
    if st_["fase"] == "main":
        f.post("/firewall/jawab", data={"_t": tf, "pilihan": str(fw.tantangan_sekarang(st_)["benar"])})
    f.post("/firewall/lanjut", data={"_t": tf})
h = f.get("/firewall/hasil").get_data(as_text=True)
cek("firewall tamat: bos kalah, lencana Human Firewall dengan 4 flag", "Bos kalah!" in h and "Human Firewall</h2>" in h and h.count("<code>YULAB{") >= 5)
cek("firewall tamat: form papan skor tampil", 'action="/firewall/papan"' in h)
cek("kartu story Human Firewall: muncul setelah lulus, kartu.js dimuat", 'data-label="HUMAN FIREWALL CHALLENGE"' in h
    and 'data-judul="Human Firewall Sejati"' in h and "js/kartu.js" in h and "data-kartu-hasil hidden" in h)
cek("penilaian: form 1-5 juga ada di akhir Human Firewall", 'name="asal" value="firewall"' in h and h.count('name="kejelasan"') == 5)
f.post("/firewall/papan", data={"_t": tf, "nama": "Tim <Elang>"})
f.post("/firewall/papan", data={"_t": tf, "nama": "Kirim lagi"})
_fw_atas = papan_skor.teratas(5, "firewall")
cek("papan firewall: skor total masuk sekali, terpisah dari papan Detektif", papan_skor.jumlah("firewall") == 1
    and _fw_atas[0]["nama"] == "Tim Elang" and _fw_atas[0]["skor"] > 1200 and all(r["nama"] != "Tim Elang" for r in papan_skor.teratas(100)))
cek("papan firewall: file sendiri berizin 600", _stat.S_IMODE(os.stat(os.path.join(papan_skor.DATA_DIR, "papan-firewall.csv")).st_mode) == 0o600)
h = f.get("/firewall/papan-skor").get_data(as_text=True)
cek("papan firewall: halaman publik menampilkan skor dan tautan ke papan Detektif", "Tim Elang" in h and 'href="/game/papan-skor"' in h)
log_fw = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log firewall: mulai, kemampuan, jawab, selesai tercatat", all(f"| {a} |" in log_fw for a in ("fw-mulai", "fw-kemampuan", "fw-jawab", "fw-selesai")))
_sk = _sp.run(["bash", SKRIP_ANALISIS, logger.LOG_FILE], capture_output=True, text=True).stdout
cek("analisis-stand.sh: bagian Human Firewall ikut dihitung", "Bos deepfake dikalahkan  : 1" in _sk and "elang" in _sk)
f.post("/firewall/reset", data={"_t": tf})
cek("firewall reset: progres dihapus, kembali ke level pertama", 'href="/firewall/tokoh/' in f.get("/firewall/peta").get_data(as_text=True)
    and f.get("/firewall/tokoh/lapis").status_code == 302)
cek("firewall: menu Human Firewall aktif di halaman firewall, kartu di beranda dan halaman game",
    'href="/firewall" aria-current="page"' in f.get("/firewall").get_data(as_text=True) and 'href="/firewall"' in f.get("/").get_data(as_text=True)
    and 'href="/firewall"' in f.get("/game").get_data(as_text=True) and 'href="/firewall"' in f.get("/materi/firewall").get_data(as_text=True))

g.post("/mulai-ulang", data={"_t": tg})
cek("mulai ulang: permainan dihapus, papan skor tetap", g.get("/game/main").status_code == 302 and len(papan_skor.teratas(10)) == 4)

# log tidak berisi key
log = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log tidak memuat API key atau target", KEY_VT not in log and KEY_WHOIS not in log and "contoh.com" not in log)

# ===== Kartu story, penilaian, dan layar stand =====
k2 = app.test_client(); k2.get("/")
cek("halaman biasa tidak memuat efek.js, detektif.js, fw.js, atau kartu.js", all(f"js/{n}" not in k2.get(u).get_data(as_text=True)
    for n in ("efek.js", "detektif.js", "fw.js", "kartu.js") for u in ("/", "/game", "/materi/scam", "/tools")))
_r = k2.get("/static/img/qr-yulab.png")
cek("kartu story dan layar stand: file QR code tersedia", _r.status_code == 200 and _r.data[:4] == b"\x89PNG"); _r.close()
_kj = k2.get("/static/js/kartu.js").get_data(as_text=True)
cek("kartu.js: dipakai kedua game, nama di kartu tidak dikirim ke server", "data-nama-kartu" in _kj and "fetch(" not in _kj and "teksBagikan" in _kj)
_dj = k2.get("/static/js/detektif.js").get_data(as_text=True)
cek("detektif.js: memakai alat lewat fetch dengan header X-Game, tanda lewat select", '"X-Game": "1"' in _dj and "alatUrl" in _dj
    and "form-putusan" in _dj and ".pilih-tanda select" in _dj and "petunjukUrl" not in _dj)
h = k2.get("/stand").get_data(as_text=True)
_st = statistik.ringkas([b for b in logger.baca_log() if b.startswith(__import__("time").strftime("%Y-%m-%d"))])
cek("layar stand: 4 slide (QR, statistik hari ini, 2 papan skor), dimuat ulang otomatis", h.count("data-slide") == 4 and "qr-yulab.png" in h
    and 'http-equiv="refresh"' in h and "js/stand.js" in h and "Hari ini di stand YuLab" in h)
cek("layar stand: angka hari ini dan kasus yang paling sering bikin tertipu", f"<strong>{_st['pengunjung']}</strong><span>pengunjung</span>" in h
    and _st["kasus_keliru"] and "Kasus yang paling sering bikin tertipu hari ini: <strong>Toko HP super murah</strong>" in h)
cek("layar stand: papan skor tampil", "Papan skor Detektif Website" in h and "Papan skor Human Firewall" in h)
_contoh = ["2026-10-29 10:00:00 | a | game-jawab | id=toko-diskon tepat=0 nyaris=0 poin=0 alat=1 bukti=1/6 alasan=1 salah=0 detik=40",
           "2026-10-29 10:01:00 | a | game-jawab | id=kuota-gratis tepat=0 nyaris=1 poin=50 alat=0 bukti=3/5 alasan=2 salah=1 detik=40",
           "2026-10-29 10:02:00 | b | game-jawab | id=toko-diskon tepat=1 nyaris=0 poin=200 alat=1 bukti=6/6 alasan=5 salah=0 detik=40",
           "2026-10-29 10:03:00 | b | game-jawab | id=portal-resmi tepat=0 nyaris=0 poin=0 alat=1 bukti=0/0 alasan=0 salah=2 detik=40",
           "2026-10-29 10:04:00 | b | penilaian | kejelasan=5 game=firewall"]
_s = statistik.ringkas(_contoh)
cek("statistik: kasus keliru tanpa salah jenis, persen tepat, bukti, alasan, dan pemakaian alat",
    _s["kasus_keliru"] == [("toko-diskon", 1), ("portal-resmi", 1)] and _s["persen_tepat"] == 25 and _s["persen_bukti"] == 59
    and _s["persen_alasan"] == 80 and _s["persen_alat"] == 75 and _s["pengunjung"] == 2 and _s["rata_kejelasan"] == 5.0)
_f_contoh = os.path.join(tempfile.mkdtemp(), "contoh.log")
open(_f_contoh, "w", encoding="utf-8").write("\n".join(_contoh) + "\n")
_sk2 = _sp.run(["bash", SKRIP_ANALISIS, _f_contoh], capture_output=True, text=True).stdout
cek("analisis-stand.sh: angka sama dengan statistik admin untuk log contoh", "Bukti ditemukan          : 10 dari 17 (59%)" in _sk2
    and "Keputusan tepat          : 1" in _sk2 and "Salah jenis (nyaris)     : 1" in _sk2 and "Pengunjung (ID unik)     : 2" in _sk2
    and "Alasannya tepat          : 8 dari 10 (80%)" in _sk2 and "Kasus yang memakai alat  : 3" in _sk2
    and "kuota-gratis" not in _sk2.split("bikin tertipu:")[1].split("---")[0])

# ===== Admin: hak akses berbeda dengan pengunjung =====
import tarfile as _tar
from werkzeug.security import generate_password_hash
from backend import statistik
PASS_ADMIN = "uji-admin-stand-2026"
a = app.test_client(); a.get("/")
with a.session_transaction() as s_: ta = s_["csrf"]
cek("admin: pengunjung tidak melihat menu admin", "bilah-admin" not in a.get("/").get_data(as_text=True))
r_ = a.get("/admin")
cek("admin: dasbor tanpa login diarahkan ke halaman masuk", r_.status_code == 302 and r_.headers["Location"].endswith("/admin/masuk"))
cek("admin: aksi admin tanpa login ditolak (403), tanpa token ditolak (400)",
    a.post("/admin/papan/firewall/reset", data={"_t": ta, "yakin": "ya"}).status_code == 403
    and a.post("/admin/log/kosongkan", data={"_t": ta, "yakin": "ya"}).status_code == 403
    and a.post("/admin/papan/detektif/hapus", data={"_t": ta, "baris": "0", "nama": "x", "skor": "1"}).status_code == 403
    and a.get("/admin/log/unduh").status_code == 302 and a.post("/admin/papan/firewall/reset", data={"yakin": "ya"}).status_code == 400)
cek("admin: papan skor tetap utuh setelah percobaan tanpa login", papan_skor.jumlah("firewall") == 1 and papan_skor.jumlah("detektif") == 4)
r_ = a.post("/admin/masuk", data={"_t": ta, "password": PASS_ADMIN})
cek("admin: password belum diatur, tidak bisa masuk", r_.status_code == 200 and "belum diatur" in r_.get_data(as_text=True) and not admin.sudah_diatur())
with open(admin.FILE_ADMIN, "w", encoding="utf-8") as f_:
    f_.write("ADMIN_HASH=" + generate_password_hash(PASS_ADMIN, method="pbkdf2:sha256:600000") + "\n")
os.chmod(admin.FILE_ADMIN, 0o600)
cek("admin: file hanya berisi hash, bukan password", PASS_ADMIN not in open(admin.FILE_ADMIN).read() and admin.sudah_diatur())
r_ = a.post("/admin/masuk", data={"_t": ta, "password": "tebakan-salah"})
cek("admin: password salah ditolak (401)", r_.status_code == 401 and "Password salah" in r_.get_data(as_text=True) and a.get("/admin").status_code == 302)
r_ = a.post("/admin/masuk", data={"_t": ta, "password": PASS_ADMIN})
cek("admin: password benar masuk ke dasbor", r_.status_code == 302 and r_.headers["Location"].endswith("/admin"))
with a.session_transaction() as s_: ta2 = s_["csrf"]
cek("admin: token CSRF diganti setelah login", ta2 != ta and a.post("/admin/papan/firewall/reset", data={"_t": ta, "yakin": "ya"}).status_code == 400)
ta = ta2
r_ = a.get("/admin"); h = r_.get_data(as_text=True)
_hp = a.get("/admin/papan").get_data(as_text=True); _r_log = a.get("/admin/log"); _hl = _r_log.get_data(as_text=True)
cek("admin: menu terpisah Statistik, Papan skor, Log, Masukan; tidak disimpan cache", r_.status_code == 200 and "Statistik stand" in h
    and 'class="admin-menu"' in h and all(x in h for x in ['href="/admin/papan"', 'href="/admin/log"', 'href="/admin/masukan"', 'href="/stand"'])
    and 'id="papan-detektif"' in _hp and 'id="papan-firewall"' in _hp and "Tim Elang" in _hp and "SHA-256" in _hl
    and all("no-store" in a.get(u).headers.get("Cache-Control", "") for u in ("/admin", "/admin/papan", "/admin/log", "/admin/masukan")))
cek("admin: tata letak sendiri tanpa menu pengunjung (game, karakter, suara, animasi pembuka)",
    all('id="nav-menu"' not in x and 'id="avatar-btn"' not in x and "layar-pembuka" not in x and "Human Firewall</a>" not in x
        and 'aria-current="page"' in x for x in (h, _hp, _hl)) and 'id="nav-menu"' not in a.get("/admin/masuk", follow_redirects=True).get_data(as_text=True))
cek("admin log: tabel aktivitas terbaru di atas, bisa disaring", "tabel-log" in _hl and _hl.index("admin-masuk") < _hl.index("fw-mulai")
    and "fw-mulai" not in a.get("/admin/log?cari=admin").get_data(as_text=True) and "admin-masuk" in a.get("/admin/log?cari=admin").get_data(as_text=True))
st_admin = statistik.ringkas(logger.baca_log())
cek("admin statistik: angka Human Firewall dihitung dari log", st_admin["fw_bos"] == 1 and st_admin["fw_mulai"] == 2 and st_admin["fw_lulus"] == 2
    and dict(st_admin["fw_tokoh"]).get("elang", 0) >= 1 and f'<span class="angka">{st_admin["fw_bos"]}</span><span>kali bos deepfake' in h)
cek("admin statistik: sama dengan analisis-stand.sh", f'Bos deepfake dikalahkan  : {st_admin["fw_bos"]}' in _sp.run(["bash", SKRIP_ANALISIS, logger.LOG_FILE], capture_output=True, text=True).stdout)
cek("admin: bilah mode admin tampil di halaman lain", "bilah-admin" in a.get("/").get_data(as_text=True))
_detektif = papan_skor.teratas(100)
_target = _detektif[-1]
a.post("/admin/papan/detektif/hapus", data={"_t": ta, "baris": str(_target["baris"]), "nama": "nama lain", "skor": str(_target["skor"])})
cek("admin hapus skor: data yang tidak cocok tidak menghapus apa-apa", papan_skor.jumlah("detektif") == 4)
a.post("/admin/papan/detektif/hapus", data={"_t": ta, "baris": str(_target["baris"]), "nama": _target["nama"], "skor": str(_target["skor"])})
cek("admin hapus skor: satu baris yang dipilih terhapus", papan_skor.jumlah("detektif") == 3
    and all((r["nama"], r["skor"]) != (_target["nama"], _target["skor"]) for r in papan_skor.teratas(100)))
a.post("/admin/papan/firewall/reset", data={"_t": ta})
cek("admin reset papan: tanpa centang konfirmasi tidak terjadi apa-apa", papan_skor.jumlah("firewall") == 1)
r_ = a.post("/admin/papan/firewall/reset", data={"_t": ta, "yakin": "ya"})
_folder_cad = os.path.join(papan_skor.DATA_DIR, "cadangan")
_cad = sorted(x for x in os.listdir(_folder_cad) if x.endswith(".tar.gz")) if os.path.isdir(_folder_cad) else []
cek("admin reset papan: papan Human Firewall kosong, papan Detektif tidak ikut", papan_skor.jumlah("firewall") == 0 and papan_skor.jumlah("detektif") == 3
    and r_.headers["Location"].endswith("/admin/papan#papan-firewall"))
cek("admin reset papan: isi lama dicadangkan (tar.gz + sha256, izin 600)", len(_cad) == 1
    and _stat.S_IMODE(os.stat(os.path.join(_folder_cad, _cad[0])).st_mode) == 0o600
    and os.path.exists(os.path.join(_folder_cad, _cad[0] + ".sha256"))
    and "Tim Elang" in _tar.open(os.path.join(_folder_cad, _cad[0])).extractfile("papan-firewall.csv").read().decode())
cek("admin reset papan: jenis papan asing ditolak", a.post("/admin/papan/rahasia/reset", data={"_t": ta, "yakin": "ya"}).status_code == 404)
r_ = a.get("/admin/log/unduh")
cek("admin log: diunduh sebagai lampiran", r_.status_code == 200 and "attachment" in r_.headers.get("Content-Disposition", "") and "| fw-mulai |" in r_.get_data(as_text=True))
r_.close()
_baris_sebelum = len(logger.baca_log())
a.post("/admin/log/kosongkan", data={"_t": ta, "yakin": "ya"})
_folder_arsip = os.path.join(logger.LOG_DIR, "arsip")
_arsip = os.listdir(_folder_arsip) if os.path.isdir(_folder_arsip) else []
cek("admin log: dikosongkan, isi lama diarsipkan berizin 600", len(logger.baca_log()) == 1 and "admin-kosongkan-log" in logger.baca_log()[0]
    and len(_arsip) == 1 and _stat.S_IMODE(os.stat(os.path.join(_folder_arsip, _arsip[0])).st_mode) == 0o600
    and len(open(os.path.join(_folder_arsip, _arsip[0]), encoding="utf-8").read().splitlines()) >= _baris_sebelum)
cek("admin log: password tidak pernah tercatat", PASS_ADMIN not in open(os.path.join(_folder_arsip, _arsip[0]), encoding="utf-8").read()
    and "tebakan-salah" not in open(os.path.join(_folder_arsip, _arsip[0]), encoding="utf-8").read())
os.chmod(admin.FILE_ADMIN, 0o644)
cek("admin: peringatan kalau izin file password terlalu longgar", "chmod 600 config/admin.env" in a.get("/admin").get_data(as_text=True))
os.chmod(admin.FILE_ADMIN, 0o600)
with a.session_transaction() as s_: s_["admin"] = 1  # pura-pura sudah 30 menit tidak aktif
cek("admin: sesi kedaluwarsa harus login lagi", a.get("/admin").status_code == 302)
a.post("/admin/masuk", data={"_t": ta, "password": PASS_ADMIN})
with a.session_transaction() as s_: ta = s_["csrf"]
a.post("/admin/keluar", data={"_t": ta})
cek("admin: setelah keluar kembali jadi pengunjung biasa", a.get("/admin").status_code == 302 and "bilah-admin" not in a.get("/").get_data(as_text=True))
b = app.test_client(); b.get("/")
with b.session_transaction() as s_: tb_ = s_["csrf"]
kode_ = [b.post("/admin/masuk", data={"_t": tb_, "password": f"salah-{i}"}).status_code for i in range(5)]
r_ = b.post("/admin/masuk", data={"_t": tb_, "password": PASS_ADMIN})
cek("admin: 5 kali salah, login dikunci sementara walau password benar (429)", kode_ == [401] * 5 and r_.status_code == 429 and b.get("/admin").status_code == 302)
cek("admin: kunci login hilang setelah 15 menit", admin.terkunci("127.0.0.1") > 0 and admin.terkunci("127.0.0.1", sekarang=__import__("time").time() + 16 * 60) == 0)
admin.reset()

# Masukan pengunjung: rating, bagian, saran (hanya admin yang membaca saran)
m1 = app.test_client(); m1.get("/")
with m1.session_transaction() as s_: tm1 = s_["csrf"]
_hm = m1.get("/masukan").get_data(as_text=True)
cek("masukan: menu Masukan ada di navigasi, form bintang 1-5 dan 6 bagian", 'href="/masukan"' in m1.get("/").get_data(as_text=True)
    and _hm.count('name="bintang"') == 5 and _hm.count('name="bagian"') == 6 and "Belum ada masukan" in _hm)
cek("masukan: tanpa token ditolak, isian tidak sah ditolak (400)", m1.post("/masukan", data={"bintang": "5", "bagian": "detektif"}).status_code == 400
    and m1.post("/masukan", data={"_t": tm1, "bintang": "6", "bagian": "detektif"}).status_code == 400
    and m1.post("/masukan", data={"_t": tm1, "bintang": "4", "bagian": "rahasia"}).status_code == 400 and masukan.ringkasan()["jumlah"] == 0)
m1.post("/masukan", data={"_t": tm1, "bintang": "5", "bagian": "detektif", "situs": "http://spam.example"})
cek("masukan: kolom jebakan bot terisi, masukan diabaikan", masukan.ringkasan()["jumlah"] == 0)
_saran = "=HYPERLINK(1) Seru! Hubungi aku di budi.santoso@contoh.id atau 0812-3456-7890, lihat www.contoh.com/x"
r_ = m1.post("/masukan", data={"_t": tm1, "bintang": "5", "bagian": "detektif", "saran": _saran})
_isi = open(masukan.FILE, encoding="utf-8").read()
cek("masukan: tersimpan, email/nomor/tautan disamarkan, aman dari rumus spreadsheet", r_.status_code == 302 and masukan.ringkasan()["jumlah"] == 1
    and "budi.santoso" not in _isi and "3456" not in _isi and "contoh.com" not in _isi and "[email disamarkan]" in _isi
    and "'=HYPERLINK" in _isi and _stat.S_IMODE(os.stat(masukan.FILE).st_mode) == 0o600)
cek("masukan: sekali per kunjungan (409)", m1.post("/masukan", data={"_t": tm1, "bintang": "1", "bagian": "materi"}).status_code == 409
    and masukan.ringkasan()["jumlah"] == 1)
_lg_m = [b for b in logger.baca_log() if "| masukan |" in b]
cek("masukan: log hanya mencatat bintang dan bagian, bukan isi saran", len(_lg_m) == 1 and _lg_m[0].endswith("bintang=5 bagian=detektif")
    and "Seru" not in open(logger.LOG_FILE, encoding="utf-8").read())
m2 = app.test_client(); m2.get("/")
with m2.session_transaction() as s_: tm2 = s_["csrf"]
m2.post("/masukan", data={"_t": tm2, "bintang": "2", "bagian": "materi", "saran": "Materinya terlalu panjang " + "x" * 900})
_hm = m1.get("/masukan").get_data(as_text=True)
cek("masukan publik: rata-rata dan jumlah tampil, isi saran tidak", "3,5" in _hm and "dari 2 masukan" in _hm and "Seru" not in _hm
    and "terlalu panjang" not in _hm and "sudah kami terima" in _hm)
cek("masukan: saran dipotong 500 karakter", all(len(m["saran"]) <= 500 for m in masukan.semua()))
_st_m = statistik.ringkas(logger.baca_log())
cek("masukan: statistik dan analisis-stand.sh menghitung jumlah dan rata-rata", _st_m["masukan"] == 2 and _st_m["rata_masukan"] == 3.5
    and "Rata-rata bintang        : 3.5" in _sp.run(["bash", SKRIP_ANALISIS, logger.LOG_FILE], capture_output=True, text=True).stdout)
_lama = app_modul.BATAS_MASUKAN_IP
app_modul.BATAS_MASUKAN_IP = (2, 600)
m3 = app.test_client(); m3.get("/")
with m3.session_transaction() as s_: tm3 = s_["csrf"]
cek("masukan: dibatasi per alamat IP (429)", m3.post("/masukan", data={"_t": tm3, "bintang": "3", "bagian": "tools"}).status_code == 429
    and masukan.ringkasan()["jumlah"] == 2)
app_modul.BATAS_MASUKAN_IP = _lama
app_modul._masukan_ip.clear()
cek("masukan: tanpa login admin, halaman dan aksi admin ditolak", m1.get("/admin/masukan").status_code == 302 and m1.get("/admin/masukan/unduh").status_code == 302
    and m1.post("/admin/masukan/hapus", data={"_t": tm1, "baris": "0", "tanggal": "x"}).status_code == 403)
am = app.test_client(); am.get("/")
with am.session_transaction() as s_: tam = s_["csrf"]
am.post("/admin/masuk", data={"_t": tam, "password": PASS_ADMIN})
a2 = am
_ham = a2.get("/admin/masukan").get_data(as_text=True)
cek("admin masukan: isi saran terbaca admin, bisa disaring", "Seru!" in _ham and "terlalu panjang" in _ham
    and "Seru!" not in a2.get("/admin/masukan?bagian=materi").get_data(as_text=True))
r_ = a2.get("/admin/masukan/unduh")
cek("admin masukan: unduh CSV", r_.status_code == 200 and "attachment" in r_.headers.get("Content-Disposition", "") and "tanggal,bintang,bagian,saran" in r_.get_data(as_text=True))
r_.close()
with a2.session_transaction() as s_: ta2 = s_["csrf"]
_m = [m for m in masukan.semua() if m["bagian"] == "materi"][0]
a2.post("/admin/masukan/hapus", data={"_t": ta2, "baris": str(_m["baris"]), "tanggal": "salah"})
_n1 = masukan.ringkasan()["jumlah"]
a2.post("/admin/masukan/hapus", data={"_t": ta2, "baris": str(_m["baris"]), "tanggal": _m["tanggal"]})
cek("admin masukan: hapus satu masukan (data harus cocok)", _n1 == 2 and masukan.ringkasan()["jumlah"] == 1 and masukan.semua()[0]["bagian"] == "detektif")
admin.reset()

# Terminal mini: pengunjung hanya melihat log miliknya sendiri, admin melihat semua
from linux import terminal as _term
def _cli(klien, perintah):
    with klien.session_transaction() as s_: t_ = s_["csrf"]
    return klien.post("/cli/run", json={"perintah": perintah}, headers={"X-CSRF-Token": t_}).get_json()["output"]
v1 = app.test_client(); v1.get("/"); v2 = app.test_client(); v2.get("/")
_cli(v1, "cek-url http://bit.ly/hadiah"); _cli(v2, "cek-teks menang hadiah")
with v1.session_transaction() as s_: pid1 = s_["pid"]
with v2.session_transaction() as s_: pid2 = s_["pid"]
_o1 = _cli(v1, "log 20")
cek("cli log: pengunjung melihat aktivitasnya sendiri saja", f"| {pid1} | cek-url" in _o1 and pid2 not in _o1
    and all(f"| {pid1} |" in x for x in _o1.splitlines()[1:]))
cek("cli cari: tidak bisa mencari aktivitas pengunjung lain", pid1 not in _cli(v2, "cari cek-url") and pid2 not in _cli(v1, f"cari {pid2}"))
cek("cli log: baris admin-gagal (juga milik sendiri) tidak pernah tampil ke pengunjung",
    "admin-gagal" in open(logger.LOG_FILE, encoding="utf-8").read() and "admin" not in _cli(b, "log 20").split("\n", 1)[1]
    and "tidak ada yang cocok" in _cli(b, "cari admin-gagal"))
a2 = app.test_client(); a2.get("/")
with a2.session_transaction() as s_: ta2 = s_["csrf"]
a2.post("/admin/masuk", data={"_t": ta2, "password": PASS_ADMIN})
_oa = _cli(a2, "log 20")
cek("cli log: admin yang login melihat semua aktivitas", "mode admin" in _oa and pid1 in _oa and pid2 in _oa and "admin-gagal" in _cli(a2, "cari admin-gagal"))
cek("cli: fungsi penyaring log", _term.boleh_dilihat("w | user-1 | cek-url | x", "user-1", False)
    and not _term.boleh_dilihat("w | user-1 | admin-masuk | ", "user-1", False) and not _term.boleh_dilihat("rusak", "user-1", False)
    and _term.boleh_dilihat("w | user-2 | admin-masuk | ", "user-1", True))
admin.reset()
os.unlink(tmp.name)
print("\nSEMUA TES LULUS" if not gagal else f"\n{len(gagal)} TES GAGAL: {gagal}")
sys.exit(1 if gagal else 0)
