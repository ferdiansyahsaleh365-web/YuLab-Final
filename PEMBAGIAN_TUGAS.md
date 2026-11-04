# Pembagian Tugas dan Struktur Folder

Folder dipisah menurut 4 peran supaya tiap anggota tahu persis file mana yang menjadi tanggung jawabnya.

| Peran | Folder | Isi | Keterkaitan mata kuliah |
|---|---|---|---|
| Pengembangan Ide | `ide/` | Materi per bab (`materi/`), kasus dan level kedua game (`game/`), karakter, dokumen analisis (`dokumen/`) | Dasar Keamanan Siber |
| Front End | `frontend/` | Halaman HTML (`templates/`), CSS (`static/css/`), logo (`templates/_logo.html`, `static/img/logo/`), **gambar diagram** (`static/gambar/`), pembuat gambar (`alat/`) | Algoritma dan Pemrograman (antarmuka) |
| Back End | `backend/` | Server Flask (`app.py`), algoritma skor (`analisis.py`), mesin game (`game.py`, `firewall.py`), VirusTotal dan WHOIS (`tools_api.py`), pembaca API key (`konfigurasi.py`), pembatas pemakaian (`pembatas.py`), tes (`tes_backend.py`) | Algoritma dan Pemrograman |
| Spesialis Linux | `linux/` dan `config/` | Log berizin terbatas (`logger.py`), papan skor game (`papan_skor.py`), terminal mini (`terminal.py`), skrip (`skrip/`), file API key (`config/`) | Linux Fundamental |

File di folder utama (`run.py`, `README.md`, `requirements.txt`) dikelola bersama.

## Rincian tanggung jawab

**Pengembangan Ide**
- Menulis dan memperbarui materi.
- Menulis kasus game Detektif Website: pesan pembuka, website tiruan, profil sosmed tiruan (kasus tersulit), bagian yang menjadi bukti beserta penjelasan dan jenis alasannya, info periksa, kotak alat (3 alat) dan tempat sembunyinya, simulasi akibat, jawaban, flag (`ide/game/teka_teki.py`). Semua merek, aplikasi, dan domain harus fiktif.
- Menjaga keadilan kasus: semua bagian yang memang mencurigakan wajib diberi `bukti`, supaya pemain yang menandainya tidak kena potongan.
- Menulis level, tokoh, dan tantangan game Human Firewall Challenge, termasuk skenario bos deepfake (`ide/game/firewall.py`). Minta izin anggota sebelum fotonya dipakai di level bos.
- Menyusun analisis keamanan untuk laporan (`ide/dokumen/analisis-keamanan.md`).
- Merancang skenario user testing dan menganalisis hasilnya.

**Front End**
- Mengelola tampilan, tema gelap/terang, dan responsif di HP.
- Interaksi di `frontend/static/js/yulab.js`: latihan baca alamat di beranda, daftar isi materi yang mengikuti posisi baca, tombol instal aplikasi. Semua halaman tetap bisa dipakai tanpa JavaScript.
- Membuat dan memperbarui gambar diagram: `python3 frontend/alat/buat_gambar.py`.
- Menjaga logo YuLab "Jalur YL": versi website di `templates/_logo.html`, file untuk podcast/laporan/poster di `static/img/logo/` (dibuat dengan `python3 frontend/alat/buat_logo.py`).
- Animasi pembuka logo: `templates/_pembuka.html`, CSS bagian 12, dan `aturPembuka()` di `yulab.js`.
- Semua file gambar ada di satu folder: `frontend/static/gambar/`.
- Halaman Detektif Website: kotak masuk tiruan, bingkai peramban tiruan, catatan penyelidikan, vonis dan simulasi akibat, skor akhir dan pangkat, papan skor mode layar stand (`game*.html`, CSS bagian 10 dan 16).
- Interaksi Detektif Website (`frontend/static/js/detektif.js`): tab Pesan/Browser/Profil, kotak periksa, tanda beralasan dan tanda wajar, kotak alat yang dipakai lewat `fetch`, bilah status, animasi akibat dan saldo yang turun.
- Halaman Human Firewall: animasi pintu gerbang, peta level bergaris sirkuit, kartu tokoh, dan lencana (`fw_*.html`, CSS bagian 13).
- Efek bersama kedua game: suara, tombol suara, confetti, skor yang menghitung naik (`frontend/static/js/efek.js`).
- Kartu story di akhir kedua game (`templates/_kartu.html`, `kartu.js`, CSS bagian 17). Mode layar stand (`stand.html`, `stand.js`, CSS bagian 18).
- Game Human Firewall yang bergerak (`frontend/static/js/fw.js`, CSS bagian 14): suara Web Audio, timer cincin, arena robot melawan monster, bos hologram 3D dari foto (CSS 3D, bisa diputar), bidak di peta, confetti. Semua animasi mati kalau pengguna memilih "kurangi gerak".
- Panel admin dengan tata letak sendiri (`base_admin.html`): login, Statistik, Papan skor, Log aktivitas, Masukan (`admin_masuk.html`, `admin.html`, `admin_papan.html`, `admin_log.html`, `admin_masukan.html`, CSS bagian 19).
- Halaman Masukan (`masukan.html`, CSS bagian 19): bintang 1 sampai 5 dan pilihan bagian tanpa JavaScript (CSS `:has`).
- Lebar halaman: `--lebar` 1320 px untuk game dan beranda, `--lebar-sedang` 920 px untuk tools dan form, `--lebar-baca` 760 px untuk teks materi. Menu garis tiga dipakai sampai lebar layar 1080 px.
- Bilah status game yang menempel saat digulir (`.hud`, tinggi menu diukur `aturTinggiNav()` di `yulab.js`) dan timer naik Detektif Website (`aturStopwatch()` di `detektif.js`).
- Versi aplikasi (PWA): ikon aplikasi di `static/img/logo/`, service worker `static/js/sw.js`, halaman `offline.html`, tombol "Instal aplikasi" (`aturAplikasi()` di `yulab.js`, CSS bagian 15).
- Kursor YuLab (CSS bagian 20): panah toska di seluruh website, tangan di tombol dan tautan, kaca pembesar di bagian yang bisa diperiksa. Hanya untuk perangkat ber-mouse, di HP tetap kursor bawaan. Gambar di `static/img/kursor/`, dibuat dengan `python3 frontend/alat/buat_kursor.py`.

**Back End**
- Rute halaman, penilaian kejelasan di akhir game (`/nilai`), dan pengalihan alamat kuis lama ke `/game` (`app.py`).
- Mesin Detektif Website: bagian pesan, website, dan profil, pemeriksaan bukti, alasan, dan keputusan di server, poin penuh/setengah/salah tandai, salah jenis (setengah poin), kotak alat gratis dengan jatah satu alat, bonus teliti dan kecepatan, nyawa, pangkat, flag (`game.py`). Balasan JSON untuk alat yang dipakai lewat `fetch` (header `X-Game: 1`).
- Mesin Human Firewall: level yang terbuka berurutan, kemampuan tokoh, nyawa dan perisai, timer dan bonus waktu yang dihitung di server, serangan bos yang datang lagi, progres (`firewall.py`). Balasan JSON untuk `fetch` (`_balas_fw` di `app.py`).
- Hak akses admin: login dengan hash password, kunci setelah 5 kali salah, keluar otomatis 30 menit, semua rute `/admin` dijaga `perlu_admin` (`admin.py`, `app.py`). Statistik dasbor (`statistik.py`).
- Rute versi aplikasi: `/manifest.webmanifest`, `/sw.js`, dan `/offline` (`app.py`).
- Rute `/stand`: statistik hari ini dari log (termasuk kasus yang paling sering bikin tertipu, `statistik.py`) dan 5 skor teratas kedua papan.
- Algoritma skor (`analisis.py`): perapian teks (angka penyamar huruf), aturan berbobot per kelompok tanda, pola gabungan, dan skor 0 sampai 100. Diuji dengan contoh pesan di `korpus_pesan.py`. Penghubung API (`tools_api.py`).
- Rute Masukan (`/masukan`): validasi, sekali per sesi, pembatas per alamat IP, kolom jebakan bot. Rute admin masukan (baca, saring, hapus, unduh).
- Pembatas pemakaian Tools (`pembatas.py`) supaya kuota key milik pengelola tidak habis.
- Menjalankan tes: `python3 backend/tes_backend.py`.

**Spesialis Linux**
- Izin file: `config/apikey.env` dan `config/admin.env` (600), `linux/logs/` (700 dan 600).
- Skrip: `setup.sh`, `atur-apikey.sh`, `atur-admin.sh` (password admin disimpan sebagai hash), `cek-integritas.sh`, `demo-linux.sh`, `analisis-stand.sh`.
- Mencatat penilaian dan hasil kedua game secara anonim di log, lalu menganalisisnya setelah stand: `bash linux/skrip/analisis-stand.sh` (grep, awk, sort, uniq). Bagian Detektif menghitung keputusan tepat, persentase bukti yang ditemukan dan alasannya yang tepat, pemakaian kotak alat, dan kasus yang paling sering bikin tertipu; bagian Human Firewall menghitung level lulus, bos yang dikalahkan, dan tokoh favorit.
- Masukan pengunjung: `linux/masukan.py` (CSV berizin 600 dengan `flock`, data pribadi di saran disamarkan, aman dari CSV injection). Contoh: `cut -d, -f2 linux/data/masukan.csv | tail -n +2 | sort | uniq -c`.
- Terminal mini (`linux/terminal.py`): `log` dan `cari` menyaring baris log per ID samaran pengunjung; baris aksi admin hanya terlihat oleh admin.
- Papan skor game: dua file CSV berizin 600 (Detektif Website dan Human Firewall) dengan penguncian `flock` (`linux/papan_skor.py`), serta skrip lihat, cadang, dan reset (`bash linux/skrip/papan-skor.sh`, tambahkan `firewall` untuk papan Human Firewall).
- Arsip log dari dasbor admin: `linux/logs/arsip/` (700 dan 600), cadangan papan skor: `linux/data/cadangan/` (tar.gz + sha256).
- Menyiapkan demo Linux untuk presentasi: `bash linux/skrip/demo-linux.sh`.
