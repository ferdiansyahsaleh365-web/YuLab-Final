# ide/game/teka_teki.py
# Tim Pengembangan Ide: isi game "Detektif Website".
#
# Pemain melihat website TIRUAN, membuka petunjuk (berbiaya poin), lalu memutuskan:
#   aman      : situs asli dan wajar dipakai
#   phishing  : mencuri akun, password, PIN, atau OTP
#   penipuan  : mengincar uang lewat tawaran atau tagihan palsu
#
# Aturan konten:
#   - Semua merek, nama orang, nomor, dan domain di sini FIKTIF. Jangan memakai nama bank, kampus,
#     atau toko yang benar-benar ada, dan jangan menulis URL sebagai tautan yang bisa diklik.
#   - Isian form hanya tampilan (bukan input sungguhan), jadi pemain tidak bisa mengetik data apa pun.
#   - Sertakan teka-teki berjawaban "aman" supaya pemain tidak terbiasa mencurigai semua situs.
#
# Format satu teka-teki:
#   id           : nama pendek unik (huruf kecil dan tanda hubung)
#   level        : mudah, menengah, atau sulit
#   judul        : nama teka-teki
#   situasi      : bagaimana pemain sampai ke halaman ini
#   url          : alamat yang tampil di bilah alamat (teks biasa)
#   halaman      : isi website tiruan (lihat contoh di bawah)
#   petunjuk_awal: petunjuk gratis
#   petunjuk     : petunjuk tambahan, masing-masing {nama, biaya, isi}
#   jawaban      : aman, phishing, atau penipuan
#   flag         : bukti berhasil, format YULAB{...}
#   indikator    : tanda-tanda yang seharusnya dikenali (tampil setelah menjawab)
#   penjelasan   : alasan jawaban yang tepat
#   materi       : daftar (id bab, nomor sub-bab mulai dari 0) untuk dibaca setelah menjawab

KEPUTUSAN = {
    "aman": {"nama": "Aman", "arti": "Situs asli dan wajar dipakai."},
    "phishing": {"nama": "Phishing", "arti": "Mencuri akun, password, PIN, atau OTP."},
    "penipuan": {"nama": "Penipuan", "arti": "Mengincar uangmu lewat tawaran atau tagihan palsu."},
}

# Poin dasar tiap level. Skor teka-teki = poin dasar - biaya petunjuk + bonus kecepatan.
LEVEL = {
    "mudah": {"nama": "Mudah", "poin": 100, "desk": "Satu atau dua tanda yang cukup jelas."},
    "menengah": {"nama": "Menengah", "poin": 200, "desk": "Beberapa tanda, termasuk satu situs yang asli."},
    "sulit": {"nama": "Sulit", "poin": 300, "desk": "Tanda yang halus, hasil tools yang bisa menyesatkan, dan satu situs yang asli."},
}

TEKA_TEKI = [
    # ------------------------------------------------------------------ MUDAH
    {
        "id": "toko-diskon",
        "level": "mudah",
        "judul": "Toko HP super murah",
        "situasi": "Iklan di media sosial dari toko Gerai Gawai Kilat (fiktif) menawarkan HP flagship terbaru dengan diskon 90%. Kamu membuka tautannya.",
        "url": "http://diskon-hp-batam.xyz/promo",
        "halaman": {
            "tema": "toko",
            "merek": "Gerai Gawai Kilat",
            "lencana": "Stok tinggal 3!",
            "judul": "HP Flagship X15 Pro cuma Rp1.499.000",
            "teks": [
                "Harga normal Rp15.999.000. Promo khusus hari ini saja, sebelum kehabisan.",
                "Pembayaran hanya lewat transfer ke rekening a.n. Budi Santoso (pemilik toko).",
            ],
            "daftar": ["Gratis ongkir ke seluruh Indonesia", "Garansi resmi 1 tahun"],
            "isian": ["Nama penerima", "Alamat lengkap", "Nomor WhatsApp"],
            "tombol": "Transfer dan pesan sekarang",
            "kaki": "Promo berakhir dalam 00:14:59",
        },
        "petunjuk_awal": "Perhatikan harga dan cara pembayarannya.",
        "petunjuk": [
            {"nama": "Cek WHOIS (simulasi)", "biaya": 20,
             "isi": "Domain diskon-hp-batam.xyz dibuat 4 hari lalu. Data pemiliknya disembunyikan."},
            {"nama": "Baca ulasan pembeli", "biaya": 20,
             "isi": "Ada 250 ulasan bintang 5. Semuanya ditulis dalam satu hari dengan kalimat yang hampir sama."},
            {"nama": "Cek kontak toko", "biaya": 10,
             "isi": "Tidak ada alamat toko fisik. Satu-satunya kontak adalah nomor WhatsApp pribadi."},
        ],
        "jawaban": "penipuan",
        "flag": "YULAB{diskon_90_persen_itu_umpan}",
        "indikator": [
            "Diskon 90% untuk barang baru tidak masuk akal.",
            "Ada tekanan waktu: stok tinggal 3 dan hitung mundur.",
            "Pembayaran ke rekening pribadi, tanpa rekening bersama atau marketplace.",
            "Tanpa HTTPS dan domain .xyz yang baru berumur 4 hari.",
        ],
        "penjelasan": "Ini penipuan belanja: yang diincar uangmu, bukan akunmu. Harga yang terlalu bagus, "
                      "tekanan waktu, dan transfer ke rekening pribadi adalah pola penipuan yang paling sering dilaporkan.",
        "materi": [("scam", 1)],
    },
    {
        "id": "kuota-gratis",
        "level": "mudah",
        "judul": "Klaim kuota gratis",
        "situasi": "SMS dari nomor tak dikenal: 'Selamat! Nomor Anda mendapat kuota 100 GB. Klaim di link berikut.' "
                   "Kamu membuka tautannya.",
        "url": "https://klaim-kuota-100gb.top/hadiah",
        "halaman": {
            "tema": "operator",
            "merek": "Promo Kuota Ceria",
            "lencana": "Hadiah pelanggan setia",
            "judul": "Klaim kuota 100 GB gratis",
            "teks": [
                "Masukkan nomor HP dan kode OTP yang kami kirim lewat SMS untuk mengaktifkan kuota.",
                "Kuota hangus jika tidak diklaim dalam 10 menit.",
            ],
            "daftar": [],
            "isian": ["Nomor HP", "Kode OTP (6 digit)"],
            "tombol": "Aktifkan kuota",
            "kaki": "Syarat dan ketentuan berlaku.",
        },
        "petunjuk_awal": "Halaman ini memakai HTTPS. Perhatikan data apa yang dimintanya.",
        "petunjuk": [
            {"nama": "Cek pengirim SMS", "biaya": 15,
             "isi": "SMS dikirim dari nomor pribadi +62 812-0000-0000, bukan dari nama resmi operator."},
            {"nama": "Cek WHOIS (simulasi)", "biaya": 20,
             "isi": "Domain klaim-kuota-100gb.top dibuat kemarin."},
            {"nama": "Lihat sumber halaman", "biaya": 25,
             "isi": "Isian form dikirim ke alamat kumpul-otp.top/simpan, bukan ke server operator."},
        ],
        "jawaban": "phishing",
        "flag": "YULAB{otp_bukan_untuk_dibagi}",
        "indikator": [
            "Halaman meminta kode OTP, padahal OTP hanya untuk kamu sendiri.",
            "Tautan datang dari SMS nomor pribadi, bukan dari operator.",
            "Ada tekanan waktu: hangus dalam 10 menit.",
            "Domain .top yang baru dibuat kemarin. Gembok HTTPS tetap ada, jadi gembok bukan jaminan.",
        ],
        "penjelasan": "Ini phishing: yang diincar kode OTP-mu supaya pelaku bisa masuk ke akunmu. "
                      "Operator asli tidak pernah meminta OTP lewat halaman web.",
        "materi": [("imp", 1)],
    },
    # --------------------------------------------------------------- MENENGAH
    {
        "id": "portal-palsu",
        "level": "menengah",
        "judul": "Verifikasi akun mahasiswa",
        "situasi": "Email bertanda 'Admin Akademik Politeknik Kenari' (kampus fiktif) memintamu memverifikasi akun dalam 24 jam supaya KRS tidak "
                   "terblokir. Kamu menekan tombol di email itu.",
        "url": "https://sso-politeknik-kenari.login-akun.site/verifikasi",
        "halaman": {
            "tema": "kampus",
            "merek": "Politeknik Kenari",
            "lencana": "",
            "judul": "Verifikasi akun mahasiswa",
            "teks": [
                "Akun Anda akan dinonaktifkan dalam 24 jam. Masuk sekarang untuk memverifikasi.",
            ],
            "daftar": [],
            "isian": ["NIM", "Password", "Kode OTP dari aplikasi autentikator"],
            "tombol": "Verifikasi",
            "kaki": "Bagian Akademik Politeknik Kenari",
        },
        "petunjuk_awal": "Tampilannya mirip portal kampus. Coba baca alamatnya dari kanan.",
        "petunjuk": [
            {"nama": "Lihat alamat portal resmi", "biaya": 20,
             "isi": "Portal resmi Politeknik Kenari ada di siakad.politeknik-kenari.ac.id."},
            {"nama": "Cek WHOIS (simulasi)", "biaya": 30,
             "isi": "Domain login-akun.site dibuat 2 hari lalu dan tidak terkait dengan kampus mana pun."},
            {"nama": "Cek pengirim email", "biaya": 30,
             "isi": "Email dikirim dari admin.akademik@mail-kampus-info.com, bukan dari domain kampus."},
        ],
        "jawaban": "phishing",
        "flag": "YULAB{baca_domain_dari_kanan}",
        "indikator": [
            "Domain utamanya login-akun.site. Nama kampus di depannya hanya subdomain buatan pelaku.",
            "Ancaman akun dinonaktifkan dalam 24 jam.",
            "Meminta password dan kode OTP sekaligus.",
            "Pengirim email bukan dari domain kampus.",
        ],
        "penjelasan": "Ini phishing. Siapa pun bisa menaruh nama kampus di depan domain miliknya. "
                      "Yang menentukan pemilik situs adalah domain utama di ujung kanan, sebelum garis miring pertama.",
        "materi": [("qr", 2), ("imp", 1)],
    },
    {
        "id": "portal-resmi",
        "level": "menengah",
        "judul": "Cek nilai di portal akademik",
        "situasi": "Kamu ingin mengecek nilai. Kamu membuka portal akademik dari bookmark yang kamu buat sendiri "
                   "saat orientasi mahasiswa baru di Politeknik Kenari (fiktif).",
        "url": "https://siakad.politeknik-kenari.ac.id/login",
        "halaman": {
            "tema": "kampus",
            "merek": "Politeknik Kenari",
            "lencana": "",
            "judul": "Sistem Informasi Akademik",
            "teks": [
                "Masuk dengan NIM dan password. Jangan bagikan password kepada siapa pun, termasuk staf kampus.",
            ],
            "daftar": ["Lupa password? Datang ke bagian akademik di gedung A lantai 1."],
            "isian": ["NIM", "Password"],
            "tombol": "Masuk",
            "kaki": "Politeknik Kenari",
        },
        "petunjuk_awal": "Tidak semua halaman login berbahaya. Perhatikan dari mana kamu membukanya.",
        "petunjuk": [
            {"nama": "Cek WHOIS (simulasi)", "biaya": 30,
             "isi": "Domain politeknik-kenari.ac.id terdaftar sejak 2016. Domain .ac.id hanya bisa didaftarkan "
                    "oleh institusi pendidikan dengan dokumen resmi."},
            {"nama": "Cek reputasi (simulasi)", "biaya": 30,
             "isi": "0 dari 90 mesin pemindai menandai domain ini. Riwayatnya sudah bertahun-tahun."},
            {"nama": "Periksa isi halaman", "biaya": 20,
             "isi": "Halaman hanya meminta NIM dan password. Tidak ada permintaan OTP, PIN, atau data kartu."},
        ],
        "jawaban": "aman",
        "flag": "YULAB{tidak_semua_login_jahat}",
        "indikator": [
            "Kamu sendiri yang membuka alamatnya lewat bookmark, bukan lewat tautan kiriman orang.",
            "Domain utama politeknik-kenari.ac.id cocok dengan kampusmu.",
            "Tidak ada desakan waktu dan tidak meminta data berlebihan.",
        ],
        "penjelasan": "Ini aman. Teka-teki ini melatihmu supaya tidak mencurigai semua halaman. "
                      "Yang membedakannya dari phishing: kamu sendiri yang membuka alamatnya, domainnya cocok, "
                      "dan halamannya tidak mendesak atau meminta data berlebihan.",
        "materi": [("investigasi", 0)],
    },
    # ------------------------------------------------------------------ SULIT
    {
        "id": "bank-mirip",
        "level": "sulit",
        "judul": "Internet banking dari iklan",
        "situasi": "Iklan teratas di hasil pencarian membawamu ke halaman internet banking yang mirip bank langgananmu, "
                   "Bank Maju Bersama (fiktif). Alamat asli bank itu bankmajubersama.com.",
        "url": "https://www.bankrnajubersama.com/ibank/login",
        "halaman": {
            "tema": "bank",
            "merek": "Bank Maju Bersama",
            "lencana": "",
            "judul": "Internet Banking",
            "teks": [
                "Demi keamanan, masukkan User ID, PIN, dan kode token untuk sinkronisasi akun Anda.",
            ],
            "daftar": [],
            "isian": ["User ID", "PIN", "Kode token / OTP"],
            "tombol": "Masuk",
            "kaki": "Bank Maju Bersama terdaftar dan diawasi oleh otoritas jasa keuangan.",
        },
        "petunjuk_awal": "Gemboknya ada dan desainnya rapi. Bandingkan alamatnya huruf demi huruf.",
        "petunjuk": [
            {"nama": "Perbesar alamat", "biaya": 40,
             "isi": "Jika dieja: b-a-n-k-r-n-a-j-u. Huruf 'r' dan 'n' yang berdempetan sengaja dipakai supaya terlihat seperti 'm'."},
            {"nama": "Cek WHOIS (simulasi)", "biaya": 40,
             "isi": "bankrnajubersama.com dibuat 5 hari lalu. bankmajubersama.com terdaftar sejak 2009."},
            {"nama": "Lihat sertifikat (simulasi)", "biaya": 30,
             "isi": "Sertifikat HTTPS gratis yang terbit 4 hari lalu. Gembok hanya membuktikan koneksinya terenkripsi, "
                    "bukan pemiliknya jujur."},
        ],
        "jawaban": "phishing",
        "flag": "YULAB{rn_bukan_m}",
        "indikator": [
            "Huruf 'rn' menggantikan 'm' (typosquatting).",
            "Domain baru 5 hari meniru bank yang sudah ada sejak 2009.",
            "Meminta PIN dan kode token sekaligus di halaman login.",
            "Datang dari iklan pencarian, bukan dari aplikasi resmi atau alamat yang kamu ketik sendiri.",
        ],
        "penjelasan": "Ini phishing dengan typosquatting: domainnya dibuat mirip satu huruf supaya lolos dari mata. "
                      "Bank membuka internet banking lewat aplikasi atau alamat yang kamu ketik sendiri, bukan lewat iklan.",
        "materi": [("qr", 2), ("investigasi", 2)],
    },
    {
        "id": "lowongan-kerja",
        "level": "sulit",
        "judul": "Lowongan kerja admin gudang",
        "situasi": "Temanmu meneruskan lowongan 'Admin Gudang, gaji Rp8 juta, tanpa pengalaman'. "
                   "Kamu membuka situs karier perusahaannya, PT Sinar Logistik Mandiri (fiktif).",
        "url": "https://karir.sinarlogistikmandiri.com/lowongan/admin-gudang",
        "halaman": {
            "tema": "karier",
            "merek": "PT Sinar Logistik Mandiri",
            "lencana": "Kuota terbatas: 5 orang",
            "judul": "Lowongan: Admin Gudang",
            "teks": [
                "Gaji Rp8.000.000 per bulan, tanpa pengalaman, langsung kerja minggu depan.",
                "Peserta yang lolos wajib membayar biaya pelatihan dan seragam Rp350.000 ke rekening HRD "
                "a.n. Rina Purnama sebelum jadwal interview dikirim.",
            ],
            "daftar": ["Interview online lewat WhatsApp"],
            "isian": ["Nama lengkap", "Nomor WhatsApp", "Foto KTP"],
            "tombol": "Daftar dan bayar",
            "kaki": "PT Sinar Logistik Mandiri",
        },
        "petunjuk_awal": "Situs ini memakai HTTPS dan domain yang sudah lama. Apakah itu cukup?",
        "petunjuk": [
            {"nama": "Cek reputasi (simulasi)", "biaya": 30,
             "isi": "0 dari 90 mesin pemindai menandai situs ini. Tidak ada malware atau phishing yang dikenali."},
            {"nama": "Cek WHOIS (simulasi)", "biaya": 30,
             "isi": "Domain terdaftar sejak 3 tahun lalu, tetapi data pemiliknya berganti bulan lalu."},
            {"nama": "Cek ke sumber resmi", "biaya": 40,
             "isi": "Kantor perusahaan, saat ditelepon lewat nomor di direktori resmi, menyatakan tidak pernah "
                    "memungut biaya rekrutmen."},
        ],
        "jawaban": "penipuan",
        "flag": "YULAB{tools_bersih_bukan_jaminan}",
        "indikator": [
            "Diminta membayar sebelum interview, ke rekening pribadi.",
            "Gaji tinggi tanpa pengalaman dan kuota yang dibatasi supaya kamu terburu-buru.",
            "Interview hanya lewat WhatsApp.",
            "Hasil pemindai yang bersih bukan jaminan: penipuannya ada di isi tawaran, bukan di kode situs.",
        ],
        "penjelasan": "Ini penipuan lowongan kerja. Pemindai keamanan mengenali malware dan phishing teknis, "
                      "bukan janji palsu. Penipuan seperti ini hanya terlihat dari isi tawarannya dan dari "
                      "verifikasi ke kanal resmi.",
        "materi": [("scam", 1), ("investigasi", 3)],
    },
    {
        "id": "unduhan-resmi",
        "level": "sulit",
        "judul": "Pembaruan aplikasi catatan",
        "situasi": "Aplikasi AksaraPad (fiktif) di laptopmu menampilkan pemberitahuan versi baru. Kamu menekan "
                   "'Lihat pembaruan' dari menu aplikasi itu sendiri, lalu halaman unduhan terbuka.",
        "url": "https://unduh.aksarapad.com/versi/5.2",
        "halaman": {
            "tema": "unduhan",
            "merek": "AksaraPad",
            "lencana": "Versi 5.2",
            "judul": "Unduh AksaraPad 5.2 untuk Windows",
            "teks": [
                "Perbaikan keamanan dan bug pada fitur sinkronisasi. Pembaruan gratis untuk semua pengguna.",
                "SHA-256: 9f2c1a7e4b8d0c3f5a6e7d8c9b0a1f2e3d4c5b6a7980f1e2d3c4b5a6978f0e1d",
            ],
            "daftar": ["Ukuran file 48 MB", "Catatan rilis lengkap ada di blog resmi"],
            "isian": [],
            "tombol": "Unduh aksarapad-5.2-setup.exe",
            "kaki": "AksaraPad, sejak 2014",
        },
        "petunjuk_awal": "Ada file .exe yang harus diunduh. Itu saja belum cukup untuk menilai.",
        "petunjuk": [
            {"nama": "Cocokkan checksum (simulasi)", "biaya": 40,
             "isi": "Hasil sha256sum file yang terunduh sama persis dengan SHA-256 di halaman dan di catatan rilis resmi."},
            {"nama": "Cek WHOIS (simulasi)", "biaya": 30,
             "isi": "Domain aksarapad.com terdaftar sejak 2014 dan pemiliknya tidak berganti."},
            {"nama": "Cek reputasi (simulasi)", "biaya": 30,
             "isi": "0 dari 90 mesin pemindai menandai file dan domain ini."},
        ],
        "jawaban": "aman",
        "flag": "YULAB{hash_cocok_file_utuh}",
        "indikator": [
            "Halaman dibuka dari menu aplikasi itu sendiri, bukan dari iklan atau pesan orang lain.",
            "Domain utama aksarapad.com cocok dan sudah lama.",
            "Checksum SHA-256 cocok, artinya file tidak diubah dalam perjalanan.",
            "Tidak meminta login, pembayaran, atau mematikan antivirus.",
        ],
        "penjelasan": "Ini aman. File .exe tidak otomatis berbahaya. Yang menentukan: sumbernya resmi, kamu membukanya "
                      "dari aplikasi sendiri, dan checksum-nya cocok. Inilah gunanya hash SHA-256 untuk menjaga integritas file.",
        "materi": [("perangkat", 1), ("perangkat", 0)],
    },
]
