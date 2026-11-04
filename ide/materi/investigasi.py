# ide/materi/investigasi.py
# Materi bab "Investigasi Sederhana: VirusTotal, WHOIS, dan Analisis Pesan".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'investigasi',
 'judul': 'Investigasi Sederhana: VirusTotal, WHOIS, dan Analisis Pesan',
 'ringkas': 'Pakai tiga tools di menu Tools untuk memeriksa tautan, domain, dan pesan yang '
            'mencurigakan, dan pahami cara membaca hasilnya.',
 'sub': [{'judul': '7.1 Mengapa perlu memeriksa, bukan menebak',
          'tingkat': 'Dasar',
          'isi': ['Kadang pesan atau tautan terlihat meyakinkan dan ciri-ciri yang kita pelajari '
                  'belum cukup untuk memutuskan. Pada saat itu kita bisa memakai alat bantu untuk '
                  'mengumpulkan bukti: reputasi tautan, usia domain, dan pola kata pada pesan. '
                  'Bukti tambahan membuat keputusan lebih tenang dan tidak asal curiga.',
                  'Ingat bahwa tidak ada alat yang sempurna. Hasil bersih bukan jaminan aman, dan '
                  'hasil buruk perlu dibaca bersama konteks. Tools hanyalah salah satu lapisan di '
                  'samping kebiasaanmu.'],
          'poin': ['Kumpulkan bukti sebelum memutuskan',
                   'Tidak ada alat yang 100 persen akurat',
                   'Gabungkan hasil tools dengan konteks',
                   'Jangan kirim data pribadi ke layanan mana pun']},
         {'judul': '7.2 VirusTotal: reputasi file, URL, dan domain',
          'tingkat': 'Menengah',
          'isi': ['VirusTotal mengumpulkan hasil dari puluhan mesin pemindai dan layanan reputasi. '
                  'Kamu memasukkan URL, domain, alamat IP, atau hash file, lalu melihat berapa '
                  'mesin yang menandainya berbahaya (malicious) atau mencurigakan (suspicious). '
                  'Hasil 0 deteksi berarti belum ada yang menandai, bukan berarti pasti aman, '
                  'apalagi untuk situs yang baru dibuat.',
                  'Tool ini memerlukan API key milik kamu sendiri yang bisa dibuat gratis di akun '
                  'VirusTotal. Perlu diingat bahwa data yang dikirim ke layanan pihak ketiga bisa '
                  'tersimpan di sana, jadi gunakan hanya untuk tautan atau hash yang memang ingin '
                  'kamu periksa, bukan data pribadi.'],
          'poin': ['Input: URL, domain, IP, atau hash file',
                   'Baca angka malicious dan suspicious',
                   '0 deteksi bukan jaminan aman',
                   'API key gratis punya batas permintaan per menit dan per hari',
                   'Jangan kirim tautan pribadi atau rahasia'],
          'gambar': 'investigasi-vt.svg',
          'kapsyen': 'VirusTotal menanyakan banyak mesin pemindai lalu merangkum hasilnya.'},
         {'judul': '7.3 WHOIS: siapa dan sejak kapan sebuah domain ada',
          'tingkat': 'Menengah',
          'isi': ['WHOIS menampilkan data pendaftaran domain: kapan dibuat, kapan kedaluwarsa, '
                  'siapa registrar-nya, dan name server yang dipakai. Informasi yang paling '
                  "berguna untuk mendeteksi penipuan adalah usia domain. Situs 'toko resmi' atau "
                  "'bank' yang baru dibuat beberapa hari lalu sangat mencurigakan.",
                  'Sebagian data pemilik disembunyikan oleh layanan privasi atau aturan '
                  'perlindungan data, jadi ketiadaan nama pemilik bukan bukti kejahatan. Fokuslah '
                  'pada tanggal pembuatan, registrar, dan kecocokan dengan klaim situs.'],
          'poin': ['Tanggal dibuat: domain sangat baru patut dicurigai',
                   'Tanggal kedaluwarsa dan registrar',
                   'Data pemilik sering disembunyikan',
                   'Cocokkan dengan klaim situs']},
         {'judul': '7.4 Analisis pesan scam dan menarik kesimpulan',
          'tingkat': 'Pendalaman',
          'isi': ['Tool analisis pesan mencari tanda bahaya yang sama dengan alasan di game Detektif Website '
                  '(kata-kata mendesak, identitas meragukan, minta data rahasia, minta uang, terlalu bagus, '
                  'menutupi jejak) ditambah tautan berbahaya. Tiap tanda punya bobot, dan kombinasi yang khas '
                  'penipuan (misalnya hadiah tapi harus bayar dulu) menambah skor. Tautan di dalam pesan ikut diperiksa.',
                  'Tool ini tetap bekerja dengan aturan, bukan AI. Angka penyamar huruf (h4d14h) sudah dikenali, '
                  'tapi ejaan yang sangat aneh bisa lolos dan konteks tidak dipahami seperti manusia. Anggap '
                  'hasilnya sebagai tanda awal, bukan putusan.',
                  'Alur investigasi yang baik: baca pesan, jalankan analisis pesan, periksa tautan '
                  'di VirusTotal, cek usia domain lewat WHOIS, lalu verifikasi ke kanal resmi. '
                  'Jika dua atau lebih sinyal buruk muncul, jangan klik dan laporkan.'],
          'poin': ['Pesan -> analisis kata -> cek tautan -> cek domain -> verifikasi resmi',
                   'Dua sinyal buruk atau lebih berarti jangan klik',
                   'Aturan kata kunci punya keterbatasan',
                   'Selalu tutup dengan verifikasi lewat kanal resmi'],
          'gambar': 'investigasi-alur.svg',
          'kapsyen': 'Alur investigasi: pesan, analisis, reputasi, usia domain, lalu verifikasi '
                     'resmi.'}]}
