import csv
import textwrap

PILIHAN = {"1": "aman", "2": "phishing", "3": "penipuan"}
SARAN = {
    "aman": "Cek alamat dan sumbernya dulu, jangan langsung curiga.",
    "phishing": "Jangan isi password atau OTP dari tautan di pesan. Buka situs resmi sendiri.",
    "penipuan": "Jangan transfer sebelum penjual atau tawarannya terverifikasi.",
}


def cetak(teks):
    print(textwrap.fill(teks, 70))


# ===== Data skenario =====
def baca_skenario(nama_berkas):
    try:
        with open(nama_berkas, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        print("Berkas skenario tidak ada:", nama_berkas)
        return []


# ===== Masukan =====
def minta_kode():
    while True:
        k = input("Kode peserta (P01, P02, ...): ").strip().upper()
        if len(k) == 3 and k[0] == "P" and k[1:].isdigit():
            return k
        print("Pakai kode seperti P01, bukan nama.")


def minta_jawaban(sk):
    print("\n---", sk["id"], sk["judul"], "---")
    cetak(sk["situasi"])
    if sk["pesan"]:
        cetak("Pesan  : " + sk["pesan"])
    print("Alamat :", sk["alamat"])
    while True:
        j = input("1=aman 2=phishing 3=penipuan: ").strip().lower()
        if j in PILIHAN:
            return PILIHAN[j]
        if j in PILIHAN.values():
            return j
        print("Ketik 1, 2, atau 3.")


# ===== Algoritma =====
def nilai(jawaban, kunci):
    if jawaban == kunci:
        return 2
    if jawaban != "aman" and kunci != "aman":
        return 1  # tahu berbahaya, tapi salah jenis
    return 0


def hitung_skor(daftar, jawaban):
    skor, maks = {}, {}
    for sk in daftar:
        jenis, bobot = sk["jawaban"], int(sk["bobot"])
        skor[jenis] = skor.get(jenis, 0) + nilai(jawaban[sk["id"]], jenis) * bobot
        maks[jenis] = maks.get(jenis, 0) + 2 * bobot
    return {j: round(skor[j] / maks[j] * 100) for j in skor}


def kategori(total):
    if total >= 80:
        return "BAIK"
    elif total >= 50:
        return "CUKUP"
    return "PERLU PERBAIKAN"


def ringkas(persen):
    total = round(sum(persen.values()) / len(persen))
    lemah = min(persen, key=persen.get)
    if persen[lemah] == 100:
        lemah = "-"
    return total, kategori(total), lemah


# ===== Feedback dan log =====
def beri_feedback(persen, daftar, jawaban):
    total, kat, lemah = ringkas(persen)
    print("\nSkor total :", total, "-", kat)
    if lemah == "-":
        print("Alasan     : semua kasus dijawab tepat.")
        print("Saran      : tetap periksa alamat sebelum mengisi data.")
        return
    print("Terlemah   :", lemah, str(persen[lemah]) + "%")
    for sk in daftar:
        if sk["jawaban"] == lemah and jawaban[sk["id"]] != lemah:
            print("\n" + sk["id"], "kamu jawab", jawaban[sk["id"]])
            cetak("Alasan: " + sk["alasan"])
    cetak("Saran: " + SARAN[lemah])


def catat_log(peserta, persen):
    total, kat, lemah = ringkas(persen)
    with open("hasil.csv", "a", encoding="utf-8") as f:
        f.write(",".join([peserta, str(total), kat, lemah]) + "\n")


# ===== Integrator =====
def jalankan_tantangan(daftar):
    peserta = minta_kode()
    jawaban = {}
    for sk in daftar:
        jawaban[sk["id"]] = minta_jawaban(sk)
    persen = hitung_skor(daftar, jawaban)
    beri_feedback(persen, daftar, jawaban)
    catat_log(peserta, persen)


def main():
    daftar = baca_skenario("skenario.csv")
    if not daftar:
        return
    while True:
        print("\n== YuLab Detektif (terminal) ==")
        pilih = input("1) Mulai  0) Keluar  Pilih: ").strip()
        if pilih == "1":
            jalankan_tantangan(daftar)
        elif pilih == "0":
            break
        else:
            print("Pilih 1 atau 0.")


main()
