# Analisis Keamanan (Dasar Keamanan Siber)

Dokumen ini membantu bagian "analisis cybersecurity" pada laporan. Sesuaikan dengan hasil diskusi tim.

## Masalah yang diangkat
Banyak insiden siber terjadi karena manusia dibujuk (social engineering), bukan karena sistem ditembus.
Tujuan YuLab: mengubah kebiasaan pengguna lewat game simulasi (pesan dan website tiruan, simulasi akibat), materi bertahap, dan tools investigasi.

## Aset, ancaman, kerentanan, risiko, kontrol

| Aset | Ancaman | Kerentanan | Risiko dan dampak | Kontrol (fitur YuLab) |
|---|---|---|---|---|
| Akun dan password pengguna | Phishing, impersonation | Mudah percaya, password dipakai ulang | Akun diambil alih (tinggi) | Game Detektif Website dan Human Firewall, analisis pesan |
| Uang dan e-wallet | Scam (giveaway, lowongan, investasi) | Tergiur imbalan, terburu-buru | Kehilangan uang (tinggi) | Bab Scam, diagram alur penipuan |
| Data pribadi | Oversharing, QR palsu | Kurang menyaring informasi | Penyalahgunaan identitas (sedang-tinggi) | Bab Privasi dan QR |
| Perangkat dan data | Malware, USB asing, Wi-Fi palsu | Tidak update, unduhan sembarang | Data hilang atau bocor (tinggi) | Bab Perangkat dan Jaringan |
| Log dan API key aplikasi | Kebocoran file | Izin file longgar | Penyalahgunaan layanan (sedang) | chmod 600, key di file, log tanpa data sensitif |
| Kuota API milik pengelola (VirusTotal, WHOIS) | Pengunjung memakai tool berulang-ulang | Key dipakai bersama semua pengunjung | Kuota habis, tool mati untuk semua (sedang) | Pembatas pemakaian per pengunjung dan per menit (`backend/pembatas.py`), key tidak pernah dikirim ke browser |
| Papan skor game | Pemain memalsukan skor atau mengisi nama tidak pantas/berbahaya | Skor dihitung dari kiriman pemain; nama bebas diketik | Papan skor tidak jujur, data rusak (rendah) | Skor dihitung dan jawaban diperiksa di server, session ditandatangani, sekali kirim per permainan, nama disaring dan dibatasi 20 karakter, CSV berizin 600 |
| Website tiruan di game | Disalahgunakan sebagai halaman phishing sungguhan | Tampilan meniru halaman login | Penipuan terhadap orang lain (rendah) | Merek dan domain fiktif, URL berupa teks, isian dan tombol hanya tampilan, pita "Simulasi YuLab" di setiap halaman |

## Tujuan keamanan (CIA) pada aplikasi
- Confidentiality: API key di file ber-izin 600, log hanya mencatat hasil, bukan teks pengguna.
- Integrity: hash sha256 untuk file materi dan kode (`linux/skrip/cek-integritas.sh`), cadangan papan skor disertai file sha256, dan jawaban game diperiksa di server sehingga skor tidak bisa diubah dari browser.
- Availability: aplikasi berjalan lokal, game dan materi tidak bergantung internet (kecuali VirusTotal dan WHOIS). Pembatas pemakaian menjaga kuota key bersama agar tool tetap tersedia.

## Batasan etika
Data contoh adalah dummy. Pengguna dilarang memasukkan password, OTP, atau data pribadi asli.
User testing minimal 10 orang di luar kelompok, dicatat anonim (ID acak).

## Keterbatasan game
Session Flask ditandatangani, sehingga skor tidak bisa dipalsukan, tetapi isinya bisa dibaca pemain dan cookie lama bisa dipakai ulang untuk mengulang satu jawaban. Karena itu kunci jawaban tidak pernah disimpan di session. Untuk stand ini risikonya rendah; bila papan skor dipakai untuk lomba sungguhan, status permainan perlu disimpan di server.
