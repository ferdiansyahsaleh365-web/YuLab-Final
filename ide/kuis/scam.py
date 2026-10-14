# ide/kuis/scam.py
# Kuis bab "Cyber Scam Detective": 10 soal bernalar (kasus, urutan langkah, hitungan skor, eliminasi).
# benar = nomor jawaban yang tepat, dihitung dari 0.
KUIS = [{'tanya': "Kamu dapat DM: 'Selamat, kamu menang iPhone! Bayar ongkir Rp150.000 dulu.' Tindakan "
           'paling tepat?',
  'opsi': ['Bayar saja, ongkirnya murah',
           'Kirim foto KTP biar cepat diverifikasi',
           'Balas dan minta bukti',
           'Abaikan, cek lewat akun resmi penyelenggara, lalu laporkan'],
  'benar': 3,
  'jelas': 'Hadiah yang minta bayar di depan adalah red flag klasik. Cek hanya lewat akun resmi.'},
 {'tanya': 'Mana yang termasuk red flag lowongan kerja?',
  'opsi': ['Gaji sesuai standar',
           'Ada proses wawancara dan email perusahaan',
           'Diminta transfer biaya administrasi sebelum mulai kerja',
           'Deskripsi pekerjaan jelas'],
  'benar': 2,
  'jelas': 'Perusahaan asli tidak meminta pelamar membayar untuk bisa bekerja.'},
 {'tanya': 'Penjual di marketplace minta pindah ke WhatsApp dan bayar transfer langsung. Kenapa '
           'berisiko?',
  'opsi': ['Transfer itu lambat',
           'WhatsApp tidak aman',
           'Sebenarnya tidak berisiko',
           'Perlindungan pembeli dari platform tidak berlaku di luar aplikasi'],
  'benar': 3,
  'jelas': 'Di luar platform, tidak ada rekber atau bantuan sengketa kalau barang tidak datang.'},
 {'tanya': 'Pada penipuan bertahap, penjual sangat ramah dulu lalu meminta uang muka. Teknik '
           'psikologis yang dipakai adalah?',
  'opsi': ['Membangun kepercayaan sebelum meminta',
           'Memberi diskon resmi',
           'Menyebar antivirus',
           'Menguji kecepatan internet'],
  'benar': 0,
  'jelas': 'Kedekatan dibangun agar permintaan uang terasa wajar.'},
 {'tanya': 'Setelah terlanjur transfer ke rekening penipu, langkah paling awal yang tepat adalah?',
  'opsi': ['Menunggu beberapa hari',
           'Mengirim uang tambahan agar dikembalikan',
           'Menghapus semua chat',
           'Menghubungi bank untuk meminta pemblokiran dan menyimpan bukti'],
  'benar': 3,
  'jelas': 'Kecepatan menghubungi bank menentukan peluang dana ditahan. Bukti jangan dihapus.'},
 {'tanya': 'Bobot: minta transfer 30, link pendek 10, batas waktu 15, hadiah besar 20. Pesan A: '
           'minta transfer + batas waktu. Pesan B: link pendek + hadiah besar. Pesan mana yang '
           'skornya lebih tinggi?',
  'opsi': ['Tidak bisa dihitung', 'B dengan 30 poin', 'A dengan 45 poin', 'Sama besar'],
  'benar': 2,
  'jelas': 'A = 30 + 15 = 45, B = 10 + 20 = 30.'},
 {'tanya': "P: 'Transfer Rp50.000 untuk daftar, gaji Rp500 ribu per hari'. Q: 'Kelas Algoritma "
           "besok jam 8 di Lab 2'. R: 'Klaim hadiahmu sekarang, hangus 1 jam'. Mana yang TIDAK "
           'punya red flag?',
  'opsi': ['Q', 'P', 'P dan R', 'R'],
  'benar': 0,
  'jelas': 'Q tidak meminta uang, data, atau tekanan waktu.'},
 {'tanya': 'Aturan: jika ada permintaan bayar di depan DAN tekanan waktu, nilai TINGGI. Pesan: '
           "'Slot tinggal 2, bayar DP sekarang'. Kesimpulan logisnya?",
  'opsi': ['Tidak bisa disimpulkan',
           'SEDANG karena hanya satu tanda',
           'TINGGI',
           'RENDAH karena pesannya singkat'],
  'benar': 2,
  'jelas': 'Ada bayar di depan (DP) dan tekanan waktu (slot tinggal 2), jadi aturan terpenuhi.'},
 {'tanya': "Penjual berkata: 'Transfer dulu, kalau ragu cek testimoni di akunku.' Mengapa 'cek "
           "testimoni' tidak membuktikan keamanan?",
  'opsi': ['Testimoni melanggar hukum',
           'Testimoni hanya untuk barang mahal',
           'Testimoni selalu benar',
           'Testimoni mudah dipalsukan dan bukan verifikasi independen'],
  'benar': 3,
  'jelas': 'Bukti yang dikendalikan penjual sendiri tidak independen.'},
 {'tanya': 'Setelah salah transfer ke penipu, kamu menyiapkan langkah: (a) hubungi bank, (b) '
           'simpan bukti, (c) lapor ke platform, (d) hapus chat. Langkah mana yang sebaiknya '
           'dihindari?',
  'opsi': ['a', 'b', 'c', 'd'],
  'benar': 3,
  'jelas': 'Chat adalah bukti. Menghapusnya mempersulit pelacakan.'}]
