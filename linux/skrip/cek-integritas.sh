#!/usr/bin/env bash
# Cek integritas file materi, kuis, isi game (kunci jawaban), dan kode dengan sha256sum.
#   bash linux/skrip/cek-integritas.sh simpan    -> simpan hash sekarang
#   bash linux/skrip/cek-integritas.sh           -> bandingkan dengan hash tersimpan
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
DAFTAR=$(ls backend/*.py ide/*.py ide/materi/*.py ide/kuis/*.py ide/game/*.py linux/*.py run.py)
HASIL="linux/logs/checksums.sha256"
if [ "${1:-}" = "simpan" ]; then
  sha256sum $DAFTAR > "$HASIL"; chmod 600 "$HASIL"
  echo "[OK] $(wc -l < "$HASIL") hash disimpan di $HASIL"
else
  [ -f "$HASIL" ] || { echo "Belum ada hash. Jalankan: bash linux/skrip/cek-integritas.sh simpan"; exit 1; }
  sha256sum -c "$HASIL" --quiet && echo "[OK] Semua file sesuai hash." || { echo "[GAGAL] Ada file yang berubah."; exit 1; }
fi
