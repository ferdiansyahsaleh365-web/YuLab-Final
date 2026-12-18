#!/usr/bin/env bash
# Kelola papan skor game (Tim Spesialis Linux). Ada dua papan: detektif (bawaan) dan firewall.
#   bash linux/skrip/papan-skor.sh                     tampilkan 10 skor tertinggi Detektif Website
#   bash linux/skrip/papan-skor.sh top 20              tampilkan 20 skor tertinggi
#   bash linux/skrip/papan-skor.sh top 10 firewall     papan skor Human Firewall Challenge
#   bash linux/skrip/papan-skor.sh cadang [firewall]   buat cadangan tar.gz bertanggal (izin 600) + sha256
#   bash linux/skrip/papan-skor.sh reset [firewall]    cadangkan dulu, lalu kosongkan papan skor (misalnya sebelum stand)
# Admin website juga bisa me-reset papan skor dari halaman /admin (cadangan tetap dibuat otomatis).
# Di server, jalankan sebagai user aplikasi supaya izin file tetap benar, contoh:
#   sudo -u yulab bash /opt/yulab/app/linux/skrip/papan-skor.sh reset
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DATA="$ROOT/linux/data"
case "${1:-top}" in top) JENIS="${3:-detektif}" ;; *) JENIS="${2:-detektif}" ;; esac
case "$JENIS" in
  detektif) NAMA="papan-skor" ;;
  firewall) NAMA="papan-firewall" ;;
  *) echo "Jenis papan harus detektif atau firewall." >&2; exit 1 ;;
esac
FILE="$DATA/$NAMA.csv"
KUNCI="$DATA/$NAMA.lock"
CADANGAN="$DATA/cadangan"
KEPALA="tanggal,nama,skor,benar,total,level,detik"
export LC_ALL=C
umask 077   # file dan folder baru hanya untuk pemilik

siapkan() {
  mkdir -p "$DATA"
  chmod 700 "$DATA"
  [ -f "$FILE" ] || printf '%s\n' "$KEPALA" > "$FILE"
  chmod 600 "$FILE"
}

teratas() {
  local n="${1:-10}"
  case "$n" in ''|*[!0-9]*) echo "Jumlah harus angka, contoh: top 20" >&2; exit 1 ;; esac
  if [ ! -r "$FILE" ] || [ "$(wc -l < "$FILE")" -le 1 ]; then
    echo "Papan skor masih kosong."
    return
  fi
  printf '%-10s %6s  %-6s %-9s %-7s %s\n' "Peringkat" "Skor" "Tepat" "Level" "Waktu" "Nama"
  # kolom: 1 tanggal, 2 nama, 3 skor, 4 benar, 5 total, 6 level, 7 detik (total waktu pengerjaan)
  # urutan: skor tertinggi dulu, lalu waktu tercepat. Skor lama tanpa catatan waktu dianggap paling lambat.
  tail -n +2 "$FILE" |
    awk -F, 'BEGIN { OFS = "," } { sub(/\r$/, ""); if ($7 == "") $7 = 999999; print }' |   # CSV dari Python berakhiran CRLF
    sort -t, -k3,3nr -k7,7n -k4,4nr | head -n "$n" |
    awk -F, '{ w = ($7 == 999999) ? "-" : sprintf("%d:%02d", int($7 / 60), $7 % 60)
               printf "%-10d %6d  %s/%-4s %-9s %-7s %s\n", NR, $3, $4, $5, $6, w, $2 }'
}

cadang() {
  siapkan
  mkdir -p "$CADANGAN"
  chmod 700 "$CADANGAN"
  local nama="$NAMA-$(date +%Y%m%d-%H%M%S).tar.gz"
  tar -czf "$CADANGAN/$nama" -C "$DATA" "$NAMA.csv"
  chmod 600 "$CADANGAN/$nama"
  (cd "$CADANGAN" && sha256sum "$nama" > "$nama.sha256" && chmod 600 "$nama.sha256")
  echo "[OK] Cadangan: linux/data/cadangan/$nama"
  echo "     Cek keutuhan nanti dengan: (cd linux/data/cadangan && sha256sum -c $nama.sha256)"
}

case "${1:-top}" in
  top)
    teratas "${2:-10}"
    ;;
  cadang)
    siapkan
    exec 9>"$KUNCI"; flock 9          # tunggu sampai aplikasi selesai menulis
    cadang
    ;;
  reset)
    siapkan
    exec 9>"$KUNCI"; flock 9
    cadang
    printf '%s\n' "$KEPALA" > "$FILE"
    chmod 600 "$FILE"
    echo "[OK] Papan skor dikosongkan."
    ;;
  *)
    echo "Pemakaian: bash linux/skrip/papan-skor.sh [top [n] [firewall] | cadang [firewall] | reset [firewall]]" >&2
    exit 1
    ;;
esac
