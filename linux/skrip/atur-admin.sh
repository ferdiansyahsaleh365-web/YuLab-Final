#!/usr/bin/env bash
# Membuat atau mengganti password admin website (Tim Spesialis Linux).
# Password tidak pernah ditampilkan atau disimpan apa adanya: yang disimpan hanya hash PBKDF2-SHA256
# (600.000 putaran, garam acak) di config/admin.env dengan izin 600.
#   bash linux/skrip/atur-admin.sh
# Di server, jalankan sebagai user aplikasi supaya aplikasi bisa membaca file-nya, contoh:
#   sudo -u yulab bash /opt/yulab/app/linux/skrip/atur-admin.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FILE="$ROOT/config/admin.env"
umask 077                                  # file baru otomatis hanya bisa dibaca pemilik
mkdir -p "$ROOT/config"

read -r -s -p "Password admin baru (minimal 10 karakter): " p1; echo
read -r -s -p "Ulangi password: " p2; echo
if [ "$p1" != "$p2" ]; then echo "Password tidak sama. Tidak ada yang diubah."; exit 1; fi
if [ "${#p1}" -lt 10 ]; then echo "Password terlalu pendek (minimal 10 karakter)."; exit 1; fi

# Password dikirim lewat stdin (bukan argumen) supaya tidak terlihat di daftar proses (ps).
HASH=$(printf '%s' "$p1" | python3 -c '
import hashlib, secrets, sys
pw = sys.stdin.read()
garam = secrets.token_hex(8)
h = hashlib.pbkdf2_hmac("sha256", pw.encode(), garam.encode(), 600000).hex()
print(f"pbkdf2:sha256:600000${garam}${h}")
')
unset p1 p2

printf '# Hash password admin YuLab (dibuat oleh linux/skrip/atur-admin.sh). Jangan dibagikan.\nADMIN_HASH=%s\n' "$HASH" > "$FILE"
chmod 600 "$FILE"
echo "[OK] Password admin tersimpan sebagai hash. Login di /admin."
ls -l "$FILE"
