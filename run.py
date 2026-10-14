#!/usr/bin/env python3
# run.py - titik masuk aplikasi.  Jalankan:  python3 run.py   lalu buka http://127.0.0.1:5000
from backend.app import app
from linux import logger

if __name__ == "__main__":
    logger.siapkan_log()
    app.run(host="127.0.0.1", port=5000, debug=False)
