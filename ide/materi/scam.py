# ide/materi/scam.py
# Materi bab 1 "Kenali Pola Penipuan".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {
    'id': 'scam',
    'judul': 'Kenali Pola Penipuan',
    'ringkas': 'Kenali modus penipuan sehari-hari: lowongan palsu, promo toko, hadiah, dan trik manipulasi.',
    'sub': [
        {'judul': '1.1 Mengenal scam dan tiga tanda utamanya',
         'tingkat': 'Dasar',
         'isi': ['Scam itu tipuan supaya kamu sendiri yang menyerahkan uang atau data. Penipu mengincar '
                 'orangnya, bukan sistemnya, karena membujuk orang biasanya lebih gampang daripada '
                 'membobol sistem. Cara membujuk ini disebut social engineering. Siapa saja bisa kena.',
                 'Curigai tiga hal: disuruh bayar dulu, hadiah tak masuk akal, dan didesak cepat.'],
         'poin': ['Diminta transfer atau bayar biaya dulu',
                  "Dipaksa cepat: 'hangus 1 jam', 'slot tinggal 2'",
                  'Meminta kode OTP, PIN, atau password'],
         'contoh': "'Selamat, kamu menang HP! Transfer ongkir Rp25.000 dalam 1 jam.' Ada permintaan "
                   'bayar di depan, imbalan besar, dan batas waktu sekaligus.',
         'gambar': 'scam-alur.svg'},
        {'judul': '1.2 Jenis-jenis scam populer',
         'tingkat': 'Menengah',
         'isi': ['Yang sering terjadi: hadiah palsu, lowongan kerja palsu, jual-beli di luar aplikasi, '
                 'investasi yang "pasti untung", pinjol ilegal, dan kenalan online yang ujungnya minta uang.',
                 'Di game Detektif Website, dua kelompok besarnya dibedakan. Penipuan mengincar uangmu '
                 'lewat tawaran atau tagihan palsu. Phishing mengincar akunmu: password, PIN, atau OTP.'],
         'poin': ['Lowongan bodong: biaya pendaftaran dan gaji tidak wajar',
                  'Investasi bodong: untung tetap dan dijamin',
                  'Pinjol ilegal: minta akses kontak dan galak menagih',
                  'Penipuan mengincar uang, phishing mengincar akun']},
        {'judul': '1.3 Psikologi di balik penipuan',
         'tingkat': 'Menengah',
         'isi': ['Penipu memainkan perasaan: panik, takut, atau senang berlebihan. Kalau merasakannya '
                 'gara-gara sebuah pesan, berhenti dulu dan cek lewat jalur lain.'],
         'poin': ["Urgensi: 'sekarang juga atau hangus'",
                  'Otoritas: mengaku aparat atau pihak resmi',
                  'Ketakutan: ancaman blokir, denda, atau pidana']},
    ],
}
