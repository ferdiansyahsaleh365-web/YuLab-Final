#!/usr/bin/env python3
# run.py - titik masuk aplikasi.  Jalankan:  python3 run.py   lalu buka http://127.0.0.1:5000
from backend import konfigurasi
from backend.app import app
from linux import logger

if __name__ == "__main__":
    logger.siapkan_log()
    for baris in konfigurasi.laporan_awal():  # status API key, hanya tampil di terminal pengelola
        print(baris)
    app.run(host="127.0.0.1", port=5000, debug=False)
