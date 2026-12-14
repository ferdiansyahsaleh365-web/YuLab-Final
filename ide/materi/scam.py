# ide/materi/scam.py
# Materi bab "Cyber Scam Detective".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'scam',
 'judul': 'Cyber Scam Detective',
 'ringkas': 'Kenali penipuan online: hadiah palsu, lowongan bodong, investasi, dan marketplace.',
 'sub': [{'judul': '2.1 Mengenal scam',
          'tingkat': 'Dasar',
          'isi': ['Scam itu tipuan supaya kamu sendiri yang menyerahkan uang atau data. Siapa saja '
                  'bisa kena. Curigai tiga hal: disuruh bayar dulu, hadiah tak masuk akal, dan '
                  'didesak cepat.'],
          'poin': ['Diminta transfer atau bayar biaya dulu',
                   "Dipaksa cepat: 'hangus 1 jam', 'slot tinggal 2'",
                   'Meminta kode OTP, PIN, atau password'],
          'contoh': "'Selamat, kamu menang HP! Transfer ongkir Rp25.000 dalam 1 jam.' Ada "
                    'permintaan bayar di depan, imbalan besar, dan batas waktu sekaligus.',
          'gambar': 'scam-alur.svg'},
         {'judul': '2.2 Jenis-jenis scam populer',
          'tingkat': 'Menengah',
          'isi': ['Yang sering terjadi: hadiah palsu, lowongan kerja palsu, jual-beli di luar '
                  'aplikasi, investasi yang "pasti untung", pinjol ilegal, dan kenalan online yang '
                  'ujungnya minta uang.'],
          'poin': ['Lowongan bodong: biaya pendaftaran dan gaji tidak wajar',
                   'Investasi bodong: untung tetap dan dijamin',
                   'Pinjol ilegal: minta akses kontak dan galak menagih']},
         {'judul': '2.3 Psikologi di balik penipuan',
          'tingkat': 'Menengah',
          'isi': ['Penipu memainkan perasaan: panik, takut, atau senang berlebihan. Kalau '
                  'merasakannya gara-gara sebuah pesan, berhenti dulu dan cek lewat jalur lain.'],
          'poin': ["Urgensi: 'sekarang juga atau hangus'",
                   'Otoritas: mengaku aparat atau pihak resmi',
                   'Ketakutan: ancaman blokir, denda, atau pidana']},
         {'judul': '2.4 Verifikasi dan langkah jika sudah tertipu',
          'tingkat': 'Pendalaman',
          'isi': ['Cek lewat kontak resmi yang kamu cari sendiri. Kalau sudah tertipu: stop balas, '
                  'simpan bukti, hubungi bank atau e-wallet, ganti password, lalu lapor.'],
          'poin': ['Verifikasi lewat kanal yang kamu cari sendiri',
                   'Setelah tertipu: stop kontak, simpan bukti, hubungi bank',
                   'Laporkan ke platform dan pihak berwenang'],
          'gambar': 'scam-aman.svg'}]}
