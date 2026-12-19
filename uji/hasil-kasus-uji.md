| ID | Jenis | Fitur | Masukan | Diharapkan | Hasil | Status |
|---|---|---|---|---|---|---|
| U01 | Normal | Cek URL | https://polibatam.ac.id | skor 0, RENDAH (situs resmi, HTTPS, tanpa ciri aneh) | skor 0, RENDAH | LULUS |
| U02 | Normal | Cek URL | http://bit.ly/promo-gift | skor 6, TINGGI (tanpa HTTPS +2, link pendek +2, kata promo dan gift +2) | skor 6, TINGGI | LULUS |
| U03 | Normal | Cek URL | https://paypa1-login.verify-akun.xyz/secure | skor 6, TINGGI (tanda hubung +1, angka mirip huruf +1, TLD .xyz +1, kata login/verify/akun +3) | skor 6, TINGGI | LULUS |
| U04 | Batas | Cek URL | https://a-b-c.com | skor 1, RENDAH (skor 1: satu di bawah batas SEDANG (2)) | skor 1, RENDAH | LULUS |
| U05 | Batas | Cek URL | http://example.com | skor 2, SEDANG (skor 2: tepat di batas SEDANG) | skor 2, SEDANG | LULUS |
| U06 | Batas | Cek URL | http://example.com/login/bonus | skor 4, SEDANG (skor 4: satu di bawah batas TINGGI (5)) | skor 4, SEDANG | LULUS |
| U07 | Batas | Cek URL | http://example.com/a.apk | skor 5, TINGGI (skor 5: tepat di batas TINGGI (tanpa HTTPS +2, .apk +3)) | skor 5, TINGGI | LULUS |
| U08 | Aneh | Cek URL | (kosong) | skor 0, RENDAH (URL kosong) | skor 0, RENDAH | LULUS |
| U09 | Aneh | Cek URL | (hanya 5 spasi) | skor 0, RENDAH (hanya spasi) | skor 0, RENDAH | LULUS |
| U10 | Aneh | Cek URL | http://[::1 | skor 0, RENDAH (format IPv6 rusak: tidak boleh error) | skor 0, RENDAH | LULUS |
| U11 | Aneh | Cek URL | HTTPS://POLIBATAM.AC.ID | skor 0, RENDAH (huruf kapital semua) | skor 0, RENDAH | LULUS |
| U12 | Aneh | Cek URL | xn--pypal-4ve.com | skor 5, TINGGI (tanpa skema, domain punycode (tanpa HTTPS +2, punycode +2, tanda hubung +1)) | skor 5, TINGGI | LULUS |
| U13 | Aneh | Cek URL | https://aaaaaaaaaaaa... (5000 karakter) | skor 1, RENDAH (URL 5000 karakter: tidak error, URL panjang +1) | skor 1, RENDAH | LULUS |
| U14 | Aneh | Cek URL | https://рaураl.com (huruf Cyrillic р, а, у, tanpa punycode) | Tidak error. Diketahui: homograf Unicode yang belum di-punycode belum terdeteksi (keterbatasan) | tidak error, skor 0, RENDAH | LULUS |
| P01 | Normal | Analisis pesan | Pesan hadiah palsu + link bit.ly + minta kode OTP | level TINGGI | skor 100, TINGGI | LULUS |
| P02 | Normal | Analisis pesan | Pesan biasa: jadwal kuliah | skor 0, RENDAH | skor 0, RENDAH | LULUS |
| P03 | Normal | Analisis pesan | Pesan resmi yang MELARANG membagikan kode OTP | RENDAH (kalimat larangan bukan permintaan kode) | skor 27, RENDAH | LULUS |
| P04 | Batas | Analisis pesan | Teks kosong | skor 0, RENDAH, tidak error | skor 0, RENDAH | LULUS |
| P05 | Batas | Analisis pesan | 5000 huruf 'a' (batas baca 2000 karakter) | tidak error, RENDAH | skor 0, RENDAH | LULUS |
| P06 | Aneh | Analisis pesan | Permintaan OTP disamarkan: 'Kirim k0d3 O T P kamu sekarang' | tetap terdeteksi (bukan RENDAH) | skor 100, TINGGI | LULUS |
| P07 | Aneh | Analisis pesan | Hanya emoji | tidak error, RENDAH | skor 0, RENDAH | LULUS |
| P08 | Aneh | Analisis pesan | Teks mirip SQL injection: ' OR 1=1; DROP TABLE users;-- | tidak error | skor 0, RENDAH | LULUS |
| P09 | Aneh | Analisis pesan (web) | <script>alert(1)</script> klik bit.ly/x | halaman 200, skrip tidak muncul mentah (di-escape) | HTTP 200, skrip mentah TIDAK ada di halaman | LULUS |
| P10 | Aneh | Analisis pesan (web) | 100.000 karakter lewat formulir | halaman 200 dan selesai kurang dari 5 detik | HTTP 200, 0.00 detik | LULUS |
| G01 | Normal | Poin game | level mudah; keputusan tepat; bukti tepat 3 dari 3; salah tandai 0; waktu 60 detik | total 220 (100 keputusan + 60 bukti + 40 teliti + 20 cepat) | total 220 (keputusan 100, bukti 60, teliti 40, cepat 20) | LULUS |
| G02 | Normal | Poin game | level mudah; keputusan keliru; bukti tepat 0 dari 3; salah tandai 0; waktu 60 detik | total 0 (keputusan keliru, tanpa bukti) | total 0 (keputusan 0, bukti 0, teliti 0, cepat 0) | LULUS |
| G03 | Normal | Poin game | level mudah; keputusan nyaris; bukti tepat 0 dari 3; salah tandai 0; waktu 60 detik | total 50 (nyaris (phishing tertukar penipuan): setengah poin) | total 50 (keputusan 50, bukti 0, teliti 0, cepat 0) | LULUS |
| G04 | Batas | Poin game | level mudah; keputusan tepat; bukti tepat 0 dari 3; salah tandai 0; waktu 90 detik | total 120 (detik 90: masih bonus cepat 20%) | total 120 (keputusan 100, bukti 0, teliti 0, cepat 20) | LULUS |
| G05 | Batas | Poin game | level mudah; keputusan tepat; bukti tepat 0 dari 3; salah tandai 0; waktu 91 detik | total 110 (detik 91: bonus turun ke 10%) | total 110 (keputusan 100, bukti 0, teliti 0, cepat 10) | LULUS |
| G06 | Batas | Poin game | level mudah; keputusan tepat; bukti tepat 0 dari 3; salah tandai 0; waktu 150 detik | total 110 (detik 150: masih bonus 10%) | total 110 (keputusan 100, bukti 0, teliti 0, cepat 10) | LULUS |
| G07 | Batas | Poin game | level mudah; keputusan tepat; bukti tepat 0 dari 3; salah tandai 0; waktu 151 detik | total 100 (detik 151: tanpa bonus cepat) | total 100 (keputusan 100, bukti 0, teliti 0, cepat 0) | LULUS |
| G08 | Batas | Poin game | level mudah; keputusan tepat; bukti tepat 0 dari 3; salah tandai 10; waktu 999 detik | total 20 (tepat tapi salah tandai 10x: tidak di bawah 20% poin dasar) | total 20 (keputusan 100, bukti -200, teliti 0, cepat 0) | LULUS |
| G09 | Aneh | Poin game | level mudah; keputusan keliru; bukti tepat 0 dari 3; salah tandai 5; waktu 60 detik | total 0 (keliru + salah tandai 5x: total tidak negatif) | total 0 (keputusan 0, bukti -100, teliti 0, cepat 0) | LULUS |
| G10 | Aneh | Timer game | jam sistem mundur (sekarang < waktu mulai) | durasi 0, tidak negatif | 0 detik | LULUS |
| G11 | Aneh | Timer game | kasus dibiarkan 10 jam | durasi dibatasi 3600 detik | 3600 detik | LULUS |
| S01 | Normal | Nama papan skor | Budi | Budi | 'Budi' | LULUS |
| S02 | Batas | Nama papan skor | 20 huruf 'a' | 20 karakter utuh | 'aaaaaaaaaaaaaaaaaaaa' | LULUS |
| S03 | Batas | Nama papan skor | 25 huruf 'a' | dipotong jadi 20 karakter | 'aaaaaaaaaaaaaaaaaaaa' | LULUS |
| S04 | Batas | Nama papan skor | (kosong) | diganti Anonim-xxxx | 'Anonim-bd79' | LULUS |
| S05 | Aneh | Nama papan skor | =HYPERLINK("http://jahat.id") | tidak diawali = + - @ dan tanpa tanda kurung | 'HYPERLINKhttpjahat.i' | LULUS |
| S06 | Aneh | Nama papan skor | <script>alert(1)</script> | tanda < > ( ) dibuang | 'scriptalert1script' | LULUS |
| S07 | Aneh | Nama papan skor | '; DROP TABLE skor;-- | karakter ' ; dibuang | 'DROP TABLE skor--' | LULUS |
| S08 | Batas | Urutan papan skor | skor sama 300, waktu 200 dt vs 90 dt, skor 400 waktu 999 dt, skor lama tanpa waktu | urutan: skor 400, lalu 90 dt, 200 dt, lalu skor tanpa waktu | Juara > Cepat > Lambat > TanpaWaktu | LULUS |
| S09 | Aneh | Papan skor (bersamaan) | 4 proses menulis 10 skor sekaligus (40 skor) | 40 baris tersimpan, tidak ada yang hilang atau rusak | 40 baris baru | LULUS |
| A01 | Normal | Daftar akun | username 'ferdi_uji', password 11 karakter | HTTP 302: akun dibuat (302 ke halaman awal) | HTTP 302 | LULUS |
| A02 | Batas | Daftar akun | username 'abc', password 8 karakter | HTTP 302: username 3 karakter dan password 8 karakter: diterima | HTTP 302 | LULUS |
| A03 | Batas | Daftar akun | username 'ab', password 8 karakter | HTTP 400: username 2 karakter: ditolak | HTTP 400 | LULUS |
| A04 | Batas | Daftar akun | username 'aaaaaaaaaaaaaaaaaaaa', password 8 karakter | HTTP 302: username 20 karakter: diterima | HTTP 302 | LULUS |
| A05 | Batas | Daftar akun | username 'aaaaaaaaaaaaaaaaaaaaa', password 8 karakter | HTTP 400: username 21 karakter: ditolak | HTTP 400 | LULUS |
| A06 | Batas | Daftar akun | username 'pwpendek', password 7 karakter | HTTP 400: password 7 karakter: ditolak | HTTP 400 | LULUS |
| A07 | Aneh | Daftar akun | username 'Nama Spasi', password 8 karakter | HTTP 400: username berisi spasi dan huruf besar: ditolak | HTTP 400 | LULUS |
| A08 | Aneh | Daftar akun | username "admin'--", password 8 karakter | HTTP 400: username seperti SQL injection: ditolak | HTTP 400 | LULUS |
| A09 | Aneh | Daftar akun | username 'FERDI_UJI', password 13 karakter | HTTP 400: username sama beda huruf besar: ditolak (sudah dipakai) | HTTP 400 | LULUS |
| A10 | Aneh | Login akun | 5 kali password salah, lalu password benar | percobaan ke-6 ditolak (HTTP 429), walau password benar | 5x salah -> [401, 401, 401, 401, 401], percobaan ke-6 -> 429 | LULUS |
| A11 | Aneh | Login akun | username tidak dikenal vs username dikenal, password sama-sama salah | respons sama (401), tidak membocorkan siapa yang terdaftar | 401 dan 401 | LULUS |
| A12 | Aneh | Login akun | POST tanpa token CSRF | ditolak (HTTP 400) | HTTP 400 | LULUS |
| A13 | Aneh | Login akun | parameter next=//jahat.example (alihkan ke situs luar) | diabaikan, tetap di situs ini | Location: / | LULUS |
| T01 | Normal | Layar stand | GET /stand/data | JSON berisi pengunjung dan papan, tidak disimpan cache | HTTP 200, kunci ['detektif_selesai', 'kasus_keliru', 'papan', 'pengunjung', 'persen_bukti', 'rata'] | LULUS |
| T02 | Normal | QR code stand | GET /qr.png dari dua alamat berbeda | dua QR berbeda sesuai alamat yang dipakai | PNG 487 dan 485 byte, sama=False | LULUS |
| T03 | Aneh | Rute tidak ada | GET /halaman-ngawur dan /materi/ngawur | 404, bukan error server | 404 dan 404 | LULUS |
