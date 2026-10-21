# Panduan Menambah atau Mengubah Konten (Tim Pengembangan Ide)

## Mengubah isi materi
Buka `ide/materi/<nama-bab>.py`. Tiap sub-bab punya: `judul`, `tingkat` (Dasar, Menengah, Pendalaman),
`isi` (daftar paragraf), `poin`, dan opsional `contoh`, `gambar`, `kapsyen`.

## Mengubah soal kuis
Buka `ide/kuis/<nama-bab>.py`. Setiap bab memiliki 10 soal. Format satu soal:
```python
{"tanya": "...", "opsi": ["A", "B", "C", "D"], "benar": 1, "jelas": "Alasan jawaban benar."}
```
`benar` adalah nomor jawaban yang tepat, dihitung dari 0 (0 = opsi pertama).
Tips soal bernalar: pakai kasus, urutan langkah, hitungan skor, atau eliminasi, bukan hafalan istilah.

## Menambah bab baru
1. Buat `ide/materi/<id>.py` (berisi `MATERI = {...}`) dan `ide/kuis/<id>.py` (berisi `KUIS = [...]`).
2. Tambahkan `<id>` ke daftar `ID_BAB` di `ide/__init__.py`.
3. Tambahkan 1-2 soal bab itu di `ide/kuis/akhir.py`, daftarkan soal itu di `ide/kuis/diagnostik.py` (label kesalahan dan sub-bab yang disarankan), dan tambahkan profilnya di `ide/profil.py`.

## Menambah gambar pada sub-bab
Minta Tim Front End menambahkan diagram di `frontend/alat/buat_gambar.py`, lalu isi `gambar` dan `kapsyen` pada sub-bab.

## Mengubah soal kuis awal (diagnostik)
Buka `ide/kuis/diagnostik.py`. Kuis awal berisi 21 soal, 3 per bab: sebagian diambil dari `ide/kuis/akhir.py`
(`DARI_AKHIR`) dan sebagian dari bank soal tiap bab (`DARI_BANK`). Tiap soal punya dua keterangan:
- `kesalahan`: kalimat pendek tentang kesalahan berpikir bila soal itu salah dijawab (tampil di halaman hasil).
- `sub`: nomor sub-bab (mulai dari 0) yang disarankan dibaca bila soal itu salah.
Status bab ditentukan di `backend/diagnostik.py`: di bawah 50% lemah, 50 sampai 69% sedang, 70% ke atas cukup.
Jalankan `python3 backend/tes_backend.py` setelah mengubah soal untuk memastikan semua nomor sub-bab valid.
