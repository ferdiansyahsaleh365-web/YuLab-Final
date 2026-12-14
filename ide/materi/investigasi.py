# ide/materi/investigasi.py
# Materi bab "Investigasi Sederhana: VirusTotal, WHOIS, dan Analisis Pesan".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'investigasi',
 'judul': 'Investigasi Sederhana: VirusTotal, WHOIS, dan Analisis Pesan',
 'ringkas': 'Periksa link, alamat situs, dan pesan yang bikin ragu dengan tiga alat, lalu pahami '
            'hasilnya.',
 'sub': [{'judul': '7.1 Mengapa perlu memeriksa, bukan menebak',
          'tingkat': 'Dasar',
          'isi': ['Kalau ragu, kumpulkan bukti dulu. Alat membantu, tapi hasil bersih belum tentu '
                  'aman.'],
          'poin': ['Kumpulkan bukti sebelum memutuskan',
                   'Tidak ada alat yang 100 persen akurat',
                   'Gabungkan hasil tools dengan konteks']},
         {'judul': '7.2 VirusTotal: reputasi file, URL, dan domain',
          'tingkat': 'Menengah',
          'isi': ['VirusTotal mengecek link atau file ke puluhan pemeriksa keamanan. Nol '
                  'peringatan belum tentu aman. Jangan kirim data pribadi.'],
          'poin': ['Input: URL, domain, IP, atau hash file',
                   'Baca angka malicious dan suspicious',
                   'API key gratis punya batas permintaan per menit dan per hari'],
          'gambar': 'investigasi-vt.svg'},
         {'judul': '7.3 WHOIS: siapa dan sejak kapan sebuah domain ada',
          'tingkat': 'Menengah',
          'isi': ['WHOIS menunjukkan kapan alamat situs didaftarkan. "Bank" atau "toko resmi" yang '
                  'baru berumur beberapa hari patut dicurigai.'],
          'poin': ['Tanggal dibuat: domain sangat baru patut dicurigai',
                   'Tanggal kedaluwarsa dan registrar',
                   'Data pemilik sering disembunyikan']},
         {'judul': '7.4 Analisis pesan scam dan menarik kesimpulan',
          'tingkat': 'Pendalaman',
          'isi': ['Analisis Pesan mencari tanda penipuan, tapi cuma mencocokkan pola. Urutannya: '
                  'analisis pesan, cek link, cek umur situs, lalu hubungi pihak resmi.'],
          'poin': ['Pesan -> analisis kata -> cek tautan -> cek domain -> verifikasi resmi',
                   'Dua sinyal buruk atau lebih berarti jangan klik',
                   'Aturan kata kunci punya keterbatasan'],
          'gambar': 'investigasi-alur.svg'}]}
