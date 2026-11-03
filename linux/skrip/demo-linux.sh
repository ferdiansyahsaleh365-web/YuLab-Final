#!/usr/bin/env bash
# Skrip demo untuk presentasi Linux: menampilkan izin, log, filter, dan hash.
#   bash linux/skrip/demo-linux.sh
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
jalan() { echo; echo "\$ $*"; "$@" 2>&1 || true; }

echo "=== 1. Izin file rahasia dan log (hanya pemilik) ==="
jalan ls -l config/apikey.env linux/logs/aktivitas.log
jalan stat -c '%A %U:%G %n' config/apikey.env linux/logs/aktivitas.log
echo; echo "=== 2. Pengguna dan proses ==="
jalan id
jalan sh -c 'ps aux | grep "[r]un.py" | head -3'
echo; echo "=== 3. Membaca dan memfilter log aktivitas ==="
jalan tail -n 5 linux/logs/aktivitas.log
jalan sh -c 'grep -c "game-jawab" linux/logs/aktivitas.log'
jalan sh -c 'grep -E "virustotal|whois" linux/logs/aktivitas.log | tail -n 3'
echo; echo "=== 4. Integritas dengan sha256sum ==="
jalan sha256sum linux/logs/aktivitas.log
jalan bash linux/skrip/cek-integritas.sh
echo; echo "=== 5. Papan skor game: izin, sort, dan cadangan ==="
jalan stat -c '%A %U:%G %n' linux/data linux/data/papan-skor.csv
jalan bash linux/skrip/papan-skor.sh top 5
echo; echo "=== 6. Pastikan API key tidak bocor ke log ==="
jalan sh -c 'grep -ci "apikey\|api_key" linux/logs/aktivitas.log'
