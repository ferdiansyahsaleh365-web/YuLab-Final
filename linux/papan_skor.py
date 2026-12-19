# linux/papan_skor.py
# Tim Spesialis Linux: penyimpanan papan skor game "Detektif Website" dan "Human Firewall Challenge".
#
# Ada dua papan (jenis), masing-masing satu file CSV di linux/data:
#   detektif : papan-skor.csv        (Detektif Website)
#   firewall : papan-firewall.csv    (Human Firewall Challenge, skor total setelah semua level selesai)
#
# Disimpan sebagai file CSV supaya bisa diolah dengan perintah Linux:
#   sort -t, -k3,3nr linux/data/papan-skor.csv | head      (skor tertinggi)
# Urutan papan: skor tertinggi dulu; kalau skor sama, yang waktu pengerjaannya paling cepat di atas.
# Folder linux/data berizin 700 dan file berizin 600 (hanya pemilik, yaitu user aplikasi, yang bisa membaca).
# Yang disimpan hanya: tanggal, ID pemain (YL-XXXXXX, dibuat server, tidak bisa diubah pemain), skor, jumlah benar,
# jumlah teka-teki, level, dan total waktu pengerjaan (detik). Nama yang diketik pemain TIDAK disimpan dan tidak
# tampil di papan skor mana pun. Pemain yang masuk 10 besar membuktikan diri dengan menunjukkan ID-nya.
# Catatan: kolom CSV tetap bernama "nama" supaya file lama dan skrip Linux lama tetap terbaca; isinya kini ID pemain.

import csv
import os
import re
import secrets
import tarfile
import hashlib
from contextlib import contextmanager
from datetime import datetime

try:
    import fcntl  # penguncian file di Linux (tidak tersedia di Windows)
except ImportError:  # pragma: no cover
    fcntl = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "linux", "data")
FILE = os.path.join(DATA_DIR, "papan-skor.csv")
FILE_KUNCI = os.path.join(DATA_DIR, "papan-skor.lock")
NAMA_FILE_FIREWALL = "papan-firewall.csv"
JENIS = ("detektif", "firewall")
KOLOM = ["tanggal", "nama", "skor", "benar", "total", "level", "detik"]   # detik: total waktu pengerjaan (kolom baru, di akhir)
BATAS_BARIS = 1000   # kalau lebih dari ini, file dirapikan
SISA_RAPI = 500      # saat dirapikan, simpan 500 skor tertinggi


def bersihkan_nama(nama):
    """Nama tampilan: huruf, angka, spasi, titik, tanda hubung; maksimal 20 karakter.

    Karakter awal '-', '.', '=' , '+', '@' dibuang supaya tidak dianggap rumus saat CSV dibuka di spreadsheet.
    Kosong berarti anonim.
    """
    nama = re.sub(r"[^\w .\-]", "", str(nama or ""))[:20]
    nama = re.sub(r"\s+", " ", nama).strip().lstrip("-.=+@ ")
    return nama or "Anonim-" + secrets.token_hex(2)


ALFABET_ID = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"   # tanpa I, L, O, 0, 1 supaya tidak tertukar saat dibaca
POLA_ID = re.compile(r"YL-[A-HJKMNP-Z2-9]{6}")


def kode_baru():
    """ID pemain acak, mis. YL-K7M2QX."""
    return "YL-" + "".join(secrets.choice(ALFABET_ID) for _ in range(6))


def kode_valid(kode):
    return bool(POLA_ID.fullmatch(str(kode or "")))


def kode_akun(akun_id):
    """ID tetap untuk satu akun (sama di semua perangkat). Diturunkan dengan HMAC dari rahasia server di
    linux/data/id.key (izin 600), jadi tidak bisa ditebak dari nomor akun."""
    import hmac
    os.makedirs(DATA_DIR, exist_ok=True)
    FILE_KUNCI_ID = os.path.join(DATA_DIR, "id.key")
    if not os.path.exists(FILE_KUNCI_ID):
        try:
            fd = os.open(FILE_KUNCI_ID, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as f:
                f.write(secrets.token_hex(32))
        except FileExistsError:
            pass
    with open(FILE_KUNCI_ID, encoding="utf-8") as f:
        rahasia = f.read().strip().encode()
    h = hmac.new(rahasia, f"akun:{int(akun_id)}".encode(), hashlib.sha256).digest()
    return "YL-" + "".join(ALFABET_ID[b % len(ALFABET_ID)] for b in h[:6])


def _berkas(jenis):
    """(file CSV, file kunci) untuk papan yang diminta."""
    if jenis == "firewall":
        dasar = os.path.join(DATA_DIR, NAMA_FILE_FIREWALL)
        return dasar, dasar[:-4] + ".lock"
    return FILE, FILE_KUNCI


def siapkan(jenis="detektif"):
    file, _ = _berkas(jenis)
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        os.chmod(DATA_DIR, 0o700)   # sama seperti: chmod 700 linux/data
    except OSError:
        pass
    if not os.path.exists(file):
        with open(file, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(KOLOM)
    try:
        os.chmod(file, 0o600)       # sama seperti: chmod 600 linux/data/papan-skor.csv
    except OSError:
        pass


@contextmanager
def _kunci(eksklusif, jenis="detektif"):
    """Kunci file terpisah supaya beberapa proses (worker gunicorn) tidak menulis bersamaan."""
    siapkan(jenis)
    fd = os.open(_berkas(jenis)[1], os.O_RDWR | os.O_CREAT, 0o600)
    try:
        if fcntl:
            fcntl.flock(fd, fcntl.LOCK_EX if eksklusif else fcntl.LOCK_SH)
        yield
    finally:
        os.close(fd)  # menutup file juga melepas kunci


def _baca(jenis="detektif"):
    baris = []
    with open(_berkas(jenis)[0], "r", encoding="utf-8", newline="") as f:
        isi = list(csv.DictReader(f))
    for i, r in enumerate(isi):
        try:
            detik = r.get("detik")   # skor lama (sebelum ada kolom detik) tidak punya catatan waktu
            baris.append({"tanggal": r["tanggal"], "nama": r["nama"], "skor": int(r["skor"]),
                          "benar": int(r["benar"]), "total": int(r["total"]), "level": r["level"],
                          "detik": int(detik) if detik not in (None, "") else None, "baris": i})
        except (KeyError, TypeError, ValueError):
            continue  # baris rusak dilewati
    return baris


def _kunci_urut(r):
    """Skor tertinggi dulu; kalau sama, waktu pengerjaan tercepat. Skor lama tanpa catatan waktu
    ditaruh di belakang skor lain yang sama besar."""
    return (-r["skor"], r["detik"] if r["detik"] is not None else float("inf"), -r["benar"], r["tanggal"])


def _urut(baris):
    return sorted(baris, key=_kunci_urut)


def _kepala_lama(jenis):
    """True kalau file masih berkepala lama (belum ada kolom detik)."""
    with open(_berkas(jenis)[0], "r", encoding="utf-8", newline="") as f:
        return next(csv.reader(f), []) != KOLOM


def tambah(nama, skor, benar, total, level, jenis="detektif", detik=None):
    """Tambahkan satu skor. detik = total waktu pengerjaan (None kalau tidak diketahui).
    Mengembalikan (nama yang tersimpan, peringkat)."""
    nama = bersihkan_nama(nama)
    data = {"tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"), "nama": nama, "skor": int(skor),
            "benar": int(benar), "total": int(total), "level": str(level)[:10],
            "detik": None if detik is None else max(0, int(detik))}
    with _kunci(eksklusif=True, jenis=jenis):   # satu penulis dalam satu waktu
        semua = _baca(jenis)
        if _kepala_lama(jenis):   # file dari versi sebelum ada kolom detik: tambahkan kolomnya dulu
            _rapikan(semua, jenis)
        with open(_berkas(jenis)[0], "a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(["" if data[k] is None else data[k] for k in KOLOM])
        semua.append(data)
        if len(semua) > BATAS_BARIS:
            _rapikan(_urut(semua)[:SISA_RAPI], jenis)
    terbaik = {}   # satu ID satu peringkat: yang dihitung skor terbaiknya
    for r in semua:
        k = _kunci_urut(r)
        if r["nama"] not in terbaik or k < terbaik[r["nama"]]:
            terbaik[r["nama"]] = k
    peringkat = 1 + sum(1 for n, k in terbaik.items() if n != nama and k < terbaik[nama])
    return nama, peringkat


def _rapikan(baris, jenis="detektif"):
    """Tulis ulang file dengan baris yang tersisa (lewat file sementara, lalu os.replace)."""
    file = _berkas(jenis)[0]
    sementara = file + ".baru"
    fd = os.open(sementara, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(KOLOM)
        for r in baris:
            w.writerow(["" if r.get(k) is None else r[k] for k in KOLOM])
    os.replace(sementara, file)


def teratas(n=10, jenis="detektif", unik=True):
    """n skor teratas. unik=True (papan publik): tiap ID tampil sekali dengan skor terbaiknya.
    unik=False (panel admin): semua baris, supaya admin bisa menghapus baris mana pun."""
    with _kunci(eksklusif=False, jenis=jenis):
        urut = _urut(_baca(jenis))
    if unik:
        lihat, tunggal = set(), []
        for r in urut:
            if r["nama"] not in lihat:
                lihat.add(r["nama"])
                tunggal.append(r)
        urut = tunggal
    baris = urut[:n]
    for i, r in enumerate(baris, 1):
        r["peringkat"] = i
    return baris


# ---------- Khusus admin ----------

def anonimkan(jenis="detektif"):
    """Ganti setiap nama lama (yang diketik pemain, atau Anonim-xxxx) dengan ID pemain. Nama yang sama mendapat
    ID yang sama. Mengembalikan jumlah baris yang diubah. Jalankan sekali setelah memperbarui aplikasi:
    python3 -c "from linux import papan_skor as p; print(p.anonimkan())" """
    with _kunci(eksklusif=True, jenis=jenis):
        semua = _baca(jenis)
        peta, diubah = {}, 0
        for r in semua:
            if not kode_valid(r["nama"]):
                if r["nama"] not in peta:
                    peta[r["nama"]] = kode_baru()
                r["nama"] = peta[r["nama"]]
                diubah += 1
        if diubah:
            cadangkan(jenis)
            _rapikan(semua, jenis)
    return diubah


def cadangkan(jenis="detektif"):
    """Buat cadangan tar.gz bertanggal + file sha256 di linux/data/cadangan (izin 600).
    Sama seperti: bash linux/skrip/papan-skor.sh cadang. Mengembalikan nama file cadangan."""
    file = _berkas(jenis)[0]
    folder = os.path.join(DATA_DIR, "cadangan")
    os.makedirs(folder, exist_ok=True)
    os.chmod(folder, 0o700)
    nama = f"{os.path.basename(file)[:-4]}-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.tar.gz"
    jalur = os.path.join(folder, nama)
    fd = os.open(jalur, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f, tarfile.open(fileobj=f, mode="w:gz") as tar:
        tar.add(file, arcname=os.path.basename(file))
    with open(jalur, "rb") as f:
        hash_ = hashlib.sha256(f.read()).hexdigest()
    fd = os.open(jalur + ".sha256", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(f"{hash_}  {nama}\n")
    return nama


def reset(jenis="detektif"):
    """Cadangkan dulu, lalu kosongkan papan skor. Mengembalikan nama file cadangan."""
    with _kunci(eksklusif=True, jenis=jenis):
        nama = cadangkan(jenis)
        _rapikan([], jenis)
    return nama


def hapus(jenis, nomor_baris, nama, skor):
    """Hapus satu baris skor. nama dan skor ikut dicocokkan supaya baris yang salah tidak terhapus
    kalau file berubah di antara membuka halaman admin dan menekan tombol hapus."""
    with _kunci(eksklusif=True, jenis=jenis):
        semua = _baca(jenis)
        cocok = [r for r in semua if r["baris"] == nomor_baris and r["nama"] == nama and r["skor"] == skor]
        if not cocok:
            return False
        _rapikan([r for r in semua if r["baris"] != nomor_baris], jenis)
    return True


def jumlah(jenis="detektif"):
    with _kunci(eksklusif=False, jenis=jenis):
        return len(_baca(jenis))
