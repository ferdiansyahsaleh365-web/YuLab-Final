# backend/analisis.py
# Tim Back End: algoritma penilaian risiko (scoring) untuk URL dan teks pesan.
# Input -> proses (aturan berbobot) -> output (skor, level, temuan, saran).
#
# Analisis pesan bekerja dalam 4 langkah:
#   1. rapikan teks  : huruf kecil, angka penyamar huruf dikembalikan (h4d14h -> hadiah, 0TP -> otp),
#                      huruf yang dispasi digabung (O T P -> otp). Panjang teks tidak berubah, supaya
#                      posisi sorotan tetap cocok dengan teks asli.
#   2. cocokkan aturan: tiap aturan punya kelompok (sama dengan alasan tanda di game Detektif Website),
#                      bobot, pola (regex), dan keterangan. Satu aturan dihitung sekali walau cocok berkali-kali.
#   3. pola gabungan : kombinasi yang khas penipuan (hadiah + bayar dulu, ngaku keluarga + minta uang, dan lain-lain)
#                      menambah bobot. Tautan di dalam pesan juga diperiksa dengan cek_url.
#   4. skor 0-100    : jumlah bobot x 9, maksimal 100. 70 ke atas TINGGI, 40 ke atas SEDANG.
# Tool ini tetap berbasis aturan: ejaan yang sangat aneh bisa lolos dan konteks tidak dipahami seperti manusia.

import re
from urllib.parse import urlparse

from ide.game import JENIS_TANDA

# ---------- Bagian algoritma scoring URL ----------

SHORTENER = ["bit.ly", "tinyurl.com", "s.id", "t.co", "cutt.ly", "is.gd", "rb.gy", "shorturl.at", "ow.ly", "tiny.cc"]
TLD_RAWAN = ["xyz", "top", "click", "icu", "tk", "site", "online", "live", "buzz", "cfd", "sbs"]
KATA_URL = ["login", "verify", "verifikasi", "akun", "hadiah", "gift", "klaim", "promo", "bonus", "secure", "bayar"]


def level_risiko(skor, batas_sedang, batas_tinggi):
    if skor >= batas_tinggi:
        return "TINGGI"
    if skor >= batas_sedang:
        return "SEDANG"
    return "RENDAH"


def cek_url(url):
    """Input: URL dummy. Output: (skor, level, daftar temuan)."""
    temuan = []
    skor = 0
    u = url.strip().lower() if isinstance(url, str) else ""   # masukan bukan teks dianggap kosong
    if not u:
        return 0, "RENDAH", ["URL kosong, tidak ada yang diperiksa."]
    if not u.startswith(("http://", "https://")):
        u = "http://" + u
    try:
        host = urlparse(u).hostname or ""
    except ValueError:
        return 0, "RENDAH", ["Format URL tidak valid."]

    if u.startswith("http://"):
        skor += 2
        temuan.append("Tidak memakai HTTPS (+2)")
    if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host):
        skor += 3
        temuan.append("Memakai alamat IP, bukan nama domain (+3)")
    if host in SHORTENER:
        skor += 2
        temuan.append("Link pendek, tujuan asli tersembunyi (+2)")
    if "@" in u:
        skor += 2
        temuan.append("Ada tanda @ di URL (+2)")
    if "xn--" in host:
        skor += 2
        temuan.append("Domain memakai karakter menyerupai huruf lain / punycode (+2)")
    if host.count(".") >= 3:
        skor += 1
        temuan.append("Subdomain terlalu banyak (+1)")
    if host.count("-") >= 2:
        skor += 1
        temuan.append("Domain banyak tanda hubung (+1)")
    if host and re.search(r"[a-z][01]", host.split(".")[0]):
        skor += 1
        temuan.append("Ada angka 0/1 yang mirip huruf, kemungkinan typosquatting (+1)")
    if host and host.rsplit(".", 1)[-1] in TLD_RAWAN:
        skor += 1
        temuan.append("Ekstensi domain sering dipakai penipu (+1)")
    if u.split("?")[0].endswith(".apk"):
        skor += 3
        temuan.append("Tautan mengunduh file aplikasi .apk (+3)")
    kata = [k for k in KATA_URL if k in u][:3]
    if kata:
        skor += len(kata)
        temuan.append(f"Kata pancingan: {', '.join(kata)} (+{len(kata)})")
    if len(u) > 75:
        skor += 1
        temuan.append("URL sangat panjang (+1)")

    if not temuan:
        temuan.append("Tidak ada indikator mencolok. Tetap cek konteksnya.")
    return skor, level_risiko(skor, 2, 5), temuan


# ---------- Bagian algoritma scoring pesan ----------

# Kelompok tanda bahaya: sama dengan alasan tanda di game Detektif Website, ditambah kelompok tautan.
KELOMPOK = dict(JENIS_TANDA)
KELOMPOK["tautan"] = {"ikon": "🔗", "nama": "Tautan atau berkas berbahaya", "arti": "Link pendek, situs mencurigakan, atau file .apk."}


def _kata(*daftar):
    """Pola regex untuk salah satu kata atau frasa, utuh (tidak di tengah kata lain)."""
    return r"(?<![a-z0-9])(?:" + "|".join(daftar) + r")(?![a-z0-9])"


_MINTA = r"(?:kirim(?:kan|in)?|sebut(?:kan)?|berikan|kasih(?:kan)?|bagikan|share|balas|masuk(?:k)?an|isi(?:kan)?|ketik|input|infokan|konfirmasi(?:kan)?|lampirkan|upload|unggah|foto(?:kan)?|minta)"
_KODE_RAHASIA = (r"otp|kode (?:otp|verifikasi|sms|keamanan|\d digit)|pin(?! ?(?:lokasi|point|poin|map))|m-?pin|(?:password|kata sandi|sandi)(?! ?(?:wifi|wi-fi|hotspot))|cvv"
                 r"|nomor kartu|no kartu|data kartu|token(?! listrik| pln)|nama ibu kandung")
# "kode" saja juga dihitung kalau didahului kata perintah, kecuali kode promo, kode kelas, dan sejenisnya
_RAHASIA = r"(?:" + _KODE_RAHASIA + r"|kode(?! ?(?:promo|voucher|kupon|kelas|mata kuliah|matkul|mk|pos|referral|booking|pesanan|warna|ruang|dosen|baju)))(?:nya|mu)?"
_RAHASIA_KETAT = r"(?:" + _KODE_RAHASIA + r")(?:nya|mu)?"
_PRIBADI = r"(?:foto ktp|ktp|nik|selfie|kartu keluarga|kk)(?:nya|mu)?"
_LARANG = r"(?:jangan|jgn|tidak boleh|dilarang|tdk boleh|tidak perlu|tak perlu)"
_MINTA_BELAKANG = r"(?:kirim(?:kan|in)?|kasih(?:kan)?|kasih tau|kasih tahu|sebut(?:kan)?|bagikan|share|balas|infokan|beritahu|beri tahu|fotoin)"

# (kunci, kelompok, bobot, pola, keterangan). Pola dicocokkan dengan teks yang sudah dirapikan.
# Aturan bertanda "asli" dicocokkan dengan teks huruf kecil tanpa perapian angka (untuk nominal dan angka).
ATURAN = [
    # 🔑 minta data rahasia
    ("minta-rahasia", "data", 8, _kata(_MINTA) + r"(?:\W+\w+){0,4}?\W+" + _kata(_RAHASIA) + "|" + _kata(_RAHASIA_KETAT) + r"(?:\W+\w+){0,6}?\W+" + _kata(_MINTA_BELAKANG),
     "Meminta kode rahasia (OTP, kode verifikasi, PIN, atau password). Pihak resmi tidak pernah memintanya"),
    ("minta-pribadi", "data", 4, _kata(_MINTA) + r"(?:\W+\w+){0,4}?\W+" + _kata(_PRIBADI), "Meminta data pribadi (foto KTP, NIK, atau selfie)"),
    ("verifikasi-akun", "data", 2, _kata(r"(?:verifikasi|konfirmasi|perbarui|update|validasi|lengkapi|amankan) (?:data|akun|identitas|kepemilikan)"),
     "Disuruh memverifikasi akun atau data lewat pesan"),
    ("syarat-ktp", "data", 2, _kata(r"(?:cukup|modal|hanya|cuma|syarat) (?:foto )?ktp"), "Cukup modal KTP: data pribadimu bisa disalahgunakan"),
    ("sebut-data", "data", 1, _kata("otp", "kode verifikasi", "pin", "password", "kata sandi", "cvv", "foto ktp", "selfie"), "Menyebut data rahasia"),
    # 💸 minta uang
    ("biaya", "uang", 4, _kata(r"biaya (?:admin|administrasi|pengiriman|pajak|pendaftaran|asuransi|aktivasi|penanganan|pelatihan|pencairan|materai|registrasi|klaim|verifikasi)"),
     "Diminta membayar biaya dulu (admin, pajak, pendaftaran, dan sejenisnya)"),
    ("transfer", "uang", 2, _kata("transfer", "tf", "trf", "transferin", r"kirim (?:uang|duit|dana)", "top ?up", "deposit", "depo", "tebus", "dp", "uang muka"),
     "Meminta transfer atau setor uang"),
    ("pinjam", "uang", 3, _kata(r"pinjam(?: uang| duit| dulu)?", r"pinjem(?: duit| uang| dulu)?", r"minta pulsa", r"beliin pulsa", r"isiin pulsa"), "Meminjam uang atau minta pulsa"),
    ("bayar-dulu", "uang", 2, _kata(r"(?:bayar|transfer|tf|trf|dp|setor|kirim uang) (?:dulu|terlebih dahulu|di ?muka)"),
     "Disuruh bayar dulu sebelum hadiah, barang, atau pekerjaan diterima"),
    ("rekening", "uang", 2, _kata(r"rekening (?:pribadi|atas nama|a\.? ?n\.?)", r"(?:ke )?rek(?:ening)? (?:ini|saya|aku|berikut)", r"no(?:mor)? rek(?:ening)?", "dompet digital", "e-?wallet"),
     "Menyebut rekening atau dompet digital tujuan"),
    ("bayar", "uang", 1, _kata(r"bayar(?:kan)?", "ongkir", "tagihan", "menunggak", "tunggakan", "lunasi", "pelunasan"), "Ada permintaan pembayaran"),
    ("nominal", "uang", 1, r"(?:rp\.? ?\d|\d+ ?(?:rb|ribu|jt|juta)(?![a-z]))", "Menyebut nominal uang", "asli"),
    # 🎁 terlalu bagus untuk jadi nyata
    ("selamat-menang", "umpan", 4, r"selamat\W+(?:\w+\W+){0,3}?(?:menang|terpilih|mendapat|mendapatkan|berhak)", "Ucapan selamat karena menang atau terpilih"),
    ("hadiah", "umpan", 3, _kata("hadiah", "undian", "menang", "memenangkan", "pemenang", "giveaway", "doorprize"), "Hadiah atau undian yang tidak kamu ikuti"),
    ("bonus", "umpan", 1, _kata("gratis", "bonus", "cashback", "voucher", "klaim"), "Kata pancingan: gratis, bonus, klaim"),
    ("diskon-besar", "umpan", 3, r"(?:diskon|potongan|off)\D{0,4}(?:[7-9]\d|100)\s?%", "Diskon yang tidak masuk akal (70% ke atas)", "asli"),
    ("kerja-mudah", "umpan", 3, _kata(r"kerja (?:dari rumah|paruh waktu|part ?time|sampingan|online)", "tanpa pengalaman", r"dibayar per (?:tugas|like|klik|follow)",
                                     "komisi", r"like (?:dan|&) (?:follow|subscribe|share)"), "Kerja gampang dengan bayaran besar"),
    ("gaji-tinggi", "umpan", 2, r"gaji\D{0,12}\d+\s?(?:jt|juta)", "Gaji tinggi yang tidak wajar", "asli"),
    ("investasi", "umpan", 4, _kata(r"profit \d+ ?% ?(?:per|/) ?(?:hari|minggu)", "pasti untung", r"untung (?:besar|pasti)", "modal kecil", "tanpa risiko",
                                    r"dijamin (?:untung|cair|profit|maxwin)", "passive income", "cuan"), "Janji untung pasti atau besar"),
    ("judi", "umpan", 4, _kata("slot", "gacor", "maxwin", "jackpot", "scatter", "togel", "judi", "casino"), "Promosi judi online"),
    ("pinjol", "umpan", 3, _kata(r"pinjaman (?:cair|online|tanpa jaminan|cepat)", r"cair (?:\d+ menit|cepat|hari ini)", "langsung cair", "tanpa jaminan", "tanpa bi checking"),
     "Pinjaman cepat tanpa syarat"),
    # ⏰ kata-kata yang mendesak
    ("segera", "desak", 2, _kata("segera", "secepatnya", "sekarang juga", "hari ini juga", "urgent", "darurat", "buruan", "cepetan"), "Kata-kata yang mendesak"),
    ("batas-waktu", "desak", 2, r"(?:dalam \d+ ?(?:jam|menit)|batas (?:waktu|akhir)|hangus|kedaluwarsa|kadaluarsa|kadaluwarsa|hanya hari ini|stok terbatas|kuota terbatas|jangan sampai)",
     "Batas waktu atau stok terbatas", "asli"),
    ("desak-bayar", "desak", 2, _kata(r"(?:bayar|transfer|lunasi|klik|daftar|hubungi|verifikasi|konfirmasi|klaim) (?:sekarang|hari ini)"), "Disuruh bertindak saat itu juga"),
    ("ancaman", "desak", 3, _kata(r"(?:akan |bakal )?(?:di)?(?:blokir|nonaktifkan|bekukan|tangguhkan)", "diblokir", "dinonaktifkan", "ditutup", "dibekukan",
                                  "ditangguhkan", "terblokir", "denda", "didenda", "sanksi", "dipolisikan", "melanggar"), "Ancaman akun diblokir, denda, atau sanksi"),
    # 🎭 identitas meragukan
    ("ngaku-petugas", "identitas", 2, _kata(r"(?:admin|cs|customer service|petugas|pihak|tim|staf|bagian) (?:bank|resmi|kurir|ekspedisi|kampus|keuangan|operator|marketplace|kami|pusat)",
                                           r"dari (?:pihak )?(?:bank|kepolisian|polisi|pengadilan|kejaksaan|pajak|bea cukai|kurir)"), "Mengaku petugas atau pihak resmi"),
    ("ganti-nomor", "identitas", 3, _kata(r"nomor (?:baru|lama (?:hilang|rusak|mati))", "ganti nomor", r"pa?ke?a?i? nomor (?:ini|teman|temen)", r"pake nomor (?:temen|teman|ini)",
                                         r"hp (?:aku|gw|gue|saya|mama|papa|ibu|ayah)? ?(?:rusak|hilang|mati)"), "Mengaku ganti nomor atau HP rusak"),
    ("ngaku-keluarga", "identitas", 1, _kata(r"ini (?:aku|mama|papa|ibu|ayah|bapak|kakak|adik|om|tante)"), "Mengaku orang dekat"),
    ("alasan-umum", "identitas", 2, _kata(r"paket (?:anda |kamu |kakak )?(?:tertahan|ditahan|tidak terkirim|gagal dikirim|bermasalah)", "surat tilang", "tilang elektronik",
                                         "etle", "surat panggilan", r"undangan (?:pernikahan|digital)", "cek resi", "foto paket", "salah transfer", r"salah kirim(?: kode)?",
                                         r"tidak sengaja (?:transfer|kirim)", "kecelakaan", r"(?:masuk|di) rumah sakit", r"tarif (?:transfer|baru|bank)",
                                         "bantuan sosial", "bansos", r"(?:saldo|dana|dompet) kaget", r"kantor pajak", r"kena tag", r"lolos seleksi"),
     "Cerita yang sering dipakai penipu (paket, tilang, undangan, salah transfer, kecelakaan, bansos)"),
    # 🙈 menutupi jejak
    ("rahasia", "jejak", 2, _kata(r"jangan (?:bilang|beritahu|kasih tahu|kasih tau|cerita|kabari|telepon|telpon|hubungi)", "rahasiakan", "rahasia",
                                  r"hapus (?:pesan|chat) ini"), "Diminta merahasiakan atau jangan menghubungi pihak lain"),
    ("luar-jalur", "jejak", 3, _kata(r"(?:lewat|via) (?:wa|whatsapp|telegram|dm|chat) (?:saja|aja)", "bukan lewat aplikasi", "di luar aplikasi", "transfer langsung",
                                     r"langsung ke admin"), "Transaksi di luar jalur resmi"),
    # 🔗 tautan atau berkas berbahaya
    ("apk", "tautan", 5, r"(?:\.apk(?![a-z0-9])|(?<![a-z0-9])apk(?![a-z0-9]))", "Menyuruh membuka file .apk (bisa memasang aplikasi pencuri SMS dan OTP)"),
    ("unduh-aplikasi", "tautan", 2, _kata(r"(?:unduh|download|install|instal|pasang) (?:aplikasi|file|apk)"), "Menyuruh mengunduh aplikasi dari chat"),
    ("link-pendek", "tautan", 3, r"(?<![a-z0-9.])(?:" + "|".join(re.escape(s) for s in SHORTENER) + r")/(?:[^\s]*[^\s.,!?)])?", "Link pendek, tujuan aslinya tersembunyi"),
    ("chat-pribadi", "jejak", 1, r"(?:wa\.me/|api\.whatsapp)", "Diarahkan ke chat pribadi"),
    ("klik", "tautan", 1, _kata(r"klik (?:link|tautan|di sini|disini)", r"buka (?:link|tautan|di sini|disini)"), "Menyuruh klik tautan"),
]

# Peringatan resmi, misalnya SMS OTP asli: "jangan berikan kode ini kepada siapa pun". Mengurangi skor.
PERINGATAN = _kata(_LARANG) + r"\W+(?:berikan|bagikan|kasih|kirim|sebutkan|beritahu|beri tahu)(?:\W+\w+){0,5}?\W+" + _kata("kode", "otp", "pin", "password", "sandi")

# Pola gabungan: (kelompok yang harus ada, bobot, keterangan)
POLA = [
    ({"umpan", "uang"}, 3, "Hadiah atau keuntungan, tapi kamu disuruh bayar dulu"),
    ({"identitas", "uang"}, 3, "Mengaku orang dekat atau petugas, lalu minta uang"),
    ({"desak", "data"}, 3, "Ditakut-takuti atau didesak, lalu diminta data rahasia"),
    ({"tautan", "data"}, 2, "Tautan ditambah permintaan data rahasia: pola phishing"),
    ({"jejak", "uang"}, 2, "Diminta merahasiakan atau bertransaksi di luar jalur resmi"),
    ({"tautan", "identitas"}, 2, "Mengaku pihak resmi lalu mengirim tautan atau file"),
    ({"identitas", "data"}, 3, "Mengaku petugas atau orang dekat, lalu minta data rahasia"),
    ({"umpan", "data"}, 3, "Diiming-imingi hadiah atau untung, lalu diminta data rahasia"),
    ({"desak", "uang"}, 2, "Didesak supaya cepat membayar"),
]

LANGKAH = {
    "data": "Jangan pernah membagikan OTP, PIN, password, atau foto KTP. Petugas resmi tidak pernah memintanya lewat chat.",
    "uang": "Jangan transfer sebelum memeriksa lewat kanal resmi, misalnya aplikasi atau nomor yang tertera di situs resmi.",
    "umpan": "Hadiah dan untung yang terlalu bagus hampir selalu umpan. Kamu tidak pernah ikut undiannya, kan?",
    "desak": "Tarik napas dulu. Penipu sengaja membuatmu panik supaya tidak sempat berpikir.",
    "identitas": "Hubungi orangnya lewat nomor lama atau kanal resmi, jangan lewat nomor yang mengirim pesan ini.",
    "jejak": "Permintaan untuk merahasiakan atau keluar dari aplikasi resmi adalah tanda bahaya.",
    "tautan": "Jangan buka tautan atau file .apk. Periksa tautannya dulu di VirusTotal.",
}

SARAN = {
    "RENDAH": "Risiko rendah menurut aturan tool ini. Tetap cek konteks dan pengirimnya.",
    "SEDANG": "Hati-hati. Jangan klik atau bayar dulu, verifikasi lewat kanal resmi.",
    "TINGGI": "Sangat mencurigakan. Jangan klik, jangan balas, laporkan ke platform atau pihak berwenang.",
}

_PETA_ANGKA = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "8": "b", "@": "a"}


def rapikan(teks):
    """Huruf kecil, angka penyamar huruf dikembalikan, huruf yang dispasi digabung. Panjang teks tetap sama."""
    t = teks.lower()
    if len(t) != len(teks):        # huruf khusus yang berubah panjang saat dikecilkan: pakai apa adanya
        t = teks
    t = re.sub(r"(?<=[a-z])[0134578@]|[0134578@](?=[a-z])", lambda m: _PETA_ANGKA[m.group()], t)
    # "o t p" atau "o.t.p" -> "otp" ditambah spasi di belakang supaya panjangnya sama
    return re.sub(r"(?<![a-z])(?:[a-z][ .]){2,}[a-z](?![a-z])",
                  lambda m: (m.group().replace(" ", "").replace(".", "")).ljust(len(m.group())), t)


def _cocok(pola, teks):
    return list(re.finditer(pola, teks))


def nilai_pesan(teks):
    """Inti analisis. Mengembalikan dict: poin, skor (0-100), level, temuan [{kelompok, bobot, keterangan}],
    pola [keterangan], sorotan [(awal, akhir, keterangan)], peringatan (bool)."""
    asli = teks.lower() if len(teks.lower()) == len(teks) else teks
    rapi = rapikan(teks)
    temuan, sorotan, kelompok = [], [], set()
    for kunci, grup, bobot, pola, ket, *opsi in ATURAN:
        cocok = _cocok(pola, asli if opsi else rapi)
        if kunci.startswith("minta-"):   # "jangan berikan kode..." bukan permintaan
            cocok = [m for m in cocok if not re.search(_LARANG + r"\W*$", rapi[max(0, m.start() - 16):m.start()])
                     and not re.search(_kata(_LARANG), m.group())]
        if not cocok:
            continue
        temuan.append({"kunci": kunci, "kelompok": grup, "bobot": bobot, "keterangan": ket})
        kelompok.add(grup)
        sorotan += [(m.start(), m.end(), ket) for m in cocok]
    poin = sum(t["bobot"] for t in temuan)
    pola = []
    for perlu, bobot, ket in POLA:
        if perlu <= kelompok:
            poin += bobot
            pola.append({"bobot": bobot, "keterangan": ket})
    peringatan = bool(re.search(PERINGATAN, rapi))
    if peringatan:
        poin -= 3
    poin = max(poin, 0)
    skor = min(100, poin * 9)
    return {"poin": poin, "skor": skor, "level": level_risiko(skor, 40, 70), "temuan": temuan, "pola": pola,
            "sorotan": sorotan, "peringatan": peringatan, "kelompok": kelompok}


def cek_teks(teks):
    """Input: teks pesan dummy. Output: (skor 0-100, level, daftar temuan). Dipakai juga terminal mini (cek-teks)."""
    if not teks.strip():
        return 0, "RENDAH", ["Teks kosong, tidak ada yang diperiksa."]
    h = nilai_pesan(teks.strip())
    temuan = [f"{KELOMPOK[t['kelompok']]['nama']}: {t['keterangan']} (+{t['bobot']})" for t in h["temuan"]]
    temuan += [f"Pola penipuan: {p['keterangan']} (+{p['bobot']})" for p in h["pola"]]
    if h["peringatan"]:
        temuan.append("Ada peringatan agar kode tidak dibagikan, ciri pesan resmi (-3)")
    if not temuan:
        temuan.append("Tidak ada tanda bahaya yang dikenal. Tetap verifikasi pengirimnya.")
    return h["skor"], h["level"], temuan


def format_hasil(skor, level, temuan):
    baris = [f"Skor risiko : {skor} ({level})", "Temuan:"]
    baris += [f"  - {t}" for t in temuan]
    baris.append("Saran: " + SARAN[level])
    return "\n".join(baris)


def sorot(teks, sorotan):
    """Pecah teks jadi potongan (isi, keterangan atau None) untuk ditampilkan dengan sorotan."""
    hasil, pos = [], 0
    for a, b, ket in sorted(sorotan):
        if b <= pos:          # sudah tercakup sorotan sebelumnya
            continue
        a = max(a, pos)       # bertumpuk dengan sorotan sebelumnya: lanjutkan dari ujungnya
        while a < b and not teks[a].isalnum():
            a += 1
        if a >= b:
            continue
        if a > pos:
            hasil.append((teks[pos:a], None))
        hasil.append((teks[a:b], ket))
        pos = b
    if pos < len(teks):
        hasil.append((teks[pos:], None))
    return hasil


def analisis_pesan(teks):
    """Dipakai menu Tools > Analisis Pesan Scam. Menilai tanda bahaya, pola penipuan, dan tautan di dalam pesan."""
    teks = teks.strip()[:2000] if isinstance(teks, str) else ""   # masukan bukan teks dianggap kosong
    h = nilai_pesan(teks)
    tautan = re.findall(r"(?:https?://|www\.|(?<![\w.])(?:" + "|".join(re.escape(s) for s in SHORTENER) + r")/)[^\s]+", teks, re.I)[:3]
    tautan += [x for x in re.findall(r"(?<![\w/])[\w.-]+\.(?:" + "|".join(TLD_RAWAN) + r"|apk)(?:/[^\s]*)?", teks, re.I)
               if not any(x in u for u in tautan)][:3 - len(tautan)]
    cek_tautan = []
    for u in tautan:
        u = u.rstrip(".,)!?")
        # tautan tanpa http/https: anggap https supaya tidak dituduh "tidak memakai HTTPS"
        s, lv, tm = cek_url(u if re.match(r"https?://", u, re.I) else "https://" + u)
        cek_tautan.append({"url": u[:100], "skor": s, "level": lv, "temuan": tm})
    # tautan yang berisiko menaikkan skor pesan
    tambahan = sum(4 if c["level"] == "TINGGI" else 2 if c["level"] == "SEDANG" else 0 for c in cek_tautan[:2])
    poin = h["poin"] + tambahan
    skor = min(100, poin * 9)
    level = level_risiko(skor, 40, 70)
    kelompok = []
    for kunci, info in KELOMPOK.items():
        isi = [t for t in h["temuan"] if t["kelompok"] == kunci]
        if isi:
            kelompok.append({"kunci": kunci, "ikon": info["ikon"], "nama": info["nama"], "temuan": isi,
                             "bobot": sum(t["bobot"] for t in isi)})
    kelompok.sort(key=lambda k: -k["bobot"])   # tanda paling berbahaya tampil pertama
    langkah = [LANGKAH[k["kunci"]] for k in kelompok]
    return {"skor": skor, "level": level, "kelompok": kelompok, "pola": h["pola"], "peringatan": h["peringatan"],
            "segmen": sorot(teks, h["sorotan"]), "tautan": cek_tautan, "tambahan_tautan": tambahan,
            "saran": SARAN[level], "langkah": langkah}
