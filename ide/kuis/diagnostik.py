# ide/kuis/diagnostik.py
# Tim Pengembangan Ide: bank soal KUIS AWAL (diagnostik) beserta label kesalahan dan materi yang disarankan.
#
# Kuis awal berisi 21 soal (3 per bab): 14 soal dari kuis.akhir + 7 soal dari bank kuis tiap bab.
# Tiap soal diberi dua keterangan:
#   kesalahan : kalimat pendek tentang kesalahan berpikir yang terlihat bila soal ini salah dijawab
#   sub       : nomor sub-bab (mulai dari 0) yang disarankan dibaca bila soal ini salah
#   (opsional) bab materi lain, bila materi yang tepat ada di bab berbeda dari bab soalnya
# Aturan status per bab ada di backend/diagnostik.py (di bawah 50% lemah, 50 sampai 69% sedang, 70% ke atas cukup).

# (nomor di KUIS_AKHIR, kesalahan, sub, bab materi lain atau None)
DARI_AKHIR = [
    (0, "Tergiur janji untung besar", 1, None),
    (1, "Tidak tahu langkah setelah telanjur tertipu", 3, None),
    (2, "Belum mengenal istilah quishing", 0, None),
    (3, "Memindai QR yang tidak diminta", 3, None),
    (4, "Kebiasaan password dan MFA belum tepat", 1, None),
    (5, "Belum paham pentingnya update", 0, "perangkat"),
    (6, "Percaya pada pihak berwenang palsu", 1, None),
    (7, "Membagikan kabar sebelum diverifikasi", 2, None),
    (8, "Belum membedakan aspek CIA yang dilanggar", 1, None),
    (9, "Tertukar istilah ancaman dan kerentanan", 2, None),
    (10, "Menyentuh USB asing", 3, None),
    (11, "Belum paham aturan backup 3-2-1", 3, None),
    (12, "Mengabaikan usia domain", 2, None),
    (13, "Mengabaikan hasil VirusTotal", 1, None),
]

# (bab, nomor soal di bank bab itu, kesalahan, sub)
DARI_BANK = [
    ("dasar", 3, "Belum bisa memilih kontrol yang menurunkan risiko", 2),
    ("scam", 3, "Tidak mengenali teknik membangun kepercayaan", 2),
    ("qr", 6, "Keliru menghitung skor risiko URL", 1),
    ("imp", 6, "Keliru menerapkan aturan tanda pesan penyamar", 1),
    ("firewall", 6, "Mengira kebocoran satu akun tidak menular", 1),
    ("perangkat", 3, "Login hal sensitif di Wi-Fi publik", 2),
    ("investigasi", 6, "Urutan investigasi belum efisien", 3),
]


def susun(kuis_akhir, bank_bab, urutan_bab):
    """Gabungkan soal menjadi daftar diagnostik, dikelompokkan menurut urutan bab."""
    daftar = []
    for i, kesalahan, sub, bab_materi in DARI_AKHIR:
        soal = dict(kuis_akhir[i])
        soal.update(kesalahan=kesalahan, ke=(bab_materi or soal["bab"], sub))
        daftar.append(soal)
    for bab, nomor, kesalahan, sub in DARI_BANK:
        soal = dict(bank_bab[bab][nomor])
        soal.update(bab=bab, kesalahan=kesalahan, ke=(bab, sub))
        daftar.append(soal)
    return sorted(daftar, key=lambda s: urutan_bab.index(s["bab"]))  # sorted stabil: urutan dalam bab tetap
