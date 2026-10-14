# linux/terminal.py
# Terminal mini ala Linux (log, cari, hash-log, izin, cek-url, cek-teks).
# Dipakai website (menu Tools > terminal mini) dan bisa dijalankan di terminal:  python3 -m linux.terminal

import os
import shlex

from backend.analisis import cek_url, cek_teks, format_hasil
from linux.logger import tulis_log, baca_log, hash_log, izin_log


BANTUAN = """Perintah yang tersedia:
  cek-url <url>        periksa URL dummy (contoh: cek-url http://bit.ly/hadiah-gratis)
  cek-teks <pesan>     periksa teks pesan dummy
  log [n]              tampilkan n baris terakhir log (seperti tail)
  cari <kata>          cari kata di log (seperti grep)
  hash-log             hitung SHA-256 file log (seperti sha256sum)
  izin                 lihat izin file log (seperti ls -l)
  bersih               bersihkan layar
Catatan: gunakan data dummy saja. Jangan ketik password, OTP, atau data pribadi asli."""


def jalankan(baris, pid="cli"):
    """Menjalankan satu perintah dan mengembalikan teks hasilnya."""
    try:
        bagian = shlex.split(baris)
    except ValueError:
        return "Format perintah salah (cek tanda kutip)."
    if not bagian:
        return ""
    perintah, args = bagian[0].lower(), bagian[1:]

    if perintah == "help":
        return BANTUAN

    if perintah == "cek-url":
        if not args:
            return "Pemakaian: cek-url <url>"
        skor, level, temuan = cek_url(args[0])
        tulis_log(pid, "cek-url", f"skor={skor} level={level}")
        return format_hasil(skor, level, temuan)

    if perintah == "cek-teks":
        if not args:
            return "Pemakaian: cek-teks <pesan>"
        skor, level, temuan = cek_teks(" ".join(args))
        tulis_log(pid, "cek-teks", f"skor={skor} level={level}")
        return format_hasil(skor, level, temuan)

    if perintah == "log":
        n = 5
        if args and args[0].isdigit():
            n = min(int(args[0]), 20)
        isi = baca_log()[-n:]
        return "\n".join(isi) if isi else "(log masih kosong)"

    if perintah == "cari":
        if not args:
            return "Pemakaian: cari <kata>"
        hasil = [b for b in baca_log() if args[0].lower() in b.lower()][-10:]
        return "\n".join(hasil) if hasil else "(tidak ada yang cocok)"

    if perintah == "hash-log":
        return f"{hash_log()}  linux/logs/aktivitas.log"

    if perintah == "izin":
        return izin_log()

    return f"Perintah '{perintah}' tidak dikenal. Ketik help untuk daftar perintah."




if __name__ == "__main__":
    print("YuLab CLI. Ketik 'help' untuk bantuan, 'keluar' untuk berhenti.")
    while True:
        try:
            masukan = input("yulab> ")
        except (EOFError, KeyboardInterrupt):
            break
        if masukan.strip().lower() in ("keluar", "exit"):
            break
        if masukan.strip().lower() == "bersih":
            os.system("clear")
            continue
        print(jalankan(masukan, "terminal"))
