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
from linux import logger, papan_skor
from backend import admin, game, konfigurasi, pembatas, tools_api
from backend.app import app
from backend import statistik

KEY_VT, KEY_WHOIS = "a" * 64, "at_" + "b" * 30
tmp = tempfile.NamedTemporaryFile("w", suffix=".env", delete=False)
tmp.write(f"VT_API_KEY={KEY_VT}\nWHOIS_API_KEY={KEY_WHOIS}\n"); tmp.close()
konfigurasi.FILE_KEY = tmp.name
_data_tes = tempfile.mkdtemp()
papan_skor.DATA_DIR = _data_tes
papan_skor.FILE = os.path.join(_data_tes, "papan-skor.csv")
papan_skor.FILE_KUNCI = os.path.join(_data_tes, "papan-skor.lock")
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
cek("bab = 7 dan tiap bab 10 soal", len(ide.BAB) == 7 and all(len(b["kuis"]) == 10 for b in ide.BAB))
cek("anggota tim = 4", ambil("/tim")[1].count('class="kartu diam"') == 4)
cek("menu Tools ada, CLI Tool tidak", ">Tools</a>" in ambil("/")[1] and "CLI Tool</a>" not in ambil("/")[1])

# logo Jalur YL dan favicon
_b = ambil("/")[1]
cek("logo: SVG Jalur YL di menu dan footer, logo lama tidak dipakai", _b.count('class="logo-yulab"') == 2 and "yulab.png" not in _b and 'aria-label="YuLab"' in _b)
cek("logo: halaman Tim memuat logo besar", ambil("/tim")[1].count('class="logo-yulab"') == 3)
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
cek("pwa: pintasan aplikasi menunjuk halaman yang ada", len(_m["shortcuts"]) == 3 and all(c.get(s["url"]).status_code == 200 for s in _m["shortcuts"]))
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

# kuis dan tombol
for i, b in enumerate(ide.BAB):
    benar = {f"q{k}": s["benar"] for k, s in enumerate(b["kuis"])}
    h = c.post(f"/kuis/{b['id']}", data={**benar, "_t": tok}).get_data(as_text=True)
    cek(f"kuis {b['id']}: tombol Ulangi Soal, Selesai, lanjut", "Ulangi Soal" in h and "Selesai</a>" in h and ("Materi Selanjutnya" in h or "Ikut Kuis Awal" in h))
salah = {f"q{k}": (s["benar"] + 1) % 4 for k, s in enumerate(ide.BAB[0]["kuis"])}
cek("skor rendah: saran mengulang", "disarankan" in c.post("/kuis/dasar", data={**salah, "_t": tok}).get_data(as_text=True))

# ===== Alur baru: kuis awal (diagnostik), hasil, materi personal, kuis ulang =====
import re, subprocess
from backend import diagnostik
from linux import logger as _lg

cek("kuis awal: 21 soal, 3 per bab", len(ide.DIAGNOSTIK) == 21 and all(sum(1 for q in ide.DIAGNOSTIK if q["bab"] == b["id"]) == 3 for b in ide.BAB))
cek("kuis awal: tiap soal punya materi yang valid", all(
    0 <= q["ke"][1] < len(next(b for b in ide.BAB if b["id"] == q["ke"][0])["sub"]) and q["kesalahan"] for q in ide.DIAGNOSTIK))
cek("status: batas 50 dan 70", [diagnostik.status(x) for x in (0, 49, 50, 69, 70, 100)] == ["lemah", "lemah", "sedang", "sedang", "cukup", "cukup"])

c2 = app.test_client()
c2.get("/")
with c2.session_transaction() as s2: t2 = s2["csrf"]
cek("hasil sebelum kuis awal diarahkan ke kuis awal", c2.get("/hasil").status_code == 302 and "/kuis-awal" in c2.get("/hasil").headers["Location"])
cek("alamat lama /kuis-akhir diarahkan", c2.get("/kuis-akhir").status_code == 302)
h = c2.get("/").get_data(as_text=True)
cek("menu: Kuis Awal ada, Kuis Akhir dan terkunci tidak ada", ">Kuis Awal<" in h and "Kuis Akhir" not in h and "terkunci" not in h and "Hasilku" not in h)
cek("kuis awal: POST tanpa token ditolak", c2.post("/kuis-awal", data={}).status_code == 400)

def jawab(salah_per_bab=None, kosong=()):
    """Bangun jawaban kuis awal. salah_per_bab: {bab: jumlah soal yang dibuat salah}."""
    f, sisa = {}, dict(salah_per_bab or {})
    for i, q in enumerate(ide.DIAGNOSTIK):
        if i in kosong:
            continue
        if sisa.get(q["bab"], 0) > 0:
            sisa[q["bab"]] -= 1
            f[f"q{i}"] = str((q["benar"] + 1) % len(q["opsi"]))
        else:
            f[f"q{i}"] = str(q["benar"])
    return f

# semua benar
r = c2.post("/kuis-awal", data={**jawab(), "_t": t2, "panggilan": "Rubah"})
h = c2.get("/hasil").get_data(as_text=True)
cek("semua benar: skor 100, Human Firewall Sejati, tanpa letak kesalahan", r.status_code == 302 and "Human Firewall Sejati" in h and 'class="salah-item"' not in h and "Semua bab sudah cukup" in h)
cek("nama panggilan tampil di hasil", "untuk Rubah" in h and ">Hasilku<" in c2.get("/").get_data(as_text=True))

# campuran: imp 3 salah (0%), qr 2 salah (33%), dasar 1 salah (67%), sisanya benar
r = c2.post("/kuis-awal", data={**jawab({"imp": 3, "qr": 2, "dasar": 1}), "_t": t2, "panggilan": "<b>Si</b> Rubah; DROP"})
h = c2.get("/hasil").get_data(as_text=True)
urut = re.findall(r"Prioritas (\d): ([^<]+?) <", h)
cek("jalur belajar urut dari skor terendah", [(n, t.replace("&amp;", "&").split()[0]) for n, t in urut] == [("1", "Misinformation"), ("2", "QR"), ("3", "Dasar")])
cek("status per bab: 2 lemah, 1 sedang, 4 cukup", h.count("s-lemah\">Lemah") >= 2 and h.count("s-sedang\">Sedang") >= 1 and h.count("s-cukup\">Cukup") >= 4)
cek("letak kesalahan: 6 soal salah, tiap soal ada tautan materi", h.count('class="salah-item"') == 6 and len(re.findall(r'href="/materi/\w+#sub\d">Baca:', h)) == 6)
cek("nama panggilan disaring (tanda < > ; dibuang)", "<b>" not in h and "bSib Rubah DROP" in h and ";" not in re.findall(r"untuk ([^<]+)<", h)[0])
cek("bab cukup tidak diprioritaskan tapi tetap bisa dibuka", "Sudah cukup sejak awal" in h and "/materi/scam" in h)
m = c2.get("/materi/imp").get_data(as_text=True)
cek("materi: banner prioritas dan sub-bab Disarankan", "Prioritas 1 untukmu" in m and "Disarankan untukmu" in m)
cek("materi bab cukup: tanpa tanda Disarankan", "Disarankan untukmu" not in c2.get("/materi/scam").get_data(as_text=True) and "sudah cukup kuat" in c2.get("/materi/scam").get_data(as_text=True))
cek("materi tetap terbuka bebas (tidak ada kunci)", all(c2.get(f"/materi/{b['id']}").status_code == 200 for b in ide.BAB))

# soal tidak dijawab dihitung salah
c3 = app.test_client(); c3.get("/")
with c3.session_transaction() as s3: t3 = s3["csrf"]
c3.post("/kuis-awal", data={**jawab(kosong={0, 1}), "_t": t3})
h3 = c3.get("/hasil").get_data(as_text=True)
cek("soal kosong dihitung salah dan ditandai tidak dijawab", "tidak dijawab" in h3 and h3.count('class="salah-item"') == 2)
with c3.session_transaction() as s3: dalam = len(app.session_interface.get_signing_serializer(app).dumps(dict(s3)))
cek("data session kecil (di bawah 3 KB)", dalam < 3000)

# kuis ulang: banding skor awal dan sekarang, lanjut ke prioritas berikutnya
def ulang(bab_id, benar=True):
    b = next(x for x in ide.BAB if x["id"] == bab_id)
    f = {f"q{k}": str(q["benar"] if benar else (q["benar"] + 1) % len(q["opsi"])) for k, q in enumerate(b["kuis"])}
    return c2.post(f"/kuis/{bab_id}", data={**f, "_t": t2}).get_data(as_text=True)
h = ulang("imp")
cek("kuis ulang: bandingkan skor awal 0% dengan sekarang 100%", "0%" in h and "100%" in h and "naik 100 poin" in h)
cek("kuis ulang: lanjut ke prioritas berikutnya (QR)", "Materi Selanjutnya: QR Code Safety Advisor" in h and "Ulangi Soal" in h and "Selesai</a>" in h)
h = c2.get("/hasil").get_data(as_text=True)
cek("hasil: perkembangan tercatat, belum semua tuntas", "Perkembanganmu" in h and "Semua bab yang tadinya lemah" not in h and "Sudah tuntas setelah belajar" in h)
cek("hasil: tombol Mulai ulang memutar ulang animasi pembuka untuk pengunjung berikutnya", "data-pembuka-ulang" in h)
h = ulang("qr", benar=False)
cek("kuis ulang salah semua: tetap di jalur, ada saran ulang", "turun" in h or "sama" in h or "naik" not in h)
cek("bab belum 70% muncul lagi sebagai belum tuntas", "belum mencapai 70%" in c2.get("/hasil").get_data(as_text=True))
ulang("qr"); h = ulang("dasar")
cek("kuis ulang terakhir: tombol Lihat Perkembanganku", "Lihat Perkembanganku" in h)
h = c2.get("/hasil").get_data(as_text=True)
cek("semua bab lemah sudah 70%: ringkasan peningkatan", "Semua bab yang tadinya lemah sudah mencapai 70%" in h and "Rata-rata skormu naik" in h)

# penilaian kejelasan
cek("penilaian tanpa token ditolak", c2.post("/nilai", data={"kejelasan": "5"}).status_code == 400)
c2.post("/nilai", data={"_t": t2, "kejelasan": "9"})
cek("penilaian tidak valid diabaikan", "Kirim penilaian" in c2.get("/hasil").get_data(as_text=True))
c2.post("/nilai", data={"_t": t2, "kejelasan": "4"}); c2.post("/nilai", data={"_t": t2, "kejelasan": "1"})
cek("penilaian valid dicatat sekali", "penilaianmu sudah tercatat" in c2.get("/hasil").get_data(as_text=True))

# log anonim dan skrip analisis
log = open(_lg.LOG_FILE, encoding="utf-8").read()
cek("log: kuis-awal dengan skor, bab lemah, dan durasi", re.search(r"\| kuis-awal \| skor=\d+ lemah=\S+ sedang=\S+ durasi=\d+s", log) is not None)
cek("log: kuis ulang mencatat awal dan selisih", "| kuis-bab | bab=imp skor=100 awal=0 selisih=100" in log)
cek("log: penilaian hanya angka, tanpa nama panggilan", "kejelasan=4" in log and log.count("kejelasan=") == 1 and "Rubah" not in log and "DROP" not in log)
ringkas = subprocess.run(["bash", SKRIP_ANALISIS, _lg.LOG_FILE], capture_output=True, text=True).stdout
cek("skrip analisis-stand.sh berjalan dan menghitung", "Kuis awal selesai        : 3" in ringkas and "Rata-rata kejelasan      : 4.0" in ringkas and "imp" in ringkas)

# mulai ulang untuk pengunjung berikutnya (stand)
png = b"\x89PNG\r\n\x1a\n" + b"0" * 40
import io
c2.post("/karakter", data={"_t": t2, "pilihan": "upload", "foto": (io.BytesIO(png), "a.png")}, content_type="multipart/form-data")
with c2.session_transaction() as s2: nama_foto = s2["karakter"]["nilai"]
cek("mulai ulang tanpa token ditolak", c2.post("/mulai-ulang", data={}).status_code == 400)
c2.post("/mulai-ulang", data={"_t": t2})
cek("mulai ulang: sesi bersih, hasil hilang, foto dihapus", c2.get("/hasil").status_code == 302 and "Hasilku" not in c2.get("/").get_data(as_text=True)
    and not os.path.exists(os.path.join(app.static_folder, "uploads", nama_foto)))
cek("log mencatat mulai-ulang", "| mulai-ulang |" in open(_lg.LOG_FILE, encoding="utf-8").read())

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
cek("css: aturan simpul peta Human Firewall tidak bocor ke jalur belajar beranda",
    not __import__("re").search(r"(^|\n)\s*\.simpul(?![\w-])", _css) and ".peta-simpul .simpul {" in _css)
cek("beranda: jalur belajar, langkah pertama aktif sebelum kuis", "jalur-langkah" in h and h.count('class="simpul"') == 4 and '<li class="sekarang">' in h and 'class="selesai"' not in h)
cek("JavaScript dan CSS terpasang", t.get("/static/js/yulab.js").status_code == 200 and b"aturKuis" in t.get("/static/js/yulab.js").data
    and 'js/yulab.js' in h and t.get("/static/css/style.css").status_code == 200)
cek("tombol tema memakai ikon SVG, bukan emoji", 'id="tema"' in h and "ikon-matahari" in h)
cek("pembuka: satu layar animasi logo, tersembunyi tanpa JS dan tidak dibaca pembaca layar",
    h.count('class="layar-pembuka"') == 1 and '<div class="layar-pembuka" aria-hidden="true" hidden>' in h and h.count('pathLength="1"') == 6)
cek("pembuka: sekali per sesi dan menghormati kurangi gerak", 'sessionStorage.getItem("pembuka")' in h and "prefers-reduced-motion: reduce" in h)
cek("pembuka: bisa dilewati dan dibuang dari halaman", b"aturPembuka" in t.get("/static/js/yulab.js").data and b"pembuka-lewat" in t.get("/static/css/style.css").data)
cek("pembuka: ada juga di halaman lain", 'class="layar-pembuka"' in t.get("/kuis-awal").get_data(as_text=True))
hk = t.get("/kuis/qr").get_data(as_text=True)
cek("kuis: progres jawaban dan form siap diperiksa JS (required tetap ada)", "data-kuis" in hk and "kuis-progres" in hk and len(_r2.findall(r'type="radio"[^>]*\brequired', hk)) == 40)
bab_qr = next(b for b in ide.BAB if b["id"] == "qr")
hk = t.post("/kuis/qr", data={**{f"q{k}": (q["benar"] + 1) % 4 for k, q in enumerate(bab_qr["kuis"])}, "_t": tt}).get_data(as_text=True)
cek("kuis selesai: tanpa progres, ada filter jawaban salah", "data-kuis" not in hk and "kuis-progres" not in hk and "data-saring" in hk)
hm = t.get("/materi/qr").get_data(as_text=True)
cek("materi: daftar isi samping, versi HP, dan progres baca", 'class="samping"' in hm and "toc-hp" in hm and "progres-baca" in hm and hm.count('href="#sub') >= 8)
t.post("/kuis-awal", data={**{f"q{k}": (q["benar"] + 1) % len(q["opsi"]) for k, q in enumerate(ide.DIAGNOSTIK)}, "_t": tt})
hh = t.get("/hasil").get_data(as_text=True)
cek("hasil: cincin skor, akordeon pertama terbuka, tombol buka semua, skala 1-5", 'class="cincin"' in hh and '<details class="salah-item" open>' in hh
    and "data-akordeon" in hh and hh.count('name="kejelasan"') == 5)
h = t.get("/").get_data(as_text=True)
cek("beranda setelah kuis awal dan satu kuis bab: tiga langkah selesai, kuis ulang aktif", h.count('<li class="selesai">') == 3 and '<li class="sekarang">' in h)
t2 = app.test_client(); t2.get("/")
with t2.session_transaction() as s_: tt2 = s_["csrf"]
t2.post("/kuis-awal", data={**{f"q{k}": (q["benar"] + 1) % len(q["opsi"]) for k, q in enumerate(ide.DIAGNOSTIK)}, "_t": tt2})
h = t2.get("/").get_data(as_text=True)
cek("beranda tepat setelah kuis awal: dua langkah selesai, langkah ketiga aktif", h.count('<li class="selesai">') == 2 and '<li class="sekarang">' in h)

# ===== Game "Detektif Website" =====
import re as _re, stat as _stat, subprocess as _sp
from ide.game import TEKA_TEKI, KEPUTUSAN, LEVEL

cek("game: 7 teka-teki, 2 mudah, 2 menengah, 3 sulit", len(TEKA_TEKI) == 7 and [sum(1 for t in TEKA_TEKI if t["level"] == lv) for lv in game.URUTAN_LEVEL] == [2, 2, 3])
cek("game: minimal 2 jawaban aman, semua jenis keputusan terpakai", sum(1 for t in TEKA_TEKI if t["jawaban"] == "aman") >= 2 and {t["jawaban"] for t in TEKA_TEKI} == set(KEPUTUSAN))
cek("game: id dan flag unik, format YULAB{...}", len({t["id"] for t in TEKA_TEKI}) == 7 and len({t["flag"] for t in TEKA_TEKI}) == 7
    and all(_re.fullmatch(r"YULAB\{[a-z0-9_]+\}", t["flag"]) for t in TEKA_TEKI))
cek("game: tiap teka-teki punya petunjuk berbiaya, indikator, dan materi yang valid", all(
    t["petunjuk"] and all(p["biaya"] > 0 for p in t["petunjuk"]) and t["indikator"] and t["materi"]
    and all(0 <= sub < len(next(b for b in ide.BAB if b["id"] == bab)["sub"]) for bab, sub in t["materi"]) for t in TEKA_TEKI))
cek("game: URL teks biasa dengan http/https, tanpa tag HTML", all(_re.fullmatch(r"https?://[a-z0-9.\-]+(/[\w.\-/]*)?", t["url"]) for t in TEKA_TEKI))
cek("game: checksum contoh berupa 64 karakter hex", all(len(x.split(": ")[1]) == 64 for t in TEKA_TEKI for x in t["halaman"]["teks"] if x.startswith("SHA-256:")))

# logika murni (tanpa web)
st = game.mulai("mudah", sekarang=0)
cek("mulai: level salah ditolak", game.mulai("ekstrem") is None)
cek("mulai dari Mudah = 7 teka-teki urut Mudah ke Sulit", len(st["urutan"]) == 7 and [game.cari(i)["level"] for i in st["urutan"]] == ["mudah"] * 2 + ["menengah"] * 2 + ["sulit"] * 3)
cek("mulai dari Sulit = 3 teka-teki", len(game.mulai("sulit")["urutan"]) == 3)
cek("petunjuk: nomor sah dibuka sekali saja", game.buka_petunjuk(st, 0) and not game.buka_petunjuk(st, 0) and not game.buka_petunjuk(st, 99) and not game.buka_petunjuk(st, -1) and game.biaya_dibuka(st) == 20)
cek("jawab: keputusan tidak dikenal ditolak", game.jawab(st, "mungkin", sekarang=10) is None and st["fase"] == "main")
h = game.jawab(st, "penipuan", sekarang=30)
cek("jawab tepat cepat: 100 - 20 + bonus 20 = 100", h["tepat"] and h["poin"] == 100 and st["skor"] == 100 and st["nyawa"] == 3)
cek("tidak bisa menjawab dua kali", game.jawab(st, "penipuan", sekarang=31) is None and st["skor"] == 100)
cek("petunjuk tidak bisa dibuka setelah menjawab", not game.buka_petunjuk(st, 1))
cek("hitung poin: bonus 10% sampai 90 detik, tanpa bonus setelahnya", game.hitung_poin(200, 0, 60) == (220, 20) and game.hitung_poin(200, 0, 91) == (200, 0))
cek("hitung poin: minimal 20% poin dasar walau banyak petunjuk", game.hitung_poin(100, 500, 999) == (20, 0))
game.lanjut(st, sekarang=40)
h = game.jawab(st, "aman", sekarang=200)
cek("jawab keliru: 0 poin, nyawa berkurang", not h["tepat"] and h["poin"] == 0 and st["nyawa"] == 2)
game.lanjut(st, sekarang=210); game.jawab(st, "aman", sekarang=220); game.lanjut(st, sekarang=230)   # keliru (phishing)
h = game.jawab(st, "penipuan", sekarang=240)                                                        # keliru (aman)
cek("nyawa habis: game berakhir walau teka-teki masih ada", st["nyawa"] == 0 and not game.masih_lanjut(st) and game.lanjut(st) and st["fase"] == "selesai")
rk = game.rekap(st)
cek("rekap: kalah, 1 tepat dari 4 dimainkan, total 7, flag pertama saja", rk["kalah"] and rk["benar"] == 1 and rk["dimainkan"] == 4 and rk["total"] == 7
    and game.flag_didapat(st) == ["YULAB{diskon_90_persen_itu_umpan}"])
_baru = str(game.mulai("mudah"))
cek("state game tidak menyimpan kunci jawaban atau flag", "YULAB{" not in _baru and not any(k in _baru for k in KEPUTUSAN))
cek("ringkasan level: skor maksimal Mudah 1800", game.ringkasan_level()[0]["maks"] == 1800)

# alur lewat halaman
g = app.test_client(); g.get("/")
with g.session_transaction() as s_: tg = s_["csrf"]
cek("game: halaman awal tampil, menu Game ada", ">Game</a>" in g.get("/").get_data(as_text=True) and "Mulai dari level mana?" in g.get("/game").get_data(as_text=True))
cek("game: /game/main dan /game/selesai tanpa permainan diarahkan ke /game", g.get("/game/main").headers.get("Location", "").endswith("/game") and g.get("/game/selesai").headers.get("Location", "").endswith("/game"))
cek("game: POST tanpa token ditolak", g.post("/game/mulai", data={"level": "mudah"}).status_code == 400 and g.post("/game/jawab", data={"keputusan": "aman"}).status_code == 400)
g.post("/game/mulai", data={"_t": tg, "level": "tidak-ada"})
cek("game: level tidak dikenal tidak memulai permainan", g.get("/game/main").status_code == 302)
g.post("/game/mulai", data={"_t": tg, "level": "mudah"})
h = g.get("/game/main").get_data(as_text=True)
_jendela = _re.search(r'<section class="peramban".*?</section>', h, _re.S).group(0)
cek("game: website tiruan tampil sebagai simulasi, tanpa input, form, atau tautan di dalamnya", "Simulasi YuLab" in _jendela
    and not _re.search(r"<(input|form|textarea|select|a)\b", _jendela) and "Tidak aman" in _jendela)
cek("game: kunci jawaban dan flag tidak ada di halaman sebelum menjawab", "YULAB{" not in h and "Tanda yang perlu dikenali" not in h)
with g.session_transaction() as s_: isi_sesi = str(dict(s_))
cek("game: session tidak berisi jawaban atau flag", "YULAB{" not in isi_sesi and "penipuan" not in isi_sesi)
g.post("/game/petunjuk", data={"_t": tg, "nomor": "1"}); g.post("/game/petunjuk", data={"_t": tg, "nomor": "abc"})
h = g.get("/game/main").get_data(as_text=True)
cek("game: petunjuk dibuka dan biayanya tampil", "Semuanya ditulis dalam satu hari" in h and "terpakai 20 poin" in h)
g.post("/game/lanjut", data={"_t": tg})
cek("game: tidak bisa lompat ke teka-teki berikutnya sebelum menjawab", "Toko HP super murah" in g.get("/game/main").get_data(as_text=True))
g.post("/game/jawab", data={"_t": tg, "keputusan": "penipuan"})
h = g.get("/game/main").get_data(as_text=True)
cek("game: vonis tepat dengan flag, rincian poin, indikator, dan tautan materi", "Tepat, ini penipuan." in h and "YULAB{diskon_90_persen_itu_umpan}" in h
    and "Poin teka-teki ini" in h and "Tanda yang perlu dikenali" in h and "/materi/scam#sub2" in h)
cek("game: setelah menjawab semua petunjuk terlihat, yang tidak dibuka ditandai", "tidak kamu buka" in h)
urutan_jawaban = ["phishing", "phishing", "aman", "phishing", "penipuan", "aman"]
for kep in urutan_jawaban:
    g.post("/game/lanjut", data={"_t": tg}); g.post("/game/jawab", data={"_t": tg, "keputusan": kep})
h = g.get("/game/main").get_data(as_text=True)
cek("game: teka-teki terakhir menawarkan skor akhir", "Lihat skor akhir" in h)
r_ = g.post("/game/lanjut", data={"_t": tg})
h = g.get("/game/selesai").get_data(as_text=True)
cek("game selesai: diarahkan ke skor akhir, 7 dari 7 tepat, 7 flag", r_.headers["Location"].endswith("/game/selesai") and "7 dari 7 keputusan tepat" in h and h.count("<code>YULAB{") == 7)
cek("game selesai: /game/main diarahkan ke skor akhir", g.get("/game/main").headers["Location"].endswith("/game/selesai"))
g.post("/game/papan", data={"_t": tg, "nama": "<b>Rubah</b>; =1+1"})
h = g.get("/game/selesai").get_data(as_text=True)
cek("papan skor: nama disaring, peringkat tampil", "bRubahb 11" in h and "<b>Rubah" not in h and "peringkat 1" in h)
g.post("/game/papan", data={"_t": tg, "nama": "Kedua kali"})
baris_csv = open(papan_skor.FILE, encoding="utf-8").read().splitlines()
cek("papan skor: satu permainan hanya bisa masuk sekali", len(baris_csv) == 2 and "Kedua kali" not in baris_csv[1])
cek("papan skor: file berizin 600 dan folder 700", _stat.S_IMODE(os.stat(papan_skor.FILE).st_mode) == 0o600 and _stat.S_IMODE(os.stat(papan_skor.DATA_DIR).st_mode) == 0o700)
h = g.get("/game/papan-skor").get_data(as_text=True)
cek("papan skor: halaman menampilkan skor", "bRubahb 11" in h and "refresh" not in h)
cek("papan skor layar stand: muat ulang otomatis", 'http-equiv="refresh"' in g.get("/game/papan-skor?layar=1").get_data(as_text=True))
g.post("/game/mulai", data={"_t": tg, "level": "sulit"}); g.post("/game/papan", data={"_t": tg, "nama": "curang"})
cek("papan skor: permainan yang belum selesai tidak bisa masuk", len(open(papan_skor.FILE, encoding="utf-8").read().splitlines()) == 2)
log_game = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log game: mulai, jawab, selesai, papan tercatat", all(f"| {a} |" in log_game for a in ("game-mulai", "game-jawab", "game-selesai", "game-papan")))
cek("log game: tanpa nama pemain", "Rubah" not in log_game and "curang" not in log_game)
for i in range(3):
    papan_skor.tambah(f"Pemain {i}", 100 * i, i, 7, "mudah")
atas = papan_skor.teratas(10)
cek("papan skor: urut dari skor tertinggi", [r_["skor"] for r_ in atas] == sorted([r_["skor"] for r_ in atas], reverse=True) and atas[0]["peringkat"] == 1)
_sk = _sp.run(["bash", SKRIP_ANALISIS, logger.LOG_FILE], capture_output=True, text=True).stdout
cek("analisis-stand.sh: bagian game ikut dihitung", "Permainan selesai        : 1" in _sk and "Teka-teki paling sering keliru" in _sk)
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
cek("firewall: menu Game aktif di halaman firewall, kartu di beranda dan halaman game",
    'href="/game" aria-current="page"' in f.get("/firewall").get_data(as_text=True) and 'href="/firewall"' in f.get("/").get_data(as_text=True)
    and 'href="/firewall"' in f.get("/game").get_data(as_text=True) and 'href="/firewall"' in f.get("/materi/firewall").get_data(as_text=True))

g.post("/mulai-ulang", data={"_t": tg})
cek("mulai ulang: permainan dihapus, papan skor tetap", g.get("/game/main").status_code == 302 and len(papan_skor.teratas(10)) == 4)

# log tidak berisi key
log = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log tidak memuat API key atau target", KEY_VT not in log and KEY_WHOIS not in log and "contoh.com" not in log)

# ===== Kuis mode kartu, kartu hasil, dan layar stand =====
k = app.test_client(); k.get("/")
with k.session_transaction() as s_: tk = s_["csrf"]
_bab0 = ide.BAB[0]; _s0 = _bab0["kuis"][0]
h = k.get(f"/kuis/{_bab0['id']}").get_data(as_text=True)
cek("kuis kartu: form membawa id kuis dan alamat cek, efek.js dan kuis.js dimuat, tombol suara ada",
    f'data-kuis-id="{_bab0["id"]}"' in h and 'data-cek="/kuis/cek"' in h and "js/efek.js" in h and "js/kuis.js" in h and "data-suara" in h)
cek("kuis kartu: penjelasan dan kunci jawaban belum ada di halaman sebelum menjawab", _s0["jelas"][:40] not in h and "data-benar" not in h)
cek("kuis kartu: efek.js, kuis.js, fw.js tidak dimuat di beranda", all(f"js/{n}" not in k.get("/").get_data(as_text=True) for n in ("efek.js", "kuis.js", "fw.js", "kartu.js")))
_cek = lambda **d: k.post("/kuis/cek", data={"_t": tk, **d})
cek("kuis cek: tanpa token ditolak, data tidak sah ditolak (400)", k.post("/kuis/cek", data={"kuis": _bab0["id"], "nomor": "0", "pilihan": "0"}).status_code == 400
    and _cek(kuis="tidak-ada", nomor="0", pilihan="0").status_code == 400 and _cek(kuis=_bab0["id"], nomor="99", pilihan="0").status_code == 400
    and _cek(kuis=_bab0["id"], nomor="0", pilihan="9").status_code == 400 and _cek(kuis=_bab0["id"], nomor="x", pilihan="0").status_code == 400)
_salah0 = (_s0["benar"] + 1) % len(_s0["opsi"])
_j = _cek(kuis=_bab0["id"], nomor="0", pilihan=str(_salah0)).get_json()
cek("kuis cek: jawaban diperiksa server, balasan berisi jawaban tepat dan penjelasan", _j["ok"] and _j["benar"] is False and _j["tepat"] == _s0["benar"]
    and _j["pilihan"] == _salah0 and _j["jelas"] == _s0["jelas"])
_j = _cek(kuis=_bab0["id"], nomor="0", pilihan=str(_s0["benar"])).get_json()
cek("kuis cek: jawaban yang sudah dikunci tidak bisa diganti", _j["benar"] is False and _j["pilihan"] == _salah0)
_j = _cek(kuis=_bab0["id"], nomor="1", pilihan=str(_bab0["kuis"][1]["benar"])).get_json()
cek("kuis cek: jawaban tepat", _j["benar"] is True)
with k.session_transaction() as s_: _isi_sesi = repr(s_.get("kuis_kunci"))
cek("kuis cek: session hanya berisi nomor dan pilihan, tanpa kunci jawaban atau penjelasan", _s0["jelas"][:20] not in _isi_sesi and "benar" not in _isi_sesi)
_form = {"_t": tk, **{f"q{i}": str(s["benar"]) for i, s in enumerate(_bab0["kuis"])}}   # form diubah jadi semua benar
h = k.post(f"/kuis/{_bab0['id']}", data=_form).get_data(as_text=True)
cek("kuis kartu: penilaian akhir memakai jawaban yang terkunci, bukan isian form yang diubah", f'<p class="skor">{len(_bab0["kuis"]) - 1}/{len(_bab0["kuis"])}</p>' in h)
with k.session_transaction() as s_: _kunci_sisa = s_.get("kuis_kunci", {})
cek("kuis kartu: kunci dihapus setelah dikirim, percobaan berikutnya bersih", _bab0["id"] not in _kunci_sisa)
k.get(f"/kuis/{_bab0['id']}"); _cek(kuis=_bab0["id"], nomor="0", pilihan=str(_salah0))
k.get(f"/kuis/{_bab0['id']}")   # buka ulang = mulai lagi
cek("kuis kartu: membuka ulang halaman kuis memulai percobaan baru", _cek(kuis=_bab0["id"], nomor="0", pilihan=str(_s0["benar"])).get_json()["benar"] is True)
h = k.get("/kuis-awal").get_data(as_text=True)
cek("kuis awal: mode kartu juga untuk kuis awal", 'data-kuis-id="awal"' in h and "js/kuis.js" in h)
_d0 = ide.DIAGNOSTIK[0]
_j = _cek(kuis="awal", nomor="0", pilihan=str((_d0["benar"] + 1) % 4)).get_json()
cek("kuis awal cek: jawaban diperiksa dan dikunci", _j["benar"] is False and _j["tepat"] == _d0["benar"])
k.post("/kuis-awal", data={"_t": tk, "panggilan": "Rubah", **{f"q{i}": str(s["benar"]) for i, s in enumerate(ide.DIAGNOSTIK)}})
with k.session_transaction() as s_: _diag = s_["diag"]
cek("kuis awal: jawaban terkunci yang keliru tetap dihitung keliru", _diag["benar"] == len(ide.DIAGNOSTIK) - 1 and [0, (_d0["benar"] + 1) % 4] in _diag["salah"])
h = k.get("/hasil").get_data(as_text=True)
cek("kartu hasil: data kartu ada, nama panggilan bisa disembunyikan, kartu.js dimuat", "data-kartu-hasil hidden" in h and 'data-panggilan="Rubah"' in h
    and "data-tampil-nama" in h and "js/kartu.js" in h and "data-qr=" in h and 'data-skor="' in h)
_r = k.get("/static/img/qr-yulab.png")
cek("kartu hasil dan layar stand: file QR code tersedia", _r.status_code == 200 and _r.data[:4] == b"\x89PNG"); _r.close()
h = k.get("/stand").get_data(as_text=True)
_st = statistik.ringkas([b for b in logger.baca_log() if b.startswith(__import__("time").strftime("%Y-%m-%d"))])
cek("layar stand: 4 slide (QR, statistik hari ini, 2 papan skor), dimuat ulang otomatis", h.count("data-slide") == 4 and "qr-yulab.png" in h
    and 'http-equiv="refresh"' in h and "js/stand.js" in h and "Hari ini di stand YuLab" in h)
cek("layar stand: angka hari ini dan bab yang paling sering salah", f"<strong>{_st['pengunjung']}</strong><span>pengunjung</span>" in h
    and _st["kuis_awal"] >= 1 and "Paling sering bikin salah hari ini" in h)
cek("layar stand: papan skor tampil", "Papan skor Detektif Website" in h and "Papan skor Human Firewall" in h)
cek("statistik: bab yang paling sering lemah dihitung dari log kuis awal",
    statistik.ringkas(["2026-10-29 10:00:00 | a | kuis-awal | skor=40 lemah=scam,qr sedang=- durasi=100s",
                       "2026-10-29 10:05:00 | b | kuis-awal | skor=90 lemah=- sedang=qr durasi=90s",
                       "2026-10-29 10:09:00 | c | kuis-awal | skor=50 lemah=qr sedang=- durasi=80s"])["bab_lemah"] == [("qr", 2), ("scam", 1)])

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
cek("admin: dasbor berisi statistik, dua papan skor, dan log; tidak disimpan cache", r_.status_code == 200 and "Dasbor stand YuLab" in h
    and 'id="papan-detektif"' in h and 'id="papan-firewall"' in h and "Tim Elang" in h and "SHA-256" in h and "no-store" in r_.headers.get("Cache-Control", ""))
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
    and r_.headers["Location"].endswith("/admin#papan-firewall"))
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
os.unlink(tmp.name)
print("\nSEMUA TES LULUS" if not gagal else f"\n{len(gagal)} TES GAGAL: {gagal}")
sys.exit(1 if gagal else 0)
