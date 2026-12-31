#!/usr/bin/env python3
"""YuLab Detektif versi CLI: tebak kasus aman / phishing / penipuan."""
import csv
import hashlib
import os
import stat
import sys
import textwrap

AKAR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(AKAR, "data", "skenario.csv")
LOG = os.path.join(AKAR, "log", "hasil_uji.csv")
JUDUL_LOG = ("Kode Peserta,Skor (0-100),Kategori Hasil,"
             "Jenis Kasus Terlemah,Tanda Bahaya Ditemukan,"
             "Tanda Bahaya Terlewat (berapa kali)")
PILIHAN = {"1": "aman", "2": "phishing", "3": "penipuan"}  # dictionary
SARAN = {
    "aman": "Cek alamat dan sumbernya dulu, jangan langsung curiga.",
    "phishing": "Jangan isi password/OTP dari tautan. Buka situs resmi sendiri.",
    "penipuan": "Jangan transfer sebelum penjual atau tawaran terverifikasi.",
}


# nomor tanda: (nama, bobot risiko) sesuai proposal
INDIKATOR = {
    "1": ("Tawaran terlalu menggiurkan / harga jauh di bawah pasar", 2),
    "2": ("Diminta transfer duluan atau membayar biaya awal", 4),
    "3": ("Tautan, domain, atau aplikasi tidak resmi", 3),
    "4": ("Mengaku pihak resmi atau kenalan, tidak bisa dibuktikan", 2),
    "5": ("Diminta data pribadi atau didesak segera konfirmasi", 2),
}


PANDUAN = """
Cara main: baca kasusnya, selidiki dulu, baru jawab.
  b = buka link (simulasi di layar ini, bukan website asli)
  c = cek detail pengirim dan alamat
Langkah: 1) tandai tanda bahaya (contoh 1,3; Enter jika tidak ada)
         2) putuskan jenis kasusnya:
  1 = aman     : tidak ada yang mencurigakan
  2 = phishing : mengincar akunmu (password, OTP, data login)
  3 = penipuan : mengincar uangmu lewat tawaran atau janji palsu
Alamat di game ini fiktif, jangan disalin ke browser."""


def cetak(teks):
    print(textwrap.fill(teks, 70))


def bersihkan_layar():
    """Kosongkan layar agar satu soal tampil sendiri."""
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def judul_bagian(teks):
    print("\n" + "=" * 70)
    print(" " + teks.upper())
    print("=" * 70)


def jeda():
    input("\nTekan Enter untuk lanjut...")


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
                    kunci = baca_tanda(baris["tanda"].replace("|", " "))
                    if kunci is None:
                        raise ValueError
                    baris["kunci"] = kunci
                    daftar.append(baris)
                except (KeyError, ValueError, TypeError, AttributeError):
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
                kode = baris.split(",")[0]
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


def baca_tanda(teks):
    """"1,3" -> {"1", "3"}. None jika ada isian di luar 1-5."""
    pilih = set(teks.replace(",", " ").split())
    return pilih if pilih <= set(INDIKATOR) else None


def risiko(kunci):
    """Skor risiko skenario dan kategorinya."""
    skor = sum(INDIKATOR[n][1] for n in kunci)
    if skor >= 6:
        return skor, "TINGGI"
    if skor >= 3:
        return skor, "SEDANG"
    return skor, "RENDAH"


def bantu_selidiki(masukan, sk):
    """Layani b dan c. True jika masukan sudah ditangani."""
    if masukan == "b":
        buka_link(sk)
    elif masukan == "c":
        tampilkan_bagian("DETAIL", sk.get("detail"))
    else:
        return False
    return True


def minta_tanda(sk):
    print("\n[LANGKAH 1] Tanda bahaya apa yang kamu lihat?")
    for nomor, (nama, _) in INDIKATOR.items():
        print(f"  {nomor}) {nama}")
    while True:
        masukan = input("Tandai (mis. 1,3 / Enter=tidak ada / b / c): ")
        masukan = masukan.strip().lower()
        if bantu_selidiki(masukan, sk):
            continue
        tanda = baca_tanda(masukan)
        if tanda is not None:
            return tanda
        print("Pilih nomor 1-5, pisahkan dengan koma.")


def minta_jawaban(sk, nomor=1, jumlah=1):
    judul_bagian(f"Soal {nomor} dari {jumlah}: {sk['judul']}")
    print("\nSITUASI")
    cetak(sk["situasi"])
    if sk["pesan"]:
        print("\nPESAN MASUK")
        cetak(sk["pesan"])
    print("\nLINK :", alamat_tampil(sk["alamat"]))
    print("Ketik b = buka link, c = cek detail")
    tanda = minta_tanda(sk)
    while True:
        print("\n[LANGKAH 2] Keputusanmu?")
        print("  1 = aman    2 = phishing    3 = penipuan    (b / c)")
        j = input("Pilih: ").strip().lower()
        if bantu_selidiki(j, sk):
            continue
        if j in PILIHAN:
            return PILIHAN[j], tanda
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


def deteksi(daftar, tanda):
    """Persen bobot tanda yang ditemukan, dan nomor tanda terlewat."""
    total, kena, terlewat = 0, 0, []
    for sk in daftar:
        total += risiko(sk["kunci"])[0]
        kena += risiko(sk["kunci"] & tanda[sk["id"]])[0]
        terlewat += sorted(sk["kunci"] - tanda[sk["id"]])
    return (round(kena / total * 100) if total else 100), sorted(terlewat)


def cetak_tanda(label, nomor):
    """Satu tanda per baris agar mudah dibaca."""
    if nomor:
        print(label)
        for n in sorted(nomor):
            print(f"  {n}) {INDIKATOR[n][0]}")


def feedback_soal(sk, jawab, pilih):
    """Pembahasan singkat, langsung setelah satu soal dijawab."""
    kunci, benar = sk["kunci"], sk["jawaban"]
    status = "BENAR" if jawab == benar else "BELUM TEPAT"
    judul_bagian(f"{sk['id']} {sk['judul']}: {status}")
    print(f"Jawabanmu: {jawab}   Seharusnya: {benar}")
    print("Tingkat risiko kasus:", risiko(kunci)[1])
    print()
    cetak("Kenapa: " + sk["alasan"])
    cetak_tanda("\nTanda bahaya yang terlewat:", kunci - pilih)
    cetak_tanda("\nSebenarnya bukan tanda bahaya di kasus ini:", pilih - kunci)
    print()
    cetak("Ingat: " + SARAN[benar])


def beri_feedback(persen, daftar, jawaban, tanda):
    """Ringkasan akhir sesi."""
    total, kategori, lemah = ringkas(persen)
    tepat = sum(jawaban[sk["id"]] == sk["jawaban"] for sk in daftar)
    judul_bagian("Hasil kamu")
    print("Skor total      :", total, "-", kategori)
    print("Keputusan tepat :", tepat, "dari", len(daftar))
    print("Tanda ditemukan :", f"{deteksi(daftar, tanda)[0]}%")
    print("\n  Soal | Jawabanmu | Kunci     | Hasil")
    print("  -----+-----------+-----------+------")
    for sk in daftar:
        jawab, benar = jawaban[sk["id"]], sk["jawaban"]
        print("  {:<4} | {:<9} | {:<9} | {}".format(
            sk["id"], jawab, benar, "BENAR" if jawab == benar else "SALAH"))
    if lemah != "-":
        print(f"\nPerlu dilatih: kasus {lemah} ({persen[lemah]}%)")
        cetak("Tips: " + SARAN[lemah])
    else:
        cetak("\nSemua keputusan tepat. Tetap periksa sebelum mengisi data.")


# nama singkat tanda untuk isi log (tanpa koma)
NAMA_SINGKAT = {
    "1": "tawaran menggiurkan",
    "2": "minta bayar",
    "3": "link tidak resmi",
    "4": "identitas meragukan",
    "5": "minta data/desakan",
}


def rekap_tanda(nomor):
    """["1", "1", "3"] -> "tawaran menggiurkan 2x + link tidak resmi 1x"."""
    return " + ".join(f"{NAMA_SINGKAT[n]} {nomor.count(n)}x"
                      for n in sorted(set(nomor))) or "tidak ada"


def catat_log(kode, persen, daftar, tanda):
    """Tulis hasil anonim, lalu batasi izin berkas (chmod 640)."""
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        baru = not os.path.exists(LOG) or os.path.getsize(LOG) == 0
        persen_tanda, terlewat = deteksi(daftar, tanda)
        isi = [kode, *map(str, ringkas(persen)), f"{persen_tanda}%",
               rekap_tanda(terlewat)]
        with open(LOG, "a", encoding="utf-8") as f:
            if baru:
                f.write(JUDUL_LOG + "\n")
            f.write(",".join(isi) + "\n")
        os.chmod(LOG, 0o640)
    except OSError as galat:
        print("Log gagal ditulis:", galat)


def sesi(daftar):
    kode = buat_kode()
    if kode is None:
        return
    print("\nKode pesertamu:", kode)
    jawaban, tanda = {}, {}
    print(PANDUAN)
    jeda()
    for nomor, sk in enumerate(daftar, start=1):
        bersihkan_layar()
        jawaban[sk["id"]], tanda[sk["id"]] = minta_jawaban(
            sk, nomor, len(daftar))
        feedback_soal(sk, jawaban[sk["id"]], tanda[sk["id"]])
        jeda()
    bersihkan_layar()
    persen = hitung_skor(daftar, jawaban)
    beri_feedback(persen, daftar, jawaban, tanda)
    catat_log(kode, persen, daftar, tanda)
    jeda()


def lihat_log():
    """Tampilkan isi log sebagai tabel rapi. Berkasnya tidak diubah."""
    try:
        with open(LOG, encoding="utf-8") as f:
            baris = [b.split(",") for b in f.read().splitlines() if b]
    except (OSError, UnicodeDecodeError) as galat:
        print("Log belum bisa dibaca:", galat)
        return
    if len(baris) < 2:
        print("Belum ada hasil.")
        return
    garis = "+------+------+-----------------+----------+---------+"
    print(garis)
    for nomor, kolom in enumerate(baris):
        if len(kolom) != 6:
            continue
        if nomor == 0:  # judul pendek agar muat di terminal
            kolom = ["Kode", "Skor", "Kategori", "Terlemah", "Tanda", ""]
        print("| {:<4} | {:<4} | {:<15} | {:<8} | {:<7} |"
              .format(*kolom[:5]))
        if nomor:
            cetak("    Terlewat: " + kolom[5])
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
