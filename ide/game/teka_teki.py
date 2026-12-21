# ide/game/teka_teki.py
# Tim Pengembangan Ide: isi game "Detektif Website".
#
# Tiap kasus dimulai dari PESAN tiruan (email, chat, SMS, DM, iklan, atau notifikasi aplikasi) yang membawa
# pemain ke sebuah WEBSITE tiruan (dan di satu kasus juga PROFIL media sosial tiruan). Pemain memeriksa
# bagian-bagiannya, MENANDAI bagian yang mencurigakan beserta ALASANNYA, boleh memakai satu alat dari
# KOTAK ALAT TERSEMBUNYI (gratis), lalu memutuskan:
#   aman      : situs asli dan wajar dipakai
#   phishing  : mencuri akun, password, PIN, atau OTP
#   penipuan  : mengincar uang lewat tawaran atau tagihan palsu
#
# Aturan konten:
#   - Semua merek, nama orang, nomor, aplikasi, dan domain di sini FIKTIF. Jangan memakai nama bank, kampus,
#     toko, atau aplikasi yang benar-benar ada, dan jangan menulis URL sebagai tautan yang bisa diklik.
#   - Isian form hanya tampilan (bukan input sungguhan), jadi pemain tidak bisa mengetik data apa pun.
#   - Sertakan kasus berjawaban "aman" supaya pemain tidak terbiasa mencurigai semua situs.
#   - ADIL untuk pemain: SEMUA bagian yang memang mencurigakan wajib diberi "bukti". Kalau ada bagian
#     mencurigakan tanpa "bukti", pemain yang menandainya malah kena potongan poin.
#
# Bagian yang bisa ditandai ditulis sebagai teks biasa (bagian wajar), atau sebagai dict:
#   {"teks": "...", "bukti": "kenapa mencurigakan", "jenis": "desak", "periksa": "yang terlihat saat diperiksa"}
#   bukti   : isi HANYA kalau bagian ini tanda bahaya. Pemain dapat poin kalau menandainya.
#   jenis   : alasan yang tepat, salah satu kunci JENIS_TANDA di bawah. Boleh daftar kalau dua alasan sama-sama
#             masuk akal, misalnya ["umpan", "desak"]. Alasan tepat = poin penuh, alasan lain = setengah.
#   periksa : info gratis saat diperiksa, seperti di browser asli (alamat asli tautan, alamat email pengirim,
#             pemilik sertifikat). Info yang butuh penyelidikan lebih (WHOIS, ulasan) taruh di alat.
#
# Format satu kasus:
#   id, level (mudah/menengah/sulit), judul
#   situasi      : bagaimana pemain sampai ke sini (tampil di catatan)
#   pesan        : pesan pembuka (boleh None kalau pemain membuka situsnya sendiri)
#       aplikasi : email, chat, sms, dm, iklan, atau notif
#       nama     : nama yang tampil di kepala aplikasi
#       waktu    : jam pesan masuk
#       pengirim : bagian (nama pengirim yang terlihat; alamat aslinya di "periksa")
#       subjek   : bagian (email dan iklan saja, boleh dihapus)
#       isi      : daftar bagian (paragraf atau gelembung pesan)
#       tautan   : bagian yang membuka website. Tidak bisa ditandai, hanya diperiksa lalu dibuka.
#       tautan_profil: (opsional) bagian yang membuka profil media sosial, juga tidak bisa ditandai
#       diteruskan: True kalau pesannya diteruskan dari orang lain (opsional)
#   url          : bagian alamat di bilah browser (teks dimulai http:// atau https://)
#   halaman      : tema, merek, lencana, judul, teks[], daftar[], isian[], tombol, kaki (semua berupa bagian)
#   profil       : (opsional) profil media sosial tiruan: aplikasi, nama, inisial, akun, angka, bio, tentang,
#                  post: [{gambar, warna, teks, suka, komentar}]. akun/angka/bio/tentang/teks/komentar berupa bagian.
#   petunjuk_awal: petunjuk gratis
#   alat_di      : id bagian tempat KOTAK ALAT disembunyikan. Pilih bagian yang WAJAR (bukan bukti), supaya
#                  menemukan kotak alat tidak membocorkan jawaban. Id bagian: pengirim, subjek, pesan-0, ...,
#                  url, merek, lencana, judul, teks-0, ..., daftar-0, ..., isian-0, ..., tombol, kaki,
#                  dan untuk profil: akun, angka, bio, tentang, post-0, ..., komentar-0, ...
#   alat         : tepat 3 alat {nama, isi}. Pemain hanya boleh memakai SATU, gratis. Buat hasilnya berbeda
#                  kegunaannya (ada yang menyesatkan, ada yang menentukan), supaya pemain harus berpikir.
#   jawaban      : aman, phishing, atau penipuan
#   flag         : bukti berhasil, format YULAB{...}
#   akibat       : simulasi akibat kalau keputusannya keliru {judul, saldo: [awal, akhir] (opsional), notif: [...]}.
#                  Untuk kasus phishing/penipuan: akibat kalau pemain percaya. Untuk kasus aman: akibat kalau terlalu curiga.
#   penjelasan   : alasan jawaban yang tepat
#   materi       : daftar (id bab, nomor sub-bab mulai dari 0) untuk dibaca setelah menjawab.
#                  Untuk panduan di menu Tools pakai ("tools", kunci), kunci dari ide/panduan.py: alur, vt, whois, pesan

KEPUTUSAN = {
    "aman": {"nama": "Aman", "arti": "Asli dan wajar."},
    "phishing": {"nama": "Phishing", "arti": "Curi akun, password, OTP."},
    "penipuan": {"nama": "Penipuan", "arti": "Incar uangmu."},
}

# Alasan yang bisa dipilih pemain saat menandai bagian yang mencurigakan
JENIS_TANDA = {
    "desak": {"ikon": "⏰", "nama": "Kata-kata yang mendesak", "arti": "Batas waktu, stok terbatas, ancaman akun ditutup."},
    "identitas": {"ikon": "🎭", "nama": "Identitas meragukan", "arti": "Pengirim, akun, atau alamat situs yang palsu, baru, atau tidak cocok."},
    "data": {"ikon": "🔑", "nama": "Minta data rahasia", "arti": "Password, OTP, PIN, token, atau foto KTP."},
    "uang": {"ikon": "💸", "nama": "Minta uang", "arti": "Transfer, biaya pendaftaran, atau tagihan tambahan."},
    "umpan": {"ikon": "🎁", "nama": "Terlalu bagus untuk jadi nyata", "arti": "Diskon gila, hadiah undian, gaji tinggi tanpa syarat."},
    "jejak": {"ikon": "🙈", "nama": "Menutupi jejak", "arti": "Komentar dimatikan, ulasan palsu, identitas pemilik disembunyikan."},
}

# poin : poin dasar keputusan yang tepat
# bukti: poin tiap bukti yang ditandai dengan benar (dan potongan tiap tanda yang salah)
LEVEL = {
    "mudah": {"nama": "Mudah", "poin": 100, "bukti": 20, "desk": "Tanda bahaya yang cukup jelas."},
    "menengah": {"nama": "Menengah", "poin": 200, "bukti": 30, "desk": "Pesan dan situs yang lebih rapi, termasuk satu situs asli."},
    "sulit": {"nama": "Sulit", "poin": 300, "bukti": 40,
              "desk": "Situs rapi, hasil tools yang bisa menyesatkan, dan jebakan buat yang asal tandai."},
}

TEKA_TEKI = [
    # ------------------------------------------------------------------ MUDAH
    {
        "id": "toko-diskon",
        "level": "mudah",
        "judul": "Toko HP super murah",
        "situasi": "Kamu lagi scroll media sosial, lalu ada DM dari akun toko yang belum pernah kamu ikuti.",
        "pesan": {
            "aplikasi": "dm",
            "nama": "Pesan langsung",
            "waktu": "19.42",
            "pengirim": {"teks": "@gerai.gawai.kilat",
                         "periksa": "Profil akun: dibuat 9 hari lalu, 41 pengikut, belum ada foto produk selain iklan ini.",
                         "bukti": "Akun toko yang baru berumur 9 hari dan belum punya riwayat jualan.", "jenis": "identitas"},
            "isi": [
                "Halo kak! Kakak terpilih dapat harga khusus HP Flagship X15 Pro 😍",
                {"teks": "Cuma Rp1.499.000, tapi promonya habis jam 12 malam ini ya kak!",
                 "bukti": "Desakan waktu supaya kamu tidak sempat berpikir atau membandingkan harga.", "jenis": "desak"},
            ],
            "tautan": {"teks": "diskon-hp-batam.xyz/promo", "periksa": "Tautan ini menuju http://diskon-hp-batam.xyz/promo"},
        },
        "url": {"teks": "http://diskon-hp-batam.xyz/promo",
                "periksa": "Tidak ada gembok: koneksinya tidak terenkripsi. Domain utama: diskon-hp-batam.xyz",
                "bukti": "Tanpa HTTPS, dan domainnya diskon-hp-batam.xyz, tidak sama dengan nama toko.", "jenis": "identitas"},
        "halaman": {
            "tema": "toko",
            "merek": "Gerai Gawai Kilat",
            "lencana": {"teks": "Stok tinggal 3!", "bukti": "Stok 'tinggal 3' adalah tekanan supaya kamu buru-buru membeli.", "jenis": "desak"},
            "judul": {"teks": "HP Flagship X15 Pro cuma Rp1.499.000",
                      "bukti": "Diskon 90% untuk HP baru tidak masuk akal. Harga yang terlalu bagus adalah umpan.", "jenis": "umpan"},
            "teks": [
                "Harga normal Rp15.999.000. Barang baru, segel, garansi resmi.",
                {"teks": "Pembayaran hanya lewat transfer ke rekening a.n. Budi Santoso (pemilik toko).",
                 "bukti": "Transfer ke rekening pribadi, tanpa rekening bersama atau marketplace. Uangnya tidak bisa ditarik lagi.", "jenis": "uang"},
            ],
            "daftar": ["Gratis ongkir ke seluruh Indonesia", "★★★★★ 250 ulasan pembeli"],
            "isian": ["Nama penerima", "Alamat lengkap", "Nomor WhatsApp"],
            "tombol": {"teks": "Transfer dan pesan sekarang", "periksa": "Tombol ini membuka chat ke nomor pribadi +62 812-0000-1111."},
            "kaki": "© Gerai Gawai Kilat · Batam",
        },
        "petunjuk_awal": "Bandingkan harganya dengan harga normal, lalu perhatikan cara bayarnya.",
        "alat_di": "daftar-1",
        "alat": [
            {"nama": "Cek WHOIS (simulasi)",
             "isi": "Domain diskon-hp-batam.xyz dibuat 4 hari lalu. Data pemiliknya disembunyikan."},
            {"nama": "Baca ulasan pembeli",
             "isi": "250 ulasan bintang 5 ditulis dalam satu hari dengan kalimat yang hampir sama."},
            {"nama": "Cek kontak toko",
             "isi": "Tidak ada alamat toko fisik. Satu-satunya kontak adalah nomor WhatsApp pribadi."},
        ],
        "jawaban": "penipuan",
        "flag": "YULAB{diskon_90_persen_itu_umpan}",
        "akibat": {
            "judul": "Uang Rp1.499.000 melayang, HP-nya tidak pernah datang",
            "saldo": [1650000, 151000],
            "notif": [
                "19.58 · Mobile banking: transfer Rp1.499.000 ke BUDI SANTOSO berhasil.",
                "20.03 · @gerai.gawai.kilat: Kak, ada biaya asuransi pengiriman Rp250.000 lagi ya, biar paketnya jalan.",
                "21.15 · Akun @gerai.gawai.kilat tidak ditemukan.",
                "Besoknya · Nomor penjual tidak aktif. Transfer ke rekening pribadi tidak bisa dibatalkan.",
            ],
        },
        "penjelasan": "Ini penipuan belanja: yang diincar uangmu, bukan akunmu. Harga yang terlalu bagus, "
                      "tekanan waktu, dan transfer ke rekening pribadi adalah pola penipuan yang paling sering dilaporkan.",
        "materi": [("scam", 1)],
    },
    {
        "id": "kuota-gratis",
        "level": "mudah",
        "judul": "Klaim kuota gratis",
        "situasi": "Pagi-pagi ada SMS masuk soal hadiah kuota. Kamu tidak pernah ikut undian apa pun.",
        "pesan": {
            "aplikasi": "sms",
            "nama": "SMS",
            "waktu": "08.15",
            "pengirim": {"teks": "+62 812-0000-0000",
                         "periksa": "Nomor HP pribadi biasa, tidak tersimpan di kontakmu. Promo operator biasanya dikirim dengan nama resmi, bukan nomor HP.",
                         "bukti": "Promo 'operator' dikirim dari nomor HP pribadi, bukan dari nama resmi operator.", "jenis": "identitas"},
            "isi": [
                {"teks": "SELAMAT! Nomor Anda terpilih mendapat kuota 100 GB dari Promo Kuota Ceria.",
                 "bukti": "Hadiah dari undian yang tidak pernah kamu ikuti.", "jenis": "umpan"},
                {"teks": "Klaim sebelum 10 menit atau hadiah hangus:", "bukti": "Desakan waktu 10 menit supaya kamu panik.", "jenis": "desak"},
            ],
            "tautan": {"teks": "klaim-kuota-100gb.top/hadiah", "periksa": "Tautan ini menuju https://klaim-kuota-100gb.top/hadiah"},
        },
        "url": {"teks": "https://klaim-kuota-100gb.top/hadiah",
                "periksa": "Ada gembok: koneksinya terenkripsi. Sertifikat diterbitkan untuk klaim-kuota-100gb.top.",
                "bukti": "Domain .top yang tidak ada hubungannya dengan operator. Gemboknya ada, jadi gembok bukan jaminan.", "jenis": "identitas"},
        "halaman": {
            "tema": "operator",
            "merek": "Promo Kuota Ceria",
            "lencana": "Hadiah pelanggan setia",
            "judul": "Klaim kuota 100 GB gratis",
            "teks": [
                {"teks": "Masukkan nomor HP dan kode OTP yang kami kirim lewat SMS untuk mengaktifkan kuota.",
                 "bukti": "Meminta kode OTP. OTP hanya untuk kamu sendiri, tidak untuk diketik di situs hadiah.", "jenis": "data"},
                "Kuota aktif otomatis setelah verifikasi berhasil.",
            ],
            "daftar": [],
            "isian": ["Nomor HP", {"teks": "Kode OTP (6 digit)", "bukti": "Kolom kode OTP. Siapa pun yang memegang OTP-mu bisa masuk ke akunmu.", "jenis": "data"}],
            "tombol": "Aktifkan kuota",
            "kaki": "Syarat dan ketentuan berlaku.",
        },
        "petunjuk_awal": "Halaman ini memakai HTTPS. Perhatikan data apa yang dimintanya.",
        "alat_di": "kaki",
        "alat": [
            {"nama": "Cek WHOIS (simulasi)",
             "isi": "Domain klaim-kuota-100gb.top dibuat kemarin."},
            {"nama": "Lihat sumber halaman",
             "isi": "Isian form dikirim ke alamat kumpul-otp.top/simpan, bukan ke server operator."},
            {"nama": "Lihat sertifikat (simulasi)",
             "isi": "Sertifikat HTTPS gratis yang terbit kemarin. Gembok hanya berarti koneksinya terenkripsi, bukan pemiliknya jujur."},
        ],
        "jawaban": "phishing",
        "flag": "YULAB{otp_bukan_untuk_dibagi}",
        "akibat": {
            "judul": "Akun chat-mu diambil alih",
            "notif": [
                "08.21 · ChatKu: kode verifikasimu dipakai untuk masuk di perangkat lain.",
                "08.23 · ChatKu: kamu keluar dari akun di HP ini.",
                "08.30 · Teman-temanmu menerima pesan 'pinjam uang dulu, besok diganti' dari akunmu.",
                "Siangnya · Tiga temanmu sudah transfer ke pelaku karena mengira itu kamu.",
            ],
        },
        "penjelasan": "Ini phishing: yang diincar kode OTP-mu supaya pelaku bisa masuk ke akunmu. "
                      "Operator asli tidak pernah meminta OTP lewat halaman web, dan hadiah dari undian yang tidak kamu ikuti hampir pasti umpan.",
        "materi": [("imp", 1)],
    },
    # --------------------------------------------------------------- MENENGAH
    {
        "id": "portal-palsu",
        "level": "menengah",
        "judul": "Verifikasi akun mahasiswa",
        "situasi": "Ada email masuk yang tampaknya dari bagian akademik Politeknik Kenari (kampus fiktif), kampusmu.",
        "pesan": {
            "aplikasi": "email",
            "nama": "Kotak masuk",
            "waktu": "21.47",
            "pengirim": {"teks": "Admin Akademik Politeknik Kenari",
                         "periksa": "Alamat asli pengirim: admin.akademik@mail-kampus-info.com",
                         "bukti": "Nama pengirimnya 'Admin Akademik', tetapi alamat aslinya dari mail-kampus-info.com, bukan domain kampus politeknik-kenari.ac.id.", "jenis": "identitas"},
            "subjek": {"teks": "[PENTING] Akun Anda akan dinonaktifkan dalam 24 jam",
                       "bukti": "Ancaman akun dinonaktifkan dalam 24 jam supaya kamu panik.", "jenis": "desak"},
            "isi": [
                "Yth. Mahasiswa,",
                "Sistem kami sedang memperbarui data mahasiswa semester ini. Silakan lakukan verifikasi melalui tombol di bawah.",
                "Salam, Bagian Akademik",
            ],
            "tautan": {"teks": "Verifikasi Akun", "periksa": "Tombol ini menuju https://sso-politeknik-kenari.login-akun.site/verifikasi"},
        },
        "url": {"teks": "https://sso-politeknik-kenari.login-akun.site/verifikasi",
                "periksa": "Ada gembok. Sertifikat diterbitkan untuk *.login-akun.site.",
                "bukti": "Domain utamanya login-akun.site. Nama kampus di depannya hanya subdomain buatan pelaku.", "jenis": "identitas"},
        "halaman": {
            "tema": "kampus",
            "merek": "Politeknik Kenari",
            "lencana": "",
            "judul": "Verifikasi akun mahasiswa",
            "teks": [
                {"teks": "Akun Anda akan dinonaktifkan dalam 24 jam. Masuk sekarang untuk memverifikasi.",
                 "bukti": "Desakan 24 jam diulang lagi di halaman.", "jenis": "desak"},
            ],
            "daftar": [],
            "isian": ["NIM", "Password", {"teks": "Kode OTP dari aplikasi autentikator",
                                          "bukti": "Meminta password dan kode OTP sekaligus: pelaku butuh keduanya untuk masuk ke akunmu.", "jenis": "data"}],
            "tombol": "Verifikasi",
            "kaki": "Bagian Akademik Politeknik Kenari",
        },
        "petunjuk_awal": "Tampilannya mirip portal kampus. Coba baca alamatnya dari kanan.",
        "alat_di": "merek",
        "alat": [
            {"nama": "Lihat alamat portal resmi",
             "isi": "Portal resmi Politeknik Kenari ada di siakad.politeknik-kenari.ac.id."},
            {"nama": "Cek WHOIS (simulasi)",
             "isi": "Domain login-akun.site dibuat 2 hari lalu dan tidak terkait dengan kampus mana pun."},
            {"nama": "Cek header email (simulasi)",
             "isi": "Email dikirim lewat layanan kirim massal, bukan server kampus. Balasannya diarahkan ke verif.akun.kampus@mail-cepat.net."},
        ],
        "jawaban": "phishing",
        "flag": "YULAB{baca_domain_dari_kanan}",
        "akibat": {
            "judul": "Akun kampusmu dipakai pelaku",
            "notif": [
                "22.10 · SIAKAD: login baru dari perangkat yang tidak dikenal.",
                "22.12 · SIAKAD: password akunmu berhasil diubah.",
                "22.15 · Email 'verifikasi akun' terkirim dari akunmu ke 312 mahasiswa.",
                "Besok pagi · Kamu tidak bisa masuk untuk mengisi KRS.",
            ],
        },
        "penjelasan": "Ini phishing. Siapa pun bisa menulis nama kampus sebagai nama pengirim email atau di depan domain miliknya. "
                      "Yang menentukan pemilik situs adalah domain utama di ujung kanan, sebelum garis miring pertama.",
        "materi": [("qr", 0), ("imp", 1)],
    },
    {
        "id": "portal-resmi",
        "level": "menengah",
        "judul": "Cek nilai di portal akademik",
        "situasi": "Kamu ingin mengecek nilai. Kamu membuka portal akademik dari bookmark yang kamu buat sendiri "
                   "saat orientasi mahasiswa baru di Politeknik Kenari (kampus fiktif).",
        "pesan": None,
        "url": {"teks": "https://siakad.politeknik-kenari.ac.id/login",
                "periksa": "Ada gembok. Sertifikat diterbitkan untuk siakad.politeknik-kenari.ac.id."},
        "halaman": {
            "tema": "kampus",
            "merek": "Politeknik Kenari",
            "lencana": "Sesi keluar otomatis setelah 15 menit tidak aktif",
            "judul": "Sistem Informasi Akademik",
            "teks": [
                "Masuk dengan NIM dan password. Jangan bagikan password kepada siapa pun, termasuk staf kampus.",
            ],
            "daftar": ["Lupa password? Datang ke bagian akademik di gedung A lantai 1.",
                       "Pengumuman: jadwal UTS semester ganjil sudah terbit."],
            "isian": ["NIM", "Password"],
            "tombol": {"teks": "Masuk", "periksa": "Isian dikirim ke https://siakad.politeknik-kenari.ac.id/login"},
            "kaki": "© Politeknik Kenari · Bantuan: helpdesk@politeknik-kenari.ac.id",
        },
        "petunjuk_awal": "Tidak semua halaman login berbahaya. Perhatikan dari mana kamu membukanya.",
        "alat_di": "isian-1",
        "alat": [
            {"nama": "Cek WHOIS (simulasi)",
             "isi": "Domain politeknik-kenari.ac.id terdaftar sejak 2016. Domain .ac.id hanya bisa didaftarkan "
                    "oleh institusi pendidikan dengan dokumen resmi."},
            {"nama": "Cek reputasi (simulasi)",
             "isi": "0 dari 90 mesin pemindai menandai domain ini. Riwayatnya sudah bertahun-tahun."},
            {"nama": "Periksa isi halaman",
             "isi": "Halaman hanya meminta NIM dan password. Tidak ada permintaan OTP, PIN, atau data kartu."},
        ],
        "jawaban": "aman",
        "flag": "YULAB{tidak_semua_login_jahat}",
        "akibat": {
            "judul": "Kamu batal cek nilai, padahal situsnya asli",
            "notif": [
                "Hari ini · Batas pengajuan perbaikan nilai ditutup jam 16.00.",
                "16.01 · SIAKAD: masa perbaikan nilai sudah berakhir.",
                "Besoknya · Teman sekelas: 'Lho, kok nggak ngajuin? Nilaimu kan salah input.'",
            ],
        },
        "penjelasan": "Ini aman. Kasus ini melatihmu supaya tidak mencurigai semua halaman. "
                      "Kamu sendiri yang membuka alamatnya, domainnya cocok, dan halamannya tidak meminta data berlebihan. "
                      "Batas sesi 15 menit itu fitur keamanan biasa, bukan desakan.",
        "materi": [("tools", "alur")],
    },
    # ------------------------------------------------------------------ SULIT
    {
        "id": "bank-mirip",
        "level": "sulit",
        "judul": "Internet banking dari iklan",
        "situasi": "Kamu mengetik 'internet banking bank maju bersama' di mesin pencari. Alamat asli Bank Maju Bersama (bank fiktif) "
                   "adalah bankmajubersama.com. Hasil paling atas berbentuk iklan.",
        "pesan": {
            "aplikasi": "iklan",
            "nama": "Hasil pencarian",
            "waktu": "",
            "pengirim": {"teks": "Bersponsor · www.bankrnajubersama.com",
                         "periksa": "Ini iklan berbayar, bukan hasil pencarian biasa.",
                         "bukti": "Hasil teratas adalah iklan berbayar. Siapa pun bisa membeli iklan, termasuk penipu.", "jenis": "identitas"},
            "subjek": "Bank Maju Bersama | Login Internet Banking Resmi",
            "isi": ["Akses rekening 24 jam. Aman dan terpercaya. Login sekarang."],
            "tautan": {"teks": "Login Internet Banking", "periksa": "Tautan ini menuju https://www.bankrnajubersama.com/ibank/login"},
        },
        "url": {"teks": "https://www.bankrnajubersama.com/ibank/login",
                "periksa": "Ada gembok. Sertifikat diterbitkan untuk www.bankrnajubersama.com.",
                "bukti": "bankrnajubersama: huruf 'r' dan 'n' yang berdempetan menyamar jadi 'm' (typosquatting).", "jenis": "identitas"},
        "halaman": {
            "tema": "bank",
            "merek": "Bank Maju Bersama",
            "lencana": "",
            "judul": "Internet Banking",
            "teks": [
                {"teks": "Demi keamanan, masukkan User ID, PIN, dan kode token untuk sinkronisasi akun Anda.",
                 "bukti": "'Sinkronisasi akun' adalah alasan karangan untuk meminta PIN dan token sekaligus.", "jenis": "data"},
            ],
            "daftar": ["Hati-hati penipuan! Bank tidak pernah meminta PIN melalui telepon."],
            "isian": ["User ID",
                      {"teks": "PIN", "bukti": "Meminta PIN di halaman login. PIN tidak pernah diminta di situs untuk sekadar masuk.", "jenis": "data"},
                      {"teks": "Kode token / OTP", "bukti": "Token hanya untuk menyetujui transaksi yang kamu buat sendiri, bukan untuk login.", "jenis": "data"}],
            "tombol": "Masuk",
            "kaki": "Bank Maju Bersama terdaftar dan diawasi oleh otoritas jasa keuangan.",
        },
        "petunjuk_awal": "Gemboknya ada dan desainnya rapi. Bandingkan alamatnya huruf demi huruf.",
        "alat_di": "daftar-0",
        "alat": [
            {"nama": "Perbesar alamat",
             "isi": "Jika dieja: b-a-n-k-r-n-a-j-u. Huruf 'r' dan 'n' yang berdempetan sengaja dipakai supaya terlihat seperti 'm'."},
            {"nama": "Cek WHOIS (simulasi)",
             "isi": "bankrnajubersama.com dibuat 5 hari lalu. bankmajubersama.com terdaftar sejak 2009."},
            {"nama": "Lihat sertifikat (simulasi)",
             "isi": "Sertifikat HTTPS gratis yang terbit 4 hari lalu. Gembok hanya membuktikan koneksinya terenkripsi, "
                    "bukan pemiliknya jujur."},
        ],
        "jawaban": "phishing",
        "flag": "YULAB{rn_bukan_m}",
        "akibat": {
            "judul": "Rekeningmu dikuras dalam dua menit",
            "saldo": [4250000, 12000],
            "notif": [
                "10.02 · Bank Maju Bersama: login internet banking dari perangkat baru.",
                "10.03 · Bank Maju Bersama: rekening tujuan baru berhasil ditambahkan.",
                "10.04 · Bank Maju Bersama: transfer keluar Rp4.238.000 berhasil.",
                "10.30 · Call center: dananya sudah dipindahkan ke enam rekening berbeda.",
            ],
        },
        "penjelasan": "Ini phishing dengan typosquatting: domainnya dibuat mirip satu huruf supaya lolos dari mata. "
                      "Peringatan 'hati-hati penipuan' dan kalimat 'diawasi otoritas' ikut disalin dari situs asli, jadi bukan tanda aman. "
                      "Buka internet banking lewat aplikasi resmi atau alamat yang kamu ketik sendiri, bukan lewat iklan.",
        "materi": [("qr", 0), ("tools", "whois")],
    },
    {
        "id": "lowongan-kerja",
        "level": "sulit",
        "judul": "Lowongan kerja admin gudang",
        "situasi": "Teman SMA-mu meneruskan info lowongan kerja di chat. Kamu memang sedang cari kerja sampingan.",
        "pesan": {
            "aplikasi": "chat",
            "nama": "ChatKu",
            "waktu": "13.05",
            "diteruskan": True,
            "pengirim": {"teks": "Dimas (teman SMA)",
                         "periksa": "Nomor ini tersimpan di kontakmu sejak 2021. Ini memang temanmu, dia hanya meneruskan pesan."},
            "isi": [
                "Eh ada loker nih, siapa tau minat 👇",
                {"teks": "LOWONGAN ADMIN GUDANG. Gaji Rp8 juta, tanpa pengalaman, langsung kerja. Kuota cuma 5 orang!",
                 "bukti": "Gaji tinggi tanpa pengalaman dan kuota yang dibatasi supaya kamu terburu-buru.", "jenis": ["umpan", "desak"]},
            ],
            "tautan": {"teks": "karir.sinarlogistikmandiri.com/lowongan",
                       "periksa": "Tautan ini menuju https://karir.sinarlogistikmandiri.com/lowongan/admin-gudang"},
            "tautan_profil": {"teks": "Info lengkap di Lensaku: @sinarlogistik.karir",
                              "periksa": "Membuka profil @sinarlogistik.karir di aplikasi Lensaku (aplikasi fiktif)"},
        },
        "url": {"teks": "https://karir.sinarlogistikmandiri.com/lowongan/admin-gudang",
                "periksa": "Ada gembok. Sertifikat diterbitkan untuk karir.sinarlogistikmandiri.com."},
        "halaman": {
            "tema": "karier",
            "merek": "PT Sinar Logistik Mandiri",
            "lencana": {"teks": "Kuota terbatas: 5 orang", "bukti": "Kuota dibatasi supaya kamu buru-buru membayar.", "jenis": "desak"},
            "judul": "Lowongan: Admin Gudang",
            "teks": [
                {"teks": "Gaji Rp8.000.000 per bulan, tanpa pengalaman, langsung kerja minggu depan.",
                 "bukti": "Gaji jauh di atas rata-rata untuk posisi tanpa pengalaman.", "jenis": "umpan"},
                {"teks": "Peserta yang lolos wajib membayar biaya pelatihan dan seragam Rp350.000 ke rekening HRD "
                         "a.n. Rina Purnama sebelum jadwal interview dikirim.",
                 "bukti": "Diminta membayar sebelum interview, ke rekening pribadi. Perusahaan asli tidak memungut biaya rekrutmen.", "jenis": "uang"},
            ],
            "daftar": [{"teks": "Interview online lewat chat", "bukti": "Interview hanya lewat chat, tanpa tatap muka atau video call resmi.", "jenis": ["identitas", "jejak"]},
                       "Penempatan: gudang Batam Centre"],
            "isian": ["Nama lengkap", "Nomor WhatsApp",
                      {"teks": "Foto KTP", "bukti": "Meminta foto KTP di tahap awal. Data ini bisa dipakai untuk pinjaman online atas namamu.", "jenis": "data"}],
            "tombol": {"teks": "Daftar dan bayar", "bukti": "Mendaftar kerja tidak seharusnya disertai pembayaran.", "jenis": "uang"},
            "kaki": "PT Sinar Logistik Mandiri · Jl. Raya Industri No. 8, Batam",
        },
        "profil": {
            "aplikasi": "Lensaku",
            "nama": "Sinar Logistik Karir",
            "inisial": "SL",
            "akun": "@sinarlogistik.karir",
            "angka": {"teks": "6 postingan · 12,4 rb pengikut · 7.502 mengikuti",
                      "bukti": "12 ribu pengikut tapi cuma 6 postingan dengan like yang sedikit. Pengikutnya kemungkinan dibeli supaya terlihat terpercaya.",
                      "jenis": "identitas"},
            "bio": {"teks": "Info loker resmi 🏢 Gaji 8 jt+ tanpa pengalaman 💰 Daftar via DM, kuota terbatas!",
                    "bukti": "Bio menjanjikan gaji tinggi tanpa pengalaman dan menekan dengan kuota terbatas.", "jenis": ["umpan", "desak"]},
            "tentang": {"teks": "ⓘ Tentang akun ini",
                        "periksa": "Bergabung Agustus 2026 · Nama akun sudah diganti 3 kali · Nama sebelumnya: @promo.hp.murah88 · Negara akun: disembunyikan",
                        "bukti": "Akun baru yang sudah 3 kali ganti nama, sebelumnya akun jualan HP, dan negaranya disembunyikan. Akun rekrutmen asli tidak berganti-ganti identitas.",
                        "jenis": ["identitas", "jejak"]},
            "post": [
                {"gambar": "LOKER ADMIN GUDANG", "warna": "kuning", "suka": "38 suka",
                 "teks": {"teks": "Dicari 5 admin gudang! Gaji 8 jt, tanpa pengalaman, langsung kerja. DM sekarang sebelum kuota penuh!",
                          "bukti": "Gaji tinggi tanpa syarat ditambah desakan kuota penuh.", "jenis": ["umpan", "desak"]},
                 "komentar": {"teks": "Komentar untuk postingan ini dinonaktifkan.",
                              "bukti": "Komentar dimatikan supaya korban tidak bisa saling memperingatkan.", "jenis": "jejak"}},
                {"gambar": "SELAMAT! 🎉", "warna": "hijau", "suka": "21 suka",
                 "teks": {"teks": "Selamat untuk peserta yang sudah lolos dan melunasi biaya pelatihan! Giliran kamu berikutnya 😉",
                          "bukti": "Pamer peserta yang sudah membayar, supaya membayar biaya rekrutmen terasa wajar.", "jenis": "uang"},
                 "komentar": {"teks": "@dewi.angg: Kak, saya sudah transfer 350 ribu dari minggu lalu, kok jadwal interview belum dikirim? 🙏",
                              "bukti": "Komentar korban: sudah membayar tapi tidak pernah dipanggil interview.", "jenis": "uang"}},
                {"gambar": "Kantor kami 🏢", "warna": "biru", "suka": "44 suka",
                 "teks": "Suasana kantor pusat kami di Batam. Profesional dan nyaman!",
                 "komentar": "@rara.putri: Wah kantornya bagus 😍"},
            ],
        },
        "petunjuk_awal": "Situs ini memakai HTTPS dan domain yang sudah lama. Apakah itu cukup? Coba periksa juga akun media sosialnya.",
        "alat_di": "post-2",
        "alat": [
            {"nama": "Cek reputasi situs (simulasi)",
             "isi": "0 dari 90 mesin pemindai menandai situs ini. Pemindai mencari malware dan phishing teknis, bukan janji palsu."},
            {"nama": "Cari gambar serupa (simulasi)",
             "isi": "Foto 'kantor kami' sudah muncul di 14 situs lain sejak 2019, termasuk sebagai foto gedung perkantoran di kota lain."},
            {"nama": "Telepon kantor resmi",
             "isi": "Kantor perusahaan, saat ditelepon lewat nomor di direktori resmi, menyatakan tidak pernah "
                    "memungut biaya rekrutmen dan tidak sedang membuka lowongan admin gudang."},
        ],
        "jawaban": "penipuan",
        "flag": "YULAB{tools_bersih_bukan_jaminan}",
        "akibat": {
            "judul": "Uang dan data KTP-mu dipakai penipu",
            "saldo": [500000, 150000],
            "notif": [
                "14.20 · Mobile banking: transfer Rp350.000 ke RINA PURNAMA berhasil.",
                "14.45 · 'HRD': Selamat lolos! Bayar biaya ID card Rp200.000 lagi ya.",
                "Seminggu kemudian · Aplikasi pinjaman online: tagihan Rp2.000.000 atas nama KTP-mu jatuh tempo.",
            ],
        },
        "penjelasan": "Ini penipuan lowongan kerja. Pesannya datang dari teman sungguhan, tetapi dia hanya meneruskan tanpa memeriksa. "
                      "Akun media sosialnya membongkar semuanya: akun baru yang berganti nama, pengikut yang tidak wajar, "
                      "komentar yang dimatikan, dan korban yang sudah membayar. "
                      "Pemindai keamanan mengenali malware dan phishing teknis, bukan janji palsu, jadi penipuan seperti ini "
                      "hanya terlihat dari isi tawarannya dan dari verifikasi ke kanal resmi.",
        "materi": [("scam", 1), ("tools", "alur")],
    },
    {
        "id": "unduhan-resmi",
        "level": "sulit",
        "judul": "Pembaruan aplikasi catatan",
        "situasi": "Aplikasi AksaraPad (fiktif) yang sudah lama terpasang di laptopmu menampilkan pemberitahuan versi baru.",
        "pesan": {
            "aplikasi": "notif",
            "nama": "Pemberitahuan aplikasi",
            "waktu": "16.30",
            "pengirim": {"teks": "AksaraPad",
                         "periksa": "Pemberitahuan ini muncul dari dalam aplikasi AksaraPad yang sudah terpasang, bukan dari browser, iklan, atau email."},
            "subjek": "Versi baru tersedia: AksaraPad 5.2",
            "isi": ["Berisi perbaikan keamanan pada fitur sinkronisasi. Pembaruan gratis untuk semua pengguna."],
            "tautan": {"teks": "Lihat pembaruan", "periksa": "Membuka https://unduh.aksarapad.com/versi/5.2 di browser"},
        },
        "url": {"teks": "https://unduh.aksarapad.com/versi/5.2",
                "periksa": "Ada gembok. Sertifikat diterbitkan untuk unduh.aksarapad.com atas nama AksaraPad Studio."},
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
            "tombol": {"teks": "Unduh aksarapad-5.2-setup.exe",
                       "periksa": "Mengunduh dari https://unduh.aksarapad.com/file/aksarapad-5.2-setup.exe"},
            "kaki": "AksaraPad, sejak 2014",
        },
        "petunjuk_awal": "Ada file .exe yang harus diunduh. Itu saja belum cukup untuk menilai.",
        "alat_di": "lencana",
        "alat": [
            {"nama": "Cocokkan checksum (simulasi)",
             "isi": "Hasil sha256sum file yang terunduh sama persis dengan SHA-256 di halaman dan di catatan rilis resmi."},
            {"nama": "Cek WHOIS (simulasi)",
             "isi": "Domain aksarapad.com terdaftar sejak 2014 dan pemiliknya tidak berganti."},
            {"nama": "Cek reputasi (simulasi)",
             "isi": "0 dari 90 mesin pemindai menandai file dan domain ini."},
        ],
        "jawaban": "aman",
        "flag": "YULAB{hash_cocok_file_utuh}",
        "akibat": {
            "judul": "Celah keamanan di laptopmu tetap terbuka",
            "notif": [
                "Minggu ini · AksaraPad mengumumkan celah keamanan di versi 5.1 yang kamu pakai.",
                "Minggu depan · Kamu membuka file catatan kiriman orang yang memanfaatkan celah itu.",
                "Sesudahnya · Laptopmu terpasang program jahat lewat celah yang sebenarnya sudah ditambal di 5.2.",
            ],
        },
        "penjelasan": "Ini aman. File .exe tidak otomatis berbahaya. Yang menentukan: sumbernya resmi, kamu membukanya "
                      "dari aplikasi sendiri, dan checksum-nya cocok. Menolak semua pembaruan juga berisiko, karena celah lama tetap terbuka.",
        "materi": [("qr", 2)],
    },
]


# Bank kasus tambahan, satu berkas per level. Game memilih kasus acak per tempat di susunan level (lihat SUSUNAN di
# backend/game.py), jadi makin banyak kasus di bank, makin beragam yang didapat tiap pemain.
# Cara menambah soal: tambahkan satu dict ke KASUS di berkas level yang sesuai (format sama seperti di atas).
from ide.game.bank_mudah import KASUS as _MUDAH        # noqa: E402
from ide.game.bank_menengah import KASUS as _MENENGAH  # noqa: E402
from ide.game.bank_sulit import KASUS as _SULIT        # noqa: E402

TEKA_TEKI += _MUDAH + _MENENGAH + _SULIT

_id = [t["id"] for t in TEKA_TEKI]
_flag = [t["flag"] for t in TEKA_TEKI]
assert len(_id) == len(set(_id)), "id kasus ganda di bank soal"
assert len(_flag) == len(set(_flag)), "flag ganda di bank soal"
