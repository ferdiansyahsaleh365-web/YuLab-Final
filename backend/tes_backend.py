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
from linux import logger
from backend import konfigurasi, pembatas, tools_api
from backend.app import app

KEY_VT, KEY_WHOIS = "a" * 64, "at_" + "b" * 30
tmp = tempfile.NamedTemporaryFile("w", suffix=".env", delete=False)
tmp.write(f"VT_API_KEY={KEY_VT}\nWHOIS_API_KEY={KEY_WHOIS}\n"); tmp.close()
konfigurasi.FILE_KEY = tmp.name
os.chmod(tmp.name, 0o600)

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
ringkas = subprocess.run(["bash", "linux/skrip/analisis-stand.sh", _lg.LOG_FILE], capture_output=True, text=True).stdout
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

# log tidak berisi key
log = open(logger.LOG_FILE, encoding="utf-8").read()
cek("log tidak memuat API key atau target", KEY_VT not in log and KEY_WHOIS not in log and "contoh.com" not in log)
os.unlink(tmp.name)
print("\nSEMUA TES LULUS" if not gagal else f"\n{len(gagal)} TES GAGAL: {gagal}")
sys.exit(1 if gagal else 0)
