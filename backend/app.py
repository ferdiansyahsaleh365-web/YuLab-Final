# backend/app.py
# Tim Back End: server dan halaman (Flask).
# Jalankan dari folder utama:  python3 run.py   lalu buka http://127.0.0.1:5000

import math
import os
import re
import secrets
import threading
import time
from collections import defaultdict, deque
from functools import wraps

from markupsafe import Markup
from flask import Flask, render_template, request, session, redirect, url_for, abort, flash, jsonify, send_file, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

import ide
from backend import admin, analisis as skor_pesan, firewall, game, konfigurasi, pembatas, statistik, tools_api
from ide.game import JENIS_TANDA, KEPUTUSAN, LEVEL, TEKA_TEKI
from linux import logger, masukan, papan_skor, terminal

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
     "desk": "Cari tanda bahaya, pola penipuan, dan tautan berisiko di sebuah pesan, lengkap dengan skor 0 sampai 100."},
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


@app.template_filter("angka")
def format_angka(n):
    """1499000 -> 1.499.000 (pemisah ribuan gaya Indonesia)."""
    return f"{int(n):,}".replace(",", ".")


@app.template_filter("desimal")
def format_desimal(n):
    """4.3 -> 4,3 (koma desimal gaya Indonesia). None -> tanda strip."""
    return "-" if n is None else str(n).replace(".", ",")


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
            "panggilan": session.get("panggilan", ""),
            "admin_aktif": "admin" in session and admin.aktif(session)}


@app.before_request
def cek_csrf():
    """Semua permintaan yang mengubah data wajib membawa token CSRF."""
    if request.method == "POST":
        token = session.get("csrf", "")
        kiriman = request.form.get("_t", "") or request.headers.get("X-CSRF-Token", "")
        if not token or not secrets.compare_digest(token, kiriman):
            abort(400)


@app.before_request
def buang_data_kuis_lama():
    """Fitur kuis sudah dihapus. Data kuis dari kunjungan sebelum update dibuang dari session."""
    for kunci in ("diag", "skor", "kuis_kunci", "mulai"):
        if kunci in session:
            session.pop(kunci)


@app.after_request
def header_aman(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.path.startswith("/admin"):
        resp.headers["Cache-Control"] = "no-store"  # halaman admin tidak disimpan di cache browser
    return resp


# ---------- Halaman ----------

@app.route("/")
def beranda():
    return render_template("index.html", bab_list=ide.BAB)


@app.route("/materi/<bab_id>")
def materi(bab_id):
    bab = cari_bab(bab_id)
    idx = ide.BAB.index(bab)
    sebelum = ide.BAB[idx - 1] if idx > 0 else None
    sesudah = ide.BAB[idx + 1] if idx < len(ide.BAB) - 1 else None
    # kasus Detektif Website yang memakai bab ini (tampil di kotak "Praktikkan di game")
    kasus = [t["judul"] for t in TEKA_TEKI if any(m[0] == bab_id for m in t["materi"])]
    return render_template("materi.html", bab=bab, sebelum=sebelum, sesudah=sesudah,
                           nomor=idx + 1, total=len(ide.BAB), kasus=kasus)


@app.route("/kuis-awal")
@app.route("/kuis-akhir")
@app.route("/hasil")
@app.route("/kuis/<path:lama>")
def alamat_lama(lama=None):
    """Fitur kuis sudah dihapus (belajar sekarang lewat game simulasi). Alamat lamanya diarahkan ke game."""
    return redirect(url_for("game_awal"))


# halaman akhir game tempat form penilaian berada: nilai asal -> nama rute
ASAL_NILAI = {"detektif": "game_selesai", "firewall": "fw_hasil"}


@app.route("/nilai", methods=["POST"])
def nilai_kejelasan():
    """Penilaian kejelasan (1 sampai 5) di akhir game, untuk user testing. Hanya angka dan nama game yang dicatat."""
    angka, asal = request.form.get("kejelasan", ""), request.form.get("asal", "")
    if asal not in ASAL_NILAI:
        return redirect(url_for("game_awal"))
    if angka in ("1", "2", "3", "4", "5") and not session.get("dinilai"):
        session["dinilai"] = True
        logger.tulis_log(pseudonim(), "penilaian", f"kejelasan={angka} game={asal}")
        flash("Terima kasih atas penilaianmu.")
    return redirect(url_for(ASAL_NILAI[asal]) + "#nilai")


# ---------- Masukan pengunjung ----------
# Rating 1-5, bagian yang dinilai, dan saran opsional. Disimpan di linux/data/masukan.csv (linux/masukan.py).
# Publik hanya melihat rata-rata; isi saran hanya bisa dibaca admin. Sekali per sesi, dan dibatasi per alamat IP.
BATAS_MASUKAN_IP = (10, 600)   # maksimal 10 masukan per 10 menit dari satu alamat IP (stand bisa berbagi Wi-Fi)
_masukan_ip = defaultdict(deque)
_kunci_masukan = threading.Lock()


def _boleh_kirim_masukan(alamat, sekarang=None):
    t = time.monotonic() if sekarang is None else sekarang
    jumlah, rentang = BATAS_MASUKAN_IP
    with _kunci_masukan:
        if len(_masukan_ip) > 5000:   # jaga memori
            _masukan_ip.clear()
        antrean = _masukan_ip[alamat]
        while antrean and t - antrean[0] > rentang:
            antrean.popleft()
        if len(antrean) >= jumlah:
            return False
        antrean.append(t)
        return True


@app.route("/masukan", methods=["GET", "POST"])
def halaman_masukan():
    galat, kode = None, 200
    if request.method == "POST":
        bintang, bagian = request.form.get("bintang", ""), request.form.get("bagian", "")
        if request.form.get("situs"):          # kolom jebakan bot (tidak terlihat oleh manusia)
            return redirect(url_for("halaman_masukan"))
        if session.get("masukan"):
            galat, kode = "Kamu sudah mengirim masukan. Terima kasih!", 409
        elif bintang not in ("1", "2", "3", "4", "5") or bagian not in masukan.BAGIAN:
            galat, kode = "Pilih jumlah bintang dan bagian yang dinilai dulu.", 400
        elif not _boleh_kirim_masukan(request.remote_addr or "?"):
            galat, kode = "Terlalu banyak masukan dari jaringan ini. Coba lagi beberapa menit lagi.", 429
        else:
            masukan.tambah(bintang, bagian, request.form.get("saran", ""))
            session["masukan"] = True
            logger.tulis_log(pseudonim(), "masukan", f"bintang={bintang} bagian={bagian}")  # isi saran tidak dicatat di log
            flash("Terima kasih! Masukanmu sudah kami terima.")
            return redirect(url_for("halaman_masukan"))
    return render_template("masukan.html", ringkas=masukan.ringkasan(), bagian=masukan.BAGIAN, galat=galat,
                           sudah=bool(session.get("masukan")), maks=masukan.MAKS_SARAN,
                           awal=request.form.get("bagian") or request.args.get("bagian", ""),
                           saran=request.form.get("saran", "")[:masukan.MAKS_SARAN] if galat else ""), kode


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
    # pengunjung hanya melihat log miliknya sendiri, admin yang sedang login melihat semua
    return {"output": terminal.jalankan(baris, pseudonim(), admin=admin.aktif(session))}


# ---------- Game "Detektif Website" ----------
# Logika ada di backend/game.py, isi teka-teki di ide/game/teka_teki.py, papan skor di linux/papan_skor.py.

def _materi_teka(teka):
    """Tautan sub-bab materi yang terkait teka-teki (tampil setelah menjawab)."""
    hasil = []
    for bab_id, sub in teka["materi"]:
        bab = cari_bab(bab_id)
        hasil.append({"url": url_for("materi", bab_id=bab_id) + f"#sub{sub + 1}", "judul": bab["sub"][sub]["judul"]})
    return hasil


def _state_game():
    """Permainan yang sedang berjalan. Permainan dari versi game lama (sebelum update) dibuang."""
    state = session.get("game")
    if state is not None and not game.sah(state):
        session.pop("game")
        return None
    return state


def _game_berjalan():
    """Permainan yang belum selesai milik pengunjung ini: (state, aktif)."""
    state = _state_game()
    return state, bool(state) and state["fase"] != "selesai"


@app.route("/game")
def game_awal():
    """Halaman depan: pembuka dan tombol Mulai Permainan. Level, cara bermain, dan aturan poin ada di dua langkah berikutnya."""
    state, aktif = _game_berjalan()
    return render_template("game.html", aktif=aktif, state=state, info_level=LEVEL, nyawa=game.NYAWA_AWAL)


@app.route("/game/level")
def game_level():
    """Langkah 1 Mulai Permainan: pilih level awal."""
    state, aktif = _game_berjalan()
    return render_template("game_level.html", level=game.ringkasan_level(), aktif=aktif, state=state, info_level=LEVEL)


@app.route("/game/panduan")
def game_panduan():
    """Langkah 2 Mulai Permainan: cara bermain dan aturan poin, untuk level yang dipilih di langkah 1."""
    pilihan = next((lv for lv in game.ringkasan_level() if lv["id"] == request.args.get("level", "")), None)
    if not pilihan:
        flash("Pilih level dulu sebelum mulai.")
        return redirect(url_for("game_level"))
    state, aktif = _game_berjalan()
    return render_template("game_panduan.html", pilihan=pilihan, aktif=aktif, keputusan=KEPUTUSAN, info_level=LEVEL,
                           bonus_teliti=game.BONUS_TELITI, bonus_cepat=game.BONUS_CEPAT,
                           nyawa=game.NYAWA_AWAL, pangkat=game.PANGKAT)


@app.route("/game/mulai", methods=["POST"])
def game_mulai():
    state = game.mulai(request.form.get("level", ""))
    if not state:
        flash("Pilih level dulu sebelum mulai.")
        return redirect(url_for("game_level"))
    session["game"] = state
    logger.tulis_log(pseudonim(), "game-mulai", f"level={state['level']} teka={len(state['urutan'])}")
    return redirect(url_for("game_main"))


@app.route("/game/main")
def game_main():
    state = _state_game()
    if not state:
        return redirect(url_for("game_awal"))
    if state["fase"] == "selesai":
        return redirect(url_for("game_selesai"))
    teka = game.teka_sekarang(state)
    hasil = state["terakhir"]
    bagian = game.semua_bagian(teka)
    tanda = dict(hasil["tanda"]) if hasil else {}
    # setelah menjawab: status tiap bagian (ketemu, setengah, terlewat, salah, wajar) untuk ditandai di website tiruan
    status = {b["id"]: game.status_bagian(b, tanda, hasil["wajar"]) for b in bagian} if hasil else {}
    return render_template("game_main.html", state=state, teka=teka, t=game.tampilan(teka), level=LEVEL[teka["level"]],
                           keputusan=KEPUTUSAN, jenis_tanda=JENIS_TANDA, hasil=hasil, materi=_materi_teka(teka),
                           lanjut_ada=game.masih_lanjut(state), nyawa_awal=game.NYAWA_AWAL,
                           status=status, tanda=tanda, wajar=set(hasil["wajar"]) if hasil else set(),
                           jenis_bagian={b["id"]: b["jenis"] for b in bagian},
                           daftar_bukti=[b for b in bagian if status.get(b["id"]) not in (None, "", "wajar")],
                           nama_alat=[a_["nama"] for a_ in teka["alat"]],
                           detik=game.detik_berjalan(state), bonus=game.info_bonus(game.detik_berjalan(state)),
                           bonus_cepat=game.BONUS_CEPAT)


@app.route("/game/alat", methods=["POST"])
def game_alat():
    """Pakai satu alat dari kotak alat tersembunyi (gratis, hanya satu per kasus).
    Dari detektif.js (header X-Game: 1) dibalas JSON, tanpa JavaScript diarahkan kembali ke halaman main."""
    state = _state_game()
    nomor = request.form.get("nomor", "")
    ok = False
    if state and nomor.isdigit():
        nomor = int(nomor)
        ok = game.pakai_alat(state, nomor)
        if ok:
            session["game"] = state
    if request.headers.get("X-Game") != "1":
        return redirect(url_for("game_main") + "#petunjuk")
    if not ok:
        return jsonify(ok=False, dipakai=state["alat"] if state else None), 400
    a_ = game.teka_sekarang(state)["alat"][nomor]
    return jsonify(ok=True, nomor=nomor, nama=a_["nama"], isi=a_["isi"])


@app.route("/game/jawab", methods=["POST"])
def game_jawab():
    state = _state_game()
    if state:
        telur = request.form.get("telur", "")
        hasil = game.jawab(state, request.form.get("keputusan", ""), request.form.getlist("tanda")[:80],
                           int(telur) if telur.isdigit() else None)
        if hasil:
            session["game"] = state
            logger.tulis_log(pseudonim(), "game-jawab", f"id={hasil['id']} tepat={int(hasil['tepat'])} nyaris={int(hasil['nyaris'])} "
                                                       f"poin={hasil['poin']} alat={0 if state['alat'] is None else 1} "
                                                       f"bukti={hasil['ketemu']}/{hasil['jumlah_bukti']} alasan={hasil['penuh']} "
                                                       f"salah={hasil['salah']} detik={hasil['detik']}")
    return redirect(url_for("game_main") + "#vonis")


@app.route("/game/lanjut", methods=["POST"])
def game_lanjut():
    state = _state_game()
    if state and game.lanjut(state):
        session["game"] = state
        if state["fase"] == "selesai":
            rek = game.rekap(state)
            logger.tulis_log(pseudonim(), "game-selesai", f"level={state['level']} skor={rek['skor']} "
                                                         f"benar={rek['benar']}/{rek['total']} nyawa={rek['nyawa']} "
                                                         f"bukti={rek['bukti_ketemu']}/{rek['bukti_total']}")
            return redirect(url_for("game_selesai"))
    return redirect(url_for("game_main"))


@app.route("/game/selesai")
def game_selesai():
    state = _state_game()
    if not state:
        return redirect(url_for("game_awal"))
    if state["fase"] != "selesai":
        return redirect(url_for("game_main"))
    return render_template("game_selesai.html", state=state, rekap=game.rekap(state), flag=game.flag_didapat(state),
                           dinilai=session.get("dinilai", False))


@app.route("/game/papan", methods=["POST"])
def game_papan():
    """Masukkan skor game yang sudah selesai ke papan skor (sekali per permainan)."""
    state = _state_game()
    if state and state["fase"] == "selesai" and not state["dikirim"]:
        rek = game.rekap(state)
        nama, peringkat = papan_skor.tambah(request.form.get("nama", ""), rek["skor"], rek["benar"], rek["total"], state["level"])
        state.update(dikirim=True, nama_papan=nama, peringkat=peringkat)
        session["game"] = state
        if not nama.startswith("Anonim-"):
            session["panggilan"] = nama  # dipakai lagi sebagai nama di kartu story dan papan skor berikutnya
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
                           kirim=session.get("fw_kirim"), dinilai=session.get("dinilai", False),
                           nyawa_awal=firewall.NYAWA_AWAL, jumlah_level=len(firewall.URUTAN),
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
        if not nama.startswith("Anonim-"):
            session["panggilan"] = nama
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
NAMA_KASUS = {t["id"]: t["judul"] for t in TEKA_TEKI}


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


def _tampil_admin(template, **data):
    """Halaman panel admin (tata letak base_admin.html) beserta peringatan keamanan bila ada."""
    return render_template(template, peringatan=[p for p in (admin.peringatan_izin(),) if p], **data)


@app.route("/admin")
@perlu_admin
def admin_dasbor():
    return _tampil_admin("admin.html", st=statistik.ringkas(logger.baca_log()), nama_kasus=NAMA_KASUS,
                         masukan=masukan.ringkasan())


@app.route("/admin/papan")
@perlu_admin
def admin_papan():
    return _tampil_admin("admin_papan.html", nama_papan=NAMA_PAPAN,
                         papan={j: papan_skor.teratas(100, j) for j in papan_skor.JENIS},
                         jumlah={j: papan_skor.jumlah(j) for j in papan_skor.JENIS})


def _pecah_log(baris):
    kolom = baris.split(" | ", 3) + ["", "", "", ""]
    return {"waktu": kolom[0], "pid": kolom[1], "aksi": kolom[2], "detail": kolom[3]}


@app.route("/admin/log")
@perlu_admin
def admin_log():
    baris_log = logger.baca_log()
    cari = request.args.get("cari", "").strip()[:40]
    cocok = [b for b in baris_log if cari.lower() in b.lower()] if cari else baris_log
    return _tampil_admin("admin_log.html", log_izin=logger.izin_log(), log_hash=logger.hash_log(), log_baris=len(baris_log),
                         cari=cari, terbaru=[_pecah_log(b) for b in reversed(cocok[-200:])])


@app.route("/admin/masukan")
@perlu_admin
def admin_masukan():
    daftar = masukan.semua()
    pilih = request.args.get("bagian", "")
    tampil = [m for m in daftar if m["bagian"] == pilih] if pilih in masukan.BAGIAN else daftar
    if request.args.get("saran") == "ada":
        tampil = [m for m in tampil if m["saran"]]
    return _tampil_admin("admin_masukan.html", ringkas=masukan.ringkasan(daftar), daftar=tampil[:300], jumlah_tampil=len(tampil),
                         bagian=masukan.BAGIAN, pilih=pilih if pilih in masukan.BAGIAN else "", hanya_saran=request.args.get("saran") == "ada")


@app.route("/admin/masukan/hapus", methods=["POST"])
@perlu_admin
def admin_hapus_masukan():
    baris = request.form.get("baris", "")
    if baris.isdigit() and masukan.hapus(int(baris), request.form.get("tanggal", "")):
        logger.tulis_log(pseudonim(), "admin-hapus-masukan", "")
        flash("Satu masukan dihapus.")
    else:
        flash("Masukan itu tidak ditemukan. Muat ulang halaman ini.")
    return redirect(url_for("admin_masukan"))


@app.route("/admin/masukan/unduh")
@perlu_admin
def admin_unduh_masukan():
    logger.tulis_log(pseudonim(), "admin-unduh-masukan", "")
    masukan.siapkan()
    return send_file(masukan.FILE, mimetype="text/csv", as_attachment=True,
                     download_name=f"masukan-yulab-{time.strftime('%Y%m%d-%H%M')}.csv", max_age=0)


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
    return redirect(url_for("admin_papan") + "#papan-" + jenis)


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
    return redirect(url_for("admin_papan") + "#papan-" + jenis)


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
    return redirect(url_for("admin_log"))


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
    # kasus Detektif Website yang paling sering membuat pengunjung tertipu hari ini
    kasus_keliru = [(NAMA_KASUS.get(i, i), n) for i, n in st["kasus_keliru"][:3]]
    return render_template("stand.html", st=st, kasus_keliru=kasus_keliru,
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
        "description": "Belajar mengenali penipuan online lewat game simulasi dan materi.",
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
            {"name": "Detektif Website", "url": url_for("game_awal"), "icons": [{"src": ikon("ikon-192.png"), "sizes": "192x192"}]},
            {"name": "Human Firewall Challenge", "url": url_for("fw_gerbang"), "icons": [{"src": ikon("ikon-192.png"), "sizes": "192x192"}]},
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
