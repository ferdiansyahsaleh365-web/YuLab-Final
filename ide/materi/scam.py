# ide/materi/scam.py
# Materi bab "Cyber Scam Detective".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'scam',
 'judul': 'Cyber Scam Detective',
 'ringkas': 'Kenali penipuan online: hadiah palsu, lowongan bodong, investasi, dan marketplace.',
 'sub': [{'judul': '2.1 Mengenal scam',
          'tingkat': 'Dasar',
          'isi': ['Scam adalah penipuan yang membuat korban menyerahkan uang atau data dengan rela '
                  'karena dibujuk. Pelaku jarang membobol komputer. Yang mereka bobol adalah rasa '
                  'percaya, rasa takut, dan keinginan korban. Karena itu scam bisa menimpa siapa '
                  'saja, termasuk orang yang paham teknologi.',
                  'Tiga tanda paling umum yang bisa kamu kenali sejak awal adalah diminta bayar di '
                  'depan, imbalan yang tidak masuk akal, dan tekanan waktu. Jika dua dari tiga '
                  'muncul bersamaan, anggap pesan itu berisiko tinggi sampai terbukti sebaliknya.'],
          'poin': ['Diminta transfer atau bayar biaya dulu',
                   'Hadiah, gaji, atau untung terlalu besar',
                   "Dipaksa cepat: 'hangus 1 jam', 'slot tinggal 2'",
                   'Pengirim tidak dikenal atau mengaku pihak resmi lewat akun pribadi',
                   'Meminta kode OTP, PIN, atau password'],
          'contoh': "'Selamat, kamu menang HP! Transfer ongkir Rp25.000 dalam 1 jam.' Ada "
                    'permintaan bayar di depan, imbalan besar, dan batas waktu sekaligus.',
          'gambar': 'scam-alur.svg',
          'kapsyen': 'Alur penipuan: pesan palsu membujuk korban sampai uang berpindah ke penipu.'},
         {'judul': '2.2 Jenis-jenis scam populer',
          'tingkat': 'Menengah',
          'isi': ['Giveaway palsu memakai nama selebgram atau merek dan meminta biaya ongkir atau '
                  'pajak. Lowongan kerja bodong menjanjikan gaji besar untuk kerja ringan, lalu '
                  'meminta biaya pendaftaran atau seragam. Penipuan jual-beli mengajak pindah ke '
                  'luar aplikasi agar tidak ada perlindungan pembeli, atau meminta kode verifikasi '
                  "dengan alasan 'cek keaslian akun'.",
                  "Investasi bodong menjanjikan untung tetap yang tinggi dan 'dijamin', sering "
                  'memakai testimoni palsu dan skema ajak teman. Pinjaman online ilegal menawarkan '
                  'cair cepat, lalu menagih dengan ancaman dan menyebarkan data kontak. Romance '
                  "scam membangun kedekatan berminggu-minggu sebelum meminta uang untuk 'keadaan "
                  "darurat'."],
          'poin': ['Giveaway palsu: bayar ongkir atau pajak dulu',
                   'Lowongan bodong: biaya pendaftaran dan gaji tidak wajar',
                   'Jual-beli: diajak transaksi di luar aplikasi',
                   'Investasi bodong: untung tetap dan dijamin',
                   'Pinjol ilegal: minta akses kontak dan galak menagih',
                   'Romance scam: akrab cepat lalu minta uang']},
         {'judul': '2.3 Psikologi di balik penipuan',
          'tingkat': 'Menengah',
          'isi': ['Penipu memakai pola psikologis yang sama berulang kali. Urgensi membuatmu '
                  'bertindak tanpa berpikir. Otoritas (mengaku polisi, bank, atau dosen) membuatmu '
                  'patuh. Rasa takut (akun diblokir, denda) dan keserakahan (untung besar) '
                  'mengalahkan logika. Bukti sosial (banyak testimoni) membuat tawaran terasa '
                  'aman.',
                  'Mengetahui polanya membantumu mengambil jeda. Saat merasa terburu-buru, takut, '
                  'atau terlalu senang karena sebuah pesan, jadikan itu alarm: berhenti, tarik '
                  'napas, dan verifikasi dulu lewat jalur lain. Penipu sangat tidak suka ketika '
                  'korban punya waktu untuk berpikir.'],
          'poin': ["Urgensi: 'sekarang juga atau hangus'",
                   'Otoritas: mengaku aparat atau pihak resmi',
                   'Ketakutan: ancaman blokir, denda, atau pidana',
                   'Keserakahan: imbalan besar dengan usaha kecil',
                   'Bukti sosial: testimoni dan tangkapan layar yang mudah dipalsukan']},
         {'judul': '2.4 Verifikasi dan langkah jika sudah tertipu',
          'tingkat': 'Pendalaman',
          'isi': ['Verifikasi yang benar dilakukan lewat kanal yang kamu cari sendiri, bukan lewat '
                  'kontak di pesan. Cari akun atau situs resmi, periksa lewat aplikasi, dan '
                  'tanyakan ke orang lain sebelum membayar. Untuk lowongan, cek perusahaan di '
                  'situs resminya dan hubungi HRD lewat kontak yang tertera di sana. Untuk '
                  'investasi, periksa izin lembaga di situs regulator.',
                  'Jika sudah terlanjur tertipu, bergerak cepat membantu. Hentikan komunikasi, '
                  'kumpulkan bukti (tangkapan layar, nomor rekening, riwayat transaksi), segera '
                  'hubungi bank atau penyedia e-wallet untuk meminta pemblokiran, ganti password '
                  'akun yang terkait, lalu laporkan ke platform dan pihak berwenang. Jangan malu '
                  'melapor, karena laporanmu membantu korban lain.'],
          'poin': ['Verifikasi lewat kanal yang kamu cari sendiri',
                   'Jangan bayar sebelum ada bukti dan jalur resmi',
                   'Setelah tertipu: stop kontak, simpan bukti, hubungi bank',
                   'Ganti password dan aktifkan MFA pada akun terkait',
                   'Laporkan ke platform dan pihak berwenang'],
          'gambar': 'scam-aman.svg',
          'kapsyen': 'Alur aman: curiga, verifikasi lewat kanal resmi, lalu blokir dan laporkan.'}]}
