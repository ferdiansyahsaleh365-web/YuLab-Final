# backend/analisis.py
# Tim Back End: algoritma penilaian risiko (scoring) untuk URL dan teks pesan.
# Input -> proses (aturan berbobot) -> output (skor, level, temuan, saran).

import re
from urllib.parse import urlparse

# ---------- Bagian algoritma scoring ----------

SHORTENER = ["bit.ly", "tinyurl.com", "s.id", "t.co", "cutt.ly", "is.gd", "rb.gy"]
TLD_RAWAN = ["xyz", "top", "click", "icu", "tk"]
KATA_URL = ["login", "verify", "verifikasi", "akun", "hadiah", "gift", "klaim", "promo", "bonus", "secure", "bayar"]

# kata mencurigakan di teks beserta bobotnya
KATA_TEKS = {
    "hadiah": 2, "menang": 2, "transfer": 2, "segera": 2, "urgent": 2,
    "otp": 3, "kode verifikasi": 3, "pin": 3, "password": 3,
    "diblokir": 2, "blokir": 2, "klik": 1, "link": 1, "investasi": 1,
    "untung": 2, "jangan beritahu": 3, "jangan bilang": 3, "rahasia": 2,
    "polisi": 2, "denda": 2, "biaya administrasi": 3, "voucher": 2, "pulsa": 1,
}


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
    u = url.strip().lower()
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


def cek_teks(teks):
    """Input: teks pesan dummy. Output: (skor, level, daftar temuan)."""
    t = teks.strip().lower()
    if not t:
        return 0, "RENDAH", ["Teks kosong, tidak ada yang diperiksa."]
    skor = 0
    temuan = []
    for kata, bobot in KATA_TEKS.items():
        if re.search(r"\b" + re.escape(kata) + r"\b", t):
            skor += bobot
            temuan.append(f"Kata '{kata}' (+{bobot})")
    if not temuan:
        temuan.append("Tidak ada kata pancingan yang dikenal. Tetap verifikasi pengirimnya.")
    return skor, level_risiko(skor, 3, 7), temuan


SARAN = {
    "RENDAH": "Risiko rendah menurut aturan tool ini. Tetap cek konteks dan pengirimnya.",
    "SEDANG": "Hati-hati. Jangan klik atau bayar dulu, verifikasi lewat kanal resmi.",
    "TINGGI": "Sangat mencurigakan. Jangan klik, jangan balas, laporkan ke platform atau pihak berwenang.",
}


def format_hasil(skor, level, temuan):
    baris = [f"Skor risiko : {skor} ({level})", "Temuan:"]
    baris += [f"  - {t}" for t in temuan]
    baris.append("Saran: " + SARAN[level])
    return "\n".join(baris)


def sorot(teks):
    """Pecah teks jadi potongan (isi, mencurigakan?) untuk ditampilkan dengan sorotan."""
    spans = []
    for kata in KATA_TEKS:
        for m in re.finditer(r"\b" + re.escape(kata) + r"\b", teks, re.I):
            spans.append((m.start(), m.end()))
    hasil, pos = [], 0
    for a, b in sorted(spans):
        if a < pos:
            continue
        if a > pos:
            hasil.append((teks[pos:a], False))
        hasil.append((teks[a:b], True))
        pos = b
    if pos < len(teks):
        hasil.append((teks[pos:], False))
    return hasil


def analisis_pesan(teks):
    """Dipakai menu Tools > Analisis Pesan Scam. Menilai kata pancingan dan tautan di dalam pesan."""
    teks = teks.strip()[:2000]
    skor, level, temuan = cek_teks(teks)
    tautan = re.findall(r"(?:https?://|www\.|bit\.ly/|tinyurl\.com/)[^\s]+", teks, re.I)[:3]
    cek_tautan = []
    for u in tautan:
        s, lv, tm = cek_url(u.rstrip(".,)"))
        cek_tautan.append({"url": u[:100], "skor": s, "level": lv, "temuan": tm})
    # level gabungan: ambil yang tertinggi
    urut = {"RENDAH": 0, "SEDANG": 1, "TINGGI": 2}
    gabungan = max([level] + [c["level"] for c in cek_tautan], key=lambda x: urut[x])
    return {"skor": skor, "level": gabungan, "level_teks": level, "temuan": temuan,
            "segmen": sorot(teks), "tautan": cek_tautan, "saran": SARAN[gabungan]}
