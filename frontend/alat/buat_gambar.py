#!/usr/bin/env python3
"""Pembuat gambar diagram materi (Tim Front End).

Jalankan:  python3 frontend/alat/buat_gambar.py
Hasil   :  frontend/static/gambar/*.svg

Gaya: tokoh/ikon dihubungkan garis panah (tanpa kotak flowchart).
Warna teks dan garis netral memakai currentColor, jadi otomatis mengikuti tema gelap/terang
saat SVG ditanam langsung di halaman. Untuk menambah gambar baru, tambahkan satu entri di DIAGRAM.
"""
import math
import os

KELUAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "gambar")

# ---------- Ikon (gambar 64x64, tanpa kotak pembungkus) ----------
IKON = {
    "hacker": '<path d="M8 60c0-15 10-26 24-26s24 11 24 26z" fill="#475569"/><path d="M15 28c0-11 7-19 17-19s17 8 17 19c0 10-7 16-17 16s-17-6-17-16z" fill="#334155"/><ellipse cx="32" cy="30" rx="11" ry="9" fill="#0f172a"/><circle cx="27.500" cy="30" r="2.300" fill="#22c55e"/><circle cx="36.500" cy="30" r="2.300" fill="#22c55e"/>',
    "penyamar": '<path d="M8 60c0-15 10-26 24-26s24 11 24 26z" fill="#475569"/><path d="M15 28c0-11 7-19 17-19s17 8 17 19c0 10-7 16-17 16s-17-6-17-16z" fill="#334155"/><ellipse cx="32" cy="30" rx="11" ry="9" fill="#e2e8f0"/><circle cx="27.500" cy="29" r="1.800" fill="#0f172a"/><circle cx="36.500" cy="29" r="1.800" fill="#0f172a"/><path d="M27 34q5 4 10 0" fill="none" stroke="#0f172a" stroke-width="1.800" stroke-linecap="round"/>',
    "korban": '<circle cx="32" cy="20" r="11" fill="#7dd3fc"/><path d="M10 60c0-14 10-23 22-23s22 9 22 23z" fill="#0ea5e9"/><circle cx="28" cy="19" r="1.600" fill="#0c4a6e"/><circle cx="36" cy="19" r="1.600" fill="#0c4a6e"/><path d="M28 25q4 3 8 0" fill="none" stroke="#0c4a6e" stroke-width="1.600" stroke-linecap="round"/>',
    "email": '<rect x="5" y="14" width="54" height="36" rx="5" fill="#f59e0b"/><path d="M8 18l24 18 24-18" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>',
    "hp": '<rect x="18" y="3" width="28" height="58" rx="6" fill="#334155"/><rect x="22" y="11" width="20" height="38" rx="2" fill="#38bdf8"/><circle cx="32" cy="55" r="2.200" fill="#94a3b8"/>',
    "laptop": '<rect x="12" y="12" width="40" height="30" rx="3" fill="#475569"/><rect x="16" y="16" width="32" height="22" fill="#38bdf8"/><path d="M3 48h58l-5 7H8z" fill="#64748b"/>',
    "web_palsu": '<circle cx="32" cy="32" r="27" fill="#ef4444"/><path d="M5 32h54M32 5c-13 13-13 41 0 54M32 5c13 13 13 41 0 54" fill="none" stroke="#fff" stroke-width="2.500"/>',
    "web_resmi": '<circle cx="32" cy="32" r="27" fill="#14b8a6"/><path d="M5 32h54M32 5c-13 13-13 41 0 54M32 5c13 13 13 41 0 54" fill="none" stroke="#fff" stroke-width="2.500"/>',
    "uang": '<circle cx="32" cy="32" r="27" fill="#f59e0b"/><text x="32" y="40" text-anchor="middle" font-size="22" font-weight="700" fill="#fff" font-family="Inter,Arial,sans-serif">Rp</text>',
    "gembok": '<path d="M22 30v-8a10 10 0 0 1 20 0v8" fill="none" stroke="#14b8a6" stroke-width="6"/><rect x="13" y="28" width="38" height="30" rx="6" fill="#14b8a6"/><circle cx="32" cy="41" r="4.500" fill="#0b2b2a"/><path d="M32 44v7" stroke="#0b2b2a" stroke-width="3.500" stroke-linecap="round"/>',
    "gembok_terbuka": '<path d="M22 30v-8a10 10 0 0 1 20 0" fill="none" stroke="#ef4444" stroke-width="6"/><rect x="13" y="28" width="38" height="30" rx="6" fill="#ef4444"/><circle cx="32" cy="41" r="4.500" fill="#450a0a"/><path d="M32 44v7" stroke="#450a0a" stroke-width="3.500" stroke-linecap="round"/>',
    "perisai": '<path d="M32 3 57 12v19c0 17-11 27-25 31C18 58 7 48 7 31V12z" fill="#14b8a6"/><path d="M20 32l9 9 16-18" fill="none" stroke="#fff" stroke-width="5.500" stroke-linecap="round" stroke-linejoin="round"/>',
    "qr": '<rect x="5" y="5" width="54" height="54" rx="5" fill="#fff" stroke="#64748b" stroke-width="2"/><g fill="#0f172a"><rect x="10" y="10" width="17" height="17"/><rect x="37" y="10" width="17" height="17"/><rect x="10" y="37" width="17" height="17"/><rect x="38" y="38" width="6" height="6"/><rect x="48" y="38" width="6" height="6"/><rect x="38" y="48" width="6" height="6"/><rect x="48" y="48" width="6" height="6"/></g><g fill="#fff"><rect x="14" y="14" width="9" height="9"/><rect x="41" y="14" width="9" height="9"/><rect x="14" y="41" width="9" height="9"/></g>',
    "server": '<path d="M10 14v34c0 5 10 9 22 9s22-4 22-9V14z" fill="#475569"/><ellipse cx="32" cy="14" rx="22" ry="8" fill="#94a3b8"/><circle cx="20" cy="38" r="2.500" fill="#22c55e"/><circle cx="20" cy="28" r="2.500" fill="#22c55e"/>',
    "dokumen": '<path d="M13 3h27l13 13v45H13z" fill="#e2e8f0"/><path d="M40 3v13h13" fill="#94a3b8"/><path d="M21 28h24M21 36h24M21 44h16" stroke="#64748b" stroke-width="3.500" stroke-linecap="round"/>',
    "bug": '<ellipse cx="32" cy="38" rx="14" ry="18" fill="#ef4444"/><circle cx="32" cy="15" r="8" fill="#b91c1c"/><path d="M18 30l-11-7M18 40H5M18 50l-11 7M46 30l11-7M46 40h13M46 50l11 7" stroke="#b91c1c" stroke-width="3.500" stroke-linecap="round"/>',
    "awan": '<path d="M17 47a12 12 0 0 1 2-24 16 16 0 0 1 31 6 10.500 10.500 0 0 1-2 18z" fill="#38bdf8"/>',
    "kaca": '<circle cx="27" cy="27" r="17" fill="#e0f2fe" fill-opacity=".25" stroke="#14b8a6" stroke-width="6"/><path d="M40 40l18 18" stroke="#14b8a6" stroke-width="8" stroke-linecap="round"/>',
    "peringatan": '<path d="M32 5 60 56H4z" fill="#f59e0b" stroke="#f59e0b" stroke-width="4" stroke-linejoin="round"/><path d="M32 22v18" stroke="#fff" stroke-width="5.500" stroke-linecap="round"/><circle cx="32" cy="48" r="3.200" fill="#fff"/>',
    "kode": '<rect x="4" y="12" width="56" height="32" rx="9" fill="#a855f7"/><path d="M16 44l-4 12 16-12z" fill="#a855f7"/><text x="32" y="34" text-anchor="middle" font-size="17" font-weight="700" fill="#fff" font-family="Inter,Arial,sans-serif">123</text>',
    "silang": '<circle cx="32" cy="32" r="27" fill="#ef4444"/><path d="M21 21l22 22M43 21L21 43" stroke="#fff" stroke-width="6" stroke-linecap="round"/>',
    "centang": '<circle cx="32" cy="32" r="27" fill="#22c55e"/><path d="M19 33l9 9 17-19" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
}
WARNA = {"bahaya": "#ef4444", "aman": "#14b8a6", "netral": "currentColor"}
UKURAN = 76  # ukuran ikon dalam gambar
R = 46       # jarak garis dari pusat ikon


def _teks(x, y, baris, ukuran, tebal=False, warna="currentColor", halo=False):
    tsp = "".join(f'<tspan x="{x}" dy="{0 if i == 0 else ukuran + 3}">{b}</tspan>' for i, b in enumerate(baris))
    dasar = (f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{ukuran}" font-weight="{700 if tebal else 500}" '
             f'style="font-family:inherit;')
    utama = dasar + f'" fill="{warna}">{tsp}</text>'
    if not halo:
        return utama
    # bayangan latar (warna kartu) di belakang teks supaya terbaca di atas garis
    return dasar + f'" fill="var(--kartu,#fff)" stroke="var(--kartu,#fff)" stroke-width="6" stroke-linejoin="round">{tsp}</text>' + utama


def buat(nama, judul, tinggi, simpul, garis, lebar=720):
    tinggi = int(max(v[2] for v in simpul.values()) + UKURAN / 2 + 17 + 2 * 17 + 14)  # tinggi mengikuti isi
    """simpul: {id: (ikon, x, y, 'label')}; garis: [(dari, ke, 'label', jenis, lengkung)]"""
    p = []
    p.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lebar} {tinggi}" role="img" aria-labelledby="t-{nama}" class="diagram">')
    p.append(f'<title id="t-{nama}">{judul}</title>')
    p.append("<defs>" + "".join(
        f'<marker id="{nama}-{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
        f'<path d="M0 0L10 5L0 10z" fill="{w}"/></marker>' for k, w in WARNA.items()) + "</defs>")
    etiket = []
    for a, b, label, jenis, lengkung in garis:
        _, x1, y1, _ = simpul[a]
        _, x2, y2, _ = simpul[b]
        dx, dy = x2 - x1, y2 - y1
        jarak = math.hypot(dx, dy) or 1
        ux, uy = dx / jarak, dy / jarak
        if lengkung:
            # garis lengkung: titik kontrol dihitung dari pusat ikon, jadi garis keluar dari sisi atas/bawah ikon
            cx, cy = (x1 + x2) / 2 - uy * lengkung, (y1 + y2) / 2 + ux * lengkung
            a1 = math.hypot(cx - x1, cy - y1) or 1
            a2 = math.hypot(cx - x2, cy - y2) or 1
            sx, sy = x1 + (cx - x1) / a1 * R, y1 + (cy - y1) / a1 * R
            ex, ey = x2 + (cx - x2) / a2 * (R + 4), y2 + (cy - y2) / a2 * (R + 4)
        else:
            sx, sy = x1 + ux * R, y1 + uy * R
            ex, ey = x2 - ux * (R + 4), y2 - uy * (R + 4)
            cx = cy = 0
        mx, my = (sx + ex) / 2, (sy + ey) / 2
        kelas = "alir" if jenis == "bahaya" else ""
        if lengkung:
            d = f"M{sx:.1f} {sy:.1f} Q{cx:.1f} {cy:.1f} {ex:.1f} {ey:.1f}"
            lx, ly = 0.25 * sx + 0.5 * cx + 0.25 * ex, 0.25 * sy + 0.5 * cy + 0.25 * ey
        else:
            d = f"M{sx:.1f} {sy:.1f} L{ex:.1f} {ey:.1f}"
            lx, ly = mx, my
        p.append(f'<path d="{d}" fill="none" stroke="{WARNA[jenis]}" stroke-width="3" stroke-linecap="round" '
                 f'class="{kelas}" marker-end="url(#{nama}-{jenis})"/>')
        if label:
            etiket.append(_teks(round(lx, 1), round(ly - 7, 1), label.split("|"), 12.5, halo=True))
    for ikon, x, y, label in simpul.values():
        sk = UKURAN / 64
        p.append(f'<g transform="translate({x - UKURAN / 2:.1f} {y - UKURAN / 2:.1f}) scale({sk:.4f})">{IKON[ikon]}</g>')
        p.append(_teks(x, y + UKURAN / 2 + 17, label.split("|"), 14, tebal=True))
    p += etiket
    p.append("</svg>")
    return "\n".join(p)


DIAGRAM = {
 "dasar-cia": ("Segitiga CIA", 330,
   {"g": ("gembok", 130, 90, "Confidentiality|hanya yang berhak"), "d": ("dokumen", 360, 90, "Integrity|tidak diubah"), "s": ("server", 590, 90, "Availability|selalu bisa diakses"), "p": ("perisai", 360, 245, "Data aman")},
   [("g", "p", "rahasia", "aman", 0), ("d", "p", "utuh", "aman", 0), ("s", "p", "tersedia", "aman", 0)]),
 "dasar-risiko": ("Risiko: ancaman, kerentanan, aset", 350,
   {"h": ("hacker", 95, 95, "Ancaman|(penipu)"), "k": ("gembok_terbuka", 360, 95, "Kerentanan|(password lemah)"), "a": ("dokumen", 625, 95, "Aset|(akun dan data)"), "p": ("perisai", 360, 265, "Kontrol|(MFA, update)")},
   [("h", "k", "memanfaatkan", "bahaya", 0), ("k", "a", "membuka akses", "bahaya", 0), ("p", "k", "menutup celah", "aman", 0)]),
 "scam-alur": ("Alur penipuan", 330,
   {"h": ("hacker", 80, 95, "Penipu"), "e": ("email", 250, 95, "Pesan hadiah|palsu"), "k": ("korban", 430, 95, "Korban"), "u": ("uang", 625, 95, "Transfer|'ongkir'")},
   [("h", "e", "kirim", "bahaya", 0), ("e", "k", "membujuk", "bahaya", 0), ("k", "u", "membayar", "bahaya", 0), ("u", "h", "uang masuk ke penipu", "bahaya", 110)]),
 "scam-aman": ("Alur aman menghadapi pesan mencurigakan", 260,
   {"k": ("korban", 85, 95, "Terima pesan"), "w": ("peringatan", 265, 95, "Curiga:|bayar dulu, buru-buru"), "v": ("kaca", 450, 95, "Verifikasi lewat|kanal resmi"), "p": ("perisai", 630, 95, "Blokir dan|laporkan")},
   [("k", "w", "", "netral", 0), ("w", "v", "jeda dulu", "aman", 0), ("v", "p", "terbukti palsu", "aman", 0)]),
 "qr-quishing": ("Quishing: QR palsu", 270,
   {"h": ("hacker", 70, 95, "Penipu"), "q": ("qr", 215, 95, "QR palsu|ditempel"), "p": ("hp", 360, 95, "Korban|memindai"), "w": ("web_palsu", 505, 95, "Situs palsu"), "o": ("kode", 650, 95, "Data dan OTP|dicuri")},
   [("h", "q", "tempel", "bahaya", 0), ("q", "p", "scan", "bahaya", 0), ("p", "w", "terbuka", "bahaya", 0), ("w", "o", "diketik", "bahaya", 0)]),
 "qr-periksa": ("Memeriksa tujuan QR", 340,
   {"q": ("qr", 70, 160, "QR"), "k": ("kaca", 255, 160, "Baca alamat dan|domain utama"), "r": ("web_resmi", 490, 70, "Cocok:|boleh dibuka"), "j": ("peringatan", 490, 245, "Janggal"), "p": ("perisai", 650, 245, "Jangan buka,|laporkan")},
   [("q", "k", "pindai", "netral", 0), ("k", "r", "domain sesuai", "aman", 0), ("k", "j", "domain aneh", "bahaya", 0), ("j", "p", "", "aman", 0)]),
 "imp-penyamar": ("Penyamar meminta OTP", 360,
   {"s": ("penyamar", 100, 95, "Penyamar|(mengaku dosen/bank)"), "h": ("hp", 340, 95, "Pesan:|'kirim OTP sekarang'"), "k": ("korban", 590, 95, "Korban"), "o": ("kode", 590, 270, "OTP diberikan")},
   [("s", "h", "kirim", "bahaya", 0), ("h", "k", "menekan", "bahaya", 0), ("k", "o", "menyerahkan", "bahaya", 0), ("o", "s", "akun diambil alih", "bahaya", -45)]),
 "imp-verifikasi": ("Verifikasi out-of-band", 270,
   {"h": ("hp", 85, 95, "Pesan|mencurigakan"), "k": ("korban", 285, 95, "Kamu"), "w": ("web_resmi", 490, 95, "Kanal resmi|yang kamu cari sendiri"), "p": ("perisai", 650, 95, "Keputusan|aman")},
   [("h", "k", "curiga", "netral", 0), ("k", "w", "jalur lain", "aman", 0), ("w", "p", "terkonfirmasi", "aman", 0)]),
 "firewall-lapisan": ("Kamu sebagai human firewall", 380,
   {"s": ("hacker", 85, 70, "Scam"), "e": ("email", 85, 175, "Phishing"), "b": ("bug", 85, 280, "Malware"), "k": ("korban", 365, 175, "Kamu:|berhenti, cek, verifikasi"), "p": ("perisai", 635, 175, "Akun dan data|aman")},
   [("s", "k", "", "bahaya", 0), ("e", "k", "", "bahaya", 0), ("b", "k", "", "bahaya", 0), ("k", "p", "lolos saringan", "aman", 0)]),
 "firewall-mfa": ("MFA menahan penyerang", 370,
   {"h": ("hacker", 80, 95, "Penyerang|tahu password"), "g": ("gembok_terbuka", 265, 95, "Password|bocor"), "m": ("kode", 455, 95, "Kode MFA"), "x": ("silang", 455, 275, "Penyerang|berhenti di sini"), "k": ("korban", 645, 95, "Pemilik akun")},
   [("h", "g", "berhasil", "bahaya", 0), ("g", "m", "lanjut", "netral", 0), ("m", "x", "tidak punya kode", "bahaya", 0), ("k", "m", "memegang perangkat", "aman", 0)]),
 "perangkat-patch": ("Update menutup celah", 360,
   {"b": ("bug", 85, 95, "Celah|diumumkan"), "h": ("hacker", 285, 95, "Penyerang|memanfaatkan"), "l": ("laptop", 500, 95, "Perangkat|belum update"), "p": ("perisai", 500, 270, "Update|menutup celah")},
   [("b", "h", "dipublikasikan", "bahaya", 0), ("h", "l", "menyerang", "bahaya", 0), ("p", "l", "melindungi", "aman", 0)]),
 "perangkat-backup": ("Backup 3-2-1", 360,
   {"l": ("laptop", 100, 95, "Data asli"), "s": ("server", 345, 95, "Salinan di|media lain"), "a": ("awan", 600, 95, "Salinan di|lokasi terpisah"), "b": ("bug", 100, 270, "Ransomware|atau rusak")},
   [("l", "s", "salin", "aman", 0), ("s", "a", "salin", "aman", 0), ("b", "l", "mengunci data", "bahaya", 0), ("a", "l", "pulihkan", "aman", 80)]),
 "investigasi-vt": ("Cara kerja VirusTotal", 340,
   {"t": ("web_palsu", 85, 150, "URL, domain,|IP, atau hash"), "v": ("server", 290, 150, "VirusTotal"), "m1": ("kaca", 490, 55, "Mesin A"), "m2": ("kaca", 490, 150, "Mesin B"), "m3": ("kaca", 490, 245, "Mesin C"), "h": ("peringatan", 650, 150, "Jumlah yang|menandai")},
   [("t", "v", "kirim", "netral", 0), ("v", "m1", "", "netral", 0), ("v", "m2", "", "netral", 0), ("v", "m3", "", "netral", 0), ("m1", "h", "", "aman", 0), ("m2", "h", "", "aman", 0), ("m3", "h", "", "aman", 0)]),
 "investigasi-alur": ("Alur investigasi sederhana", 260,
   {"e": ("email", 65, 95, "Pesan"), "k": ("kaca", 225, 95, "Analisis|pesan"), "v": ("server", 380, 95, "VirusTotal"), "d": ("dokumen", 535, 95, "WHOIS|usia domain"), "p": ("perisai", 665, 95, "Verifikasi|resmi")},
   [("e", "k", "", "netral", 0), ("k", "v", "tautan", "netral", 0), ("v", "d", "reputasi", "netral", 0), ("d", "p", "kesimpulan", "aman", 0)]),
}

if __name__ == "__main__":
    os.makedirs(KELUAR, exist_ok=True)
    for nama, (judul, tinggi, simpul, garis) in DIAGRAM.items():
        with open(os.path.join(KELUAR, nama + ".svg"), "w", encoding="utf-8") as f:
            f.write(buat(nama, judul, tinggi, simpul, garis))
    print(f"{len(DIAGRAM)} gambar dibuat di {os.path.normpath(KELUAR)}")
