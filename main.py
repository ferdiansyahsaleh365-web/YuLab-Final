#!/usr/bin/env python3
"""YuLab Detektif versi CLI: tebak kasus aman / phishing / penipuan."""
import csv
import hashlib
import os
import stat
import textwrap

AKAR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(AKAR, "data", "skenario.csv")
LOG = os.path.join(AKAR, "log", "hasil_uji.csv")
PILIHAN = {"1": "aman", "2": "phishing", "3": "penipuan"}  # dictionary
SARAN = {
    "aman": "Cek alamat dan sumbernya dulu, jangan langsung curiga.",
    "phishing": "Jangan isi password/OTP dari tautan. Buka situs resmi sendiri.",
    "penipuan": "Jangan transfer sebelum penjual atau tawaran terverifikasi.",
}


PANDUAN = """
Cara main: baca kasusnya, selidiki dulu, baru jawab.
  b = buka link (simulasi di layar ini, bukan website asli)
  c = cek detail pengirim dan alamat
  1 = aman     : tidak ada yang mencurigakan
  2 = phishing : mengincar akunmu (password, OTP, data login)
  3 = penipuan : mengincar uangmu lewat tawaran atau janji palsu
Alamat di game ini fiktif, jangan disalin ke browser."""


def cetak(teks):
    print(textwrap.fill(teks, 70))


def alamat_tampil(alamat):
    """Buang http:// agar terminal tidak menjadikannya link."""
    return alamat.split("://", 1)[-1]


def tampilkan_bagian(judul, isi):
    """Tampilkan teks CSV berpemisah | sebagai kotak baris per baris."""
    print("\n  +--", judul)
    for bagian in (isi or "Tidak ada info tambahan.").split("|"):
        for baris in textwrap.wrap(bagian.strip(), 62):
            print("  |", baris)
    print("  +--")


def buka_link(sk):
    aman = sk["alamat"].startswith("https://")
    koneksi = "HTTPS (ada gembok)" if aman else "HTTP (tidak ada gembok)"
    isi = f"{alamat_tampil(sk['alamat'])}|{koneksi}|" + (sk.get("halaman") or "")
    tampilkan_bagian("BROWSER SIMULASI", isi)


def baca_skenario(berkas):
    """Baca CSV menjadi list of dict. Baris rusak dilewati."""
    daftar = []  # list
    try:
        with open(berkas, encoding="utf-8", newline="") as f:
            for nomor, baris in enumerate(csv.DictReader(f), start=2):
                try:
                    teks = ("id", "judul", "situasi", "alamat", "alasan")
                    if not all(baris[k] for k in teks) or baris["pesan"] is None:
                        raise ValueError
                    if baris["jawaban"] not in SARAN or int(baris["bobot"]) < 1:
                        raise ValueError
                    daftar.append(baris)
                except (KeyError, ValueError, TypeError):
                    print("Baris", nomor, "dilewati (data rusak).")
    except (OSError, UnicodeDecodeError, csv.Error) as galat:
        print("Berkas skenario tidak bisa dibaca:", galat)
    return daftar


def buat_kode():
    """Kode anonim otomatis: nomor terbesar di log + 1. None jika gagal."""
    terbesar = 0
    try:
        with open(LOG, encoding="utf-8") as f:
            for baris in f:
                kode = baris.split(";")[0]
                if kode[:1] == "P" and kode[1:].isdecimal():
                    terbesar = max(terbesar, int(kode[1:]))
    except FileNotFoundError:
        pass
    except (OSError, UnicodeDecodeError) as galat:
        print("Log tidak bisa dibaca:", galat)
        return None
    if terbesar >= 99:
        print("Kode peserta habis (P99). Pindahkan log lama dulu.")
        return None
    return f"P{terbesar + 1:02d}"


def minta_jawaban(sk):
    print("\n---", sk["id"], sk["judul"], "---")
    cetak(sk["situasi"])
    if sk["pesan"]:
        cetak("Pesan  : " + sk["pesan"])
    print("Link   :", alamat_tampil(sk["alamat"]))
    while True:
        print("\nb=buka link  c=cek detail  |  1=aman 2=phishing 3=penipuan")
        j = input("Pilih: ").strip().lower()
        if j == "b":
            buka_link(sk)
            continue
        if j == "c":
            tampilkan_bagian("DETAIL", sk.get("detail"))
            continue
        if j in PILIHAN:
            return PILIHAN[j]
        print("Ketik b, c, 1, 2, atau 3.")


def nilai(jawaban, kunci):
    """2 = tepat, 1 = tahu berbahaya tapi salah jenis, 0 = salah."""
    if jawaban == kunci:
        return 2
    if jawaban != "aman" and kunci != "aman":
        return 1
    return 0


def hitung_skor(daftar, jawaban):
    """Persentase berbobot untuk tiap jenis kasus."""
    skor, maks = {}, {}
    for sk in daftar:
        jenis, bobot = sk["jawaban"], int(sk["bobot"])
        skor[jenis] = skor.get(jenis, 0) + nilai(jawaban[sk["id"]], jenis) * bobot
        maks[jenis] = maks.get(jenis, 0) + 2 * bobot
    return {j: round(skor[j] / maks[j] * 100) for j in skor}


def ringkas(persen):
    """Skor total (rata-rata antar jenis), kategori, dan jenis terlemah."""
    total = round(sum(persen.values()) / len(persen))
    lemah = min(persen, key=persen.get)
    if persen[lemah] == 100:
        lemah = "-"
    if total >= 80:
        return total, "BAIK", lemah
    if total >= 50:
        return total, "CUKUP", lemah
    return total, "PERLU PERBAIKAN", lemah


def beri_feedback(persen, daftar, jawaban):
    total, kategori, lemah = ringkas(persen)
    print("\nSkor total :", total, "-", kategori)
    if lemah == "-":
        cetak("Semua kasus tepat. Tetap periksa alamat sebelum mengisi data.")
        return
    print("Terlemah   :", lemah, f"{persen[lemah]}%")
    for sk in daftar:
        kunci = sk["jawaban"]
        if jawaban[sk["id"]] != kunci:
            print(f"\n{sk['id']}: kamu jawab {jawaban[sk['id']]}, seharusnya {kunci}")
            cetak("Alasan: " + sk["alasan"])
            cetak("Saran : " + SARAN[kunci])


def catat_log(kode, persen):
    """Tulis hasil anonim, lalu batasi izin berkas (chmod 640)."""
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        baru = not os.path.exists(LOG) or os.path.getsize(LOG) == 0
        with open(LOG, "a", encoding="utf-8") as f:
            if baru:
                f.write("kode;skor;kategori;terlemah\n")
            f.write(";".join([kode, *map(str, ringkas(persen))]) + "\n")
        os.chmod(LOG, 0o640)
    except OSError as galat:
        print("Log gagal ditulis:", galat)


def sesi(daftar):
    kode = buat_kode()
    if kode is None:
        return
    print("\nKode pesertamu:", kode)
    jawaban = {}
    print(PANDUAN)
    for sk in daftar:
        jawaban[sk["id"]] = minta_jawaban(sk)
    persen = hitung_skor(daftar, jawaban)
    beri_feedback(persen, daftar, jawaban)
    catat_log(kode, persen)


def lihat_log():
    """Tampilkan isi log sebagai tabel rapi. Berkasnya tidak diubah."""
    try:
        with open(LOG, encoding="utf-8") as f:
            baris = [b.split(";") for b in f.read().splitlines() if b]
    except (OSError, UnicodeDecodeError) as galat:
        print("Log belum bisa dibaca:", galat)
        return
    if len(baris) < 2:
        print("Belum ada hasil.")
        return
    garis = "+------+------+-----------------+----------+"
    print(garis)
    for nomor, kolom in enumerate(baris):
        if len(kolom) != 4:
            continue
        print("| {:<4} | {:<4} | {:<15} | {:<8} |".format(*kolom))
        if nomor == 0:
            print(garis)
    print(garis)


def cek_log_linux():
    """Setara dengan ls -l dan sha256sum."""
    try:
        with open(LOG, "rb") as f:
            sidik = hashlib.sha256(f.read()).hexdigest()
        print("Izin  :", stat.filemode(os.stat(LOG).st_mode))
        print("SHA256:", sidik)
    except OSError:
        print("Log belum ada atau tidak bisa dibaca.")


def main():
    daftar = baca_skenario(DATA)                              # (1)
    if not daftar:
        return
    try:
        while True:
            print("\n== YuLab Detektif ==")
            print("1) Mulai  2) Lihat log  3) Cek log  0) Keluar")
            pilih = input("Pilih: ").strip()                  # (2)
            if pilih == "1":                                  # (3)
                sesi(daftar)
            elif pilih == "2":                                # (4)
                lihat_log()
            elif pilih == "3":                                # (5)
                cek_log_linux()
            elif pilih == "0":                                # (6)
                break
            else:                                             # (7)
                print("Pilihan tidak dikenal.")
    except (EOFError, KeyboardInterrupt):
        print("\nKeluar.")


if __name__ == "__main__":
    main()
