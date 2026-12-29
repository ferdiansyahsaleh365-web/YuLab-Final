#!/usr/bin/env python3
"""Tabel kasus uji Mini PBL (normal, batas, aneh). Jalankan dari folder utama:  python3 uji/kasus_uji_lengkap.py

Setiap kasus memanggil kode program yang sebenarnya, lalu membandingkan hasilnya dengan kolom "Diharapkan".
Kolom "Diharapkan" ditulis dari aturan di kode (skor URL, poin game, aturan nama papan skor, dst), bukan disalin
dari hasil program. Kalau hasil tidak cocok, statusnya GAGAL dan dicatat apa adanya.

Keluaran: uji/hasil-kasus-uji.csv, uji/hasil-kasus-uji.md, dan uji/hasil-kasus-uji.json (dipakai untuk laporan PDF).
Data uji ditulis ke folder sementara, jadi log aktivitas dan papan skor asli (data user testing) tidak tersentuh.
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from linux import logger, papan_skor   # noqa: E402
from backend import admin, akun, analisis, game   # noqa: E402

# semua data uji ke folder sementara
_tmp = tempfile.mkdtemp()
papan_skor.DATA_DIR = _tmp
papan_skor.FILE = os.path.join(_tmp, "papan-skor.csv")
papan_skor.FILE_KUNCI = os.path.join(_tmp, "papan-skor.lock")
logger.LOG_DIR = _tmp
logger.LOG_FILE = os.path.join(_tmp, "aktivitas.log")
akun.FILE_DB = os.path.join(_tmp, "akun.db")
admin.FILE_GAGAL = os.path.join(_tmp, "admin-gagal.json")
os.environ.pop("GOOGLE_CLIENT_ID", None)

from backend.app import app   # noqa: E402  (setelah path data dialihkan)

KASUS = []   # (id, jenis, fitur, masukan, diharapkan, fungsi) ; fungsi() -> (hasil_teks, lulus_bool)


def kasus(kode, jenis, fitur, masukan, diharapkan):
    def hias(fn):
        KASUS.append((kode, jenis, fitur, masukan, diharapkan, fn))
        return fn
    return hias


# ---------------------------------------------------------------- Cek URL (analisis.cek_url)
def _url(u, skor, level):
    def fn():
        s, lv, _ = analisis.cek_url(u)
        return f"skor {s}, {lv}", (s, lv) == (skor, level)
    return fn


for kode, jenis, u, skor, level, ket in [
    ("U01", "Normal", "https://polibatam.ac.id", 0, "RENDAH", "situs resmi, HTTPS, tanpa ciri aneh"),
    ("U02", "Normal", "http://bit.ly/promo-gift", 6, "TINGGI", "tanpa HTTPS +2, link pendek +2, kata promo dan gift +2"),
    ("U03", "Normal", "https://paypa1-login.verify-akun.xyz/secure", 6, "TINGGI",
     "tanda hubung +1, angka mirip huruf +1, TLD .xyz +1, kata login/verify/akun +3"),
    ("U04", "Batas", "https://a-b-c.com", 1, "RENDAH", "skor 1: satu di bawah batas SEDANG (2)"),
    ("U05", "Batas", "http://example.com", 2, "SEDANG", "skor 2: tepat di batas SEDANG"),
    ("U06", "Batas", "http://example.com/login/bonus", 4, "SEDANG", "skor 4: satu di bawah batas TINGGI (5)"),
    ("U07", "Batas", "http://example.com/a.apk", 5, "TINGGI", "skor 5: tepat di batas TINGGI (tanpa HTTPS +2, .apk +3)"),
    ("U08", "Aneh", "", 0, "RENDAH", "URL kosong"),
    ("U09", "Aneh", "     ", 0, "RENDAH", "hanya spasi"),
    ("U10", "Aneh", "http://[::1", 0, "RENDAH", "format IPv6 rusak: tidak boleh error"),
    ("U11", "Aneh", "HTTPS://POLIBATAM.AC.ID", 0, "RENDAH", "huruf kapital semua"),
    ("U12", "Aneh", "xn--pypal-4ve.com", 5, "TINGGI", "tanpa skema, domain punycode (tanpa HTTPS +2, punycode +2, tanda hubung +1)"),
    ("U13", "Aneh", "https://" + "a" * 5000 + ".com", 1, "RENDAH", "URL 5000 karakter: tidak error, URL panjang +1"),
]:
    tampil = "(kosong)" if u == "" else f"(hanya {len(u)} spasi)" if not u.strip() else u if len(u) < 60 else u[:20] + "... (5000 karakter)"
    kasus(kode, jenis, "Cek URL", tampil, f"skor {skor}, {level} ({ket})")(_url(u, skor, level))


@kasus("U14", "Aneh", "Cek URL", "https://рaураl.com (huruf Cyrillic р, а, у, tanpa punycode)",
       "Tidak error. Diketahui: homograf Unicode yang belum di-punycode belum terdeteksi (keterbatasan)")
def _u14():
    s, lv, _ = analisis.cek_url("https://\u0440a\u0443\u0440al.com")
    return f"tidak error, skor {s}, {lv}", True


# ---------------------------------------------------------------- Analisis pesan (analisis.analisis_pesan)
def _pesan(teks, cek):
    def fn():
        h = analisis.analisis_pesan(teks)
        ok, ket = cek(h)
        return f"skor {h['skor']}, {h['level']}{(' ' + ket) if ket else ''}", ok
    return fn


kasus("P01", "Normal", "Analisis pesan", "Pesan hadiah palsu + link bit.ly + minta kode OTP", "level TINGGI")(
    _pesan("SELAMAT! Anda menang hadiah Rp50.000.000. Segera klik bit.ly/hadiah-bca dan kirim kode OTP Anda "
           "sekarang atau hadiah hangus!", lambda h: (h["level"] == "TINGGI", "")))
kasus("P02", "Normal", "Analisis pesan", "Pesan biasa: jadwal kuliah", "skor 0, RENDAH")(
    _pesan("Besok kuliah Pemrograman jam 8 di lab ya", lambda h: (h["skor"] == 0 and h["level"] == "RENDAH", "")))
kasus("P03", "Normal", "Analisis pesan", "Pesan resmi yang MELARANG membagikan kode OTP",
      "RENDAH (kalimat larangan bukan permintaan kode)")(
    _pesan("Jangan berikan kode OTP kepada siapa pun, termasuk pihak bank.", lambda h: (h["level"] == "RENDAH", "")))
kasus("P04", "Batas", "Analisis pesan", "Teks kosong", "skor 0, RENDAH, tidak error")(
    _pesan("", lambda h: (h["skor"] == 0 and h["level"] == "RENDAH", "")))
kasus("P05", "Batas", "Analisis pesan", "5000 huruf 'a' (batas baca 2000 karakter)", "tidak error, RENDAH")(
    _pesan("a" * 5000, lambda h: (h["level"] == "RENDAH", "")))
kasus("P06", "Aneh", "Analisis pesan", "Permintaan OTP disamarkan: 'Kirim k0d3 O T P kamu sekarang'",
      "tetap terdeteksi (bukan RENDAH)")(
    _pesan("Kirim k0d3 O T P kamu sekarang juga ke nomor ini", lambda h: (h["level"] != "RENDAH", "")))
kasus("P07", "Aneh", "Analisis pesan", "Hanya emoji", "tidak error, RENDAH")(
    _pesan("\U0001F600\U0001F600\U0001F600", lambda h: (h["level"] == "RENDAH", "")))
kasus("P08", "Aneh", "Analisis pesan", "Teks mirip SQL injection: ' OR 1=1; DROP TABLE users;--", "tidak error")(
    _pesan("' OR 1=1; DROP TABLE users;--", lambda h: (True, "")))


def _web_pesan(teks):
    c = app.test_client()
    c.get("/")
    with c.session_transaction() as s:
        t = s["csrf"]
    t0 = time.time()
    r = c.post("/tools/analisis-pesan", data={"_t": t, "teks": teks})
    return r, r.get_data(as_text=True), time.time() - t0


@kasus("P09", "Aneh", "Analisis pesan (web)", "<script>alert(1)</script> klik bit.ly/x", "halaman 200, skrip tidak muncul mentah (di-escape)")
def _p09():
    r, h, _ = _web_pesan("<script>alert(1)</script> klik bit.ly/x")
    ok = r.status_code == 200 and "<script>alert(1)</script>" not in h
    return f"HTTP {r.status_code}, skrip mentah {'TIDAK ' if ok else ''}ada di halaman", ok


@kasus("P10", "Aneh", "Analisis pesan (web)", "100.000 karakter lewat formulir", "halaman 200 dan selesai kurang dari 5 detik")
def _p10():
    r, h, dt = _web_pesan("kirim otp " * 10000)
    return f"HTTP {r.status_code}, {dt:.2f} detik", r.status_code == 200 and dt < 5


# ---------------------------------------------------------------- Poin game (game.hitung_poin), level mudah: dasar 100, nilai bukti 20
def _poin(args, total, kunci=None):
    def fn():
        r = game.hitung_poin("mudah", *args)
        return f"total {r['total']} (keputusan {r['keputusan']}, bukti {r['bukti']}, teliti {r['teliti']}, cepat {r['cepat']})", r["total"] == total
    return fn


# argumen: tepat, nyaris, penuh, setengah, salah_tanda, jumlah_bukti, detik
for kode, jenis, args, total, ket in [
    ("G01", "Normal", (True, False, 3, 0, 0, 3, 60), 220, "100 keputusan + 60 bukti + 40 teliti + 20 cepat"),
    ("G02", "Normal", (False, False, 0, 0, 0, 3, 60), 0, "keputusan keliru, tanpa bukti"),
    ("G03", "Normal", (False, True, 0, 0, 0, 3, 60), 50, "nyaris (phishing tertukar penipuan): setengah poin"),
    ("G04", "Batas", (True, False, 0, 0, 0, 3, 90), 120, "detik 90: masih bonus cepat 20%"),
    ("G05", "Batas", (True, False, 0, 0, 0, 3, 91), 110, "detik 91: bonus turun ke 10%"),
    ("G06", "Batas", (True, False, 0, 0, 0, 3, 150), 110, "detik 150: masih bonus 10%"),
    ("G07", "Batas", (True, False, 0, 0, 0, 3, 151), 100, "detik 151: tanpa bonus cepat"),
    ("G08", "Batas", (True, False, 0, 0, 10, 3, 999), 20, "tepat tapi salah tandai 10x: tidak di bawah 20% poin dasar"),
    ("G09", "Aneh", (False, False, 0, 0, 5, 3, 60), 0, "keliru + salah tandai 5x: total tidak negatif"),
]:
    t_, n_, pe_, se_, sa_, jb_, dt_ = args
    uraian = (f"level mudah; keputusan {'tepat' if t_ else 'nyaris' if n_ else 'keliru'}; bukti tepat {pe_} dari {jb_}"
              f"; salah tandai {sa_}; waktu {dt_} detik")
    kasus(kode, jenis, "Poin game", uraian, f"total {total} ({ket})")(_poin(args, total))


@kasus("G10", "Aneh", "Timer game", "jam sistem mundur (sekarang < waktu mulai)", "durasi 0, tidak negatif")
def _g10():
    d = game.detik_berjalan({"t0": 100}, sekarang=50)
    return f"{d} detik", d == 0


@kasus("G11", "Aneh", "Timer game", "kasus dibiarkan 10 jam", "durasi dibatasi 3600 detik")
def _g11():
    d = game.detik_berjalan({"t0": 0}, sekarang=36000)
    return f"{d} detik", d == 3600


# ---------------------------------------------------------------- Papan skor
def _nama(masuk, cek, ket):
    def fn():
        n = papan_skor.bersihkan_nama(masuk)
        return repr(n), cek(n)
    return fn


kasus("S01", "Normal", "Nama papan skor", "Budi", "Budi")(_nama("Budi", lambda n: n == "Budi", ""))
kasus("S02", "Batas", "Nama papan skor", "20 huruf 'a'", "20 karakter utuh")(_nama("a" * 20, lambda n: n == "a" * 20, ""))
kasus("S03", "Batas", "Nama papan skor", "25 huruf 'a'", "dipotong jadi 20 karakter")(_nama("a" * 25, lambda n: n == "a" * 20, ""))
kasus("S04", "Batas", "Nama papan skor", "(kosong)", "diganti Anonim-xxxx")(_nama("", lambda n: n.startswith("Anonim-"), ""))
kasus("S05", "Aneh", "Nama papan skor", '=HYPERLINK("http://jahat.id")', "tidak diawali = + - @ dan tanpa tanda kurung")(
    _nama('=HYPERLINK("http://jahat.id")', lambda n: n[:1] not in "=+-@" and "(" not in n, ""))
kasus("S06", "Aneh", "Nama papan skor", "<script>alert(1)</script>", "tanda < > ( ) dibuang")(
    _nama("<script>alert(1)</script>", lambda n: not any(x in n for x in "<>()"), ""))
kasus("S07", "Aneh", "Nama papan skor", "'; DROP TABLE skor;--", "karakter ' ; dibuang")(
    _nama("'; DROP TABLE skor;--", lambda n: "'" not in n and ";" not in n, ""))


@kasus("S08", "Batas", "Urutan papan skor", "skor sama 300, waktu 200 dt vs 90 dt, skor 400 waktu 999 dt, skor lama tanpa waktu",
       "urutan: skor 400, lalu 90 dt, 200 dt, lalu skor tanpa waktu")
def _s08():
    papan_skor.tambah("Lambat", 300, 3, 3, "mudah", detik=200)
    papan_skor.tambah("Cepat", 300, 3, 3, "mudah", detik=90)
    papan_skor.tambah("Juara", 400, 3, 3, "mudah", detik=999)
    papan_skor.tambah("TanpaWaktu", 300, 3, 3, "mudah", detik=None)
    urut = [r["nama"] for r in papan_skor.teratas(10)]
    return " > ".join(urut), urut == ["Juara", "Cepat", "Lambat", "TanpaWaktu"]


@kasus("S09", "Aneh", "Papan skor (bersamaan)", "4 proses menulis 10 skor sekaligus (40 skor)", "40 baris tersimpan, tidak ada yang hilang atau rusak")
def _s09():
    awal = len(papan_skor.teratas(1000))
    kode = ("import sys; sys.path.insert(0, %r); from linux import papan_skor as p; "
            "p.DATA_DIR=%r; p.FILE=%r; p.FILE_KUNCI=%r; "
            "[p.tambah('P%%d' %% i, 100+i, 3, 3, 'mudah', detik=50+i) for i in range(10)]"
            % (ROOT, papan_skor.DATA_DIR, papan_skor.FILE, papan_skor.FILE_KUNCI))
    proses = [subprocess.Popen([sys.executable, "-c", kode]) for _ in range(4)]
    for p_ in proses:
        p_.wait()
    n = len(papan_skor._baca("detektif")) - awal
    return f"{n} baris baru", n == 40 and all(p_.returncode == 0 for p_ in proses)


# ---------------------------------------------------------------- Akun dan login
def _klien():
    c = app.test_client()
    c.get("/")
    with c.session_transaction() as s:
        return c, s["csrf"]


def _daftar(user, pw, kode_ok):
    def fn():
        c, t = _klien()
        r = c.post("/akun/daftar", data={"_t": t, "username": user, "password": pw, "ulangi": pw})
        return f"HTTP {r.status_code}", r.status_code == kode_ok
    return fn


for kode, jenis, user, pw, kode_ok, diharapkan in [
    ("A01", "Normal", "ferdi_uji", "rahasia-123", 302, "akun dibuat (302 ke halaman awal)"),
    ("A02", "Batas", "abc", "12345678", 302, "username 3 karakter dan password 8 karakter: diterima"),
    ("A03", "Batas", "ab", "12345678", 400, "username 2 karakter: ditolak"),
    ("A04", "Batas", "a" * 20, "12345678", 302, "username 20 karakter: diterima"),
    ("A05", "Batas", "a" * 21, "12345678", 400, "username 21 karakter: ditolak"),
    ("A06", "Batas", "pwpendek", "1234567", 400, "password 7 karakter: ditolak"),
    ("A07", "Aneh", "Nama Spasi", "12345678", 400, "username berisi spasi dan huruf besar: ditolak"),
    ("A08", "Aneh", "admin'--", "12345678", 400, "username seperti SQL injection: ditolak"),
    ("A09", "Aneh", "FERDI_UJI", "lain-lain-123", 400, "username sama beda huruf besar: ditolak (sudah dipakai)"),
]:
    kasus(kode, jenis, "Daftar akun", f"username {user if len(user) < 22 else '(%d huruf)' % len(user)!r}, password {len(pw)} karakter",
          f"HTTP {kode_ok}: {diharapkan}")(_daftar(user, pw, kode_ok))


@kasus("A10", "Aneh", "Login akun", "5 kali password salah, lalu password benar", "percobaan ke-6 ditolak (HTTP 429), walau password benar")
def _a10():
    akun.daftar("korban_uji", "password-benar-1")
    c, t = _klien()
    kode = [c.post("/akun/masuk", data={"_t": t, "username": "korban_uji", "password": "salah"}).status_code for _ in range(5)]
    r6 = c.post("/akun/masuk", data={"_t": t, "username": "korban_uji", "password": "password-benar-1"}).status_code
    return f"5x salah -> {kode}, percobaan ke-6 -> {r6}", kode == [401] * 5 and r6 == 429


@kasus("A11", "Aneh", "Login akun", "username tidak dikenal vs username dikenal, password sama-sama salah", "respons sama (401), tidak membocorkan siapa yang terdaftar")
def _a11():
    c, t = _klien()
    a = c.post("/akun/masuk", data={"_t": t, "username": "tidak_ada_1", "password": "salah"})
    b = c.post("/akun/masuk", data={"_t": t, "username": "ferdi_uji", "password": "salah"})
    return f"{a.status_code} dan {b.status_code}", a.status_code == b.status_code == 401 and a.get_data() == b.get_data()


@kasus("A12", "Aneh", "Login akun", "POST tanpa token CSRF", "ditolak (HTTP 400)")
def _a12():
    r = app.test_client().post("/akun/masuk", data={"username": "ferdi_uji", "password": "rahasia-123"})
    return f"HTTP {r.status_code}", r.status_code == 400


@kasus("A13", "Aneh", "Login akun", "parameter next=//jahat.example (alihkan ke situs luar)", "diabaikan, tetap di situs ini")
def _a13():
    c, t = _klien()
    r = c.post("/akun/masuk", data={"_t": t, "username": "ferdi_uji", "password": "rahasia-123", "next": "//jahat.example"})
    lok = r.headers.get("Location", "")
    return f"Location: {lok}", r.status_code == 302 and "jahat.example" not in lok


# ---------------------------------------------------------------- Halaman stand
@kasus("T01", "Normal", "Layar stand", "GET /stand/data", "JSON berisi pengunjung dan papan, tidak disimpan cache")
def _t01():
    r = app.test_client().get("/stand/data")
    j = r.get_json()
    return f"HTTP {r.status_code}, kunci {sorted(j)}", r.status_code == 200 and "papan" in j and "no-store" in r.headers.get("Cache-Control", "")


@kasus("T02", "Normal", "QR code stand", "GET /qr.png dari dua alamat berbeda", "dua QR berbeda sesuai alamat yang dipakai")
def _t02():
    c = app.test_client()
    a = c.get("/qr.png", base_url="https://alamat-satu.contoh.test").data
    b = c.get("/qr.png", base_url="https://alamat-dua.contoh.test").data
    return f"PNG {len(a)} dan {len(b)} byte, sama={a == b}", a[:4] == b"\x89PNG" and a != b


@kasus("T03", "Aneh", "Rute tidak ada", "GET /halaman-ngawur dan /materi/ngawur", "404, bukan error server")
def _t03():
    c = app.test_client()
    a, b = c.get("/halaman-ngawur").status_code, c.get("/materi/ngawur").status_code
    return f"{a} dan {b}", a == b == 404


def jalankan():
    hasil = []
    for kode, jenis, fitur, masukan, diharapkan, fn in KASUS:
        try:
            teks, ok = fn()
        except Exception as e:   # kasus yang membuat program error = GAGAL
            teks, ok = f"ERROR {type(e).__name__}: {e}", False
        hasil.append({"id": kode, "jenis": jenis, "fitur": fitur, "masukan": masukan, "diharapkan": diharapkan,
                      "hasil": teks, "status": "LULUS" if ok else "GAGAL"})
    return hasil


if __name__ == "__main__":
    h = jalankan()
    folder = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(folder, "hasil-kasus-uji.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(h[0]))
        w.writeheader()
        w.writerows(h)
    with open(os.path.join(folder, "hasil-kasus-uji.json"), "w", encoding="utf-8") as f:
        json.dump(h, f, ensure_ascii=False, indent=1)
    with open(os.path.join(folder, "hasil-kasus-uji.md"), "w", encoding="utf-8") as f:
        f.write("| ID | Jenis | Fitur | Masukan | Diharapkan | Hasil | Status |\n|---|---|---|---|---|---|---|\n")
        for r in h:
            f.write("| " + " | ".join(str(r[k]).replace("|", "/") for k in ("id", "jenis", "fitur", "masukan", "diharapkan", "hasil", "status")) + " |\n")
    for r in h:
        print(f"{r['status']:6} {r['id']} {r['jenis']:6} {r['fitur']:24} {r['hasil']}")
    n_gagal = sum(r["status"] == "GAGAL" for r in h)
    print(f"\n{len(h)} kasus: {len(h) - n_gagal} LULUS, {n_gagal} GAGAL")
    sys.exit(1 if n_gagal else 0)
