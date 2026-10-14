# YuLab: Cybersecurity for Humans

Website belajar keamanan siber (Flask). 7 bab materi bertahap dengan gambar diagram, kuis logika 10 soal per bab, kuis akhir dengan analisis kepribadian, serta Tools (VirusTotal, WHOIS, Analisis Pesan Scam).
Pembagian folder dan tugas anggota: lihat `PEMBAGIAN_TUGAS.md`.

## Struktur
```
yulab-pbl/
├── run.py                    titik masuk: python3 run.py
├── PEMBAGIAN_TUGAS.md        siapa mengerjakan folder mana
├── ide/                      PENGEMBANGAN IDE
│   ├── materi/               satu file per bab (sub-bab, poin, gambar)
│   ├── kuis/                 satu file per bab (10 soal) + akhir.py
│   ├── profil.py, karakter.py
│   └── dokumen/              analisis keamanan, panduan konten
├── frontend/                 FRONT END
│   ├── templates/            halaman HTML
│   ├── static/css/           style.css
│   ├── static/img/           logo YuLab dan Polibatam
│   ├── static/gambar/        14 gambar diagram materi (SVG)
│   ├── static/uploads/       foto karakter pengguna
│   └── alat/buat_gambar.py   pembuat gambar diagram
├── backend/                  BACK END
│   ├── app.py                server dan rute
│   ├── analisis.py           algoritma skor URL dan pesan
│   ├── tools_api.py          VirusTotal dan WHOIS
│   ├── konfigurasi.py        membaca API key dari file
│   └── tes_backend.py        tes otomatis
├── linux/                    SPESIALIS LINUX
│   ├── logger.py             log aktivitas (izin 600), hash, cek izin
│   ├── terminal.py           terminal mini
│   ├── skrip/                setup.sh, atur-apikey.sh, cek-integritas.sh, demo-linux.sh
│   └── logs/                 aktivitas.log (dibuat otomatis)
└── config/
    ├── apikey.contoh.env     contoh (aman dibagikan)
    └── apikey.env            file key asli (dibuat sendiri, jangan dibagikan)
```

## Menjalankan (Linux)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
bash linux/skrip/setup.sh        # siapkan izin file dan config/apikey.env
python3 run.py
```
Buka http://127.0.0.1:5000

## Menyambungkan API key (lewat file, bukan lewat website)
1. `bash linux/skrip/atur-apikey.sh` (key diketik tersembunyi dan tersimpan di `config/apikey.env`), atau
2. Salin `config/apikey.contoh.env` menjadi `config/apikey.env`, isi `VT_API_KEY=` dan `WHOIS_API_KEY=`, lalu `chmod 600 config/apikey.env`.

File dibaca ulang setiap tool dipakai, jadi server tidak perlu di-restart. Halaman tool menampilkan status "terhubung" dan memperingatkan jika izin file terlalu longgar.

| Tool | Layanan | Daftar gratis |
|---|---|---|
| VirusTotal | VirusTotal API v3 | virustotal.com (menu API key) |
| WHOIS | WhoisXML API | whoisxmlapi.com |

Catatan: input yang dikirim ke VirusTotal dan WhoisXML diteruskan ke pihak ketiga. Akun gratis VirusTotal dibatasi sekitar 4 permintaan per menit.

## Tes dan demo
```bash
python3 backend/tes_backend.py       # tes otomatis (layanan luar dipalsukan)
bash linux/skrip/demo-linux.sh       # demo Linux untuk presentasi
python3 -m linux.terminal            # terminal mini di terminal
python3 frontend/alat/buat_gambar.py # buat ulang gambar diagram
```

## Yang perlu diganti
- Nama anggota di `TIM` pada `backend/app.py` (4 orang).
- Untuk dipakai di luar laptop sendiri: set `SECRET_KEY` dan jalankan lewat gunicorn, jangan `debug=True`.

## Menjalankan di server

Layanan systemd menggunakan titik masuk `wsgi:app`, misalnya:

```bash
gunicorn --workers 2 --bind 127.0.0.1:8000 wsgi:app
```

Untuk situs HTTPS, set environment variable `SECRET_KEY` yang panjang dan `SESSION_COOKIE_SECURE=true`.
