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
3. Tambahkan 1-2 soal bab itu di `ide/kuis/akhir.py` dan profilnya di `ide/profil.py`.

## Menambah gambar pada sub-bab
Minta Tim Front End menambahkan diagram di `frontend/alat/buat_gambar.py`, lalu isi `gambar` dan `kapsyen` pada sub-bab.
