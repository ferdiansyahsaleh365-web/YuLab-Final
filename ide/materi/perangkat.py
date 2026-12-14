# ide/materi/perangkat.py
# Materi bab "Keamanan Perangkat dan Jaringan".
# Tiap sub-bab: judul, tingkat (Dasar/Menengah/Pendalaman), isi (daftar paragraf), poin, contoh (opsional),
# gambar + kapsyen (opsional, file SVG ada di frontend/static/gambar/).
MATERI = {'id': 'perangkat',
 'judul': 'Keamanan Perangkat dan Jaringan',
 'ringkas': 'Kebiasaan supaya HP dan laptopmu aman: update, unduh dari sumber resmi, hati-hati '
            'Wi-Fi umum dan USB asing, simpan cadangan data.',
 'sub': [{'judul': '6.1 Update dan patch',
          'tingkat': 'Dasar',
          'isi': ['Update menutup celah yang bisa dipakai penyerang. Nyalakan update otomatis dan '
                  'hindari aplikasi bajakan.'],
          'poin': ['Update menutup celah yang sudah diketahui',
                   'Aktifkan update otomatis',
                   'Prioritaskan browser dan sistem operasi'],
          'gambar': 'perangkat-patch.svg'},
         {'judul': '6.2 Malware dan unduhan aman',
          'tingkat': 'Menengah',
          'isi': ['Malware adalah program jahat. Unduh hanya dari sumber resmi. Curigai nama file '
                  'ganda seperti tagihan.pdf.exe. Ragu? Cek dulu di VirusTotal.'],
          'poin': ['Unduh dari sumber resmi',
                   'Waspadai lampiran dan ekstensi ganda',
                   'Cocokkan hash dengan sha256sum'],
          'contoh': 'Di Linux: sha256sum file.iso, lalu bandingkan hasilnya dengan hash di situs '
                    'resmi. Jika berbeda, jangan dipakai.'},
         {'judul': '6.3 Wi-Fi publik',
          'tingkat': 'Menengah',
          'isi': ['Wi-Fi umum bisa diintip atau dipalsukan. Untuk bank dan akun penting, pakai '
                  'data seluler.'],
          'poin': ['Evil twin: hotspot palsu bernama mirip',
                   'Hindari transaksi di Wi-Fi publik',
                   'Pastikan HTTPS dan pakai VPN tepercaya']},
         {'judul': '6.4 USB asing dan backup 3-2-1',
          'tingkat': 'Pendalaman',
          'isi': ['Jangan colok flashdisk temuan. Simpan cadangan data dengan aturan 3-2-1: 3 '
                  'salinan, 2 jenis media, 1 di tempat terpisah.'],
          'poin': ['Jangan colokkan USB temuan ke laptopmu',
                   'Aturan 3-2-1: 3 salinan, 2 media, 1 offsite',
                   'Simpan salah satu backup secara offline'],
          'gambar': 'perangkat-backup.svg'}]}
