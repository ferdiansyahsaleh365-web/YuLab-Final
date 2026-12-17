# Panduan Menambah atau Mengubah Konten (Tim Pengembangan Ide)

YuLab tidak memakai kuis lagi (saran dosen). Pemahaman pengunjung dilatih lewat game simulasi:
**Detektif Website**. Materi tetap ada sebagai bacaan (4 bab, 3 sub-bab per bab), dan tiap kasus game menautkan sub-bab atau panduan Tools yang membahasnya.

## Mengubah isi materi
Buka `ide/materi/<nama-bab>.py`. Tiap sub-bab punya: `judul`, `tingkat` (Dasar, Menengah, Pendalaman),
`isi` (daftar paragraf), `poin`, dan opsional `contoh`, `gambar`, `kapsyen`.

## Menambah bab baru
1. Buat `ide/materi/<id>.py` (berisi `MATERI = {...}`).
2. Tambahkan `<id>` ke daftar `ID_BAB` di `ide/__init__.py`.
3. Tautkan bab itu dari kasus game lewat kolom `materi` (lihat di bawah), supaya pemain diarahkan ke sana setelah menjawab.

## Mengubah panduan menu Tools
Buka `ide/panduan.py`. Ada 4 panduan: `alur` (halaman Tools), `vt`, `whois`, dan `pesan`. Angka batas penilaian di sana harus sama dengan kode di `backend/tools_api.py` dan `backend/analisis.py`.

## Menambah gambar pada sub-bab
Minta Tim Front End menambahkan diagram di `frontend/alat/buat_gambar.py`, lalu isi `gambar` dan `kapsyen` pada sub-bab.

## Menambah kasus game Detektif Website
Buka `ide/game/teka_teki.py`, salin satu kasus, lalu ubah isinya. Keterangan tiap kolom ada di bagian atas file itu.

**Alur satu kasus:** pesan tiruan → pemain memeriksa dan membuka tautannya → website tiruan (dan kalau ada, profil sosmed
tiruan) → pemain menandai bukti beserta alasannya, boleh memakai satu alat dari kotak alat tersembunyi → keputusan aman,
phishing, atau penipuan.

**Bagian dan bukti.** Hampir semua teks di pesan dan website adalah "bagian" yang bisa diperiksa dan ditandai.
- Bagian yang wajar cukup ditulis sebagai teks biasa: `"Gratis ongkir ke seluruh Indonesia"`.
- Bagian yang mencurigakan ditulis sebagai dict dengan `bukti` (penjelasan, tampil setelah pemain menjawab) dan `jenis`
  (alasan yang tepat):
  `{"teks": "Stok tinggal 3!", "bukti": "Stok 'tinggal 3' adalah tekanan supaya kamu buru-buru.", "jenis": "desak"}`
- Pilihan `jenis` ada di `JENIS_TANDA`: `desak` (kata-kata yang mendesak), `identitas` (identitas meragukan), `data` (minta
  data rahasia), `uang` (minta uang), `umpan` (terlalu bagus untuk jadi nyata), `jejak` (menutupi jejak). Kalau dua alasan
  sama-sama masuk akal, tulis keduanya: `"jenis": ["umpan", "desak"]`. Alasan yang tepat dapat poin penuh, alasan lain setengah.
- `periksa` berisi info gratis yang di dunia nyata juga bisa dilihat tanpa alat khusus: alamat asli tautan
  (seperti saat kursor diarahkan ke link), alamat email asli di balik nama pengirim, pemilik sertifikat (ketuk gembok).
  Info yang butuh penyelidikan lebih (WHOIS, ulasan, sumber halaman) taruh di `petunjuk`.
- **Adil untuk pemain:** semua bagian yang memang mencurigakan wajib diberi `bukti`. Kalau lupa, pemain yang jeli
  menandainya malah kena potongan poin. Sebaliknya, sengaja taruh bagian yang tampak mencurigakan tapi wajar
  (misalnya batas sesi 15 menit di portal asli) supaya pemain tidak asal tandai.
- Kasus berjawaban `aman` tidak punya bukti sama sekali.

**Kotak alat tersembunyi (easter egg).** Tiap kasus punya `alat_di` dan tepat 3 `alat` `{nama, isi}`.
- `alat_di` adalah id bagian tempat kotak alat disembunyikan: `pengirim`, `subjek`, `pesan-0`, `pesan-1`, `url`, `merek`,
  `lencana`, `judul`, `teks-0`, `teks-1`, `daftar-0`, `isian-0`, `tombol`, `kaki`, dan untuk profil `akun`, `angka`, `bio`,
  `tentang`, `post-0`, `komentar-0` (angka dimulai dari 0).
- Taruh kotak alat di bagian yang WAJAR, bukan bukti, supaya menemukannya tidak membocorkan jawaban.
- Pemain hanya boleh memakai SATU alat, gratis. Buat ketiga alat berbeda kegunaannya: misalnya satu hasilnya menyesatkan
  (pemindai bersih), satu lumayan, satu menentukan. Dengan begitu pemain belajar memilih alat yang tepat.

**Profil media sosial (opsional).** Tambahkan `tautan_profil` di pesan dan `profil` di kasus (lihat kasus `lowongan-kerja`):
`aplikasi` (nama aplikasi fiktif), `nama`, `inisial`, `akun`, `angka`, `bio`, `tentang`, dan `post` (gambar, warna kuning/hijau/biru,
teks, suka, komentar). `akun`, `angka`, `bio`, `tentang`, teks postingan, dan komentar adalah bagian yang bisa ditandai.
Tanda akun penipu yang bagus: baru bergabung, sering ganti nama, pengikut banyak tapi postingan sedikit, komentar dinonaktifkan,
dan komentar korban.

**Simulasi akibat.** `akibat` tampil kalau keputusan pemain keliru: `judul`, `notif` (3 sampai 4 notifikasi
berurutan, diawali jam atau keterangan waktu), dan opsional `saldo: [awal, akhir]` (angka rupiah tanpa titik).
Untuk kasus phishing/penipuan, ceritakan akibatnya kalau pemain percaya. Untuk kasus aman, ceritakan ruginya
kalau pemain terlalu curiga (misalnya batal mengurus nilai atau tidak memasang pembaruan keamanan).

**Aturan lain:**
- Pakai merek, nama orang, nomor, aplikasi, dan domain **fiktif**. Cek dulu di mesin pencari bahwa namanya tidak dipakai lembaga sungguhan.
- `pesan.aplikasi`: `email`, `chat`, `sms`, `dm`, `iklan`, atau `notif`. Boleh `None` kalau pemain membuka situsnya sendiri (misalnya dari bookmark).
- `tema` halaman menentukan warna website tiruan: `toko`, `operator`, `kampus`, `bank`, `karier`, atau `unduhan`.
- `isian` hanya label kotak tiruan, bukan input. Jangan menambahkan tautan atau HTML di teks.
- Sertakan kasus berjawaban `aman` supaya pemain tidak terbiasa mencurigai semua situs.
- `materi` berisi pasangan (id bab, nomor sub-bab mulai dari 0) yang tampil sebagai "Pelajari lagi" setelah menjawab. Untuk panduan menu Tools pakai `("tools", "alur")`, `("tools", "vt")`, `("tools", "whois")`, atau `("tools", "pesan")`.

Jalankan `python3 backend/tes_backend.py` setelahnya. Tes memeriksa flag unik, format URL, alasan bukti yang dikenal,
kotak alat berisi 3 alat di bagian yang wajar, akibat, dan nomor sub-bab yang valid.
