# ide/materi/imp.py
# Materi bab "Misinformation & Impersonation Checker".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'imp',
 'judul': 'Misinformation & Impersonation Checker',
 'ringkas': 'Kenali orang yang menyamar, dan cek kabar sebelum kamu sebarkan.',
 'sub': [{'judul': '4.1 Impersonation dan misinformation',
          'tingkat': 'Dasar',
          'isi': ['Impersonation artinya pura-pura jadi orang lain, misalnya dosen atau bank. '
                  'Misinformation artinya kabar salah yang menyebar. Kalau sengaja dibuat untuk '
                  'menipu, namanya disinformasi.'],
          'poin': ['Impersonation: menyamar jadi pihak tepercaya',
                   'Misinformation: informasi salah yang tersebar',
                   'Disinformasi: informasi salah yang sengaja dibuat']},
         {'judul': '4.2 Ciri pesan penyamar',
          'tingkat': 'Menengah',
          'isi': ['Cirinya: akun pribadi mengaku resmi, mengancam, mendesak, minta OTP atau '
                  'password, atau minta dirahasiakan.'],
          'poin': ['Nomor pribadi yang mengaku pihak resmi',
                   'Ancaman diblokir, denda, atau sanksi',
                   'Perintah segera dan batas waktu'],
          'contoh': "'Saya Pak Dosen Pembimbing. Kirim kode OTP sekarang untuk update nilai. "
                    "Jangan bilang siapa-siapa.' Ada nomor tak dikenal, permintaan OTP, perintah "
                    'segera, dan perintah merahasiakan.',
          'gambar': 'imp-penyamar.svg'},
         {'judul': '4.3 Verifikasi out-of-band dan cek fakta',
          'tingkat': 'Pendalaman',
          'isi': ['Jangan tanya ke pengirimnya. Cek lewat jalur lain, misalnya situs atau nomor '
                  'resmi. Untuk berita, cek sumber dan tanggalnya. Belum yakin? Jangan '
                  'diteruskan.'],
          'poin': ['Konfirmasi lewat saluran lain yang kamu cari sendiri',
                   'Jangan pakai nomor atau tautan dari pesan itu',
                   'Periksa sumber asli, tanggal, dan konteks'],
          'gambar': 'imp-verifikasi.svg'},
         {'judul': '4.4 Teknologi peniru: suara dan video palsu',
          'tingkat': 'Pendalaman',
          'isi': ['Suara dan video sekarang bisa dipalsukan dengan AI (deepfake). Kalau ada yang '
                  'minta uang mendesak, telepon balik ke nomor yang sudah kamu simpan.'],
          'poin': ['Suara dan wajah bisa ditiru',
                   'Permintaan uang mendesak harus diverifikasi lewat jalur kedua',
                   'Telepon balik ke nomor yang sudah tersimpan']}]}
