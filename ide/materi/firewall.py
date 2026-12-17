# ide/materi/firewall.py
# Materi bab 4 "Amankan Akun & Cara Lapor".
# (id bab tetap "firewall" supaya alamat /materi/firewall tidak berubah.)
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
#
# Jalur lapor di sub-bab 4.3 (CekRekening.id, AduanNomor.id, iasc.ojk.go.id, OJK 157, patrolisiber.id)
# dicek terakhir Desember 2026. Alamat dan nomor layanan bisa berubah, cek ulang sebelum stand dibuka.
MATERI = {
    'id': 'firewall',
    'judul': 'Amankan Akun & Cara Lapor',
    'ringkas': 'Aktifkan keamanan akun, ambil langkah awal saat kena tipu, dan pilih jalur lapor yang tepat.',
    'sub': [
        {'judul': '4.1 Password kuat dan MFA',
         'tingkat': 'Menengah',
         'isi': ['Alat keamanan tidak bisa mencegah kamu memberikan password sendiri, jadi kebiasaanmu '
                 'yang jadi pertahanan terakhir. Password yang panjang dan berbeda di tiap akun lebih '
                 'aman. Bisa pakai gabungan beberapa kata acak, atau aplikasi pengelola password. Jangan '
                 'dibagikan ke siapa pun.',
                 'MFA adalah pengaman kedua selain password, misalnya kode atau sidik jari. Kalau password '
                 'terlanjur bocor, MFA masih bisa menghambat penipu. Tapi MFA masih bisa diakali, jadi '
                 'jangan berikan kodenya dan jangan setujui login yang bukan kamu.'],
         'poin': ['Panjang dan unik lebih penting daripada rumit',
                  'Frasa sandi dari beberapa kata acak, dan jangan dipakai di banyak akun',
                  'Aplikasi autentikator lebih baik daripada SMS',
                  'Jangan setujui notifikasi yang tidak kamu mulai, dan jangan berbagi kode MFA'],
         'gambar': 'firewall-mfa.svg'},
        {'judul': '4.2 Jaga data pribadi',
         'tingkat': 'Menengah',
         'isi': ['Unggahanmu bisa dikumpulkan penipu. Jangan pamer KTM, tiket, alamat, atau nama ibu. Cek '
                 'juga pengaturan privasi akunmu.'],
         'poin': ['Data publik bisa digabung jadi profil lengkap tentangmu',
                  'Jangan unggah KTM, tiket, atau alamat lengkap',
                  'Batasi siapa yang bisa melihat postinganmu']},
        {'judul': '4.3 Kalau sudah tertipu: langkah awal dan cara melapor',
         'tingkat': 'Pendalaman',
         'isi': ['Bertindak cepat. Stop membalas pelaku, simpan bukti (tangkapan layar chat, bukti '
                 'transfer, nomor rekening, dan tautan), lalu hubungi bank atau e-wallet-mu. Ganti '
                 'password akun yang datanya terlanjur kamu berikan.',
                 'Lalu lapor sesuai jenis kasusnya: rekening pelaku ke CekRekening.id, nomor telepon '
                 'pelaku ke AduanNomor.id, penipuan keuangan ke OJK lewat iasc.ojk.go.id atau nomor 157, '
                 'dan kejahatan siber ke polisi lewat patrolisiber.id. Akun atau konten penipu dilaporkan '
                 'juga lewat fitur lapor di platformnya.',
                 'Saat menulis laporan, catat kapan kejadiannya, apa yang terjadi, dan apa yang sudah '
                 'kamu lakukan. Jangan sertakan password atau OTP.'],
         'poin': ['Stop kontak, simpan bukti, hubungi bank atau e-wallet',
                  'Rekening ke CekRekening.id, nomor telepon ke AduanNomor.id',
                  'Penipuan keuangan: iasc.ojk.go.id atau OJK 157. Kejahatan siber: patrolisiber.id',
                  'Jangan menyertakan password atau OTP di laporan'],
         'gambar': 'scam-aman.svg'},
    ],
}
