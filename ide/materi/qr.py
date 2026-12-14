# ide/materi/qr.py
# Materi bab "QR Code Safety Advisor".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'qr',
 'judul': 'QR Code Safety Advisor',
 'ringkas': 'Pelajari cara menilai QR code sebelum kamu scan dan buka linknya.',
 'sub': [{'judul': '3.1 Apa itu QR code',
          'tingkat': 'Dasar',
          'isi': ['QR code adalah kotak-kotak berisi data, biasanya link. Isinya tidak bisa dibaca '
                  'mata, jadi penipu memakainya untuk membawa korban ke situs palsu (quishing).'],
          'poin': ['QR hanya pembawa data, tujuannya yang bisa berbahaya',
                   'Kita tidak bisa membaca isi QR dengan mata',
                   'Quishing: QR dipakai untuk mengarahkan ke situs palsu']},
         {'judul': '3.2 Tanda-tanda QR berbahaya',
          'tingkat': 'Menengah',
          'isi': ['Curigai QR yang ditempel sembarangan, menutupi QR asli, atau datang dari orang '
                  'tak dikenal. Sebelum dibuka, baca alamatnya. Waspadai link pendek dan alamat '
                  'aneh.'],
          'poin': ['Konteks tidak masuk akal atau terlalu menggiurkan',
                   'QR tempelan menutupi QR asli',
                   'http tanpa s dan domain aneh'],
          'contoh': 'Tujuan QR: http://parkir-promo.xyz/login-bayar. Ada http, akhiran .xyz, dan '
                    'kata login pada URL pembayaran.',
          'gambar': 'qr-quishing.svg'},
         {'judul': '3.3 Membaca URL dengan benar',
          'tingkat': 'Pendalaman',
          'isi': ['Cari alamat utama situsnya. Di bank.contoh.evil.top, pemiliknya evil.top, bukan '
                  'contoh. Penipu juga memakai salah ketik halus, misalnya angka 0 untuk huruf O.'],
          'poin': ['Cari domain utama: bagian sebelum akhiran',
                   'Waspadai 0 vs O, 1 vs l, dan tanda hubung berlebihan',
                   'Subdomain panjang sering dipakai untuk menyamarkan domain asli'],
          'gambar': 'qr-periksa.svg'},
         {'judul': '3.4 Kebiasaan aman saat memindai QR',
          'tingkat': 'Menengah',
          'isi': ['Lihat alamatnya sebelum membuka. Saat membayar, cek nama penerima. Jangan isi '
                  'password atau OTP dari halaman hasil scan QR.'],
          'poin': ['Lihat alamat tujuan sebelum membuka',
                   'Bayar lewat aplikasi resmi dan cek nama penerima',
                   'Jangan isi data sensitif dari halaman hasil scan']}]}
