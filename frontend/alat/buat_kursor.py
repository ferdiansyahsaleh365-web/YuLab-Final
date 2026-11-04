#!/usr/bin/env python3
"""Pembuat kursor YuLab (Tim Front End).

Jalankan:  python3 frontend/alat/buat_kursor.py
Hasil   :  frontend/static/img/kursor/*.svg

Tiga kursor, dipakai di style.css bagian 20:
  panah.svg   : kursor biasa di seluruh website (panah toska, garis tepi gelap).
  tangan.svg  : di atas tombol dan tautan (jari menunjuk), supaya jelas mana yang bisa diklik.
  periksa.svg : kaca pembesar di bagian yang bisa diperiksa (game Detektif Website dan latihan alamat di beranda).

Ukuran 32 x 32 piksel, batas aman supaya kursor tampil di semua browser.
Garis tepi gelap dan warna toska membuat kursor tetap terlihat di tema gelap maupun terang.
File PNG cadangan (untuk browser yang tidak menampilkan kursor SVG) diekspor dari SVG ini,
misalnya: inkscape panah.svg -o panah.png  (ukuran 32 x 32).

Kalau bentuk kursor diubah, cek juga titik kliknya (hotspot) di style.css bagian 20:
  panah 3 2   (ujung panah)    tangan 13 2   (ujung jari)    periksa 13 13   (tengah lensa)
"""
import os

KELUAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "img", "kursor")

TEAL = "#2dd4bf"   # sama dengan --aksen di style.css
TINTA = "#081416"  # sama dengan --bg tema gelap

AWAL = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'


def panah():
    """Panah klasik dengan sudut membulat, mirip garis logo YuLab."""
    titik = "M3 2 L3 24 L8.5 19 L12.5 28 L16.5 26.2 L12.6 17.5 L20 17.5 Z"
    return (AWAL +
            f'<path d="{titik}" fill="{TEAL}" stroke="{TINTA}" stroke-width="1.6" stroke-linejoin="round"/>'
            '</svg>')


def tangan():
    """Tangan menunjuk dari beberapa kotak membulat.
    Digambar dua kali: dulu garis tepi gelap yang tebal, lalu isian toska di atasnya,
    supaya bentuknya menyatu tanpa garis di tengah."""
    bentuk = [
        '<rect x="10.5" y="2" width="5" height="16" rx="2.5"/>',                     # telunjuk
        '<rect x="15" y="10" width="4.5" height="9" rx="2.2"/>',                     # jari tengah
        '<rect x="19" y="11.5" width="4.5" height="8" rx="2.2"/>',                   # jari manis
        '<rect x="23" y="13.5" width="4" height="7" rx="2"/>',                       # kelingking
        '<rect x="8" y="15" width="19" height="13" rx="5"/>',                        # telapak
        '<rect x="4" y="16" width="8" height="4.4" rx="2.2" transform="rotate(30 8 18)"/>',  # jempol
    ]
    isi = "".join(bentuk)
    sela = "".join(f'<path d="M{x} {y1} V{y2}"/>' for x, y1, y2 in [(15.2, 12, 17), (19.2, 13, 17.5), (23.2, 15, 18)])
    return (AWAL +
            f'<g fill="{TINTA}" stroke="{TINTA}" stroke-width="2.6" stroke-linejoin="round">{isi}</g>'
            f'<g fill="{TEAL}">{isi}</g>'
            f'<g stroke="{TINTA}" stroke-width="1" stroke-linecap="round">{sela}</g>'
            '</svg>')


def periksa():
    """Kaca pembesar: lensa bulat dan gagang, titik klik di tengah lensa."""
    return (AWAL +
            f'<g fill="none" stroke-linecap="round">'
            f'<line x1="19" y1="19" x2="28" y2="28" stroke="{TINTA}" stroke-width="7"/>'
            f'<circle cx="13" cy="13" r="8" stroke="{TINTA}" stroke-width="6.5"/>'
            f'<line x1="19" y1="19" x2="28" y2="28" stroke="{TEAL}" stroke-width="4"/>'
            f'<circle cx="13" cy="13" r="8" stroke="{TEAL}" stroke-width="3.5" fill="{TEAL}" fill-opacity=".15"/>'
            '</g></svg>')


def main():
    os.makedirs(KELUAR, exist_ok=True)
    for nama, buat in (("panah", panah), ("tangan", tangan), ("periksa", periksa)):
        with open(os.path.join(KELUAR, nama + ".svg"), "w", encoding="utf-8") as f:
            f.write(buat() + "\n")
        print("dibuat:", nama + ".svg")


if __name__ == "__main__":
    main()
