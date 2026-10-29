# Pembagian Tugas dan Struktur Folder

Folder dipisah menurut 4 peran supaya tiap anggota tahu persis file mana yang menjadi tanggung jawabnya.

| Peran | Folder | Isi | Keterkaitan mata kuliah |
|---|---|---|---|
| Pengembangan Ide | `ide/` | Materi per bab (`materi/`), kuis 10 soal per bab dan soal kuis awal (`kuis/`), teka-teki game (`game/`), profil kepribadian, karakter, dokumen analisis (`dokumen/`) | Dasar Keamanan Siber |
| Front End | `frontend/` | Halaman HTML (`templates/`), CSS (`static/css/`), logo (`templates/_logo.html`, `static/img/logo/`), **gambar diagram** (`static/gambar/`), pembuat gambar (`alat/`) | Algoritma dan Pemrograman (antarmuka) |
| Back End | `backend/` | Server Flask (`app.py`), algoritma skor (`analisis.py`), kuis awal dan jalur belajar (`diagnostik.py`), mesin game (`game.py`), VirusTotal dan WHOIS (`tools_api.py`), pembaca API key (`konfigurasi.py`), pembatas pemakaian (`pembatas.py`), tes (`tes_backend.py`) | Algoritma dan Pemrograman |
| Spesialis Linux | `linux/` dan `config/` | Log berizin terbatas (`logger.py`), papan skor game (`papan_skor.py`), terminal mini (`terminal.py`), skrip (`skrip/`), file API key (`config/`) | Linux Fundamental |

File di folder utama (`run.py`, `README.md`, `requirements.txt`) dikelola bersama.

## Rincian tanggung jawab

**Pengembangan Ide**
- Menulis dan memperbarui materi, kuis, dan profil.
- Menyusun soal kuis awal beserta label kesalahan dan sub-bab yang disarankan (`ide/kuis/diagnostik.py`).
- Menulis teka-teki game Detektif Website: situasi, website tiruan, petunjuk, jawaban, flag, indikator (`ide/game/teka_teki.py`). Semua merek dan domain harus fiktif.
- Menulis level, tokoh, dan tantangan game Human Firewall Challenge, termasuk skenario bos deepfake (`ide/game/firewall.py`). Minta izin anggota sebelum fotonya dipakai di level bos.
- Menyusun analisis keamanan untuk laporan (`ide/dokumen/analisis-keamanan.md`).
- Merancang skenario user testing dan menganalisis hasilnya.

**Front End**
- Mengelola tampilan, tema gelap/terang, dan responsif di HP.
- Interaksi di `frontend/static/js/yulab.js`: latihan baca alamat di beranda, progres kuis dan lompat ke soal kosong, filter jawaban salah, daftar isi materi yang mengikuti posisi baca, cincin skor dan akordeon di halaman hasil. Semua halaman tetap bisa dipakai tanpa JavaScript.
- Membuat dan memperbarui gambar diagram: `python3 frontend/alat/buat_gambar.py`.
- Menjaga logo YuLab "Jalur YL": versi website di `templates/_logo.html`, file untuk podcast/laporan/poster di `static/img/logo/` (dibuat dengan `python3 frontend/alat/buat_logo.py`).
- Animasi pembuka logo: `templates/_pembuka.html`, CSS bagian 12, dan `aturPembuka()` di `yulab.js`.
- Semua file gambar ada di satu folder: `frontend/static/gambar/`.
- Halaman game: bingkai peramban tiruan, catatan penyelidikan, vonis, skor akhir, dan papan skor mode layar stand (`game*.html`).
- Halaman Human Firewall: animasi pintu gerbang, peta level bergaris sirkuit, kartu tokoh, dan lencana (`fw_*.html`, CSS bagian 13).
- Efek bersama game dan kuis: suara, tombol suara, confetti (`frontend/static/js/efek.js`).
- Kuis mode kartu: satu soal per layar, titik progres, combo, animasi (`kuis.js`, CSS bagian 16). Kartu hasil untuk story (`kartu.js`, CSS bagian 17). Mode layar stand (`stand.html`, `stand.js`, CSS bagian 18).
- Game Human Firewall yang bergerak (`frontend/static/js/fw.js`, CSS bagian 14): suara Web Audio, timer cincin, arena robot melawan monster, bos hologram 3D dari foto (CSS 3D, bisa diputar), bidak di peta, confetti. Semua animasi mati kalau pengguna memilih "kurangi gerak".
- Halaman admin: login dan dasbor (`admin_masuk.html`, `admin.html`).
- Versi aplikasi (PWA): ikon aplikasi di `static/img/logo/`, service worker `static/js/sw.js`, halaman `offline.html`, tombol "Instal aplikasi" (`aturAplikasi()` di `yulab.js`, CSS bagian 15).

**Back End**
- Rute halaman, penilaian kuis, tombol Ulangi Soal / Materi Selanjutnya / Selesai.
- Alur kuis awal: skor per bab, status lemah/sedang/cukup, urutan jalur belajar, dan perbandingan skor awal dengan kuis ulang (`diagnostik.py`).
- Mesin game: biaya petunjuk, pemeriksaan jawaban di server, poin dan bonus kecepatan, nyawa, flag, rute halaman game (`game.py`, `app.py`).
- Mesin Human Firewall: level yang terbuka berurutan, kemampuan tokoh, nyawa dan perisai, timer dan bonus waktu yang dihitung di server, serangan bos yang datang lagi, progres (`firewall.py`). Balasan JSON untuk `fetch` (`_balas_fw` di `app.py`).
- Hak akses admin: login dengan hash password, kunci setelah 5 kali salah, keluar otomatis 30 menit, semua rute `/admin` dijaga `perlu_admin` (`admin.py`, `app.py`). Statistik dasbor (`statistik.py`).
- Rute versi aplikasi: `/manifest.webmanifest`, `/sw.js`, dan `/offline` (`app.py`).
- Pemeriksaan kuis satu per satu: `/kuis/cek` mengunci jawaban pertama di session, dan penilaian akhir memakai jawaban terkunci (`_form_terkunci` di `app.py`).
- Rute `/stand`: statistik hari ini dari log (termasuk bab yang paling sering lemah, `statistik.py`) dan 5 skor teratas kedua papan.
- Algoritma skor (`analisis.py`) dan penghubung API (`tools_api.py`).
- Pembatas pemakaian Tools (`pembatas.py`) supaya kuota key milik pengelola tidak habis.
- Menjalankan tes: `python3 backend/tes_backend.py`.

**Spesialis Linux**
- Izin file: `config/apikey.env` dan `config/admin.env` (600), `linux/logs/` (700 dan 600).
- Skrip: `setup.sh`, `atur-apikey.sh`, `atur-admin.sh` (password admin disimpan sebagai hash), `cek-integritas.sh`, `demo-linux.sh`, `analisis-stand.sh`.
- Mencatat hasil kuis awal, kuis ulang, penilaian, dan kedua game secara anonim di log, lalu menganalisisnya setelah stand: `bash linux/skrip/analisis-stand.sh` (grep, awk, sort, uniq). Bagian Human Firewall menghitung level lulus, bos yang dikalahkan, dan tokoh favorit.
- Papan skor game: dua file CSV berizin 600 (Detektif Website dan Human Firewall) dengan penguncian `flock` (`linux/papan_skor.py`), serta skrip lihat, cadang, dan reset (`bash linux/skrip/papan-skor.sh`, tambahkan `firewall` untuk papan Human Firewall).
- Arsip log dari dasbor admin: `linux/logs/arsip/` (700 dan 600), cadangan papan skor: `linux/data/cadangan/` (tar.gz + sha256).
- Menyiapkan demo Linux untuk presentasi: `bash linux/skrip/demo-linux.sh`.
