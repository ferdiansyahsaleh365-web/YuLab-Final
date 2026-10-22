# ide/game/firewall.py
# Tim Pengembangan Ide: isi game "Human Firewall Challenge".
#
# Alur: buka gerbang -> peta level -> pilih tokoh -> hadapi tantangan -> hasil level -> level berikutnya terbuka.
# Level terakhir adalah bos "Deepfake YuLab": penipu yang memakai wajah dan nama anggota tim kami,
# untuk menunjukkan bahwa wajah dan suara sekarang bisa dipalsukan.
#
# Aturan konten:
#   - Semua nomor, rekening, link, dan domain di sini FIKTIF. Link ditulis sebagai teks biasa, bukan tautan.
#   - Foto anggota tim di level bos dipakai dengan izin anggota yang bersangkutan.
#   - Pilihan jawaban dibuat sama-sama masuk akal panjangnya, supaya jawaban tepat tidak mudah ditebak.
#
# Tiap level punya "waktu": batas detik untuk menjawab satu tantangan. Menjawab cepat memberi bonus,
# menjawab setelah waktu habis tetap boleh, tapi poinnya tinggal sedikit (aturannya di backend/firewall.py).
#
# Format satu tantangan:
#   judul      : nama tantangan
#   situasi    : apa yang sedang terjadi
#   pesan      : (opsional) pesan yang diterima pemain: {"dari": ..., "isi": ...}
#   pilihan    : 4 pilihan tindakan
#   benar      : nomor pilihan yang tepat (mulai dari 0)
#   sorotan    : tanda bahaya yang ditunjukkan kemampuan Mata Elang
#   penjelasan : alasan jawaban yang tepat (tampil setelah menjawab)
#   materi     : daftar (id bab, nomor sub-bab mulai dari 0) untuk dibaca setelah menjawab
#   anggota    : (khusus level bos) nomor anggota di daftar TIM (backend/app.py) yang wajahnya dipakai penipu

# Tokoh yang bisa dipilih. Tiap tokoh punya satu kemampuan; di level "unggul" kemampuannya bisa dipakai 2 kali.
TOKOH = {
    "kunci": {
        "nama": "Penjaga Kunci", "peran": "Ahli password", "kemampuan": "Saring Pilihan",
        "desk": "Menghapus satu pilihan yang salah, seperti password manager yang menolak password lemah.",
        "unggul": "gerbang",
    },
    "perisai": {
        "nama": "Perisai MFA", "peran": "Lapisan kedua", "kemampuan": "Lapisan Kedua",
        "desk": "Aktif otomatis: menahan satu jawaban salah sehingga nyawamu tidak berkurang, seperti MFA yang tetap menjaga akun walau password bocor.",
        "unggul": "lapis",
    },
    "elang": {
        "nama": "Mata Elang", "peran": "Pemeriksa detail", "kemampuan": "Sorot Bahaya",
        "desk": "Menyorot tanda bahaya pada tantangan yang sedang kamu hadapi.",
        "unggul": "jejak",
    },
    "pelapor": {
        "nama": "Sang Pelapor", "peran": "Pelapor insiden", "kemampuan": "Laporkan",
        "desk": "Melaporkan satu serangan sehingga dilewati dengan setengah poin, tanpa kehilangan nyawa.",
        "unggul": "bos",
    },
}

# Urutan level di peta. Level berikutnya terbuka setelah level sebelumnya selesai.
LEVEL = [
    # ------------------------------------------------------------------ 1. MUDAH
    {
        "id": "gerbang", "nama": "Gerbang Password", "tingkat": "Mudah", "poin": 100, "waktu": 30,
        "desk": "Password yang kuat dan tidak dipinjamkan.",
        "flag": "YULAB{panjang_mengalahkan_rumit}",
        "tantangan": [
            {
                "judul": "Password baru",
                "situasi": "Kamu membuat password baru untuk akun e-learning kampus. Mana yang paling kuat?",
                "pilihan": ["Polibatam2026", "P@ssw0rd!", "kopi-hujan-sepeda-lampu-27", "Budi12345"],
                "benar": 2,
                "sorotan": "Panjang lebih penting daripada simbol. Nama kampus, tahun, nama orang, dan pola seperti P@ssw0rd sudah ada di daftar tebakan penyerang.",
                "penjelasan": "Frasa sandi dari empat kata acak ditambah angka panjangnya 26 karakter: mudah diingat, tapi sangat sulit ditebak. \"P@ssw0rd!\" terlihat rumit, padahal pola mengganti huruf dengan simbol sudah dikenal program penebak password.",
                "materi": [("firewall", 1)],
            },
            {
                "judul": "Satu password untuk semua?",
                "situasi": "Kamu punya akun email, Instagram, dan e-wallet. Bagaimana cara paling aman mengatur password ketiganya?",
                "pilihan": [
                    "Satu password panjang yang sama untuk ketiganya",
                    "Password berbeda di tiap akun, disimpan di password manager",
                    "Password berbeda, dicatat di aplikasi catatan HP tanpa kunci",
                    "Tanggal lahir dengan format berbeda di tiap akun",
                ],
                "benar": 1,
                "sorotan": "Kalau satu situs bocor, penyerang mencoba password yang sama di akun-akunmu yang lain (credential stuffing).",
                "penjelasan": "Password manager mengingat semua password yang panjang dan berbeda, jadi kamu cukup mengingat satu password utama. Catatan tanpa kunci bisa dibaca siapa pun yang memegang HP-mu, dan tanggal lahir mudah dicari di media sosial.",
                "materi": [("firewall", 1)],
            },
            {
                "judul": "Teman meminjam akun",
                "situasi": "Teman sekelas mengirim chat kepadamu.",
                "pesan": {"dari": "Teman sekelas", "isi": "Eh, pinjam akun e-learning-mu sebentar ya, mau lihat tugas yang kamu kumpulkan. Kirim password-nya, nanti chat-nya langsung kuhapus."},
                "pilihan": [
                    "Kirim saja, dia teman dekat",
                    "Kirim, lalu ganti password setelah dia selesai",
                    "Kirim lewat pesan sekali lihat supaya hilang sendiri",
                    "Tolak dengan sopan dan tawarkan menjelaskan tugasnya",
                ],
                "benar": 3,
                "sorotan": "Akunmu adalah identitasmu. Semua yang dilakukan lewat akunmu tercatat sebagai perbuatanmu.",
                "penjelasan": "Password tidak untuk dipinjamkan, sedekat apa pun temannya. Akunmu bisa dipakai menyalin tugas atas namamu, dan chat bisa di-screenshot sebelum dihapus. Kalau ingin membantu, jelaskan tugasnya atau berbagi lewat fitur resmi.",
                "materi": [("firewall", 0)],
            },
        ],
    },
    # ------------------------------------------------------------------ 2. MENENGAH
    {
        "id": "lapis", "nama": "Lapisan Kedua", "tingkat": "Menengah", "poin": 150, "waktu": 30,
        "desk": "OTP, notifikasi login, dan memilih MFA.",
        "flag": "YULAB{otp_hanya_untukmu}",
        "tantangan": [
            {
                "judul": "Kode yang \"salah kirim\"",
                "situasi": "HP-mu menerima SMS kode verifikasi WhatsApp yang tidak kamu minta. Semenit kemudian masuk chat dari nomor tak dikenal.",
                "pesan": {"dari": "Nomor tidak dikenal", "isi": "Maaf kak, kode verifikasi saya salah kirim ke nomor kakak. Boleh tolong kirimkan 6 angkanya? Penting banget, makasih."},
                "pilihan": [
                    "Jangan kirim, lalu aktifkan verifikasi dua langkah WhatsApp",
                    "Kirim karena kasihan, toh hanya angka",
                    "Kirim separuh angkanya saja",
                    "Tanya namanya dulu, kalau sopan baru dikirim",
                ],
                "benar": 0,
                "sorotan": "Kode verifikasi selalu untuk pemilik nomor. Tidak ada kode yang \"salah kirim\" ke nomormu.",
                "penjelasan": "Penipu sedang mencoba masuk ke WhatsApp memakai nomormu. Begitu kodenya kamu berikan, akunmu pindah ke HP mereka dan dipakai menipu kontakmu. PIN verifikasi dua langkah menambah lapisan kedua.",
                "materi": [("firewall", 2)],
            },
            {
                "judul": "Notifikasi jam 2 pagi",
                "situasi": "Jam 2 pagi, HP-mu terus memunculkan notifikasi \"Apakah kamu sedang mencoba masuk?\" padahal kamu tidak sedang login. Sudah 10 kali.",
                "pilihan": [
                    "Tekan Ya supaya notifikasinya berhenti",
                    "Matikan HP lalu tidur saja",
                    "Tekan Tidak, lalu segera ganti password akun itu",
                    "Abaikan, nanti berhenti sendiri",
                ],
                "benar": 2,
                "sorotan": "Permintaan login yang tidak kamu minta berarti seseorang sudah tahu password-mu.",
                "penjelasan": "Ini serangan MFA fatigue: penyerang yang sudah punya password-mu mengirim permintaan berkali-kali, berharap kamu menekan Ya karena kesal. Tolak, lalu ganti password karena password lamamu sudah bocor.",
                "materi": [("firewall", 2)],
            },
            {
                "judul": "Memilih lapisan kedua",
                "situasi": "Kamu ingin mengaktifkan MFA di akun email. Pilihan mana yang paling sulit dibobol?",
                "pilihan": [
                    "Pertanyaan rahasia: nama hewan peliharaan pertama",
                    "Aplikasi authenticator atau kunci keamanan",
                    "Kode yang dikirim lewat SMS",
                    "Kode yang dikirim ke email yang sama",
                ],
                "benar": 1,
                "sorotan": "Lapisan kedua yang baik tidak bisa ditebak dan tidak ikut bocor bersama password.",
                "penjelasan": "Aplikasi authenticator membuat kode di HP-mu sendiri, jadi tidak bisa dicegat di jalan. Kode SMS tetap lebih baik daripada tanpa MFA, tapi bisa dicuri lewat tukar kartu SIM (SIM swap). Jawaban pertanyaan rahasia sering bisa ditebak dari media sosial, dan kode ke email yang sama tidak menambah lapisan apa pun.",
                "materi": [("firewall", 2)],
            },
        ],
    },
    # ------------------------------------------------------------------ 3. SULIT
    {
        "id": "jejak", "nama": "Jejak Digital", "tingkat": "Sulit", "poin": 200, "waktu": 35,
        "desk": "Data pribadi di media sosial dan melapor.",
        "flag": "YULAB{privasi_adalah_pertahanan}",
        "tantangan": [
            {
                "judul": "Pamer kartu mahasiswa",
                "situasi": "Kartu mahasiswa barumu sudah jadi dan kamu ingin mengunggahnya ke story.",
                "pilihan": [
                    "Unggah utuh, tapi hanya untuk Close Friends",
                    "Tutup NIM, barcode, dan tanggal lahir sebelum diunggah",
                    "Unggah utuh, nanti hilang sendiri setelah 24 jam",
                    "Unggah utuh, kartu mahasiswa bukan data penting",
                ],
                "benar": 1,
                "sorotan": "Story bisa di-screenshot dalam sedetik, termasuk oleh teman dari temanmu.",
                "penjelasan": "NIM, barcode, dan tanggal lahir bisa dipakai untuk mengaku sebagai kamu, misalnya mereset akun kampus atau mendaftar layanan atas namamu. Story yang hilang setelah 24 jam tidak menolong kalau sudah di-screenshot.",
                "materi": [("firewall", 3)],
            },
            {
                "judul": "Kuis nama superhero",
                "situasi": "Sebuah postingan viral muncul di berandamu.",
                "pesan": {"dari": "Akun hiburan (fiktif)", "isi": "CARI TAHU NAMA SUPERHERO-MU! Tulis di komentar: nama ibu kandung + bulan lahir + nama hewan peliharaan pertamamu."},
                "pilihan": [
                    "Ikut, cuma iseng",
                    "Ikut, tapi pakai akun kedua",
                    "Kirim jawabannya lewat DM supaya tidak terlihat orang",
                    "Jangan ikut, itu jawaban pertanyaan keamanan akun",
                ],
                "benar": 3,
                "sorotan": "Perhatikan jenis data yang diminta. Semuanya sering dipakai sebagai pertanyaan keamanan akun dan bank.",
                "penjelasan": "Kuis seperti ini mengumpulkan jawaban pertanyaan keamanan secara massal. Nama ibu kandung bahkan sering ditanyakan bank saat verifikasi. Lewat DM pun sama saja, karena datanya tetap sampai ke pembuat kuis.",
                "materi": [("firewall", 3)],
            },
            {
                "judul": "Akun palsu memakai fotomu",
                "situasi": "Temanmu bilang ada akun Instagram baru yang memakai foto dan namamu, lalu meminjam uang ke teman-temanmu.",
                "pilihan": [
                    "Laporkan ke platform, minta teman ikut melapor, dan umumkan di akun aslimu",
                    "Kirim pesan ancaman ke akun itu supaya pelakunya takut",
                    "Diamkan saja, teman-temanmu pasti tahu itu bukan kamu",
                    "Buat akun tandingan untuk menjebak dan mempermalukan pelakunya",
                ],
                "benar": 0,
                "sorotan": "Semakin cepat dan semakin banyak yang melapor, semakin cepat akun palsu ditutup.",
                "penjelasan": "Melapor adalah bagian dari human firewall. Platform menutup akun palsu berdasarkan laporan, dan pengumuman di akun aslimu mencegah teman-temanmu tertipu. Membalas atau membuat akun tandingan hanya membuang waktu dan bisa membuatmu ikut bermasalah.",
                "materi": [("firewall", 4)],
            },
        ],
    },
    # ------------------------------------------------------------------ 4. FINAL: BOS
    {
        "id": "bos", "nama": "Bos: Deepfake YuLab", "tingkat": "Final", "poin": 250, "waktu": 40, "bos": True,
        "desk": "Penipu menyamar memakai wajah dan suara tim YuLab.",
        "flag": "YULAB{verifikasi_lewat_jalur_lain}",
        "tantangan": [
            {
                "judul": "Video call darurat",
                "anggota": 0,
                "situasi": "Ada video call singkat dari kontak bernama Yusuf. Wajah dan suaranya mirip, tapi gambarnya putus-putus.",
                "pesan": {"dari": "Yusuf (video call)", "isi": "Bro, darurat! Transfer 500 ribu dulu ke rekening ini, nanti malam kuganti. Jangan bilang anak-anak ya."},
                "pilihan": [
                    "Transfer, wajahnya jelas Yusuf",
                    "Minta dia mengirim foto KTP dulu",
                    "Akhiri panggilan, lalu hubungi Yusuf lewat nomor yang kamu simpan",
                    "Transfer setengahnya dulu",
                ],
                "benar": 2,
                "sorotan": "Mendesak, meminta uang, dan minta dirahasiakan: tiga tanda penipuan sekaligus.",
                "penjelasan": "Wajah dan suara sekarang bisa dipalsukan dengan deepfake. Yang tidak bisa dipalsukan penipu adalah jalur yang sudah kamu kenal: telepon nomor lama Yusuf atau tanya langsung. Foto KTP juga mudah dicuri dan dipalsukan.",
                "materi": [("imp", 3), ("imp", 2)],
            },
            {
                "judul": "Nomor baru",
                "anggota": 1,
                "situasi": "Masuk voice note dari nomor baru. Suaranya mirip Ferdiansyah.",
                "pesan": {"dari": "Nomor baru (mengaku Ferdiansyah)", "isi": "Ini nomor baruku, HP lama hilang. Barusan ada kode masuk ke HP-mu kan? Tolong kirim ke aku ya, buat login akunku."},
                "pilihan": [
                    "Tanyakan hal yang hanya kalian berdua tahu, atau telepon nomor lamanya",
                    "Kirim kodenya, suaranya memang Ferdiansyah",
                    "Simpan nomor barunya, lalu kirim kodenya",
                    "Kirim kodenya, asal dia janji tidak menyalahgunakan",
                ],
                "benar": 0,
                "sorotan": "Kode yang masuk ke HP-mu adalah kunci akunmu sendiri, bukan akun orang lain.",
                "penjelasan": "Ini gabungan dua modus: suara tiruan dan pencurian OTP. Kode yang masuk ke HP-mu dipakai untuk mengambil alih akunmu. Periksa dulu dengan pertanyaan pribadi atau lewat nomor lamanya sebelum percaya.",
                "materi": [("imp", 3), ("firewall", 2)],
            },
            {
                "judul": "File di grup kelas",
                "anggota": 2,
                "situasi": "Di grup kelas, akun Rama mengirim sebuah file.",
                "pesan": {"dari": "Rama (grup kelas)", "isi": "Jadwal_UAS_Revisi.apk. Buka sekarang ya, jadwalnya berubah!"},
                "pilihan": [
                    "Pasang saja, kan dari teman sendiri",
                    "Teruskan ke grup lain supaya semua tahu",
                    "Pasang di HP lama yang jarang dipakai",
                    "Jangan dipasang, konfirmasi ke Rama lewat jalur lain dan ingatkan grup",
                ],
                "benar": 3,
                "sorotan": "Jadwal tidak pernah berbentuk aplikasi. File berakhiran .apk adalah aplikasi Android.",
                "penjelasan": "File .apk yang berkedok jadwal, undangan, atau tagihan adalah modus malware untuk membaca SMS dan OTP di HP korban. Akun Rama mungkin sudah dibobol. Konfirmasi lewat jalur lain, dan ingatkan grup supaya tidak ada yang memasangnya.",
                "materi": [("perangkat", 1)],
            },
            {
                "judul": "Login ulang",
                "anggota": 3,
                "situasi": "Jost mengirim link lewat chat pribadi.",
                "pesan": {"dari": "Jost", "isi": "Sesi e-learning kita habis, harus login ulang sebelum jam 12: elearning-kampus-login.xyz"},
                "pilihan": [
                    "Login lewat link itu sebelum jam 12",
                    "Ketik sendiri alamat resmi e-learning atau buka dari bookmark",
                    "Balas \"ini asli?\" ke chat yang sama",
                    "Buka linknya di mode penyamaran",
                ],
                "benar": 1,
                "sorotan": "Alamat resmi kampus tidak berakhiran .xyz, dan batas waktu dibuat supaya kamu terburu-buru.",
                "penjelasan": "Jangan login dari link di chat, sekalipun dari teman. Ketik sendiri alamat resminya atau pakai bookmark. Bertanya ke chat yang sama tidak menolong, karena kalau akun Jost dibobol, penipulah yang menjawab. Mode penyamaran juga tidak melindungi dari halaman login palsu.",
                "materi": [("qr", 2), ("imp", 2)],
            },
        ],
    },
]
