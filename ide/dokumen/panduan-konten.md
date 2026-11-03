# Panduan Menambah atau Mengubah Konten (Tim Pengembangan Ide)

YuLab tidak memakai kuis lagi (saran dosen). Pemahaman pengunjung dilatih lewat game simulasi:
**Detektif Website** dan **Human Firewall Challenge**. Materi tetap ada sebagai bacaan, dan tiap kasus game menautkan sub-bab yang membahasnya.

## Mengubah isi materi
Buka `ide/materi/<nama-bab>.py`. Tiap sub-bab punya: `judul`, `tingkat` (Dasar, Menengah, Pendalaman),
`isi` (daftar paragraf), `poin`, dan opsional `contoh`, `gambar`, `kapsyen`.

## Menambah bab baru
1. Buat `ide/materi/<id>.py` (berisi `MATERI = {...}`).
2. Tambahkan `<id>` ke daftar `ID_BAB` di `ide/__init__.py`.
3. Tautkan bab itu dari kasus game lewat kolom `materi` (lihat di bawah), supaya pemain diarahkan ke sana setelah menjawab.

## Menambah gambar pada sub-bab
Minta Tim Front End menambahkan diagram di `frontend/alat/buat_gambar.py`, lalu isi `gambar` dan `kapsyen` pada sub-bab.

## Menambah kasus game Detektif Website
Buka `ide/game/teka_teki.py`, salin satu kasus, lalu ubah isinya. Keterangan tiap kolom ada di bagian atas file itu.

**Alur satu kasus:** pesan tiruan → pemain memeriksa dan membuka tautannya → website tiruan → pemain menandai bukti,
boleh membuka petunjuk tersembunyi → keputusan aman, phishing, atau penipuan.

**Bagian dan bukti.** Hampir semua teks di pesan dan website adalah "bagian" yang bisa diperiksa dan ditandai.
- Bagian yang wajar cukup ditulis sebagai teks biasa: `"Gratis ongkir ke seluruh Indonesia"`.
- Bagian yang mencurigakan ditulis sebagai dict dengan `bukti` (alasannya, tampil setelah pemain menjawab):
  `{"teks": "Stok tinggal 3!", "bukti": "Stok 'tinggal 3' adalah tekanan supaya kamu buru-buru."}`
- `periksa` berisi info gratis yang di dunia nyata juga bisa dilihat tanpa alat khusus: alamat asli tautan
  (seperti saat kursor diarahkan ke link), alamat email asli di balik nama pengirim, pemilik sertifikat (ketuk gembok).
  Info yang butuh penyelidikan lebih (WHOIS, ulasan, sumber halaman) taruh di `petunjuk`.
- **Adil untuk pemain:** semua bagian yang memang mencurigakan wajib diberi `bukti`. Kalau lupa, pemain yang jeli
  menandainya malah kena potongan poin. Sebaliknya, sengaja taruh bagian yang tampak mencurigakan tapi wajar
  (misalnya batas sesi 15 menit di portal asli) supaya pemain tidak asal tandai.
- Kasus berjawaban `aman` tidak punya bukti sama sekali.

**Petunjuk tersembunyi (easter egg).** Tiap kasus punya 3 petunjuk `{nama, biaya, di, isi}`.
- `di` adalah id bagian tempat petunjuk disembunyikan: `pengirim`, `subjek`, `pesan-0`, `pesan-1`, `url`, `merek`,
  `lencana`, `judul`, `teks-0`, `teks-1`, `daftar-0`, `isian-0`, `tombol`, `kaki` (angka dimulai dari 0).
- Sebar petunjuk di bagian bukti DAN bagian wajar. Kalau semua petunjuk ada di bagian bukti, menemukan petunjuk
  sama saja dengan membocorkan jawaban.
- `biaya` antara 10 dan 40 poin.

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
- `materi` berisi pasangan (id bab, nomor sub-bab mulai dari 0) yang tampil sebagai "Pelajari lagi" setelah menjawab.

Jalankan `python3 backend/tes_backend.py` setelahnya. Tes memeriksa flag unik, format URL, tempat petunjuk yang
valid, petunjuk yang tidak semuanya di bagian bukti, akibat, dan nomor sub-bab yang valid.

## Mengubah game Human Firewall Challenge
Buka `ide/game/firewall.py`. Keterangan level, tokoh, dan tantangan ada di bagian atas file itu.
Minta izin anggota tim sebelum fotonya dipakai di level bos.
