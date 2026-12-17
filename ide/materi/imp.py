# ide/materi/imp.py
# Materi bab 3 "Akun Palsu & Bujukan Chat".
# (id bab tetap "imp" supaya alamat /materi/imp dan rujukan di game tidak berubah.)
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {
    'id': 'imp',
    'judul': 'Akun Palsu & Bujukan Chat',
    'ringkas': 'Kenali akun yang menyamar, tekanan di chat, serta permintaan OTP dan data pribadi.',
    'sub': [
        {'judul': '3.1 Akun palsu dan penyamaran',
         'tingkat': 'Dasar',
         'isi': ['Impersonation artinya pura-pura jadi orang lain, misalnya dosen, bank, atau temanmu. '
                 'Akun palsu dibuat supaya kamu percaya, lalu dibujuk memberi uang atau data.',
                 'Pesan dari akun temanmu juga belum tentu dari dia: akunnya bisa saja sudah dibobol, atau '
                 'dia cuma meneruskan pesan tanpa memeriksanya.'],
         'poin': ['Menyamar jadi pihak tepercaya: dosen, bank, atau teman',
                  'Akun baru, sering ganti nama, atau jumlah pengikut yang janggal',
                  'Komentar dimatikan dan tidak ada interaksi yang wajar',
                  'Akun teman yang dibobol bisa dipakai untuk menipu']},
        {'judul': '3.2 Ciri pesan penyamar dan bujukan di chat',
         'tingkat': 'Menengah',
         'isi': ['Cirinya: akun pribadi mengaku resmi, mengancam, mendesak, minta OTP atau password, atau '
                 'minta dirahasiakan.',
                 'Penyamar juga sering meminta data pribadi, misalnya foto KTP, NIK, atau selfie. Pihak '
                 'resmi tidak pernah meminta kode rahasia lewat chat.'],
         'poin': ['Nomor pribadi yang mengaku pihak resmi',
                  'Ancaman diblokir, denda, atau sanksi',
                  'Perintah segera dan batas waktu',
                  'Meminta OTP, password, foto KTP, atau selfie'],
         'contoh': "'Saya Pak Dosen Pembimbing. Kirim kode OTP sekarang untuk update nilai. Jangan bilang "
                   "siapa-siapa.' Ada nomor tak dikenal, permintaan OTP, perintah segera, dan perintah "
                   'merahasiakan.',
         'gambar': 'imp-penyamar.svg'},
        {'judul': '3.3 Verifikasi lewat jalur lain, termasuk suara dan video palsu',
         'tingkat': 'Pendalaman',
         'isi': ['Jangan tanya ke pengirimnya. Cek lewat jalur lain, misalnya situs atau nomor resmi yang '
                 'kamu cari sendiri. Belum yakin? Jangan lanjutkan.',
                 'Suara dan video sekarang bisa dipalsukan dengan AI (deepfake). Kalau ada yang minta uang '
                 'mendesak, telepon balik ke nomor yang sudah kamu simpan.'],
         'poin': ['Konfirmasi lewat saluran lain yang kamu cari sendiri',
                  'Jangan pakai nomor atau tautan dari pesan itu',
                  'Suara dan wajah bisa ditiru, jadi permintaan uang mendesak harus diverifikasi',
                  'Telepon balik ke nomor yang sudah tersimpan'],
         'gambar': 'imp-verifikasi.svg'},
    ],
}
