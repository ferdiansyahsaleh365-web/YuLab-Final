# Pembagian Tugas dan Struktur Folder

Folder dipisah menurut 4 peran supaya tiap anggota tahu persis file mana yang menjadi tanggung jawabnya.

| Peran | Folder | Isi | Keterkaitan mata kuliah |
|---|---|---|---|
| Pengembangan Ide | `ide/` | Materi per bab (`materi/`), kuis 10 soal per bab (`kuis/`), profil kepribadian, karakter, dokumen analisis (`dokumen/`) | Dasar Keamanan Siber |
| Front End | `frontend/` | Halaman HTML (`templates/`), CSS (`static/css/`), logo (`static/img/`), **gambar diagram** (`static/gambar/`), pembuat gambar (`alat/`) | Algoritma dan Pemrograman (antarmuka) |
| Back End | `backend/` | Server Flask (`app.py`), algoritma skor (`analisis.py`), VirusTotal dan WHOIS (`tools_api.py`), pembaca API key (`konfigurasi.py`), pembatas pemakaian (`pembatas.py`), tes (`tes_backend.py`) | Algoritma dan Pemrograman |
| Spesialis Linux | `linux/` dan `config/` | Log berizin terbatas (`logger.py`), terminal mini (`terminal.py`), skrip (`skrip/`), file API key (`config/`) | Linux Fundamental |

File di folder utama (`run.py`, `README.md`, `requirements.txt`) dikelola bersama.

## Rincian tanggung jawab

**Pengembangan Ide**
- Menulis dan memperbarui materi, kuis, dan profil.
- Menyusun analisis keamanan untuk laporan (`ide/dokumen/analisis-keamanan.md`).
- Merancang skenario user testing dan menganalisis hasilnya.

**Front End**
- Mengelola tampilan, tema gelap/terang, dan responsif di HP.
- Membuat dan memperbarui gambar diagram: `python3 frontend/alat/buat_gambar.py`.
- Semua file gambar ada di satu folder: `frontend/static/gambar/`.

**Back End**
- Rute halaman, penilaian kuis, tombol Ulangi Soal / Materi Selanjutnya / Selesai.
- Algoritma skor (`analisis.py`) dan penghubung API (`tools_api.py`).
- Pembatas pemakaian Tools (`pembatas.py`) supaya kuota key milik pengelola tidak habis.
- Menjalankan tes: `python3 backend/tes_backend.py`.

**Spesialis Linux**
- Izin file: `config/apikey.env` (600), `linux/logs/` (700 dan 600).
- Skrip: `setup.sh`, `atur-apikey.sh`, `cek-integritas.sh`, `demo-linux.sh`.
- Menyiapkan demo Linux untuk presentasi: `bash linux/skrip/demo-linux.sh`.
