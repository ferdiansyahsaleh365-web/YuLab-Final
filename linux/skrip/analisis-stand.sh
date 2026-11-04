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
echo "--- Pengunjung ---"
echo "Pengunjung (ID unik)     : $(awk -F ' [|] ' 'NF >= 3 {print $2}' "$LOG" | sort -u | wc -l)"
echo
echo "--- Penilaian kejelasan di akhir game (1 sampai 5) ---"
echo "Jumlah penilaian         : $(ambil_angka penilaian kejelasan | wc -l)"
echo "Rata-rata kejelasan      : $(ambil_angka penilaian kejelasan | rata)"
echo
echo "--- Masukan pengunjung (menu Masukan, 1 sampai 5 bintang) ---"
echo "Masukan dikirim          : $(ambil_angka masukan bintang | wc -l)"
echo "Rata-rata bintang        : $(ambil_angka masukan bintang | rata)"
echo "Bagian yang paling sering dinilai:"
awk -F ' [|] ' '$3 == "masukan" && match($4, /bagian=[a-z]+/) {
    print substr($4, RSTART + 7, RLENGTH - 7)
  }' "$LOG" | sort | uniq -c | sort -rn | awk '{printf "  %-16s %d kali\n", $2, $1}'
echo "(Isi saran tidak ada di log. Baca di panel admin atau linux/data/masukan.csv)"
echo
echo "--- Game Detektif Website ---"
echo "Permainan dimulai        : $(grep -cF '| game-mulai |' "$LOG")"
echo "Permainan selesai        : $(grep -cF '| game-selesai |' "$LOG")"
echo "Rata-rata skor akhir     : $(ambil_angka game-selesai skor | rata)"
echo "Kasus dijawab            : $(grep -cF '| game-jawab |' "$LOG")"
echo "Keputusan tepat          : $(grep -F '| game-jawab |' "$LOG" | grep -cF 'tepat=1')"
echo "Salah jenis (nyaris)     : $(grep -F '| game-jawab |' "$LOG" | grep -cF 'nyaris=1')"
echo "Kasus yang memakai alat  : $(grep -F '| game-jawab |' "$LOG" | grep -cF 'alat=1')"
# detail log: bukti=3/6 artinya 3 dari 6 bukti ditandai, alasan=2 artinya 2 di antaranya dengan alasan yang tepat
awk -F ' [|] ' '$3 == "game-jawab" && match($4, /bukti=[0-9]+\/[0-9]+/) {
    split(substr($4, RSTART + 6, RLENGTH - 6), b, "/"); ketemu += b[1]; total += b[2]
    if (match($4, /alasan=[0-9]+/)) tepat += substr($4, RSTART + 7, RLENGTH - 7)
  } END {
    if (total) printf "Bukti ditemukan          : %d dari %d (%.0f%%)\n", ketemu, total, 100 * ketemu / total
    if (ketemu) printf "Alasannya tepat          : %d dari %d (%.0f%%)\n", tepat, ketemu, 100 * tepat / ketemu
  }' "$LOG"
echo "Kasus yang paling sering bikin tertipu:"
awk -F ' [|] ' '$3 == "game-jawab" && $4 ~ /tepat=0/ && $4 !~ /nyaris=1/ && match($4, /id=[^ ]+/) {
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
