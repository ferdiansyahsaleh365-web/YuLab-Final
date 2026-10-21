# backend/app.py
# Tim Back End: server dan halaman (Flask).
# Jalankan dari folder utama:  python3 run.py   lalu buka http://127.0.0.1:5000

import os
import re
import secrets
import time

from markupsafe import Markup
from flask import Flask, render_template, request, session, redirect, url_for, abort, flash
from werkzeug.middleware.proxy_fix import ProxyFix

import ide
from backend import analisis as skor_pesan, diagnostik, konfigurasi, pembatas, tools_api
from linux import logger, terminal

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
            "punya_hasil": "diag" in session, "panggilan": session.get("panggilan", "")}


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
    return resp


# ---------- Halaman ----------

def _status_bab():
    """Status tiap bab (lemah/sedang/cukup) dari kuis awal, kosong kalau pengunjung belum mengerjakannya."""
    diag = session.get("diag")
    if not diag:
        return {}
    kini = diagnostik.persen_sekarang(diag, session.get("skor", {}))
    return {bid: diagnostik.status(p) for bid, p in kini.items()}


@app.route("/")
def beranda():
    return render_template("index.html", bab_list=ide.BAB, skor=session.get("skor", {}), status_bab=_status_bab())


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


@app.route("/kuis/<bab_id>", methods=["GET", "POST"])
def kuis(bab_id):
    """Kuis bab (10 soal). Setelah belajar, ini berfungsi sebagai kuis ulang dan dibandingkan dengan skor awal."""
    bab = cari_bab(bab_id)
    diag = session.get("diag")
    hasil = None
    benar = 0
    banding = None
    if request.method == "POST":
        hasil, benar = nilai(bab["kuis"], request.form, "q")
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
    return render_template("kuis.html", judul="Kuis: " + bab["judul"], soal=bab["kuis"],
                           aksi=url_for("kuis", bab_id=bab_id), hasil=hasil, benar=benar, banding=banding,
                           kembali=url_for("materi", bab_id=bab_id), lanjut=lanjut,
                           selesai=url_for("hasil") if diag else url_for("beranda"))


@app.route("/kuis-awal", methods=["GET", "POST"])
def kuis_awal():
    """Kuis diagnostik: 21 soal bernalar dari semua bab. Hasilnya menentukan materi yang disarankan."""
    if request.method == "POST":
        diag = diagnostik.nilai_diagnostik(request.form)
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
    return render_template("kuis.html", judul="Kuis Awal", soal=ide.DIAGNOSTIK, aksi=url_for("kuis_awal"),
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


@app.route("/tentang")
def tentang():
    return render_template("tentang.html")


@app.route("/tim")
def tim():
    return render_template("tim.html", tim=TIM)


@app.errorhandler(413)
def terlalu_besar(e):
    return "Foto terlalu besar. Maksimal 2 MB.", 413


@app.errorhandler(404)
def tidak_ada(e):
    return render_template("tentang.html", hilang=True), 404
