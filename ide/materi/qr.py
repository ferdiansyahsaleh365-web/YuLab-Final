# ide/materi/qr.py
# Materi bab 2 "Waspada Link, QR & File Palsu".
# (id bab tetap "qr" supaya alamat /materi/qr dan rujukan di game tidak berubah.)
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {
    'id': 'qr',
    'judul': 'Waspada Link, QR & File Palsu',
    'ringkas': 'Periksa alamat tautan, scan QR code, dan file mencurigakan sebelum dibuka atau diunduh.',
    'sub': [
        {'judul': '2.1 Membaca alamat tautan (URL) dengan benar',
         'tingkat': 'Dasar',
         'isi': ['Sebelum membuka tautan, baca alamatnya. Cari alamat utama situsnya (domain). Di '
                 'bank.contoh.evil.top, pemiliknya evil.top, bukan contoh. Penipu juga memakai salah ketik '
                 'halus, misalnya angka 0 untuk huruf O.',
                 'Waspadai juga link pendek, http tanpa s, dan akhiran domain yang aneh.'],
         'poin': ['Cari domain utama: bagian sebelum akhiran',
                  'Waspadai 0 vs O, 1 vs l, dan tanda hubung berlebihan',
                  'Subdomain panjang sering dipakai untuk menyamarkan domain asli',
                  'http tanpa s, link pendek, dan akhiran aneh perlu dicurigai'],
         'contoh': 'Tujuan: http://parkir-promo.xyz/login-bayar. Ada http, akhiran .xyz, dan kata login '
                   'pada URL pembayaran.',
         'gambar': 'qr-periksa.svg',
         'kapsyen': 'Baca alamat tujuan dulu, baik dari tautan maupun dari hasil pindai QR.'},
        {'judul': '2.2 QR code dan quishing',
         'tingkat': 'Menengah',
         'isi': ['QR code adalah kotak-kotak berisi data, biasanya link. Isinya tidak bisa dibaca mata, '
                 'jadi penipu memakainya untuk membawa korban ke situs palsu (quishing).',
                 'Curigai QR yang ditempel sembarangan, menutupi QR asli, atau datang dari orang tak '
                 'dikenal. Lihat alamatnya sebelum membuka. Saat membayar, cek nama penerima. Jangan isi '
                 'password atau OTP dari halaman hasil scan QR.'],
         'poin': ['QR hanya pembawa data, tujuannya yang bisa berbahaya',
                  'QR tempelan menutupi QR asli, atau datang dari orang tak dikenal',
                  'Lihat alamat tujuan sebelum membuka',
                  'Bayar lewat aplikasi resmi dan cek nama penerima',
                  'Jangan isi password atau OTP dari halaman hasil scan'],
         'gambar': 'qr-quishing.svg'},
        {'judul': '2.3 File dan unduhan mencurigakan',
         'tingkat': 'Pendalaman',
         'isi': ['File palsu sering datang sebagai undangan, jadwal, resi paket, atau tagihan. Malware '
                 'adalah program jahat, dan file .apk adalah aplikasi Android, jadi jadwal atau undangan '
                 'yang berbentuk .apk pasti janggal. Curigai juga nama file ganda seperti tagihan.pdf.exe.',
                 'Unduh dan perbarui aplikasi hanya dari sumber resmi, dan hindari aplikasi bajakan. '
                 'Cocokkan hash file kalau situs resminya menyediakan. Ragu? Periksa dulu link atau '
                 'hash-nya di VirusTotal (menu Tools).'],
         'poin': ['Unduh dari sumber resmi',
                  'Waspadai lampiran .apk dan ekstensi ganda',
                  'Cocokkan hash dengan sha256sum',
                  'Jangan menolak semua pembaruan: update dari sumber resmi menutup celah lama'],
         'contoh': 'Di Linux: sha256sum file.iso, lalu bandingkan hasilnya dengan hash di situs resmi. '
                   'Jika berbeda, jangan dipakai.'},
    ],
}
