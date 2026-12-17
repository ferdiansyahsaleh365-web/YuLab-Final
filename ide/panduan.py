# ide/panduan.py
# Tim Pengembangan Ide: panduan memakai menu Tools (dulu bab "Investigasi Sederhana" di materi).
# Tampil di bagian "Panduan" halaman Tools dan di halaman tiap alat. Kasus game juga bisa menautkannya
# lewat kolom "materi", contoh: ("tools", "whois") (lihat ide/dokumen/panduan-konten.md).
#
# Kunci: alur (halaman /tools), vt, whois, pesan.
# Tiap panduan: judul, rute (nama rute Flask halaman yang memuatnya), isi (daftar paragraf), poin,
# gambar (opsional, file SVG di frontend/static/gambar/).
# Angka batas penilaian di sini harus sama dengan kode: backend/tools_api.py (VirusTotal, WHOIS)
# dan backend/analisis.py (Analisis Pesan).

PANDUAN = {
    "alur": {
        "judul": "Alur investigasi sederhana: periksa, jangan menebak",
        "rute": "tools",
        "isi": ["Kalau ragu, kumpulkan bukti dulu. Alat membantu, tapi hasil bersih belum tentu aman.",
                "Urutannya: analisis pesan, cek link di VirusTotal, cek umur situs di WHOIS, lalu hubungi "
                "pihak resmi lewat kanal yang kamu cari sendiri."],
        "poin": ["Kumpulkan bukti sebelum memutuskan",
                 "Tidak ada alat yang 100 persen akurat",
                 "Dua sinyal buruk atau lebih berarti jangan klik",
                 "Gabungkan hasil tools dengan konteks"],
        "gambar": "investigasi-alur.svg",
    },
    "vt": {
        "judul": "Membaca hasil VirusTotal",
        "rute": "tool_virustotal",
        "isi": ["VirusTotal mengecek link atau file ke puluhan pemeriksa keamanan. Nol peringatan belum "
                "tentu aman. Jangan kirim data pribadi."],
        "poin": ["Input: URL, domain, IP, atau hash file",
                 "Baca angka berbahaya (malicious) dan mencurigakan (suspicious)",
                 "Di sini: TINGGI kalau 3 pemeriksa atau lebih menandai berbahaya, SEDANG kalau 1 atau 2 "
                 "menandai berbahaya atau 2 atau lebih menandai mencurigakan",
                 "Akun gratis punya batas permintaan per menit dan per hari"],
        "gambar": "investigasi-vt.svg",
    },
    "whois": {
        "judul": "Membaca hasil WHOIS",
        "rute": "tool_whois",
        "isi": ["WHOIS menunjukkan kapan alamat situs didaftarkan. \"Bank\" atau \"toko resmi\" yang baru "
                "berumur beberapa hari patut dicurigai."],
        "poin": ["Tanggal dibuat: domain sangat baru patut dicurigai",
                 "Di sini: TINGGI kalau umur kurang dari 30 hari, SEDANG kalau kurang dari 180 hari",
                 "Tanggal kedaluwarsa dan registrar juga ditampilkan",
                 "Data pemilik sering disembunyikan, jadi data kosong bukan berarti penipuan"],
    },
    "pesan": {
        "judul": "Membaca hasil Analisis Pesan",
        "rute": "tool_pesan",
        "isi": ["Analisis Pesan mencari tanda penipuan, tapi cuma mencocokkan pola. Skornya 0 sampai 100, "
                "dan tautan di dalam pesan ikut diperiksa."],
        "poin": ["Skor 70 ke atas TINGGI, 40 ke atas SEDANG, di bawahnya RENDAH",
                 "Tindak lanjut: pesan, lalu cek tautan, lalu cek domain, lalu verifikasi ke pihak resmi",
                 "Aturan kata kunci punya keterbatasan: ejaan aneh bisa lolos dan konteks tidak dipahami"],
    },
}
