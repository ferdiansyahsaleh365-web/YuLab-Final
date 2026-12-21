# uji/kasus_uji.py
# Tabel kasus uji normal / batas / aneh. Kolom "sebenarnya" diisi dari hasil MENJALANKAN fungsi aslinya.
# Pemakaian (dari folder utama):  python3 uji/kasus_uji.py [putaran]   -> tulis uji/hasil_putaran<N>.csv
import csv
import os
import sys

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AKAR)

from backend import analisis                 # noqa: E402
from linux import masukan, papan_skor        # noqa: E402

PESAN_HADIAH = "SELAMAT! Anda memenangkan hadiah undian Rp50.000.000. Segera transfer biaya admin Rp500.000 ke rekening kami hari ini juga, kirim kode OTP untuk verifikasi."
PESAN_WAJAR = "Halo, siang ini jadi makan siang bareng di kantin jam 12 ya?"
PESAN_OTP = "Pak, tolong kirim k0d3 0TP yang barusan masuk ke HP bapak, penting dan mendesak, akun bapak akan diblokir!"


def level_skor(s):
    return analisis.level_risiko(s, 40, 70)


def hasil_pesan(t):
    return analisis.analisis_pesan(t)["level"]


def hasil_url(u):
    return analisis.cek_url(u)[1]


def nama_bukan_rumus(n):
    return not papan_skor.bersihkan_nama(n).startswith(("=", "+", "-", "@"))


# (jenis, nama fungsi, deskripsi masukan, fungsi, masukan, diharapkan)
KASUS = [
    ("normal", "level_risiko", "skor 15", level_skor, 15, "RENDAH"),
    ("normal", "level_risiko", "skor 55", level_skor, 55, "SEDANG"),
    ("normal", "level_risiko", "skor 85", level_skor, 85, "TINGGI"),
    ("batas", "level_risiko", "skor 39", level_skor, 39, "RENDAH"),
    ("batas", "level_risiko", "skor 40", level_skor, 40, "SEDANG"),
    ("batas", "level_risiko", "skor 69", level_skor, 69, "SEDANG"),
    ("batas", "level_risiko", "skor 70", level_skor, 70, "TINGGI"),
    ("batas", "level_risiko", "skor 100", level_skor, 100, "TINGGI"),
    ("aneh", "level_risiko", "skor 0", level_skor, 0, "RENDAH"),
    ("aneh", "level_risiko", "skor -5", level_skor, -5, "RENDAH"),
    ("normal", "analisis_pesan", "pesan penipuan hadiah + biaya admin", hasil_pesan, PESAN_HADIAH, "TINGGI"),
    ("normal", "analisis_pesan", "pesan wajar ajakan makan siang", hasil_pesan, PESAN_WAJAR, "RENDAH"),
    ("normal", "analisis_pesan", "minta kode OTP (leetspeak)", hasil_pesan, PESAN_OTP, "TINGGI"),
    ("batas", "analisis_pesan", "pesan kosong ''", hasil_pesan, "", "RENDAH"),
    ("batas", "analisis_pesan", "pesan spasi saja ' '", hasil_pesan, " ", "RENDAH"),
    ("batas", "analisis_pesan", "pesan 5000 karakter 'a' (potong 2000)", hasil_pesan, "a" * 5000, "RENDAH"),
    ("aneh", "analisis_pesan", "emoji saja", hasil_pesan, "\U0001F600\U0001F680", "RENDAH"),
    ("aneh", "analisis_pesan", "baris baru + tab saja", hasil_pesan, "\n\t\n", "RENDAH"),
    ("aneh", "analisis_pesan", "None (bukan teks)", hasil_pesan, None, "RENDAH"),
    ("aneh", "analisis_pesan", "angka 12345 (bukan teks)", hasil_pesan, 12345, "RENDAH"),
    ("normal", "cek_url", "http://bank-verifikasi.xyz/login", hasil_url, "http://bank-verifikasi.xyz/login", "TINGGI"),
    ("normal", "cek_url", "https://www.wikipedia.org", hasil_url, "https://www.wikipedia.org", "RENDAH"),
    ("batas", "cek_url", "URL kosong ''", hasil_url, "", "RENDAH"),
    ("aneh", "cek_url", "bukan URL 'halo dunia' (tanpa skema -> http://)", hasil_url, "halo dunia", "SEDANG"),
    ("aneh", "cek_url", "None (bukan teks)", hasil_url, None, "RENDAH"),
    ("normal", "bersihkan_saran", "saran biasa", masukan.bersihkan_saran, "Gamenya seru", "Gamenya seru"),
    ("batas", "bersihkan_saran", "600 karakter -> 500", lambda t: len(masukan.bersihkan_saran(t)), "x" * 600, 500),
    ("aneh", "bersihkan_saran", "awalan rumus '=1+1'", masukan.bersihkan_saran, "=1+1", "'=1+1"),
    ("aneh", "bersihkan_saran", "email disamarkan", masukan.bersihkan_saran, "hubungi budi@mail.com", "hubungi [email disamarkan]"),
    ("aneh", "bersihkan_saran", "nomor HP disamarkan", masukan.bersihkan_saran, "wa 081234567890", "wa [nomor disamarkan]"),
    ("normal", "bersihkan_nama", "nama 'Rani'", papan_skor.bersihkan_nama, "Rani", "Rani"),
    ("batas", "bersihkan_nama", "nama 25 huruf -> 20", lambda t: len(papan_skor.bersihkan_nama(t)), "A" * 25, 20),
    ("aneh", "bersihkan_nama", "'=SUM(A1)' tidak boleh jadi rumus", nama_bukan_rumus, "=SUM(A1)", True),
]


def jalankan(fungsi, masukan_):
    try:
        return fungsi(masukan_)
    except Exception as e:   # kasus uji harus mencatat crash, bukan ikut berhenti
        return "CRASH:" + type(e).__name__


def main():
    putaran = sys.argv[1] if len(sys.argv) > 1 else "2"
    baris, lulus = [], 0
    for jenis, fn, desk, f, m, harap in KASUS:
        # Harapan awal kami keliru: cek_url sengaja memperlakukan masukan tanpa skema sebagai http://
        # (kena "Tidak memakai HTTPS"), jadi putaran 2 merevisi harapan menjadi SEDANG. Revisi dicatat terbuka di laporan.
        if putaran == "1" and desk.startswith("bukan URL"):
            harap = "RENDAH"
        nyata = jalankan(f, m)
        ok = nyata == harap
        lulus += ok
        baris.append([jenis, fn, desk, harap, nyata, "LULUS" if ok else "GAGAL"])
    out = os.path.join(AKAR, "uji", f"hasil_putaran{putaran}.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["jenis", "fungsi", "masukan", "diharapkan", "sebenarnya", "status"])
        w.writerows(baris)
    for b in baris:
        if b[-1] == "GAGAL":
            print("GAGAL:", b[1], "|", b[2], "| harap", b[3], "| dapat", b[4])
    print(f"Putaran {putaran}: {lulus} dari {len(KASUS)} lulus -> {out}")


if __name__ == "__main__":
    main()
