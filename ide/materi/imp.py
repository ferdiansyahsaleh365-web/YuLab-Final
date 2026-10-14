# ide/materi/imp.py
# Materi bab "Misinformation & Impersonation Checker".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'imp',
 'judul': 'Misinformation & Impersonation Checker',
 'ringkas': 'Bedakan pesan asli dan tiruan, serta cek kabar sebelum dibagikan.',
 'sub': [{'judul': '4.1 Impersonation dan misinformation',
          'tingkat': 'Dasar',
          'isi': ['Impersonation adalah menyamar sebagai orang atau lembaga yang dipercaya, '
                  'seperti dosen, bank, kurir, atau admin kampus, agar korban menurut. '
                  'Misinformation adalah informasi yang salah dan tersebar, kadang tanpa niat '
                  'jahat karena orang meneruskan tanpa memeriksa. Jika kesalahan itu sengaja '
                  'dibuat untuk menipu atau memanipulasi, disebut disinformasi.',
                  "Keduanya sama-sama mengandalkan kepercayaan. Pesan dari 'dosen' lebih mudah "
                  'dituruti, dan kabar yang diteruskan teman lebih mudah dipercaya. Karena itu '
                  'pengirim yang terlihat meyakinkan belum tentu asli.'],
          'poin': ['Impersonation: menyamar jadi pihak tepercaya',
                   'Misinformation: informasi salah yang tersebar',
                   'Disinformasi: informasi salah yang sengaja dibuat',
                   'Nama dan foto profil mudah dipalsukan']},
         {'judul': '4.2 Ciri pesan penyamar',
          'tingkat': 'Menengah',
          'isi': ['Pesan penyamar biasanya datang dari nomor atau akun pribadi yang mengaku pihak '
                  'resmi. Isinya mengandung ancaman (akun diblokir, denda), perintah segera, dan '
                  'permintaan data seperti OTP atau password. Sering ada perintah untuk '
                  'merahasiakan percakapan agar korban tidak bertanya ke orang lain.',
                  'Pihak resmi tidak meminta OTP, password, atau PIN lewat chat. Mereka juga '
                  'jarang memakai ancaman dan tautan asing. Jika ada keraguan, hentikan percakapan '
                  'dan verifikasi lewat kanal resmi.'],
          'poin': ['Nomor pribadi yang mengaku pihak resmi',
                   'Ancaman diblokir, denda, atau sanksi',
                   'Perintah segera dan batas waktu',
                   'Meminta OTP, password, atau data pribadi',
                   'Disuruh merahasiakan dari orang lain'],
          'contoh': "'Saya Pak Dosen Pembimbing. Kirim kode OTP sekarang untuk update nilai. "
                    "Jangan bilang siapa-siapa.' Ada nomor tak dikenal, permintaan OTP, perintah "
                    'segera, dan perintah merahasiakan.',
          'gambar': 'imp-penyamar.svg',
          'kapsyen': 'Penyamar membujuk korban menyerahkan OTP lalu mengambil alih akun.'},
         {'judul': '4.3 Verifikasi out-of-band dan cek fakta',
          'tingkat': 'Pendalaman',
          'isi': ['Verifikasi out-of-band artinya mengonfirmasi lewat saluran yang berbeda dari '
                  'pesan yang masuk. Karena penyerang bisa mengendalikan saluran pesannya, '
                  'membalas pesan itu untuk bertanya tidak membantu. Cari kontak resmi sendiri: '
                  'buka aplikasi atau situs resmi, atau hubungi nomor yang tertera di kartu atau '
                  'situs.',
                  'Untuk kabar yang beredar, periksa sumber asli, tanggal, dan konteksnya. Cari '
                  'apakah media tepercaya atau situs pemeriksa fakta sudah membahasnya. Pembaruan '
                  'lama sering dipakai ulang seolah baru, dan tangkapan layar mudah direkayasa. '
                  'Jika belum pasti, tahan jarimu: jangan meneruskan.'],
          'poin': ['Konfirmasi lewat saluran lain yang kamu cari sendiri',
                   'Jangan pakai nomor atau tautan dari pesan itu',
                   'Periksa sumber asli, tanggal, dan konteks',
                   'Cari hasil cek fakta sebelum membagikan',
                   'Belum pasti berarti jangan diteruskan'],
          'gambar': 'imp-verifikasi.svg',
          'kapsyen': 'Verifikasi out-of-band: konfirmasi lewat jalur lain, bukan membalas pesan '
                     'itu.'},
         {'judul': '4.4 Teknologi peniru: suara dan video palsu',
          'tingkat': 'Pendalaman',
          'isi': ['Teknologi AI membuat suara dan video seseorang bisa ditiru dengan cukup '
                  'meyakinkan (deepfake). Penipu bisa menelepon dengan suara yang mirip atasan '
                  'atau keluarga untuk meminta uang mendesak. Karena itu suara atau wajah yang '
                  'terasa dikenal bukan lagi bukti identitas.',
                  'Pertahanan terbaiknya adalah prosedur: untuk permintaan uang atau data yang '
                  'penting, wajib konfirmasi lewat jalur kedua, misalnya menelepon balik ke nomor '
                  'yang tersimpan atau menanyakan hal yang hanya diketahui orang asli. Sepakati '
                  "'kata kunci keluarga' bila perlu."],
          'poin': ['Suara dan wajah bisa ditiru',
                   'Permintaan uang mendesak harus diverifikasi lewat jalur kedua',
                   'Telepon balik ke nomor yang sudah tersimpan',
                   'Tanyakan hal yang hanya diketahui orang asli']}]}
