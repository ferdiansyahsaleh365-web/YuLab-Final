#!/usr/bin/env bash
# Mengisi API key ke file config/apikey.env tanpa menampilkan key di layar.
# Jalankan dari folder utama:  bash linux/skrip/atur-apikey.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FILE="$ROOT/config/apikey.env"
umask 077                                  # file baru otomatis hanya bisa dibaca pemilik
[ -f "$FILE" ] || cp "$ROOT/config/apikey.contoh.env" "$FILE"

isi() {  # $1 = nama variabel, $2 = label
  read -r -s -p "$2 (kosongkan untuk melewati): " nilai; echo
  [ -z "$nilai" ] && return
  if [[ ! "$nilai" =~ ^[A-Za-z0-9_-]{16,128}$ ]]; then
    echo "  Format key tidak valid (16-128 huruf, angka, _ atau -). Dilewati."; return
  fi
  if grep -q "^$1=" "$FILE"; then sed -i "s|^$1=.*|$1=$nilai|" "$FILE"; else echo "$1=$nilai" >> "$FILE"; fi
  echo "  $1 tersimpan."
}

isi VT_API_KEY "API key VirusTotal"
isi WHOIS_API_KEY "API key WhoisXML"
chmod 600 "$FILE"
echo "Izin file:"; ls -l "$FILE"
