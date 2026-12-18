#!/usr/bin/env bash
# Setup lingkungan Linux YuLab (Tim Spesialis Linux).
# Jalankan dari folder utama:  bash linux/skrip/setup.sh
# Yang dilakukan: siapkan folder log, batasi izin, siapkan file API key, beri izin eksekusi skrip.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

mkdir -p linux/logs linux/data config frontend/static/uploads
for papan in papan-skor papan-firewall; do   # papan skor Detektif Website dan Human Firewall
  [ -f "linux/data/$papan.csv" ] || printf 'tanggal,nama,skor,benar,total,level,detik\n' > "linux/data/$papan.csv"
  chmod 600 "linux/data/$papan.csv"
done
chmod 700 linux/data                 # papan skor game: hanya pemilik
touch linux/logs/aktivitas.log
chmod 700 linux/logs                 # hanya pemilik yang boleh masuk folder log
chmod 600 linux/logs/aktivitas.log   # hanya pemilik yang boleh baca/tulis log

if [ ! -f config/apikey.env ]; then
  cp config/apikey.contoh.env config/apikey.env
  echo "[INFO] config/apikey.env dibuat dari contoh. Isi key-nya (atau jalankan linux/skrip/atur-apikey.sh)."
fi
chmod 700 config
chmod 600 config/apikey.env          # file berisi rahasia

[ -f config/admin.env ] && chmod 600 config/admin.env
[ -f config/admin.env ] || echo "[INFO] Password admin belum diatur. Jalankan: bash linux/skrip/atur-admin.sh"

chmod 750 linux/skrip/*.sh
echo "[OK] Setup selesai. Izin saat ini:"
ls -ld config linux/logs linux/data
ls -l config/apikey.env linux/logs/aktivitas.log linux/data/papan-skor.csv linux/data/papan-firewall.csv
