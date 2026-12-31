# backend/akun.py
# Tim Back End: akun pemain (OPSIONAL). Pemain tetap bisa main tanpa login; akun hanya untuk tampil dengan
# nama yang sama di papan skor dari perangkat mana pun.
#
# Dua cara masuk:
#   1. username + password  : password disimpan sebagai hash (werkzeug, scrypt), tidak pernah sebagai teks biasa
#   2. Google (OpenID Connect): hanya meminta scope "openid", jadi yang tersimpan cuma ID akun Google (sub).
#      Email dan nama asli Google TIDAK diminta dan TIDAK disimpan.
#
# Data disimpan di SQLite: linux/data/akun.db (folder 700, file 600, tidak ikut Git).
# Nama tampilan (dipakai di papan skor yang publik) dibuat acak "Pemain-xxxx" untuk akun Google, dan bisa
# diganti pemain. Disaring oleh papan_skor.bersihkan_nama seperti nama papan skor biasa.

import json
import os
import re
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from linux import papan_skor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_DB = os.path.join(ROOT, "linux", "data", "akun.db")

POLA_USERNAME = re.compile(r"[a-z0-9_]{3,20}")
PASSWORD_MIN, PASSWORD_MAKS = 8, 128
# hash palsu: dipakai supaya waktu proses sama baik username-nya ada maupun tidak (tidak membocorkan siapa yang terdaftar)
_HASH_PALSU = generate_password_hash(secrets.token_hex(8))


def _buka():
    os.makedirs(os.path.dirname(FILE_DB), mode=0o700, exist_ok=True)
    baru = not os.path.exists(FILE_DB)
    db = sqlite3.connect(FILE_DB, timeout=10)
    db.row_factory = sqlite3.Row
    if baru:
        try:
            os.chmod(FILE_DB, 0o600)
        except OSError:
            pass
    db.execute("""CREATE TABLE IF NOT EXISTS akun (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        google_sub TEXT UNIQUE,
        nama TEXT NOT NULL,
        dibuat TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS riwayat (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        akun_id INTEGER NOT NULL,
        level TEXT NOT NULL,
        skor INTEGER NOT NULL,
        persen INTEGER NOT NULL,
        jenis TEXT NOT NULL,
        dibuat TEXT NOT NULL)""")
    return db


def rapikan_username(teks):
    return str(teks or "").strip().lower()


def ambil(akun_id):
    """Akun {id, nama} atau None kalau tidak ada."""
    if not isinstance(akun_id, int):
        return None
    with closing(_buka()) as db:
        r = db.execute("SELECT id, nama FROM akun WHERE id = ?", (akun_id,)).fetchone()
    return {"id": r["id"], "nama": r["nama"]} if r else None


def daftar(username, password, nama=""):
    """Buat akun username+password. Mengembalikan (akun, galat): salah satunya None."""
    username = rapikan_username(username)
    if not POLA_USERNAME.fullmatch(username):
        return None, "Username 3 sampai 20 karakter: huruf kecil, angka, atau garis bawah (_)."
    password = str(password or "")
    if not PASSWORD_MIN <= len(password) <= PASSWORD_MAKS:
        return None, f"Password minimal {PASSWORD_MIN} karakter (maksimal {PASSWORD_MAKS})."
    tampil = papan_skor.bersihkan_nama(nama) if str(nama or "").strip() else username
    try:
        with closing(_buka()) as db, db:
            cur = db.execute("INSERT INTO akun (username, password_hash, nama, dibuat) VALUES (?, ?, ?, ?)",
                             (username, generate_password_hash(password), tampil, datetime.now().strftime("%Y-%m-%d %H:%M")))
            return {"id": cur.lastrowid, "nama": tampil}, None
    except sqlite3.IntegrityError:
        return None, "Username itu sudah dipakai. Coba yang lain."


def cek_login(username, password):
    """Akun kalau username dan password cocok, kalau tidak None. Akun yang hanya punya Google tidak bisa masuk lewat sini."""
    username = rapikan_username(username)[:20]
    with closing(_buka()) as db:
        r = db.execute("SELECT id, nama, password_hash FROM akun WHERE username = ?", (username,)).fetchone()
    h = r["password_hash"] if r and r["password_hash"] else _HASH_PALSU
    try:
        cocok = check_password_hash(h, str(password or "")[:PASSWORD_MAKS])
    except (ValueError, TypeError):
        cocok = False
    return {"id": r["id"], "nama": r["nama"]} if r and r["password_hash"] and cocok else None


def masuk_google(sub):
    """Akun milik ID Google ini; dibuat otomatis kalau baru pertama kali masuk."""
    sub = str(sub or "")
    if not sub:
        return None
    with closing(_buka()) as db, db:
        r = db.execute("SELECT id, nama FROM akun WHERE google_sub = ?", (sub,)).fetchone()
        if r:
            return {"id": r["id"], "nama": r["nama"]}
        nama = "Pemain-" + secrets.token_hex(2)
        cur = db.execute("INSERT INTO akun (google_sub, nama, dibuat) VALUES (?, ?, ?)",
                         (sub, nama, datetime.now().strftime("%Y-%m-%d %H:%M")))
        return {"id": cur.lastrowid, "nama": nama}


def ganti_nama(akun_id, nama):
    """Ganti nama tampilan. Mengembalikan nama yang tersimpan (sudah disaring) atau None kalau akun tidak ada."""
    if not str(nama or "").strip():
        return None
    bersih = papan_skor.bersihkan_nama(nama)
    with closing(_buka()) as db, db:
        n = db.execute("UPDATE akun SET nama = ? WHERE id = ?", (bersih, akun_id)).rowcount
    return bersih if n else None


# ---------- Riwayat permainan (untuk halaman Akunku) ----------

def simpan_riwayat(akun_id, level, skor, persen, jenis):
    """Catat satu permainan yang sudah selesai. jenis: {jenis tanda: [ketemu, muncul]}."""
    with closing(_buka()) as db, db:
        db.execute("INSERT INTO riwayat (akun_id, level, skor, persen, jenis, dibuat) VALUES (?, ?, ?, ?, ?, ?)",
                   (akun_id, str(level)[:10], int(skor), int(persen), json.dumps(jenis),
                    datetime.now().strftime("%Y-%m-%d %H:%M")))


def statistik(akun_id):
    """{main, skor_terbaik, persen_terbaik, jenis: {jenis: [ketemu, muncul]}} dari semua permainan akun ini."""
    with closing(_buka()) as db:
        baris = db.execute("SELECT skor, persen, jenis FROM riwayat WHERE akun_id = ?", (akun_id,)).fetchall()
    total = {}
    for r in baris:
        for nama, (ketemu, muncul) in json.loads(r["jenis"]).items():
            angka = total.setdefault(nama, [0, 0])
            angka[0] += ketemu
            angka[1] += muncul
    return {"main": len(baris), "skor_terbaik": max((r["skor"] for r in baris), default=0),
            "persen_terbaik": max((r["persen"] for r in baris), default=0), "jenis": total}


def hapus_riwayat(akun_id):
    with closing(_buka()) as db, db:
        db.execute("DELETE FROM riwayat WHERE akun_id = ?", (akun_id,))
