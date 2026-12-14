# ide/materi/firewall.py
# Materi bab "Amankan Akun dan Data".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'firewall',
 'judul': 'Amankan Akun dan Data',
 'ringkas': 'Password, MFA, privasi, dan cara melapor kalau ada masalah.',
 'sub': [{'judul': '5.1 Kenapa kamu perlu waspada',
          'tingkat': 'Dasar',
          'isi': ['Alat keamanan tidak bisa mencegah kamu memberikan password sendiri. Mulai dari '
                  'empat kebiasaan: password berbeda, MFA, hemat data pribadi, dan cepat lapor.'],
          'poin': ['Password kuat dan unik', 'Aktifkan MFA', 'Laporkan kejanggalan dengan cepat'],
          'gambar': 'firewall-lapisan.svg'},
         {'judul': '5.2 Password dan frasa sandi',
          'tingkat': 'Menengah',
          'isi': ['Password yang panjang dan berbeda di tiap akun lebih aman. Bisa pakai gabungan '
                  'beberapa kata acak, atau aplikasi pengelola password. Jangan dibagikan ke siapa '
                  'pun.'],
          'poin': ['Panjang dan unik lebih penting daripada rumit',
                   'Frasa sandi dari beberapa kata acak',
                   'Jangan memakai password yang sama di banyak akun']},
         {'judul': '5.3 MFA (autentikasi multi-faktor)',
          'tingkat': 'Menengah',
          'isi': ['MFA adalah pengaman kedua selain password, misalnya kode atau sidik jari. Masih '
                  'bisa diakali, jadi jangan berikan kodenya dan jangan setujui login yang bukan '
                  'kamu.'],
          'poin': ['Aplikasi autentikator lebih baik daripada SMS',
                   'Jangan setujui notifikasi yang tidak kamu mulai',
                   'Jangan berbagi kode MFA'],
          'gambar': 'firewall-mfa.svg'},
         {'judul': '5.4 Privasi dan oversharing',
          'tingkat': 'Pendalaman',
          'isi': ['Unggahanmu bisa dikumpulkan penipu. Jangan pamer KTM, tiket, alamat, atau nama '
                  'ibu. Cek juga pengaturan privasi akunmu.'],
          'poin': ['OSINT: data publik bisa digabung jadi profil lengkap',
                   'Jangan unggah KTM, tiket, atau alamat lengkap',
                   'Batasi siapa yang bisa melihat postinganmu']},
         {'judul': '5.5 Pelaporan insiden',
          'tingkat': 'Pendalaman',
          'isi': ['Akun diambil, salah klik, atau laptop hilang? Segera lapor. Tulis kapan, apa '
                  'yang terjadi, dan apa yang sudah dilakukan. Jangan sertakan password.'],
          'poin': ['Lapor cepat, jangan disembunyikan',
                   'Catat waktu, gejala, perangkat, dan tindakan',
                   'Jangan menyertakan password atau OTP di laporan']}]}
