# ide/profil.py
# Tipe kepribadian keamanan, dipilih dari bab dengan skor terendah di kuis akhir.
PROFIL = {'scam': {'tipe': 'Si Gampang Tergiur',
          'desk': 'Kamu masih mudah tergoda iming-iming dan tekanan waktu. Penipu suka sasaran '
                  "seperti ini karena kata 'untung besar' cepat bikin semangat.",
          'saran': 'Ulangi bab Cyber Scam Detective. Biasakan: tawaran yang terlalu bagus berarti '
                   'curiga dulu.'},
 'qr': {'tipe': 'Si Cepat Scan',
        'desk': 'Kamu cenderung scan dulu, mikir belakangan. Padahal QR code tidak bisa dibaca '
                'mata, jadi satu scan bisa membawamu ke halaman palsu.',
        'saran': 'Ulangi bab QR Code Safety Advisor. Biasakan lihat preview URL sebelum membuka '
                 'link.'},
 'firewall': {'tipe': 'Si Santai Bablas',
              'desk': 'Kebiasaan dasarmu masih ada yang longgar, entah di password, update, atau '
                      'cara menanggapi insiden.',
              'saran': 'Ulangi bab Human Firewall Challenge. Mulai dari satu kebiasaan kecil: '
                       'aktifkan MFA hari ini.'},
 'imp': {'tipe': 'Si Terlalu Percaya Nama',
         'desk': 'Kamu mudah percaya kalau pesan memakai nama orang atau lembaga yang dikenal. '
                 'Nama dan foto profil itu gampang ditiru.',
         'saran': 'Ulangi bab Misinformation & Impersonation Checker. Biasakan verifikasi lewat '
                  'kontak yang sudah kamu simpan.'},
 'dasar': {'tipe': 'Si Pemula Konsep',
           'desk': 'Istilah dasar seperti kerentanan, ancaman, dan CIA masih sering tertukar. '
                   'Padahal ini kerangka berpikir untuk semua bab lain.',
           'saran': 'Ulangi bab Dasar Keamanan Siber dan coba kelompokkan tiap contoh ke aset, '
                    'ancaman, kerentanan, dan risiko.'},
 'perangkat': {'tipe': 'Si Lupa Perawatan',
               'desk': 'Kamu paham tipuan, tetapi perawatan perangkat (update, backup, unduhan, '
                       'dan jaringan) masih terlewat.',
               'saran': 'Ulangi bab Keamanan Perangkat dan Jaringan, lalu aktifkan update otomatis '
                        'dan buat backup 3-2-1.'},
 'investigasi': {'tipe': 'Si Percaya Hasil Mentah',
                 'desk': 'Kamu cenderung menelan hasil tools tanpa menimbang konteks, atau '
                         'sebaliknya tidak memanfaatkannya.',
                 'saran': 'Ulangi bab Investigasi Sederhana dan latihan alur: pesan, tautan, '
                          'domain, lalu verifikasi resmi.'}}
