# YuLab Detektif CLI (produk Mini PBL): Kelompok 07

Melatih pengguna membedakan kasus aman, phishing, dan penipuan, lalu memberi skor, alasan, dan saran.

Masalah: banyak orang percaya pada pesan yang mendesak atau menggiurkan tanpa memeriksa pengirim dan alamatnya. Akibatnya akun bisa diambil alih atau uang hilang. Program ini melatih kebiasaan menyelidiki dulu sebelum memutuskan.

## Cara menjalankan versi CLI (Linux, tanpa pip)
```bash
python3 main.py
```
Data: `data/skenario.csv`. Hasil anonim: `log/hasil_uji.csv`. Desain: `docs/`.

Link di skenario tidak bisa diklik dengan sengaja. Ketik `b` untuk membukanya sebagai simulasi teks, dan `c` untuk melihat detail pengirim.

## Contoh sesi (potongan)
```
Kode pesertamu: P01

======================================================================
 SOAL 2 DARI 7: KLAIM KUOTA GRATIS
======================================================================

SITUASI
Pagi-pagi ada SMS masuk soal hadiah kuota.

PESAN MASUK
+62 812-0000-0000: SELAMAT! Nomor Anda terpilih mendapat kuota 100 GB
dari Promo Kuota Ceria. Klaim sebelum 10 menit atau hadiah hangus:

LINK : klaim-kuota-100gb.top/hadiah
Ketik b = buka link, c = cek detail

[LANGKAH 1] Tanda bahaya apa yang kamu lihat?
  1) Tawaran terlalu menggiurkan / harga jauh di bawah pasar
  2) Diminta transfer duluan atau membayar biaya awal
  3) Tautan, domain, atau aplikasi tidak resmi
  4) Mengaku pihak resmi atau kenalan, tidak bisa dibuktikan
  5) Diminta data pribadi atau didesak segera konfirmasi
Tandai (mis. 1,3 / Enter=tidak ada / b / c): b

  +-- BROWSER SIMULASI
  | klaim-kuota-100gb.top/hadiah
  | HTTPS (ada gembok)
  | SELAMAT! Kuota 100 GB menunggumu
  | Isi nomor HP: [__________]
  | Masukkan kode OTP dari SMS: [______]
  | Tombol: [ KLAIM SEKARANG ] sisa waktu 09:59
  +--
Tandai (mis. 1,3 / Enter=tidak ada / b / c): 1,3,5

[LANGKAH 2] Keputusanmu?
  1 = aman    2 = phishing    3 = penipuan    (b / c)
Pilih: 2

======================================================================
 K2 KLAIM KUOTA GRATIS: BENAR
======================================================================
Jawabanmu: phishing   Seharusnya: phishing
Tingkat risiko kasus: TINGGI

Kenapa: Ini phishing: yang diincar kode OTP-mu supaya pelaku bisa
masuk ke akunmu. Operator asli tidak pernah meminta OTP lewat halaman
web, dan hadiah dari undian yang tidak kamu ikuti hampir pasti umpan.

Ingat: Jangan isi password/OTP dari tautan. Buka situs resmi sendiri.
```
Setiap kasus: tandai tanda bahaya 1-5 dulu, lalu putuskan aman, phishing, atau penipuan. Pembahasan muncul setelah tiap soal, ringkasan di akhir.

## Integrasi Linux
```bash
ls -l log/hasil_uji.csv      # -rw-r----- setelah satu sesi (chmod 640)
sha256sum log/hasil_uji.csv  # sidik jari untuk cek perubahan
```
## Menu CLI
- `1) Mulai`: menjalankan sesi kuis/simulasi kasus `K1`–`K7` dengan kode anonim `P01`–`P99`, memberi umpan balik, lalu menulis hasil ke `log/hasil_uji.csv` (`chmod 640`).
- `2) Lihat log`: menampilkan isi `log/hasil_uji.csv` dalam bentuk tabel rapi tanpa mengubah berkas.
- `3) Cek log`: memeriksa izin berkas (`stat.filemode`) dan *hash* SHA-256 `log/hasil_uji.csv` (setara `ls -l` dan `sha256sum`).
- `0) Keluar`: keluar dari program CLI.

## Anggota dan peran
| Nama | NIM | Peran |
|---|---|---|
| Yusuf Syahputra Siregar | 4332601002 | Ketua, Pengembangan Ide, Linux |
| Ferdiansyah Saleh | 4332601008 | Back End, Linux |
| Muhammad Rama Fadillah | 4332601018 | Front End |
| Jost Arsen Halawa | 4332601003 | Front End |

---

Di bawah ini versi website (pengembangan tambahan).

# YuLab: Cybersecurity for Humans

Website belajar keamanan siber (Flask). Pengunjung belajar lewat **game simulasi** (saran dosen: tanpa kuis): **Detektif Website** (pesan, website, dan profil sosmed tiruan, tandai bukti beserta alasannya, kotak alat tersembunyi, simulasi akibat). Ada juga 4 bab materi singkat (3 sub-bab per bab) dengan gambar diagram yang ditautkan dari tiap kasus, serta Tools (VirusTotal, WHOIS, Analisis Pesan Scam, lengkap dengan panduan membaca hasilnya) dan menu **Masukan** (rating bintang dan saran).
Pembagian folder dan tugas anggota: lihat `PEMBAGIAN_TUGAS.md`.

## Struktur
```
yulab-pbl/
├── run.py                    titik masuk: python3 run.py
├── PEMBAGIAN_TUGAS.md        siapa mengerjakan folder mana
├── ide/                      PENGEMBANGAN IDE
│   ├── materi/               satu file per bab (4 bab: scam, qr, imp, firewall; sub-bab, poin, gambar)
│   ├── panduan.py            panduan membaca hasil menu Tools (alur, VirusTotal, WHOIS, Analisis Pesan)
│   ├── game/teka_teki.py     7 kasus Detektif Website: pesan, website, profil sosmed, bukti dan alasannya, kotak alat, akibat
│   ├── karakter.py
│   └── dokumen/              analisis keamanan, panduan konten
├── frontend/                 FRONT END
│   ├── templates/            halaman HTML
│   ├── static/css/           style.css (warna, tata letak, tema gelap dan terang)
│   ├── static/js/yulab.js    interaksi: tema, menu, latihan baca alamat, daftar isi materi, aplikasi
│   ├── static/js/efek.js     efek game: suara (Web Audio), tombol suara, confetti, skor menghitung naik
│   ├── static/js/detektif.js Detektif Website: tab pesan/browser/profil, kotak periksa, tanda beralasan, kotak alat, akibat
│   ├── static/js/kartu.js    kartu story IG/WA di akhir game (digambar di canvas)
│   ├── static/js/stand.js    memutar slide di mode layar stand
│   ├── static/js/sw.js       service worker versi aplikasi (PWA): halaman offline kalau internet putus
│   ├── templates/_logo.html  logo YuLab "Jalur YL" untuk menu, footer, dan Tim (warnanya ikut tema)
│   ├── static/img/logo/      file logo untuk podcast, laporan, poster (SVG, PNG), favicon, dan ikon aplikasi (ikon-192/512, ikon-maskable-512)
│   ├── static/img/           logo Polibatam dan foto tim (QR dibuat otomatis di /qr.png)
│   ├── static/gambar/        9 gambar diagram materi dan panduan Tools (SVG)
│   ├── static/uploads/       foto karakter pengguna
│   ├── alat/buat_gambar.py   pembuat gambar diagram
│   └── alat/buat_logo.py     pembuat file SVG logo YuLab
├── backend/                  BACK END
│   ├── app.py                server dan rute
│   ├── analisis.py           algoritma skor URL dan Analisis Pesan Scam (aturan berbobot, pola gabungan)
│   ├── korpus_pesan.py       contoh pesan penipuan dan pesan wajar untuk menguji Analisis Pesan Scam
│   ├── game.py               mesin Detektif Website: bagian, bukti dan alasannya, kotak alat, poin, nyawa, pangkat, flag
│   ├── admin.py              login admin (hash password, kunci setelah 5 kali salah, keluar otomatis)
│   ├── statistik.py          angka stand untuk dasbor admin (dari log aktivitas)
│   ├── tools_api.py          VirusTotal dan WHOIS
│   ├── konfigurasi.py        membaca API key dari file
│   └── tes_backend.py        tes otomatis
├── linux/                    SPESIALIS LINUX
│   ├── logger.py             log aktivitas (izin 600), hash, cek izin
│   ├── terminal.py           terminal mini (pengunjung hanya melihat log miliknya, admin melihat semua)
│   ├── masukan.py            masukan pengunjung: bintang, bagian, saran (CSV berizin 600, dikunci dengan flock)
│   ├── papan_skor.py         papan skor game (CSV berizin 600, dikunci dengan flock)
│   ├── skrip/                setup.sh, atur-apikey.sh, atur-admin.sh, cek-integritas.sh, demo-linux.sh, analisis-stand.sh, papan-skor.sh
│   ├── logs/                 aktivitas.log (dibuat otomatis)
│   └── data/                 papan-skor.csv, masukan.csv, dan cadangannya (dibuat otomatis, tidak ikut Git)
└── config/
    ├── apikey.contoh.env     contoh (aman dibagikan)
    ├── apikey.env            file key asli (dibuat sendiri, jangan dibagikan)
    └── admin.env             hash password admin (dibuat atur-admin.sh, jangan dibagikan)
```

## Alur belajar (saran dosen: paham lewat game simulasi)
Fitur kuis (kuis awal, kuis bab, halaman hasil, jalur belajar) sudah **dihapus permanen**. Alamat lamanya (`/kuis-awal`, `/kuis/...`, `/hasil`) diarahkan ke `/game`, dan data kuis lama di session pengunjung dibuang otomatis.
1. Pengunjung langsung main **Detektif Website** (tombol utama di beranda).
2. Tiap kasus selesai dengan penjelasan dan tautan ke sub-bab materi atau panduan Tools yang membahasnya, jadi materi dibaca saat memang dibutuhkan.
3. Di akhir game: pangkat, **kartu story** untuk IG/WA, papan skor, dan **penilaian kejelasan 1 sampai 5** (untuk user testing, hanya angkanya yang dicatat), plus tautan ke menu Masukan.
5. Selama bermain, **bilah status menempel** di bawah menu saat halaman digulir, jadi timer, skor, dan nyawa selalu terlihat. Detektif Website punya **timer naik** yang menunjukkan sisa waktu bonus cepat (+20% sampai 90 detik, +10% sampai 150 detik). Bonus tetap dihitung di server.
4. Untuk stand: tombol **Mulai ulang dari awal** di halaman skor akhir Detektif menghapus data sesi pengunjung (papan skor tetap).

## Materi (`/materi/<bab>`) dan panduan Tools
Materi dirapikan jadi **4 bab, masing-masing 3 sub-bab**, semuanya seputar mengenali dan menghindari penipuan online:
1. `scam`: Kenali Pola Penipuan
2. `qr`: Waspada Link, QR & File Palsu
3. `imp`: Akun Palsu & Bujukan Chat
4. `firewall`: Amankan Akun & Cara Lapor

Id bab dipertahankan dari versi 7 bab supaya alamat dan rujukan game tidak berubah. Bab lama yang sudah digabung atau dipindah (`dasar`, `perangkat`, `investigasi`) tidak dihapus dari alamatnya: `BAB_LAMA` di `backend/app.py` mengalihkannya ke bab baru atau ke panduan Tools. Isi bab "Investigasi Sederhana" pindah ke `ide/panduan.py` dan tampil di bagian **Panduan** pada halaman Tools dan tiap alat. Kasus game menautkan panduan itu dengan `("tools", "<kunci>")` di kolom `materi`. Jalur lapor di sub-bab 4.3 (CekRekening.id, AduanNomor.id, iasc.ojk.go.id, OJK 157, patrolisiber.id) bisa berubah, cek ulang sebelum stand dibuka.

## Game Detektif Website (`/game`)
Terinspirasi CTF (event bergaya Vinco dan TryHackMe), tetapi dari sisi bertahan: pemain tidak menyerang apa pun, melainkan menyelidiki pesan dan **website tiruan** lalu memutuskan apakah itu **Aman**, **Phishing**, atau **Penipuan**.
1. **Mulai Permainan** (dua langkah, tanpa JavaScript pun jalan). Halaman depan `/game` hanya berisi pembuka dan tombol **Mulai Permainan**. Langkah 1 (`/game/level`): pilih level (Mudah 2 kasus, Menengah 2, Sulit 3). Tiap level hanya berisi kasusnya sendiri; setelah lulus, halaman akhir menawarkan tombol **Lanjut ke level berikutnya** (kalau nyawa habis: **Ulangi level**). Langkah 2 (`/game/panduan?level=...`): **cara bermain** dan **aturan poin** (poin, bonus, 3 nyawa, pangkat), lalu tombol **Mulai main** mengirim `POST /game/mulai`. Pilihan level hanya dibawa lewat alamat, jadi tidak ada yang tersimpan di session sebelum tombol Mulai main ditekan, dan level yang tidak dikenal dikembalikan ke langkah 1. Teks cara bermain ada di `frontend/templates/game_panduan.html`; angka poin, nyawa, dan pangkat dibaca dari `backend/game.py` dan `ide/game/teka_teki.py`, jadi tidak perlu diubah di HTML.
2. **Kotak masuk tiruan**: tiap kasus dimulai dari pesan (email, chat, SMS, DM, iklan pencarian, atau notifikasi aplikasi). Situsnya baru tampil di tab Browser setelah tautan di pesan dibuka, seperti kejadian sungguhan.
3. **Periksa**: semua bagian pesan dan situs bisa diketuk. Kotak periksa menunjukkan info yang di browser asli juga bisa dilihat, misalnya alamat asli tautan, alamat email asli pengirim, atau pemilik sertifikat. Tautan dan tombol yang disorot kursor tampil di bilah status.
4. **Tandai bukti beserta alasannya** 🚩: ⏰ Kata-kata yang mendesak, 🎭 Identitas meragukan, 🔑 Minta data rahasia, 💸 Minta uang, 🎁 Terlalu bagus untuk jadi nyata, atau 🙈 Menutupi jejak (daftarnya `JENIS_TANDA` di `ide/game/teka_teki.py`). Bagian dan alasan tepat: poin penuh (Mudah 20, Menengah 30, Sulit 40). Bagian benar tapi alasan lain: setengah. Tanda di bagian yang wajar mengurangi poin penuh. Semua bukti ketemu dengan alasan tepat tanpa salah tandai: bonus teliti 2× nilai bukti. Jadi tidak bisa asal tebak.
5. **Tanda wajar** ✅: bagian yang dianggap aman boleh ditandai "Kelihatan wajar". Hanya catatan pemain, tanpa poin; setelah menjawab ditampilkan apakah tebakannya benar.
6. **Kotak alat tersembunyi** 🥚 (easter egg): di satu bagian tiap kasus tersembunyi kotak berisi 3 alat penyelidikan (WHOIS, cek reputasi, cari gambar serupa, dan lain-lain). Kotaknya baru muncul saat bagian tempatnya diperiksa. Memakai alat **gratis**, tetapi hanya **satu** alat per kasus, jadi pemain harus memilih yang paling berguna. Hasilnya diambil dari server (`/game/alat`), tidak ada di halaman sebelum dipakai, dan server menolak alat kedua.
7. **Profil media sosial tiruan**: di kasus tersulit (Lowongan kerja admin gudang) pesan berisi tautan ke akun penipu di aplikasi fiktif "Lensaku". Pemain memeriksa "Tentang akun ini" (baru bergabung, berganti nama), angka pengikut yang janggal, bio, postingan dengan komentar dinonaktifkan, dan komentar korban.
8. **Putuskan**. Tepat: flag `YULAB{...}`, poin, dan bonus cepat (+20% dalam 90 detik, +10% dalam 150 detik). Salah jenis (phishing tertukar penipuan): setengah poin keputusan, nyawa aman. Keliru: **simulasi akibat** (saldo terkuras, akun diambil alih, atau rugi karena terlalu curiga di kasus yang aman) dan satu dari tiga nyawa hilang.
9. Setelah menjawab, pesan, website, dan profil tiruan diberi warna: bukti yang ditemukan, alasan yang kurang tepat, bukti yang terlewat, tanda yang salah, dan tanda wajar yang benar, lengkap dengan alasannya. Ketiga alat juga ditampilkan hasilnya beserta tempat kotak alatnya.
10. Skor akhir: **pangkat** (Magang, Junior, Senior, Legenda dari persentase skor maksimal), kartu story, dan papan skor (`/game/papan-skor`, tambahkan `?layar=1` untuk layar stand yang muat ulang otomatis).

Jawaban dan bukti diperiksa di server (`backend/game.py`). Session hanya menyimpan id kasus, nomor alat yang dipakai, skor, nyawa, dan riwayat angka; kunci jawaban, daftar bukti dan alasannya, hasil alat, dan flag tidak pernah dikirim ke browser sebelum pemain menjawab. Tanpa JavaScript game tetap bisa dimainkan: tiap bagian punya pilihan "Tandai" (alasan atau kelihatan wajar), info periksa tampil sebagai teks kecil, dan kotak alat tampil sebagai tiga tombol.

Semua merek, nama, nomor, aplikasi, dan domain di game ini fiktif, URL hanya tampil sebagai teks (bukan tautan), dan isian form di website tiruan hanya gambar, jadi pemain tidak bisa mengetik data apa pun. Menambah kasus: lihat `ide/dokumen/panduan-konten.md`.

## Mode layar stand (`/stand`)
Buka `/stand` di TV atau laptop yang menghadap pengunjung, lalu tekan **Layar penuh**. Tiga slide bergantian setiap 10 detik:
1. QR code besar dan ajakan "Kenali penipuan online dalam 5 menit".
2. Statistik **hari ini**: pengunjung, Detektif Website selesai, rata-rata skornya, persentase bukti penipuan yang ditemukan, dan kasus yang paling sering bikin tertipu.
3. Papan skor Detektif Website (5 teratas).

Halaman dimuat ulang otomatis tiap 2 menit supaya angkanya selalu baru. Panah kiri/kanan atau klik layar untuk pindah slide. Isinya hanya angka gabungan dan nama tampilan papan skor, jadi tidak perlu login. Tautannya juga ada di dasbor admin.

**QR code** dibuat otomatis oleh server di `/qr.png` dari alamat yang dipakai membuka halaman, jadi tidak perlu diganti manual kalau alamat berubah. Kalau layar stand dibuka lewat `localhost` di laptop server, isi environment variable `PUBLIC_URL` (mis. `https://yulab.contoh.ts.net`) supaya QR tidak mengarah ke localhost.

## Versi aplikasi Android (PWA)
Website ini bisa dipasang di HP Android seperti aplikasi, tanpa Play Store dan tanpa file APK.
1. Buka website di **Chrome Android**.
2. Ketuk tombol **Instal aplikasi** (di bagian bawah beranda dan di footer), atau menu **⋮ → Instal aplikasi**.
3. Ikon YuLab muncul di layar utama. Aplikasi terbuka penuh layar tanpa kolom alamat. Tekan lama ikonnya untuk pintasan ke Detektif Website.

Cara kerjanya:
- `/manifest.webmanifest` (rute `manifest` di `backend/app.py`): nama, ikon, warna, dan pintasan aplikasi.
- `/sw.js` (file `frontend/static/js/sw.js`): service worker. Halaman selalu diambil dari server; kalau internet putus atau server mati, yang tampil halaman `/offline`. File tampilan disimpan salinannya hanya untuk saat offline. Hasil game, skor, halaman admin, dan foto upload tidak disimpan di HP.
- Syaratnya website dibuka lewat **HTTPS** (atau `localhost` saat mencoba di laptop).

Isi aplikasi tetap website ini, jadi setiap `update-yulab`, aplikasi di HP pengunjung ikut berubah tanpa perlu dipasang ulang. Kalau daftar file di `SIAPKAN` pada `sw.js` diubah, naikkan juga `VERSI` di file itu.

## Analisis Pesan Scam (`/tools/analisis-pesan`)
Berbasis aturan (bukan AI, gratis, tanpa API key). Langkahnya:
1. **Rapikan teks**: huruf kecil, angka penyamar huruf dikembalikan (`h4d14h` jadi `hadiah`, `0TP` jadi `otp`), huruf berspasi digabung (`O T P`).
2. **Cocokkan aturan** per kelompok tanda, sama dengan alasan di game Detektif Website (kata-kata mendesak, identitas meragukan, minta data rahasia, minta uang, terlalu bagus, menutupi jejak) ditambah tautan atau berkas berbahaya (.apk, link pendek). Permintaan OTP/PIN/password diberi bobot paling besar, kecuali didahului "jangan" (misalnya SMS OTP asli).
3. **Pola gabungan** khas penipuan menambah skor, misalnya hadiah tapi harus bayar dulu, atau mengaku keluarga lalu minta uang. Tautan di pesan ikut diperiksa dengan aturan URL.
4. **Skor 0 sampai 100**: 70 ke atas TINGGI, 40 ke atas SEDANG.

Hasilnya menyorot kata yang mencurigakan (arahkan kursor untuk alasannya), mengelompokkan tanda bahaya, dan memberi langkah aman. Akurasinya diuji dengan `backend/korpus_pesan.py` (35 pesan penipuan harus TINGGI, 25 pesan wajar harus RENDAH). Kalau menemukan pesan penipuan yang lolos, tambahkan ke korpus, perbaiki aturannya di `backend/analisis.py`, lalu jalankan tes.

## Masukan pengunjung (`/masukan`)
Pengunjung memberi **1 sampai 5 bintang**, memilih bagian yang dinilai (Detektif Website, Materi, Tools, Tampilan, Lainnya), dan boleh menulis saran (maksimal 500 karakter). Tanpa nama dan tanpa login.
- Publik hanya melihat **rata-rata**, sebaran bintang, dan rata-rata per bagian. **Isi saran hanya bisa dibaca admin.**
- Sekali per kunjungan dan dibatasi 10 masukan per 10 menit dari satu jaringan. Ada kolom jebakan untuk bot.
- Email, nomor telepon, dan tautan di saran otomatis disamarkan sebelum disimpan. Saran yang diawali `=`, `+`, `-`, `@` diberi tanda kutip supaya tidak dianggap rumus saat CSV dibuka di spreadsheet.
- Disimpan di `linux/data/masukan.csv` (izin 600). Log hanya mencatat `bintang=n bagian=x`, bukan isi saran.
- Penilaian kejelasan di akhir game tetap ada (untuk user testing), terpisah dari menu ini.

## Terminal mini (`/cli`)
Perintah `log` dan `cari` untuk pengunjung hanya menampilkan baris log dengan ID samaran miliknya sendiri, dan tidak pernah baris aksi admin (misalnya `admin-gagal`). Admin yang sedang login melihat semua baris. Di server, `python3 -m linux.terminal` dijalankan pengelola dan melihat semua log.

## Admin (`/admin`): hak akses berbeda dengan pengunjung
Pengunjung tidak punya akun dan tetap anonim. Hanya pengelola stand yang bisa masuk sebagai admin. Panel admin punya **tata letak sendiri** (`base_admin.html`): tanpa menu game, karakter, suara, dan animasi pembuka, hanya menu khusus admin: **Statistik** (`/admin`), **Papan skor** (`/admin/papan`), **Log aktivitas** (`/admin/log`), **Masukan** (`/admin/masukan`), Layar stand, dan Lihat website. Yang bisa dilakukan admin:
- melihat **statistik stand** (pengunjung, penilaian, Detektif Website termasuk persentase bukti dan kasus yang paling sering bikin tertipu, Tools), dihitung dari log yang sama dengan `analisis-stand.sh`;
- **menghapus satu skor** atau **mengosongkan papan skor** Detektif Website (isi lama selalu dicadangkan dulu ke `linux/data/cadangan/` sebagai tar.gz + sha256, izin 600);
- melihat **200 baris log terbaru** (yang paling baru di atas, bisa disaring), **mengunduh log** aktivitas, dan **mengosongkan log** (isi lama dipindahkan ke `linux/logs/arsip/`, izin 600);
- membaca, menyaring, **menghapus** (misalnya spam), dan **mengunduh CSV** masukan pengunjung.

Mengatur password admin (sekali, di server):
```bash
bash linux/skrip/atur-admin.sh                                   # di laptop
sudo -u yulab bash /opt/yulab/app/linux/skrip/atur-admin.sh       # di server (user aplikasi)
```
Password diketik tersembunyi (minimal 10 karakter). Yang disimpan hanya **hash PBKDF2** di `config/admin.env` (izin 600, tidak ikut Git), bukan passwordnya. Setelah itu buka `/admin` dan masuk.

Pengamanan: semua halaman dan tombol admin diperiksa di server (bukan cuma disembunyikan), aksi admin tanpa login ditolak (403), salah password 5 kali dalam 15 menit membuat login dikunci sementara, admin keluar otomatis setelah 30 menit tidak aktif, token CSRF diganti setelah login, halaman admin tidak disimpan di cache browser, dan password tidak pernah ditulis ke log. Mengosongkan papan skor dan log harus dicentang dulu konfirmasinya.

## Logo YuLab "Jalur YL"
Huruf Y dan L dibentuk dari satu garis sirkuit. Tiga titiknya adalah tiga langkah detektif YuLab: periksa, tandai, putuskan.
- Warna: teal `#2dd4bf` di latar gelap, teal tua `#0d8075` di latar terang, hitam kehijauan `#081416`, putih `#f2f7f6`.
- Di website: `frontend/templates/_logo.html`, warnanya diatur `.logo-yulab` di `style.css`. Favicon di `static/img/logo/` dan `/favicon.ico`.
- Animasi pembuka (`frontend/templates/_pembuka.html`, bagian 12 di `style.css`): garis logo menyala, tiga simpul muncul, tulisan YuLab tergambar, lalu memudar dalam kurang dari 2 detik. Hanya sekali per sesi browser, bisa dilewati dengan klik atau tombol apa saja, dan tidak tampil kalau JavaScript mati atau pengguna memilih kurangi gerak. Tombol **Mulai ulang** di halaman hasil memutarnya lagi untuk pengunjung stand berikutnya.
- File untuk keperluan lain ada di `frontend/static/img/logo/`:

| File | Dipakai untuk |
|---|---|
| `yulab-latar-gelap.svg/.png` | logo di latar gelap (slide gelap, video, podcast) |
| `yulab-latar-terang.svg/.png` | logo di latar terang (laporan, poster) |
| `yulab-hitam` / `yulab-putih` | satu warna: stiker, kaos, cap, cetak hitam putih |
| `yulab-simbol.svg`, `yulab-simbol-512.png` | simbol saja, untuk ruang sempit |
| `yulab-ikon.svg`, `yulab-ikon-1024.png` | ikon aplikasi, foto profil media sosial, dasar sampul podcast |
| `favicon-32.png`, `favicon.ico`, `apple-touch-icon.png` | ikon tab browser dan layar utama HP |

Mengubah logo: edit `frontend/alat/buat_logo.py`, jalankan `python3 frontend/alat/buat_logo.py`, lalu ekspor ulang PNG dari SVG-nya. Kalau bentuknya berubah, samakan juga `_logo.html`.

## Menjalankan (Linux)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
bash linux/skrip/setup.sh        # siapkan izin file dan config/apikey.env
python3 run.py
```
Buka http://127.0.0.1:5000

## API key Tools (milik pengelola, pengguna tidak perlu mengisi apa pun)
Menu Tools memakai API key milik tim (pengelola situs). Pengunjung **hanya menempelkan link** yang mau diperiksa: tidak ada kolom API key di website, dan key tidak pernah dikirim ke browser.

Pengelola mengisi key sekali di server, lewat file:
1. `bash linux/skrip/atur-apikey.sh` (key diketik tersembunyi dan tersimpan di `config/apikey.env`), atau
2. Salin `config/apikey.contoh.env` menjadi `config/apikey.env`, isi `VT_API_KEY=` dan `WHOIS_API_KEY=`, lalu `chmod 600 config/apikey.env`.

File dibaca ulang setiap tool dipakai, jadi server tidak perlu di-restart. Status key hanya tampil di terminal pengelola saat server mulai (`python3 run.py` atau log gunicorn). Kalau key belum diisi, pengunjung melihat pesan netral "Tool ini belum diaktifkan oleh pengelola situs" dan tombolnya nonaktif.

| Tool | Layanan | Daftar gratis |
|---|---|---|
| VirusTotal | VirusTotal API v3 | virustotal.com (menu API key) |
| WHOIS | WhoisXML API | whoisxmlapi.com |

**Pembatas pemakaian** (`backend/pembatas.py`): karena key dipakai bersama, tiap pengunjung diberi jeda 5 detik antar pemeriksaan dan maksimal 20 per jam, dan seluruh situs dibatasi 4 permintaan VirusTotal per menit (sesuai akun gratis) dan 10 WHOIS per menit. Ubah angkanya di bagian atas file itu sesuai paket API-mu.
- Pengunjung dikenali dari alamat IP. Di balik nginx atau proxy lain, pastikan proxy mengirim header `X-Forwarded-For`. Kalau server dibuka langsung tanpa proxy, header itu bisa dipalsukan, tetapi batas per menit untuk seluruh situs tetap melindungi kuota.
- Hitungan disimpan di memori. Dengan beberapa worker gunicorn, batas per menit berlaku per worker.
- Link yang diperiksa dikirim ke VirusTotal dan WhoisXML memakai akun pengelola. Kalau key bocor, buat ulang di akun layanannya dan perbarui `config/apikey.env`.

## Tes dan demo
```bash
python3 backend/tes_backend.py       # tes otomatis (layanan luar dipalsukan)
bash linux/skrip/demo-linux.sh       # demo Linux untuk presentasi
python3 -m linux.terminal            # terminal mini di terminal
python3 frontend/alat/buat_gambar.py # buat ulang gambar diagram
python3 frontend/alat/buat_kursor.py # buat ulang gambar kursor YuLab
```

## Yang perlu diganti
- Nama anggota di `TIM` pada `backend/app.py` (4 orang).
- Untuk dipakai di luar laptop sendiri: set `SECRET_KEY` dan jalankan lewat gunicorn, jangan `debug=True`.

## Menjalankan di server

Layanan systemd menggunakan titik masuk `wsgi:app`, misalnya:

```bash
gunicorn --workers 2 --bind 127.0.0.1:8000 wsgi:app
```

Hitungan salah password admin disimpan di `linux/data/admin-gagal.json` (dikunci flock), jadi batas 5 kali berlaku sama berapa pun jumlah worker.

Untuk situs HTTPS, set environment variable `SECRET_KEY` yang panjang dan `SESSION_COOKIE_SECURE=true`.

## Akun pemain (opsional)
Pemain tetap bisa main tanpa akun. Akun (menu avatar, kanan atas) membuat nama di papan skor tetap sama dari perangkat mana pun. Data di `linux/data/akun.db` (SQLite, izin 600, tidak ikut Git); password disimpan sebagai hash.

Login Google aktif otomatis kalau dua environment variable ini diisi (tanpa itu tombolnya tidak muncul):
```bash
GOOGLE_CLIENT_ID=...apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=...
SECRET_KEY=...panjang dan TETAP (wajib kalau worker lebih dari satu)
```
Cara mendapatkannya: Google Cloud Console, buat project, APIs & Services, OAuth consent screen, lalu Credentials, Create OAuth client ID, tipe Web application. Isi **Authorized redirect URI** persis: `https://ALAMAT-SITUSMU/akun/google/balik` (harus HTTPS, kecuali `localhost` untuk uji coba). Yang diminta dari Google hanya scope `openid`, jadi email dan nama asli tidak diterima atau disimpan; nama di papan skor dibuat acak `Pemain-xxxx` dan bisa diganti pemain.

## Analisis hasil stand (Spesialis Linux)
Log aktivitas anonim (`linux/logs/aktivitas.log`) hanya berisi ID acak, aksi, dan angka hasil. Setelah stand, jalankan:
```bash
bash linux/skrip/analisis-stand.sh
```
Skrip memakai `grep`, `awk`, `sort`, dan `uniq` untuk menghitung jumlah pengunjung, rata-rata penilaian kejelasan, jumlah dan rata-rata bintang menu Masukan, hasil Detektif Website (keputusan tepat, salah jenis, persentase bukti yang ditemukan dan alasannya yang tepat, pemakaian kotak alat, kasus yang paling sering bikin tertipu), dan jumlah permintaan yang ditahan pembatas.

## Papan skor game (Spesialis Linux)
Papan skor Detektif Website disimpan di `linux/data/papan-skor.csv`. Folder 700, file 600). Yang disimpan hanya tanggal, nama tampilan pilihan pemain (atau `Anonim-xxxx`), skor, jumlah tepat, jumlah kasus, level, dan total waktu pengerjaan (detik). Urutan: skor tertinggi dulu, kalau sama yang tercepat di atas. File lama tanpa kolom `detik` otomatis ditambah kolomnya saat ada skor baru.
```bash
bash linux/skrip/papan-skor.sh            # 10 skor tertinggi (tail, sort, awk)
bash linux/skrip/papan-skor.sh top 20
bash linux/skrip/papan-skor.sh cadang     # cadangan tar.gz bertanggal + file sha256
bash linux/skrip/papan-skor.sh reset      # cadangkan lalu kosongkan, misalnya sebelum stand dimulai
```
Papan skor juga bisa dikosongkan dari dasbor admin (lihat bagian Admin).
Di server, jalankan sebagai user aplikasi supaya pemilik file tetap benar, contoh `sudo -u yulab bash /opt/yulab/app/linux/skrip/papan-skor.sh reset`. Skrip memakai `flock` pada file kunci yang sama dengan aplikasi, jadi aman dijalankan saat server hidup.
