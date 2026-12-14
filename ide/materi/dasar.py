# ide/materi/dasar.py
# Materi bab "Dasar Keamanan Siber".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'dasar',
 'judul': 'Dasar Keamanan Siber',
 'ringkas': 'Kenali istilah dasarnya: apa yang dilindungi, apa bahayanya, dan di mana titik '
            'lemahnya.',
 'sub': [{'judul': '1.1 Apa itu keamanan siber dan mengapa manusia penting',
          'tingkat': 'Dasar',
          'isi': ['Keamanan siber artinya menjaga HP, laptop, akun, internet, dan data kita supaya '
                  'tidak diambil atau dirusak orang lain. Banyak kasus berawal dari hal kecil: '
                  'asal klik link, memberi kode OTP, atau memakai satu password untuk semua akun.',
                  'Penipu sering mengincar orangnya, karena membujuk orang biasanya lebih gampang '
                  'daripada membobol sistem. Cara membujuk ini disebut social engineering.'],
          'poin': ['Teknologi melindungi sistem, kebiasaan melindungi akun',
                   'Satu klik salah bisa membuka jalan ke seluruh akun',
                   'Penyerang menyasar emosi: takut, senang, buru-buru, dan rasa ingin menolong'],
          'contoh': "Seorang mahasiswa menerima pesan 'KRS Anda bermasalah, login di sini'. Sistem "
                    'kampus aman, tetapi halaman login palsu berhasil mengambil password karena ia '
                    'tidak memeriksa alamatnya.'},
         {'judul': '1.2 Segitiga CIA: Confidentiality, Integrity, Availability',
          'tingkat': 'Dasar',
          'isi': ['Ada tiga hal yang dijaga, disingkat CIA. Confidentiality (rahasia): hanya yang '
                  'berhak boleh melihat. Integrity (keaslian): data tidak diubah tanpa izin, '
                  'misalnya nilaimu di portal. Availability (bisa dipakai): data dan layanan ada '
                  'saat kamu butuh.',
                  'Contohnya: password dicuri berarti rahasia bocor. File dikunci penipu lalu '
                  'dimintai tebusan (ransomware) berarti tidak bisa dipakai. Nominal transfer '
                  'diubah berarti keasliannya rusak.'],
          'poin': ['Rahasia: password, OTP, dan data pribadi jangan dibagikan',
                   'Keaslian: pastikan file unduhan tidak diubah orang',
                   'Bisa dipakai: rajin backup (salin cadangan) dan update'],
          'gambar': 'dasar-cia.svg'},
         {'judul': '1.3 Aset, ancaman, kerentanan, dan risiko',
          'tingkat': 'Menengah',
          'isi': ['Aset adalah hal berharga milikmu: akun email, foto, data KTM, uang di e-wallet, '
                  'nama baik. Ancaman adalah yang bisa merugikan, misalnya penipu atau program '
                  'jahat (malware). Kerentanan adalah titik lemah, misalnya password gampang '
                  'ditebak atau aplikasi belum di-update.',
                  'Risiko muncul saat ancaman bisa memanfaatkan titik lemah. Ukurnya dari dua hal: '
                  'seberapa mungkin terjadi dan seberapa parah akibatnya. Tangani dulu yang '
                  'gampang terjadi dan akibatnya parah.'],
          'poin': ['Aset: apa yang dilindungi',
                   'Ancaman: siapa atau apa yang bisa merugikan',
                   'Kerentanan: celah yang membuat ancaman berhasil'],
          'contoh': 'Aset: akun e-wallet. Ancaman: penipu yang meminta OTP. Kerentanan: kebiasaan '
                    'percaya pada pesan yang mengatasnamakan bank. Risiko: saldo terkuras, '
                    'dampaknya besar dan kemungkinannya tinggi jika tidak waspada.',
          'gambar': 'dasar-risiko.svg'},
         {'judul': '1.4 Kontrol keamanan dan defense in depth',
          'tingkat': 'Pendalaman',
          'isi': ['Ada tiga cara mengurangi risiko: mencegah (misalnya verifikasi dua langkah), '
                  'mendeteksi (misalnya pemberitahuan ada login baru), dan memulihkan (misalnya '
                  'mengembalikan data dari backup). Bentuknya bisa alat, aturan atau pelatihan, '
                  'atau pengaman fisik seperti kunci ruangan.',
                  'Jangan bergantung pada satu pengaman (defense in depth). Kalau kamu terlanjur '
                  'mengisi password di situs palsu, verifikasi dua langkah (MFA) masih bisa '
                  'menghambat penipu, walau tidak selalu. Segera ganti passwordnya. Beri juga '
                  'akses seperlunya saja (least privilege).'],
          'poin': ['Cegah, ketahui, pulihkan',
                   'Pakai password berbeda, MFA, update, dan backup',
                   'Beri izin seperlunya saja']}]}
