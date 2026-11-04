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
  log [n]              tampilkan n baris terakhir log aktivitasmu (seperti tail)
  cari <kata>          cari kata di log aktivitasmu (seperti grep)
  hash-log             hitung SHA-256 file log (seperti sha256sum)
  izin                 lihat izin file log (seperti ls -l)
  bersih               bersihkan layar
Catatan: gunakan data dummy saja. Jangan ketik password, OTP, atau data pribadi asli.
Pengunjung hanya melihat baris log miliknya sendiri. Admin yang sedang login melihat semua baris."""


def boleh_dilihat(baris, pid, admin):
    """Admin melihat semua baris log. Pengunjung hanya baris dengan ID miliknya sendiri,
    dan tidak pernah baris aksi admin (misalnya admin-gagal), supaya aktivitas orang lain tidak bocor.
    Format baris log: waktu | pid | aksi | detail"""
    if admin:
        return True
    kolom = baris.split(" | ")
    return len(kolom) >= 3 and kolom[1] == pid and not kolom[2].startswith("admin")


def log_terlihat(pid, admin):
    return [b for b in baca_log() if boleh_dilihat(b, pid, admin)]


def jalankan(baris, pid="cli", admin=False):
    """Menjalankan satu perintah dan mengembalikan teks hasilnya.
    pid  : ID samaran pengunjung (dipakai untuk mencatat log dan menyaring log yang boleh dilihat).
    admin: True kalau yang menjalankan adalah admin yang sedang login (boleh melihat semua log)."""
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
        isi = log_terlihat(pid, admin)[-n:]
        judul = "(mode admin: semua aktivitas)" if admin else f"(hanya aktivitasmu sendiri, ID samaran {pid})"
        return judul + "\n" + ("\n".join(isi) if isi else "(belum ada aktivitas)")

    if perintah == "cari":
        if not args:
            return "Pemakaian: cari <kata>"
        hasil = [b for b in log_terlihat(pid, admin) if args[0].lower() in b.lower()][-10:]
        return "\n".join(hasil) if hasil else "(tidak ada yang cocok di log yang boleh kamu lihat)"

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
        print(jalankan(masukan, "terminal", admin=True))  # dijalankan pengelola langsung di server
