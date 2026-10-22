#!/usr/bin/env bash
# Ringkasan hasil stand dari log aktivitas anonim, memakai grep, awk, sort, dan uniq.
#   bash linux/skrip/analisis-stand.sh                 (memakai linux/logs/aktivitas.log)
#   bash linux/skrip/analisis-stand.sh /jalur/log      (memakai file log lain)
# Format baris log:  waktu | id-acak | aksi | detail   (log tidak berisi nama atau teks pengunjung)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
LOG="${1:-$ROOT/linux/logs/aktivitas.log}"
export LC_ALL=C

if [ ! -r "$LOG" ]; then
  echo "Log tidak bisa dibaca: $LOG" >&2
  exit 1
fi

# ambil_angka AKSI KUNCI : cetak nilai angka KUNC=... dari semua baris AKSI (satu per baris)
ambil_angka() {
  awk -F ' [|] ' -v aksi="$1" -v kunci="$2" '
    $3 == aksi && match($4, kunci "=-?[0-9]+") {
      v = substr($4, RSTART + length(kunci) + 1, RLENGTH - length(kunci) - 1); print v
    }' "$LOG"
}
# rata-rata dari angka di stdin
rata() { awk '{s += $1; n++} END { if (n) printf "%.1f", s / n; else printf "-" }'; }

echo "=== Ringkasan stand YuLab ==="
echo "File log      : $LOG"
echo "Baris log     : $(wc -l < "$LOG")"
echo
echo "--- Pengunjung dan kuis awal ---"
echo "Kuis awal selesai        : $(grep -cF '| kuis-awal |' "$LOG")"
echo "Pengunjung (ID unik)     : $(grep -F '| kuis-awal |' "$LOG" | awk -F ' [|] ' '{print $2}' | sort -u | wc -l)"
echo "Rata-rata skor awal      : $(ambil_angka kuis-awal skor | rata)"
echo "Rata-rata waktu (detik)  : $(ambil_angka kuis-awal durasi | rata)"
echo
echo "--- Bab yang paling sering lemah (skor awal di bawah 50%) ---"
awk -F ' [|] ' '$3 == "kuis-awal" && match($4, /lemah=[^ ]+/) {
    n = split(substr($4, RSTART + 6, RLENGTH - 6), a, ",")
    for (i = 1; i <= n; i++) if (a[i] != "-") print a[i]
  }' "$LOG" | sort | uniq -c | sort -rn | awk '{printf "  %-12s %d pengunjung\n", $2, $1}'
echo
echo "--- Peningkatan setelah belajar (kuis ulang bab) ---"
echo "Kuis ulang dikerjakan    : $(ambil_angka kuis-bab selisih | wc -l)"
echo "Rata-rata peningkatan    : $(ambil_angka kuis-bab selisih | rata) poin"
echo "Yang skornya naik        : $(ambil_angka kuis-bab selisih | awk '$1 > 0' | wc -l)"
echo
echo "--- Penilaian kejelasan (1 sampai 5) ---"
echo "Jumlah penilaian         : $(ambil_angka penilaian kejelasan | wc -l)"
echo "Rata-rata kejelasan      : $(ambil_angka penilaian kejelasan | rata)"
echo
echo "--- Game Detektif Website ---"
echo "Permainan dimulai        : $(grep -cF '| game-mulai |' "$LOG")"
echo "Permainan selesai        : $(grep -cF '| game-selesai |' "$LOG")"
echo "Rata-rata skor akhir     : $(ambil_angka game-selesai skor | rata)"
echo "Rata-rata petunjuk dibuka: $(ambil_angka game-jawab petunjuk | rata) per teka-teki"
echo "Teka-teki paling sering keliru:"
awk -F ' [|] ' '$3 == "game-jawab" && $4 ~ /tepat=0/ && match($4, /id=[^ ]+/) {
    print substr($4, RSTART + 3, RLENGTH - 3)
  }' "$LOG" | sort | uniq -c | sort -rn | head -n 3 | awk '{printf "  %-16s %d kali\n", $2, $1}'
echo
echo "--- Game Human Firewall Challenge ---"
echo "Level dimulai            : $(grep -cF '| fw-mulai |' "$LOG")"
echo "Level lulus              : $(grep -F '| fw-selesai |' "$LOG" | grep -cF 'lulus=1')"
echo "Bos deepfake dikalahkan  : $(grep -F '| fw-selesai |' "$LOG" | grep -F 'level=bos' | grep -cF 'lulus=1')"
echo "Jawaban lewat waktu      : $(grep -F '| fw-jawab |' "$LOG" | grep -cF 'telat=1')"
awk -F ' [|] ' '$3 == "fw-jawab" && match($4, /detik=[0-9]+/) {
    n++; total += substr($4, RSTART + 6, RLENGTH - 6)
  } END { if (n) printf "Rata-rata waktu menjawab : %.1f detik (%d jawaban)\n", total / n, n }' "$LOG"
echo "Tokoh yang paling sering dipilih:"
awk -F ' [|] ' '$3 == "fw-mulai" && match($4, /tokoh=[a-z]+/) {
    print substr($4, RSTART + 6, RLENGTH - 6)
  }' "$LOG" | sort | uniq -c | sort -rn | awk '{printf "  %-16s %d kali\n", $2, $1}'
echo
echo "--- Penyalahgunaan Tools ---"
echo "Permintaan ditahan pembatas: $(grep -cF '| dibatasi' "$LOG")"
