# backend/app.py
# Tim Back End: server dan halaman (Flask).
# Jalankan dari folder utama:  python3 run.py   lalu buka http://127.0.0.1:5000

import math
import os
import re
import secrets
import time
from functools import wraps

from markupsafe import Markup
from flask import Flask, render_template, request, session, redirect, url_for, abort, flash, jsonify, send_file, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

import ide
from backend import admin, analisis as skor_pesan, diagnostik, firewall, game, konfigurasi, pembatas, statistik, tools_api
from ide.game import KEPUTUSAN, LEVEL
from linux import logger, papan_skor, terminal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = Flask(__name__,
            template_folder=os.path.join(ROOT, "frontend", "templates"),
            static_folder=os.path.join(ROOT, "frontend", "static"))
# Kunci rahasia untuk session. Di server sungguhan, isi lewat environment variable SECRET_KEY.
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(16))
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # foto maksimal 2 MB
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true",
)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

FOLDER_UPLOAD = os.path.join(app.static_folder, "uploads")
os.makedirs(FOLDER_UPLOAD, exist_ok=True)

# Pesan untuk pengelola di log server (bukan untuk pengunjung): status API key Tools.
for _baris in konfigurasi.laporan_awal():
    if "BELUM AKTIF" in _baris or "PERINGATAN" in _baris:
        app.logger.warning(_baris)

# ===== DATA HALAMAN "TIM KAMI" =====
# Ganti nama, peran, dan foto tiap anggota di sini. Tidak perlu mengubah file HTML.
#   nama : nama yang tampil di kartu
#   peran: tulisan kecil di bawah nama (mis. "Front End", "Back End")
#   foto : nama file gambar di folder frontend/static/img/tim/  (mis. "ferdi.jpg")
#          Kosongkan ("") bila belum ada foto, maka tampil huruf inisial nama.
TIM = [
    {"nama": "Yusuf Syahputra Siregar", "peran": "Ketua & Pengembangan Ide", "foto": "ucup.jpeg", "ig": "https://www.instagram.com/xymikey_12/"},
    {"nama": "Ferdiansyah Saleh", "peran": "Back End", "foto": "ferdii.jpeg", "ig": "https://www.instagram.com/perediee/"},
    {"nama": "Muhammad Rama Fadillah", "peran": "Front End", "foto": "rama.jpeg", "ig": "https://www.instagram.com/mramaf7/"},
    {"nama": "Jost Arsen Halawa", "peran": "Spesialis Linux", "foto": "jost.jpeg", "ig": "https://www.instagram.com/josep_hal_23/"},
]

# Daftar tools di menu Tools (nama + penjelasan singkat fungsinya).
TOOLS = [
    {"id": "virustotal", "nama": "VirusTotal", "rute": "tool_virustotal", "layanan": "vt",
     "desk": "Periksa reputasi URL, domain, alamat IP, atau hash file lewat puluhan mesin pemindai keamanan."},
    {"id": "whois", "nama": "WHOIS", "rute": "tool_whois", "layanan": "whois",
     "desk": "Lihat usia dan data pendaftaran sebuah domain untuk mengenali situs yang baru dibuat."},
    {"id": "pesan", "nama": "Analisis Pesan Scam", "rute": "tool_pesan", "layanan": None,
     "desk": "Tandai kata pancingan dan tautan mencurigakan pada sebuah pesan, lengkap dengan skor risikonya."},
]

# API key milik pengelola dibaca dari file config/apikey.env (lihat backend/konfigurasi.py), bukan dari website.
# Pengunjung cukup menempelkan link. Pemakaian dibatasi lewat backend/pembatas.py.
NAMA_LAYANAN = {"vt": "VirusTotal", "whois": "WHOIS (WhoisXML API)"}

FOLDER_GAMBAR = os.path.join(app.static_folder, "gambar")


# ---------- Fungsi bantu ----------

def pseudonim():
    """ID acak untuk tiap pengunjung, supaya log tidak berisi identitas asli."""
    if "pid" not in session:
        session["pid"] = "user-" + secrets.token_hex(3)
    return session["pid"]


@app.template_global()
def gambar(nama):
    """Tanam gambar SVG dari frontend/static/gambar langsung ke halaman (warna ikut tema)."""
    if not re.fullmatch(r"[a-z0-9\-]+\.svg", nama or ""):
        return ""
    try:
        with open(os.path.join(FOLDER_GAMBAR, nama), encoding="utf-8") as f:
            return Markup(f.read())
    except OSError:
        return ""


def cari_bab(bab_id):
    for bab in ide.BAB:
        if bab["id"] == bab_id:
            return bab
    abort(404)


def nilai(daftar_soal, form, awalan):
    """Periksa jawaban. Mengembalikan (hasil per soal, jumlah benar)."""
    hasil = []
    benar = 0
    for i, soal in enumerate(daftar_soal):
        pilih = form.get(f"{awalan}{i}")
        pilih = int(pilih) if pilih and pilih.isdigit() else None
        ok = pilih == soal["benar"]
        benar += 1 if ok else 0
        hasil.append({"soal": soal, "pilih": pilih, "ok": ok})
    return hasil, benar


def analisis(persen_bab, total):
    """Buat analisis kepribadian dari skor kuis awal (bab dengan skor terendah menentukan tipenya)."""
    if total == 100:
        return {"judul": "Human Firewall Sejati",
                "desk": "Semua jawabanmu tepat. Kamu tenang, teliti, dan tidak mudah dibujuk.",
                "saran": "Bantu teman-temanmu juga. Jadi firewall untuk lingkunganmu."}
    terlemah = min(persen_bab, key=persen_bab.get)
    if total >= 85:
        level = "Penjaga Tangguh"
    elif total >= 60:
        level = "Waspada, Tapi Kadang Lengah"
    else:
        level = "Masih Mudah Dibujuk"
    profil = ide.PROFIL[terlemah]
    return {"judul": f"{level}: {profil['tipe']}", "desk": profil["desk"], "saran": profil["saran"]}


@app.context_processor
def data_umum():
    """Variabel yang tersedia di semua halaman (karakter pengguna)."""
    k = session.get("karakter")
    avatar = {"emoji": "🦊", "foto": None}
    if k and k["tipe"] == "foto":
        avatar = {"emoji": None, "foto": url_for("static", filename="uploads/" + k["nilai"])}
    elif k:
        for c in ide.KARAKTER:
            if c["id"] == k["nilai"]:
                avatar = {"emoji": c["emoji"], "foto": None}
    session.setdefault("csrf", secrets.token_hex(16))
    return {"csrf": session["csrf"], "avatar": avatar, "daftar_karakter": ide.KARAKTER, "pilihan_karakter": k,
            "punya_hasil": "diag" in session, "panggilan": session.get("panggilan", ""),
            "admin_aktif": "admin" in session and admin.aktif(session)}


@app.before_request
def cek_csrf():
    """Semua permintaan yang mengubah data wajib membawa token CSRF."""
    if request.method == "POST":
        token = session.get("csrf", "")
        kiriman = request.form.get("_t", "") or request.headers.get("X-CSRF-Token", "")
        if not token or not secrets.compare_digest(token, kiriman):
            abort(400)


@app.after_request
def header_aman(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.path.startswith("/admin"):
        resp.headers["Cache-Control"] = "no-store"  # halaman admin tidak disimpan di cache browser
    return resp


# ---------- Halaman ----------

def _status_bab():
    """Status tiap bab (lemah/sedang/cukup) dari kuis awal, kosong kalau pengunjung belum mengerjakannya."""
    diag = session.get("diag")
    if not diag:
        return {}
    kini = diagnostik.persen_sekarang(diag, session.get("skor", {}))
    return {bid: diagnostik.status(p) for bid, p in kini.items()}


def _langkah_belajar():
    """Posisi pengunjung di jalur belajar beranda (0 sampai 4) dan bab kuis ulang berikutnya."""
    diag = session.get("diag")
    if not diag:
        return 0, None
    belum, _, _ = diagnostik.jalur_belajar(diag, session.get("skor", {}))
    if not belum:
        return 4, None
    return (3 if session.get("skor") else 2), belum[0]["id"]


@app.route("/")
def beranda():
    langkah, bab_berikut = _langkah_belajar()
    return render_template("index.html", bab_list=ide.BAB, skor=session.get("skor", {}), status_bab=_status_bab(),
                           langkah=langkah, bab_berikut=bab_berikut)


@app.route("/materi/<bab_id>")
def materi(bab_id):
    bab = cari_bab(bab_id)
    idx = ide.BAB.index(bab)
    sebelum = ide.BAB[idx - 1] if idx > 0 else None
    sesudah = ide.BAB[idx + 1] if idx < len(ide.BAB) - 1 else None
    diag = session.get("diag")
    prioritas = disarankan = status_bab = None
    if diag:
        belum, tuntas, cukup = diagnostik.jalur_belajar(diag, session.get("skor", {}))
        prioritas = next((b["prioritas"] for b in belum if b["id"] == bab_id), None)
        status_bab = _status_bab().get(bab_id)
        disarankan = diagnostik.sub_disarankan(diag, bab_id)
    return render_template("materi.html", bab=bab, sebelum=sebelum, sesudah=sesudah,
                           nomor=idx + 1, total=len(ide.BAB), prioritas=prioritas,
                           disarankan=disarankan or set(), status_bab=status_bab, punya_hasil=bool(diag))


# ---------- Kuis mode kartu: jawaban diperiksa satu per satu ----------
# Kalau JavaScript aktif, frontend/static/js/kuis.js menampilkan satu soal per layar. Setiap jawaban dikirim
# ke /kuis/cek, server memeriksa, lalu MENGUNCI jawaban itu di session:
#   - kunci jawaban tidak pernah ada di halaman (baru dikirim setelah pengunjung menjawab)
#   - jawaban yang sudah dipilih tidak bisa diganti, walaupun /kuis/cek dipanggil lagi
# Saat form dikirim di akhir, jawaban yang terkunci itulah yang dinilai (lihat _form_terkunci).
# Tanpa JavaScript, kuis tetap berupa satu form panjang seperti biasa.

def _soal_kuis(kuis_id):
    """Daftar soal untuk id kuis: "awal" (kuis awal) atau id bab. None kalau tidak dikenal."""
    if kuis_id == "awal":
        return ide.DIAGNOSTIK
    bab = next((b for b in ide.BAB if b["id"] == kuis_id), None)
    return bab["kuis"] if bab else None


def _mulai_kuis(kuis_id):
    """Halaman kuis dibuka = percobaan baru: jawaban yang terkunci sebelumnya dihapus."""
    semua = session.get("kuis_kunci", {})
    semua[kuis_id] = {}
    session["kuis_kunci"] = semua


def _form_terkunci(kuis_id):
    """Isi form kuis, dengan jawaban yang sudah dikunci lewat /kuis/cek menggantikan isian form."""
    isi = request.form.to_dict()
    semua = session.get("kuis_kunci", {})
    for nomor, pilihan in semua.pop(kuis_id, {}).items():
        isi[f"q{nomor}"] = str(pilihan)
    session["kuis_kunci"] = semua
    return isi


@app.route("/kuis/cek", methods=["POST"])
def kuis_cek():
    kuis_id = request.form.get("kuis", "")
    soal = _soal_kuis(kuis_id)
    nomor, pilihan = request.form.get("nomor", ""), request.form.get("pilihan", "")
    if not soal or not nomor.isdigit() or not pilihan.isdigit() or int(nomor) >= len(soal) \
            or int(pilihan) >= len(soal[int(nomor)]["opsi"]):
        return jsonify(ok=False), 400
    s = soal[int(nomor)]
    semua = session.get("kuis_kunci", {})
    kunci = semua.setdefault(kuis_id, {})
    kunci.setdefault(nomor, int(pilihan))  # hanya jawaban PERTAMA yang dipakai
    session["kuis_kunci"] = semua
    dipilih = kunci[nomor]
    return jsonify(ok=True, pilihan=dipilih, benar=dipilih == s["benar"], tepat=s["benar"], jelas=s["jelas"])


@app.route("/kuis/<bab_id>", methods=["GET", "POST"])
def kuis(bab_id):
    """Kuis bab (10 soal). Setelah belajar, ini berfungsi sebagai kuis ulang dan dibandingkan dengan skor awal."""
    bab = cari_bab(bab_id)
    diag = session.get("diag")
    hasil = None
    benar = 0
    banding = None
    if request.method == "POST":
        hasil, benar = nilai(bab["kuis"], _form_terkunci(bab_id), "q")
        persen_ulang = 100 * benar // len(bab["kuis"])
        tersimpan = session.get("skor", {})
        tersimpan[bab_id] = {"benar": benar, "total": len(bab["kuis"])}
        session["skor"] = tersimpan
        detail = f"bab={bab_id} skor={persen_ulang}"
        if diag:
            awal = diagnostik.persen_awal(diag)[bab_id]
            banding = {"awal": awal, "sekarang": persen_ulang, "selisih": persen_ulang - awal}
            detail += f" awal={awal} selisih={persen_ulang - awal}"
        logger.tulis_log(pseudonim(), "kuis-bab", detail)

    # tombol setelah kuis: Ulangi Soal, langkah berikutnya, dan Selesai
    if diag:  # lanjut ke bab prioritas berikutnya yang belum tuntas
        belum, _, _ = diagnostik.jalur_belajar(diag, session.get("skor", {}))
        berikut = next((b for b in belum if b["id"] != bab_id and not b["sudah_kuis_ulang"]), None)
        if berikut:
            lanjut = {"url": url_for("materi", bab_id=berikut["id"]), "label": "Materi Selanjutnya", "ket": berikut["judul"]}
        else:
            lanjut = {"url": url_for("hasil"), "label": "Lihat Perkembanganku", "ket": ""}
    else:
        idx = ide.BAB.index(bab)
        if idx < len(ide.BAB) - 1:
            nxt = ide.BAB[idx + 1]
            lanjut = {"url": url_for("materi", bab_id=nxt["id"]), "label": "Materi Selanjutnya", "ket": nxt["judul"]}
        else:
            lanjut = {"url": url_for("kuis_awal"), "label": "Ikut Kuis Awal", "ket": ""}
    if request.method == "GET":
        _mulai_kuis(bab_id)
    return render_template("kuis.html", judul="Kuis: " + bab["judul"], soal=bab["kuis"], kuis_id=bab_id,
                           aksi=url_for("kuis", bab_id=bab_id), hasil=hasil, benar=benar, banding=banding,
                           kembali=url_for("materi", bab_id=bab_id), lanjut=lanjut,
                           selesai=url_for("hasil") if diag else url_for("beranda"))


@app.route("/kuis-awal", methods=["GET", "POST"])
def kuis_awal():
    """Kuis diagnostik: 21 soal bernalar dari semua bab. Hasilnya menentukan materi yang disarankan."""
    if request.method == "POST":
        diag = diagnostik.nilai_diagnostik(_form_terkunci("awal"))
        session["diag"] = diag
        # nama panggilan bebas dan opsional, hanya tampil di layar pengguna (tidak dicatat di log)
        session["panggilan"] = re.sub(r"[^\w .\-]", "", request.form.get("panggilan", ""))[:20].strip()
        mulai = session.pop("mulai", None)
        durasi = int(min(max(time.time() - mulai, 0), 3600)) if mulai else 0
        persen = diagnostik.persen_awal(diag)
        lemah = ",".join(b for b, p in persen.items() if diagnostik.status(p) == "lemah") or "-"
        sedang = ",".join(b for b, p in persen.items() if diagnostik.status(p) == "sedang") or "-"
        logger.tulis_log(pseudonim(), "kuis-awal", f"skor={diag['total']} lemah={lemah} sedang={sedang} durasi={durasi}s")
        return redirect(url_for("hasil"))
    session["mulai"] = time.time()
    _mulai_kuis("awal")
    return render_template("kuis.html", judul="Kuis Awal", soal=ide.DIAGNOSTIK, kuis_id="awal", aksi=url_for("kuis_awal"),
                           hasil=None, benar=0, banding=None, kembali=url_for("beranda"), lanjut=None,
                           selesai=url_for("beranda"), awal=True)


@app.route("/kuis-akhir")
def kuis_akhir():
    """Alamat lama: kuis akhir sudah digantikan kuis awal."""
    return redirect(url_for("kuis_awal"))


@app.route("/hasil")
def hasil():
    """Hasil kuis awal: skor, letak kesalahan, tipe kepribadian, dan jalur belajar sesuai kekurangan."""
    diag = session.get("diag")
    if not diag:
        return redirect(url_for("kuis_awal"))
    skor_bab = session.get("skor", {})
    awal = diagnostik.persen_awal(diag)
    ana = analisis(awal, diag["total"])
    belum, tuntas, cukup = diagnostik.jalur_belajar(diag, skor_bab)
    per_bab = [{"id": b["id"], "judul": b["judul"], "persen": awal[b["id"]],
                "benar": diag["bab"][b["id"]][0], "total": diag["bab"][b["id"]][1],
                "status": diagnostik.status(awal[b["id"]])} for b in ide.BAB]
    banding = diagnostik.perkembangan(diag, skor_bab)
    yang_dipelajari = [b for b in belum + tuntas]
    selesai_semua = bool(yang_dipelajari) and not belum
    rata_naik = round(sum(r["selisih"] for r in banding) / len(banding)) if banding else None
    return render_template("hasil.html", diag=diag, ana=ana, per_bab=per_bab, salah=diagnostik.letak_kesalahan(diag),
                           belum=belum, tuntas=tuntas, cukup=cukup, banding=banding, selesai_semua=selesai_semua,
                           rata_naik=rata_naik, dinilai=session.get("dinilai", False), batas=diagnostik.BATAS_CUKUP)


@app.route("/nilai", methods=["POST"])
def nilai_kejelasan():
    """Penilaian kejelasan penjelasan (1 sampai 5) dari pengunjung. Hanya angkanya yang dicatat."""
    angka = request.form.get("kejelasan", "")
    if angka in ("1", "2", "3", "4", "5") and not session.get("dinilai"):
        session["dinilai"] = True
        logger.tulis_log(pseudonim(), "penilaian", f"kejelasan={angka}")
        flash("Terima kasih atas penilaianmu.")
    return redirect(url_for("hasil"))


@app.route("/mulai-ulang", methods=["POST"])
def mulai_ulang():
    """Untuk stand: hapus semua data sesi pengunjung ini supaya pengunjung berikutnya mulai dari awal."""
    k = session.get("karakter")
    if k and k.get("tipe") == "foto":
        try:
            os.remove(os.path.join(FOLDER_UPLOAD, k["nilai"]))
        except OSError:
            pass
    logger.tulis_log(pseudonim(), "mulai-ulang", "")
    session.clear()
    return redirect(url_for("beranda"))


def simpan_foto(berkas):
    """Simpan foto karakter. Dicek ekstensi + isi file (magic bytes), nama diacak."""
    if not berkas or not berkas.filename:
        return None
    ekstensi = berkas.filename.rsplit(".", 1)[-1].lower()
    kepala = berkas.read(12)
    berkas.seek(0)
    cocok = (
        (ekstensi == "png" and kepala.startswith(b"\x89PNG"))
        or (ekstensi in ("jpg", "jpeg") and kepala.startswith(b"\xff\xd8\xff"))
        or (ekstensi == "webp" and kepala[:4] == b"RIFF" and kepala[8:12] == b"WEBP")
    )
    if not cocok:
        return None
    nama = secrets.token_hex(8) + "." + ekstensi
    berkas.save(os.path.join(FOLDER_UPLOAD, nama))
    return nama


@app.route("/karakter", methods=["POST"])
def karakter():
    """Dipanggil dari panel profil (pojok kanan atas). Setelah selesai, kembali ke halaman asal."""
    lama = session.get("karakter")
    if request.form.get("pilihan") == "upload":
        nama = simpan_foto(request.files.get("foto"))
        if nama:
            session["karakter"] = {"tipe": "foto", "nilai": nama}
            flash("Foto karakter tersimpan.")
        else:
            flash("Foto gagal dipakai. Gunakan file PNG, JPG, atau WEBP (maks 2 MB).")
    elif request.form.get("pilihan") in [c["id"] for c in ide.KARAKTER]:
        session["karakter"] = {"tipe": "bawaan", "nilai": request.form["pilihan"]}
        flash("Karakter diganti.")
    # hapus foto lama kalau sudah tidak dipakai
    baru = session.get("karakter")
    if lama and lama["tipe"] == "foto" and baru != lama:
        try:
            os.remove(os.path.join(FOLDER_UPLOAD, lama["nilai"]))
        except OSError:
            pass
    tujuan = request.form.get("next", "/")
    if not tujuan.startswith("/") or tujuan.startswith("//") or tujuan.startswith("/\\"):
        tujuan = "/"
    return redirect(tujuan)


@app.route("/tools")
def tools():
    for t in TOOLS:
        t["ada"] = konfigurasi.status(t["layanan"])["ada"] if t["layanan"] else None
    return render_template("tools.html", tools=TOOLS)


def _jalankan_tool(layanan, fungsi, validasi, templat, nama_log):
    """Urutan: key aktif? -> input valid? -> dalam batas pemakaian? -> hubungi layanan luar."""
    target = request.form.get("target", "").strip() if request.method == "POST" else ""
    hasil = galat = None
    if request.method == "POST":
        try:
            api_key = konfigurasi.ambil(layanan)
            if not api_key:  # pengunjung tidak perlu tahu detail pengaturan key
                raise tools_api.ApiError("Tool ini belum diaktifkan oleh pengelola situs. Coba lagi nanti.")
            info = validasi(target)  # input yang salah tidak memakai jatah pemakaian
            biaya = 2 if layanan == "vt" and info[0] == "url" else 1  # URL baru bisa butuh 2 permintaan
            pembatas.periksa(layanan, request.remote_addr or "?", biaya)
            hasil = fungsi(api_key, target)
            ringkas = hasil.get("level", "belum-ada") if hasil.get("ditemukan") else "tidak-ditemukan"
            logger.tulis_log(pseudonim(), nama_log, f"hasil={ringkas}")
        except tools_api.ApiError as e:
            galat = str(e)
            logger.tulis_log(pseudonim(), nama_log, "dibatasi" if isinstance(e, pembatas.Dibatasi) else "gagal")
    return render_template(templat, hasil=hasil, galat=galat, target=target, layanan=layanan,
                           nama_layanan=NAMA_LAYANAN[layanan],
                           status={"ada": konfigurasi.status(layanan)["ada"]})


@app.route("/tools/virustotal", methods=["GET", "POST"])
def tool_virustotal():
    return _jalankan_tool("vt", tools_api.vt_periksa, tools_api.jenis_target, "tool_vt.html", "virustotal")


@app.route("/tools/whois", methods=["GET", "POST"])
def tool_whois():
    return _jalankan_tool("whois", tools_api.whois_periksa, lambda t: (tools_api.ambil_domain(t),), "tool_whois.html", "whois")


@app.route("/tools/analisis-pesan", methods=["GET", "POST"])
def tool_pesan():
    teks = request.form.get("pesan", "")[:2000] if request.method == "POST" else ""
    hasil = None
    if teks.strip():
        hasil = skor_pesan.analisis_pesan(teks)
        logger.tulis_log(pseudonim(), "analisis-pesan", f"skor={hasil['skor']} level={hasil['level']}")
    return render_template("tool_pesan.html", hasil=hasil, teks=teks, kosong=(request.method == "POST" and not teks.strip()))


@app.route("/cli")
def cli():
    """Terminal mini untuk demo perintah Linux (log, cari, hash-log, izin). Dibuka dari halaman Tools."""
    return render_template("cli.html")


@app.route("/cli/run", methods=["POST"])
def cli_run():
    isi = request.get_json(silent=True) or {}
    baris = str(isi.get("perintah", ""))[:500]
    return {"output": terminal.jalankan(baris, pseudonim())}


# ---------- Game "Detektif Website" ----------
# Logika ada di backend/game.py, isi teka-teki di ide/game/teka_teki.py, papan skor di linux/papan_skor.py.

def _materi_teka(teka):
    """Tautan sub-bab materi yang terkait teka-teki (tampil setelah menjawab)."""
    hasil = []
    for bab_id, sub in teka["materi"]:
        bab = cari_bab(bab_id)
        hasil.append({"url": url_for("materi", bab_id=bab_id) + f"#sub{sub + 1}", "judul": bab["sub"][sub]["judul"]})
    return hasil


@app.route("/game")
def game_awal():
    state = session.get("game")
    aktif = bool(state) and state["fase"] != "selesai"
    return render_template("game.html", level=game.ringkasan_level(), keputusan=KEPUTUSAN, aktif=aktif,
                           state=state, info_level=LEVEL)


@app.route("/game/mulai", methods=["POST"])
def game_mulai():
    state = game.mulai(request.form.get("level", ""))
    if not state:
        flash("Pilih level dulu sebelum mulai.")
        return redirect(url_for("game_awal"))
    session["game"] = state
    logger.tulis_log(pseudonim(), "game-mulai", f"level={state['level']} teka={len(state['urutan'])}")
    return redirect(url_for("game_main"))


@app.route("/game/main")
def game_main():
    state = session.get("game")
    if not state:
        return redirect(url_for("game_awal"))
    if state["fase"] == "selesai":
        return redirect(url_for("game_selesai"))
    teka = game.teka_sekarang(state)
    return render_template("game_main.html", state=state, teka=teka, level=LEVEL[teka["level"]],
                           keputusan=KEPUTUSAN, hasil=state["terakhir"], materi=_materi_teka(teka),
                           biaya=game.biaya_dibuka(state), lanjut_ada=game.masih_lanjut(state),
                           nyawa_awal=game.NYAWA_AWAL)


@app.route("/game/petunjuk", methods=["POST"])
def game_petunjuk():
    state = session.get("game")
    nomor = request.form.get("nomor", "")
    if state and nomor.isdigit() and game.buka_petunjuk(state, int(nomor)):
        session["game"] = state
    return redirect(url_for("game_main") + "#petunjuk")


@app.route("/game/jawab", methods=["POST"])
def game_jawab():
    state = session.get("game")
    if state:
        hasil = game.jawab(state, request.form.get("keputusan", ""))
        if hasil:
            session["game"] = state
            logger.tulis_log(pseudonim(), "game-jawab", f"id={hasil['id']} tepat={int(hasil['tepat'])} poin={hasil['poin']} "
                                                       f"petunjuk={len(state['buka'])} detik={hasil['detik']}")
    return redirect(url_for("game_main") + "#vonis")


@app.route("/game/lanjut", methods=["POST"])
def game_lanjut():
    state = session.get("game")
    if state and game.lanjut(state):
        session["game"] = state
        if state["fase"] == "selesai":
            rek = game.rekap(state)
            logger.tulis_log(pseudonim(), "game-selesai", f"level={state['level']} skor={rek['skor']} "
                                                         f"benar={rek['benar']}/{rek['total']} nyawa={rek['nyawa']}")
            return redirect(url_for("game_selesai"))
    return redirect(url_for("game_main"))


@app.route("/game/selesai")
def game_selesai():
    state = session.get("game")
    if not state:
        return redirect(url_for("game_awal"))
    if state["fase"] != "selesai":
        return redirect(url_for("game_main"))
    return render_template("game_selesai.html", state=state, rekap=game.rekap(state), flag=game.flag_didapat(state))


@app.route("/game/papan", methods=["POST"])
def game_papan():
    """Masukkan skor game yang sudah selesai ke papan skor (sekali per permainan)."""
    state = session.get("game")
    if state and state["fase"] == "selesai" and not state["dikirim"]:
        rek = game.rekap(state)
        nama, peringkat = papan_skor.tambah(request.form.get("nama", ""), rek["skor"], rek["benar"], rek["total"], state["level"])
        state.update(dikirim=True, nama_papan=nama, peringkat=peringkat)
        session["game"] = state
        logger.tulis_log(pseudonim(), "game-papan", f"skor={rek['skor']} peringkat={peringkat}")  # nama tidak dicatat
    return redirect(url_for("game_selesai") + "#papan")


@app.route("/game/papan-skor")
def game_papan_skor():
    """Papan skor. Tambahkan ?layar=1 untuk layar stand: tulisan besar dan muat ulang otomatis."""
    return render_template("game_papan.html", baris=papan_skor.teratas(10), layar=request.args.get("layar") == "1")


# ---------- Game Human Firewall Challenge ----------
# Logika ada di backend/firewall.py, isi level dan tokoh di ide/game/firewall.py.
# Session: "fw" = progres {id_level: skor terbaik}, "fwm" = level yang sedang dimainkan.
# Halaman bekerja dengan form biasa (tanpa JavaScript). Kalau JavaScript aktif, frontend/static/js/fw.js
# mengirim form lewat fetch dengan header X-Fw: 1, lalu server membalas JSON berisi potongan HTML
# (_fw_hud.html dan _fw_isi.html) dan "efek" untuk animasi dan suara. Kunci jawaban tetap hanya di server.

def _progres_fw():
    return dict(session.get("fw", {}))


def _anggota_bos(t):
    """Anggota tim yang wajahnya dipakai penipu di level bos (foto dari halaman Tim)."""
    if t is None or "anggota" not in t:
        return None
    a = TIM[t["anggota"] % len(TIM)]
    foto = url_for("static", filename="img/tim/" + a["foto"]) if a["foto"] else ""
    return {"nama": a["nama"], "panggilan": a["nama"].split()[0], "foto": foto}


def _konteks_fw(state):
    lv = firewall.cari_level(state["lv"])
    t = firewall.tantangan_sekarang(state)
    return dict(state=state, lv=lv, t=t, tk=firewall.TOKOH[state["tk"]], hasil=state["terakhir"],
                bisa_pakai=firewall.bisa_pakai_kemampuan(state), lanjut_ada=firewall.masih_lanjut(state),
                nyawa_awal=firewall.NYAWA_AWAL, anggota=_anggota_bos(t),
                materi=_materi_teka(t) if state["terakhir"] and t else [],
                posisi=state["ke"] + 1, jumlah=len(state["urutan"]),
                sisa=firewall.sisa_waktu(state), waktu=firewall.waktu_level(state["lv"]))


def _minta_json():
    return request.headers.get("X-Fw") == "1"


def _balas_fw(state, efek=None):
    """Balasan untuk fetch: potongan HTML terbaru + efek untuk animasi. Tanpa JavaScript: redirect biasa."""
    if not _minta_json():
        if state and state["fase"] == "selesai":
            return redirect(url_for("fw_hasil"))
        tujuan = "#hasil" if state and state["fase"] == "hasil" else "#tantangan"
        return redirect(url_for("fw_main") + tujuan if state else url_for("fw_peta"))
    if not state:
        return jsonify(ok=False, ke=url_for("fw_peta"))
    if state["fase"] == "selesai":
        return jsonify(ok=True, efek=efek, selesai=url_for("fw_hasil"), lulus=firewall.lulus(state))
    k = _konteks_fw(state)
    return jsonify(ok=efek is not None, efek=efek, bos=k["anggota"],
                   hud=render_template("_fw_hud.html", **k), isi=render_template("_fw_isi.html", **k))


@app.route("/firewall")
def fw_gerbang():
    return render_template("fw_gerbang.html", sedang=session.get("fwm"), progres=_progres_fw())


@app.route("/firewall/peta")
def fw_peta():
    progres = _progres_fw()
    simpul = firewall.peta(progres)
    sedang = session.get("fwm")
    # posisi bidak: level terbuka pertama yang belum lulus (atau level terakhir kalau semua sudah lulus)
    posisi = next((s["no"] - 1 for s in simpul if s["status"] == "terbuka"), len(simpul) - 1)
    return render_template("fw_peta.html", simpul=simpul, progres=progres, posisi=posisi,
                           baru=session.pop("fw_baru", None), tokoh_bidak=(sedang or {}).get("tk", "perisai"),
                           total=firewall.total_progres(progres), tamat=firewall.tamat(progres),
                           level_fw={lv["id"]: lv for lv in firewall.LEVEL}, sedang=sedang)


@app.route("/firewall/tokoh/<level_id>")
def fw_tokoh(level_id):
    lv = firewall.cari_level(level_id)
    if not lv:
        abort(404)
    if not firewall.terbuka(_progres_fw(), level_id):
        flash("Level itu masih terkunci. Selesaikan level sebelumnya dulu.")
        return redirect(url_for("fw_peta"))
    jatah = {tk: firewall.jatah_kemampuan(tk, level_id) for tk in firewall.TOKOH}
    return render_template("fw_tokoh.html", lv=lv, tokoh=firewall.TOKOH, jatah=jatah)


@app.route("/firewall/mulai", methods=["POST"])
def fw_mulai():
    state = firewall.mulai(request.form.get("level", ""), request.form.get("tokoh", ""), _progres_fw())
    if not state:
        flash("Pilih tokoh dan level yang sudah terbuka.")
        return redirect(url_for("fw_peta"))
    session["fwm"] = state
    logger.tulis_log(pseudonim(), "fw-mulai", f"level={state['lv']} tokoh={state['tk']}")
    return redirect(url_for("fw_main"))


@app.route("/firewall/main")
def fw_main():
    state = session.get("fwm")
    if not state:
        return redirect(url_for("fw_peta"))
    if state["fase"] == "selesai":
        return redirect(url_for("fw_hasil"))
    return render_template("fw_main.html", **_konteks_fw(state))


@app.route("/firewall/kemampuan", methods=["POST"])
def fw_kemampuan():
    state = session.get("fwm")
    efek = None
    if state:
        skor_lama = state["skor"]
        jenis = firewall.pakai_kemampuan(state)
        if jenis:
            session["fwm"] = state
            efek = {"jenis": jenis, "skor_lama": skor_lama, "skor": state["skor"], "nyawa": state["nyawa"]}
            logger.tulis_log(pseudonim(), "fw-kemampuan", f"level={state['lv']} tokoh={state['tk']} efek={jenis}")
    return _balas_fw(state, efek)


@app.route("/firewall/jawab", methods=["POST"])
def fw_jawab():
    state = session.get("fwm")
    pilihan = request.form.get("pilihan", "")
    efek = None
    if state and pilihan.isdigit():
        hasil = firewall.jawab(state, int(pilihan))
        if hasil:
            session["fwm"] = state
            efek = {"jenis": "jawab", "tepat": hasil["tepat"], "perisai": hasil["perisai"], "telat": hasil["telat"],
                    "poin": hasil["poin"], "skor_lama": hasil["skor_lama"], "skor": state["skor"], "nyawa": state["nyawa"]}
            logger.tulis_log(pseudonim(), "fw-jawab", f"level={state['lv']} no={hasil['no']} tepat={int(hasil['tepat'])} "
                             f"perisai={int(hasil['perisai'])} detik={hasil['detik']} telat={int(hasil['telat'])}")
    return _balas_fw(state, efek)


@app.route("/firewall/lanjut", methods=["POST"])
def fw_lanjut():
    state = session.get("fwm")
    efek = None
    if state and firewall.lanjut(state):
        session["fwm"] = state
        efek = {"jenis": "lanjut"}
        if state["fase"] == "selesai":
            progres = _progres_fw()
            if firewall.simpan_progres(progres, state):
                berikut = firewall.level_berikutnya(state["lv"])
                if berikut:
                    session["fw_baru"] = firewall.URUTAN.index(berikut)  # peta menganimasikan bidak ke level baru
            session["fw"] = progres
            logger.tulis_log(pseudonim(), "fw-selesai", f"level={state['lv']} lulus={int(firewall.lulus(state))} "
                             f"skor={firewall.skor_akhir(state)}")
    return _balas_fw(state, efek)


@app.route("/firewall/hasil")
def fw_hasil():
    state = session.get("fwm")
    if not state:
        return redirect(url_for("fw_peta"))
    if state["fase"] != "selesai":
        return redirect(url_for("fw_main"))
    progres = _progres_fw()
    berikut = firewall.level_berikutnya(state["lv"])
    return render_template("fw_hasil.html", r=firewall.rekap(state), state=state, tk=firewall.TOKOH[state["tk"]],
                           berikut=firewall.cari_level(berikut) if berikut else None, progres=progres,
                           total=firewall.total_progres(progres), tamat=firewall.tamat(progres),
                           kirim=session.get("fw_kirim"),
                           semua_flag=[lv["flag"] for lv in firewall.LEVEL if lv["id"] in progres])


@app.route("/firewall/papan", methods=["POST"])
def fw_papan():
    """Masukkan skor total Human Firewall ke papan skor (sekali, setelah keempat level lulus)."""
    progres = _progres_fw()
    if firewall.tamat(progres) and not session.get("fw_kirim"):
        total = firewall.total_progres(progres)
        nama, peringkat = papan_skor.tambah(request.form.get("nama", ""), total, len(progres), len(firewall.URUTAN),
                                            "tamat", jenis="firewall")
        session["fw_kirim"] = {"nama": nama, "peringkat": peringkat}
        logger.tulis_log(pseudonim(), "fw-papan", f"skor={total} peringkat={peringkat}")  # nama tidak dicatat
    return redirect(url_for("fw_hasil") + "#papan")


@app.route("/firewall/papan-skor")
def fw_papan_skor():
    return render_template("game_papan.html", baris=papan_skor.teratas(10, "firewall"), jenis="firewall",
                           layar=request.args.get("layar") == "1")


@app.route("/firewall/reset", methods=["POST"])
def fw_reset():
    """Untuk stand: hapus progres game ini saja supaya pengunjung berikutnya mulai dari level pertama."""
    for k in ("fw", "fwm", "fw_kirim", "fw_baru"):
        session.pop(k, None)
    logger.tulis_log(pseudonim(), "fw-reset", "")
    return redirect(url_for("fw_gerbang"))


# ---------- Admin ----------
# Login dan pengamanan ada di backend/admin.py, statistik di backend/statistik.py.
# Pengunjung tidak punya akun. Semua halaman /admin diperiksa di server lewat perlu_admin.

def perlu_admin(fungsi):
    @wraps(fungsi)
    def bungkus(*args, **kwargs):
        if not admin.aktif(session):
            if request.method == "POST":
                abort(403)
            return redirect(url_for("admin_masuk"))
        return fungsi(*args, **kwargs)
    return bungkus


NAMA_PAPAN = {"detektif": "Detektif Website", "firewall": "Human Firewall Challenge"}


@app.route("/admin/masuk", methods=["GET", "POST"])
def admin_masuk():
    if admin.aktif(session):
        return redirect(url_for("admin_dasbor"))
    galat, kode = None, 200
    alamat = request.remote_addr or "?"
    if request.method == "POST":
        sisa = admin.terkunci(alamat)
        if sisa:
            galat, kode = f"Terlalu banyak percobaan yang salah. Coba lagi dalam {math.ceil(sisa / 60)} menit.", 429
        elif not admin.sudah_diatur():
            galat = "Password admin belum diatur di server."
        elif admin.cek_password(request.form.get("password", "")):
            admin.bersihkan_gagal(alamat)
            session["csrf"] = secrets.token_hex(16)  # token baru setelah login
            admin.masuk(session)
            logger.tulis_log(pseudonim(), "admin-masuk", "")
            return redirect(url_for("admin_dasbor"))
        else:
            admin.catat_gagal(alamat)
            logger.tulis_log(pseudonim(), "admin-gagal", "")  # password tidak pernah dicatat
            galat, kode = "Password salah.", 401
    return render_template("admin_masuk.html", galat=galat, diatur=admin.sudah_diatur()), kode


@app.route("/admin/keluar", methods=["POST"])
def admin_keluar():
    admin.keluar(session)
    return redirect(url_for("beranda"))


@app.route("/admin")
@perlu_admin
def admin_dasbor():
    baris_log = logger.baca_log()
    return render_template("admin.html", st=statistik.ringkas(baris_log), nama_papan=NAMA_PAPAN,
                           papan={j: papan_skor.teratas(100, j) for j in papan_skor.JENIS},
                           jumlah={j: papan_skor.jumlah(j) for j in papan_skor.JENIS},
                           log_izin=logger.izin_log(), log_hash=logger.hash_log(), log_baris=len(baris_log),
                           peringatan=[p for p in (admin.peringatan_izin(),) if p])


@app.route("/admin/papan/<jenis>/reset", methods=["POST"])
@perlu_admin
def admin_reset_papan(jenis):
    if jenis not in papan_skor.JENIS:
        abort(404)
    if request.form.get("yakin") != "ya":
        flash("Centang dulu konfirmasinya sebelum mengosongkan papan skor.")
    else:
        cadangan = papan_skor.reset(jenis)
        logger.tulis_log(pseudonim(), "admin-reset-papan", f"jenis={jenis}")
        flash(f"Papan skor {NAMA_PAPAN[jenis]} dikosongkan. Cadangan: linux/data/cadangan/{cadangan}")
    return redirect(url_for("admin_dasbor") + "#papan-" + jenis)


@app.route("/admin/papan/<jenis>/hapus", methods=["POST"])
@perlu_admin
def admin_hapus_skor(jenis):
    if jenis not in papan_skor.JENIS:
        abort(404)
    baris, skor = request.form.get("baris", ""), request.form.get("skor", "")
    if baris.isdigit() and skor.isdigit() and papan_skor.hapus(jenis, int(baris), request.form.get("nama", ""), int(skor)):
        logger.tulis_log(pseudonim(), "admin-hapus-skor", f"jenis={jenis} skor={skor}")
        flash("Satu skor dihapus.")
    else:
        flash("Skor itu tidak ditemukan. Mungkin papan skor sudah berubah, muat ulang halaman ini.")
    return redirect(url_for("admin_dasbor") + "#papan-" + jenis)


@app.route("/admin/log/unduh")
@perlu_admin
def admin_unduh_log():
    logger.tulis_log(pseudonim(), "admin-unduh-log", "")
    logger.siapkan_log()
    return send_file(logger.LOG_FILE, mimetype="text/plain", as_attachment=True,
                     download_name=f"aktivitas-yulab-{time.strftime('%Y%m%d-%H%M')}.log", max_age=0)


@app.route("/admin/log/kosongkan", methods=["POST"])
@perlu_admin
def admin_kosongkan_log():
    if request.form.get("yakin") != "ya":
        flash("Centang dulu konfirmasinya sebelum mengosongkan log.")
    else:
        arsip = logger.arsipkan_log()
        logger.tulis_log(pseudonim(), "admin-kosongkan-log", "")
        flash(f"Log dikosongkan. Isi lamanya dipindahkan ke linux/logs/arsip/{arsip}")
    return redirect(url_for("admin_dasbor") + "#log")


@app.route("/tentang")
def tentang():
    return render_template("tentang.html")


@app.route("/tim")
def tim():
    return render_template("tim.html", tim=TIM)


@app.route("/favicon.ico")
def favicon():
    # Browser selalu meminta /favicon.ico di akar website, jadi file logonya dikirim dari sini.
    return send_from_directory(os.path.join(app.static_folder, "img", "logo"), "favicon.ico",
                               mimetype="image/vnd.microsoft.icon", max_age=86400)


# ---------- Mode layar stand ----------
# Halaman untuk TV atau laptop di meja stand: QR code, statistik hari ini, dan dua papan skor bergantian
# (diputar oleh JavaScript di stand.html). Halaman dimuat ulang otomatis supaya angkanya selalu baru.
# Isinya hanya angka gabungan dan nama tampilan papan skor yang memang sudah publik, jadi tidak perlu login.

@app.route("/stand")
def stand():
    hari_ini = time.strftime("%Y-%m-%d")
    st = statistik.ringkas([b for b in logger.baca_log() if b.startswith(hari_ini)])
    nama_bab = {b["id"]: b["judul"].split(":")[0] for b in ide.BAB}
    bab_lemah = [(nama_bab.get(i, i), n) for i, n in st["bab_lemah"][:3]]
    return render_template("stand.html", st=st, bab_lemah=bab_lemah,
                           papan_detektif=papan_skor.teratas(5, "detektif"), papan_firewall=papan_skor.teratas(5, "firewall"),
                           alamat=request.host, tanggal=time.strftime("%d-%m-%Y"))


# ---------- Aplikasi Android (PWA) ----------
# Website bisa diinstal di HP seperti aplikasi. Butuh 3 hal:
#   1. manifest  : nama, ikon, dan warna aplikasi (dibaca Chrome saat menawarkan "Instal aplikasi")
#   2. service worker (frontend/static/js/sw.js) : menampilkan halaman offline kalau internet putus
#   3. HTTPS     : syarat dari browser (website di server sudah HTTPS)
# Isi aplikasi tetap website ini, jadi setiap update-yulab, aplikasinya ikut berubah.

@app.route("/manifest.webmanifest")
def manifest():
    ikon = lambda nama: url_for("static", filename="img/logo/" + nama)
    data = {
        "id": "/",
        "name": "YuLab: Cybersecurity for Humans",
        "short_name": "YuLab",
        "description": "Belajar mengenali penipuan online lewat kuis, materi, dan game.",
        "lang": "id",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",          # tampil penuh tanpa kolom alamat browser
        "background_color": "#081416",    # warna layar pembuka saat aplikasi dibuka
        "theme_color": "#081416",
        "categories": ["education"],
        "icons": [
            {"src": ikon("ikon-192.png"), "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": ikon("ikon-512.png"), "sizes": "512x512", "type": "image/png", "purpose": "any"},
            # maskable: logo berada di tengah, aman dipotong bulat atau kotak oleh launcher Android
            {"src": ikon("ikon-maskable-512.png"), "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        # pintasan saat ikon aplikasi ditekan lama
        "shortcuts": [
            {"name": "Kuis awal", "url": url_for("kuis_awal"), "icons": [{"src": ikon("ikon-192.png"), "sizes": "192x192"}]},
            {"name": "Human Firewall Challenge", "url": url_for("fw_gerbang"), "icons": [{"src": ikon("ikon-192.png"), "sizes": "192x192"}]},
            {"name": "Detektif Website", "url": url_for("game_awal"), "icons": [{"src": ikon("ikon-192.png"), "sizes": "192x192"}]},
        ],
    }
    resp = jsonify(data)
    resp.mimetype = "application/manifest+json"
    return resp


@app.route("/sw.js")
def service_worker():
    # Disajikan dari akar website (bukan /static/) supaya service worker berlaku untuk semua halaman.
    resp = send_from_directory(os.path.join(app.static_folder, "js"), "sw.js", mimetype="application/javascript", max_age=0)
    resp.headers["Cache-Control"] = "no-cache"  # versi baru langsung terpakai setelah update
    return resp


@app.route("/offline")
def offline():
    # Disimpan service worker saat aplikasi dipasang, lalu ditampilkan kalau internet putus.
    return render_template("offline.html")


@app.errorhandler(413)
def terlalu_besar(e):
    return "Foto terlalu besar. Maksimal 2 MB.", 413


@app.errorhandler(404)
def tidak_ada(e):
    return render_template("tentang.html", hilang=True), 404
