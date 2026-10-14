# Analisis Keamanan (Dasar Keamanan Siber)

Dokumen ini membantu bagian "analisis cybersecurity" pada laporan. Sesuaikan dengan hasil diskusi tim.

## Masalah yang diangkat
Banyak insiden siber terjadi karena manusia dibujuk (social engineering), bukan karena sistem ditembus.
Tujuan YuLab: mengubah kebiasaan pengguna lewat materi bertahap, kuis bernalar, dan tools investigasi.

## Aset, ancaman, kerentanan, risiko, kontrol

| Aset | Ancaman | Kerentanan | Risiko dan dampak | Kontrol (fitur YuLab) |
|---|---|---|---|---|
| Akun dan password pengguna | Phishing, impersonation | Mudah percaya, password dipakai ulang | Akun diambil alih (tinggi) | Bab Human Firewall, kuis logika, analisis pesan |
| Uang dan e-wallet | Scam (giveaway, lowongan, investasi) | Tergiur imbalan, terburu-buru | Kehilangan uang (tinggi) | Bab Scam, diagram alur penipuan |
| Data pribadi | Oversharing, QR palsu | Kurang menyaring informasi | Penyalahgunaan identitas (sedang-tinggi) | Bab Privasi dan QR |
| Perangkat dan data | Malware, USB asing, Wi-Fi palsu | Tidak update, unduhan sembarang | Data hilang atau bocor (tinggi) | Bab Perangkat dan Jaringan |
| Log dan API key aplikasi | Kebocoran file | Izin file longgar | Penyalahgunaan layanan (sedang) | chmod 600, key di file, log tanpa data sensitif |
| Kuota API milik pengelola (VirusTotal, WHOIS) | Pengunjung memakai tool berulang-ulang | Key dipakai bersama semua pengunjung | Kuota habis, tool mati untuk semua (sedang) | Pembatas pemakaian per pengunjung dan per menit (`backend/pembatas.py`), key tidak pernah dikirim ke browser |

## Tujuan keamanan (CIA) pada aplikasi
- Confidentiality: API key di file ber-izin 600, log hanya mencatat hasil, bukan teks pengguna.
- Integrity: hash sha256 untuk file materi dan kode (`linux/skrip/cek-integritas.sh`).
- Availability: aplikasi berjalan lokal, kuis dan materi tidak bergantung internet (kecuali VirusTotal dan WHOIS). Pembatas pemakaian menjaga kuota key bersama agar tool tetap tersedia.

## Batasan etika
Data contoh adalah dummy. Pengguna dilarang memasukkan password, OTP, atau data pribadi asli.
User testing minimal 10 orang di luar kelompok, dicatat anonim (ID acak).
