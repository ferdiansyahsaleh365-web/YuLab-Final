# ide/materi/interaktif.py
# Tim Pengembangan Ide: latihan "Coba sendiri" di tiap sub-bab materi (tanpa nilai, tidak disimpan di server).
# Kuncinya nomor sub-bab, sama seperti di awam.py. Ada 4 jenis:
#   tandai  : ketuk bagian pesan atau alamat. bagian = (teks, mencurigakan?, penjelasan)
#   pilih   : jawab situasi. soal = (situasi, [(pilihan, tepat?, penjelasan), ...])
#   langkah : buka langkah satu per satu. langkah = (judul, penjelasan)
#   banding : pilih contoh lalu bandingkan. opsi = (label, tingkat 0-100, penjelasan)

COBA = {
"1.1": {"jenis": "tandai", "judul": "Ketuk bagian pesan yang mencurigakan", "bagian": [
    ("Selamat, kamu menang HP!", True, "Hadiah besar padahal kamu tidak ikut undian apa pun."),
    ("Terima kasih sudah berbelanja.", False, "Kalimat biasa, bukan tanda penipuan."),
    ("Transfer ongkir Rp25.000", True, "Diminta bayar dulu. Jumlah kecil supaya kamu tidak curiga."),
    ("dalam 1 jam atau hangus.", True, "Didesak cepat supaya kamu tidak sempat berpikir."),
]},
"1.2": {"jenis": "pilih", "judul": "Penipu mengincar apa?", "soal": [
    ("\"Lowongan admin, gaji Rp9 juta. Bayar seragam Rp150.000 dulu.\"", [
        ("Uang", True, "Ini penipuan: tawaran palsu yang ujungnya minta kamu membayar."),
        ("Akun", False, "Di pesan ini yang diminta adalah pembayaran.")]),
    ("\"Akunmu akan diblokir. Masukkan password di halaman ini.\"", [
        ("Uang", False, "Belum ada tagihan. Yang diminta adalah password."),
        ("Akun", True, "Ini phishing: yang diambil kunci akunmu.")]),
    ("\"Investasi pasti untung 30% per minggu, setor sekarang.\"", [
        ("Uang", True, "Untung tetap dan dijamin adalah ciri investasi bodong."),
        ("Akun", False, "Yang diminta adalah setoran uang.")]),
]},
"1.3": {"jenis": "pilih", "judul": "Tebak perasaan yang dimainkan", "soal": [
    ("\"Ini polisi. Transfer sekarang atau kamu kami proses pidana.\"", [
        ("Takut dan otoritas", True, "Mengaku aparat lalu mengancam, supaya kamu patuh tanpa bertanya."),
        ("Senang berlebihan", False, "Tidak ada hadiah atau kabar gembira di sini.")]),
    ("\"Tinggal 2 slot! Promo hangus 10 menit lagi.\"", [
        ("Urgensi", True, "Batas waktu dipakai supaya kamu tidak sempat mengecek."),
        ("Otoritas", False, "Pengirim tidak mengaku sebagai pihak berwenang.")]),
]},
"2.1": {"jenis": "tandai", "judul": "Ketuk bagian alamat yang patut dicurigai", "alamat": True, "bagian": [
    ("http://", True, "Tanpa s: sambungan tidak terenkripsi."),
    ("bank.contoh.", True, "Hanya subdomain. Nama di depan bisa diisi apa saja oleh pemilik situs."),
    ("evil.top", True, "Inilah domain utamanya, pemilik situs yang sebenarnya."),
    ("/login", False, "Halaman login itu wajar. Yang menentukan aman atau tidak adalah domainnya."),
]},
"2.2": {"jenis": "pilih", "judul": "Kamu baru memindai QR", "soal": [
    ("Di kotak amal ada stiker QR. Saat dipindai, penerimanya nama pribadi.", [
        ("Batalkan dan tanyakan pengurus", True, "Nama penerima tidak cocok. QR aslinya mungkin ditutupi."),
        ("Bayar saja, nominalnya kecil", False, "Kecil atau besar, uangnya tetap masuk ke penipu.")]),
    ("QR di poster membuka halaman yang meminta OTP.", [
        ("Isi supaya cepat selesai", False, "OTP yang kamu ketik bisa langsung dipakai penipu."),
        ("Tutup halamannya", True, "Jangan isi password atau OTP dari halaman hasil scan.")]),
]},
"2.3": {"jenis": "pilih", "judul": "Buka atau jangan?", "soal": [
    ("Chat dari nomor tak dikenal: Undangan_Nikah.apk", [
        ("Jangan pasang", True, "Undangan tidak berbentuk aplikasi."),
        ("Pasang untuk melihat undangannya", False, ".apk memasang aplikasi, yang bisa meminta izin membaca SMS.")]),
    ("Lampiran email: tagihan.pdf.exe", [
        ("Buka, karena ada tulisan pdf", False, "Ekstensi terakhir yang berlaku: .exe adalah program."),
        ("Jangan buka", True, "Ekstensi ganda dipakai untuk menyamarkan program.")]),
]},
"3.1": {"jenis": "tandai", "judul": "Ketuk tanda akun tiruan di profil ini", "bagian": [
    ("Foto profil sama dengan foto dosen", False, "Foto bisa disalin siapa saja, jadi tidak membuktikan asli atau palsu."),
    ("Akun dibuat 2 hari lalu", True, "Akun sangat baru patut dicurigai."),
    ("Nomor beda dari yang di grup kelas", True, "Bandingkan selalu dengan nomor yang sudah kamu simpan."),
    ("Minta dibelikan pulsa, sedang rapat", True, "Minta uang sambil menutup jalan untuk ditelepon."),
]},
"3.2": {"jenis": "tandai", "judul": "Ketuk bujukan yang berbahaya", "bagian": [
    ("Selamat siang, Kak.", False, "Sapaan sopan itu biasa, penipu pun memakainya."),
    ("Saya petugas bank.", True, "Pengakuan saja belum bukti. Cek lewat nomor resmi."),
    ("Sebutkan kode OTP yang baru masuk", True, "Pihak resmi tidak meminta kode rahasia lewat chat."),
    ("sekarang juga,", True, "Desakan waktu."),
    ("jangan beri tahu siapa pun.", True, "Disuruh merahasiakan supaya tidak ada yang mengingatkanmu."),
]},
"3.3": {"jenis": "langkah", "judul": "Ada suara mirip keluarga minta uang", "langkah": [
    ("Jangan transfer dulu", "Suara yang mirip belum cukup sebagai bukti."),
    ("Putuskan percakapan", "Jangan bertanya ke pengirim untuk memastikan."),
    ("Telepon nomor yang sudah kamu simpan", "Jangan pakai nomor atau tautan dari pesan itu."),
    ("Belum tersambung? Cek lewat orang lain", "Hubungi keluarga atau teman dekatnya. Belum yakin, jangan lanjutkan."),
]},
"4.1": {"jenis": "banding", "judul": "Bandingkan kekuatan pengamanan", "catatan": "Ilustrasi urutan, bukan hasil pengukuran. Jangan ketik password aslimu di mana pun untuk dites.", "opsi": [
    ("budi2005", 15, "Nama dan tahun lahir gampang ditebak."),
    ("Bud!2005", 30, "Terlihat rumit, tetapi pendek dan polanya umum."),
    ("Frasa panjang acak", 65, "Beberapa kata acak: panjang dan lebih mudah diingat. Jangan pakai contoh dari mana pun."),
    ("Frasa unik + MFA", 90, "Kalau password bocor, masih ada pengaman kedua. Jangan berikan kodenya."),
]},
"4.2": {"jenis": "tandai", "judul": "Ketuk isi unggahan yang sebaiknya tidak dibagikan", "bagian": [
    ("Liburan seru!", False, "Cerita umum tanpa data pribadi."),
    ("Foto tiket lengkap dengan barcode", True, "Barcode dan kode pemesanan bisa dipakai orang lain."),
    ("Rumah kosong sampai Minggu", True, "Memberi tahu orang kapan rumahmu tidak dijaga."),
    ("Foto KTM baru", True, "Berisi identitas yang bisa dirangkai menjadi profilmu."),
]},
"4.3": {"jenis": "langkah", "judul": "Baru sadar tertipu? Urutannya begini", "langkah": [
    ("Stop membalas pelaku", "Jangan kirim uang lagi, termasuk untuk \"biaya pengembalian\"."),
    ("Hubungi bank atau e-wallet", "Minta pemblokiran secepatnya."),
    ("Simpan bukti", "Tangkapan layar chat, bukti transfer, nomor rekening, dan tautan."),
    ("Amankan akun", "Ganti password akun yang datanya terlanjur kamu berikan."),
    ("Lapor", "iasc.ojk.go.id atau 157, patrolisiber.id, CekRekening.id, dan AduanNomor.id."),
]},
}
