#!/usr/bin/env python3
"""Pembuat file logo YuLab "Jalur YL" (Tim Front End).

Jalankan:  python3 frontend/alat/buat_logo.py
Hasil   :  frontend/static/img/logo/*.svg

Makna logo: huruf Y dan L dibentuk dari satu garis sirkuit. Tiga titik bulatnya adalah simpul
jalur belajar YuLab: kuis awal, belajar, lalu kuis ulang.

Logo yang tampil di website tidak memakai file ini, tapi ditanam langsung lewat
frontend/templates/_logo.html supaya warnanya ikut tema gelap/terang. File di folder logo/
dipakai untuk keperluan lain: podcast, laporan, poster, dan media sosial.
File PNG dan favicon.ico dibuat dari SVG ini (diekspor lewat browser atau Inkscape).
"""
import os

KELUAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "img", "logo")

# Warna resmi logo (sama dengan --aksen di style.css)
TEAL = "#2dd4bf"       # aksen untuk latar gelap
TEAL_TUA = "#0d8075"   # aksen untuk latar terang
TINTA = "#081416"      # hitam kehijauan, juga latar ikon aplikasi
PUTIH = "#f2f7f6"

# Batas gambar logo lengkap: simbol di kiri, tulisan di kanan (satuan bebas, diskalakan SVG)
KOTAK_LOGO = "16 14 366 90"


def simbol(warna):
    """Simbol Jalur YL di kotak 120 x 120: satu garis membentuk Y dan L, tiga titik di ujungnya."""
    return (f'<path d="M28 26 L52 54 L76 26 M52 54 V92 H88" fill="none" stroke="{warna}" '
            f'stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<g fill="{warna}"><circle cx="28" cy="26" r="10"/><circle cx="76" cy="26" r="10"/>'
            f'<circle cx="92" cy="92" r="10"/></g>')


def tulisan(warna_yu, warna_lab):
    """Tulisan YuLab dari garis setebal 16 dengan ujung bulat, diletakkan di kanan simbol."""
    garis = 'fill="none" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"'
    yu = '<path d="M8 8 L34 50 L60 8 M34 50 V92 M88 44 V68 A24 24 0 0 0 136 68 V44 M136 68 V92"/>'
    lab = ('<path d="M168 8 V92 H212 M280 44 V92 M308 8 V92"/>'
           '<circle cx="256" cy="68" r="24"/><circle cx="332" cy="68" r="24"/>')
    return (f'<g transform="translate(154 29) scale(0.62)">'
            f'<g {garis} stroke="{warna_yu}">{yu}</g><g {garis} stroke="{warna_lab}">{lab}</g></g>')


def svg(kotak, isi):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{kotak}" role="img" aria-label="YuLab">{isi}</svg>\n'


def ikon_aplikasi(sudut):
    """Simbol di atas kotak gelap 512 x 512. sudut=0 untuk apple-touch-icon (iPhone membulatkan sendiri)."""
    return svg("0 0 512 512", f'<rect width="512" height="512" rx="{sudut}" fill="{TINTA}"/>'
                              f'<g transform="translate(76 76) scale(3)">{simbol(TEAL)}</g>')


FILE = {
    # logo lengkap, latar transparan
    "yulab-latar-gelap.svg": svg(KOTAK_LOGO, simbol(TEAL) + tulisan(PUTIH, TEAL)),
    "yulab-latar-terang.svg": svg(KOTAK_LOGO, simbol(TEAL_TUA) + tulisan(TINTA, TEAL_TUA)),
    "yulab-hitam.svg": svg(KOTAK_LOGO, simbol(TINTA) + tulisan(TINTA, TINTA)),
    "yulab-putih.svg": svg(KOTAK_LOGO, simbol("#ffffff") + tulisan("#ffffff", "#ffffff")),
    # simbol saja
    "yulab-simbol.svg": svg("16 14 88 90", simbol(TEAL)),
    # ikon aplikasi dan favicon
    "yulab-ikon.svg": ikon_aplikasi(112),
    "yulab-ikon-persegi.svg": ikon_aplikasi(0),
}

if __name__ == "__main__":
    os.makedirs(KELUAR, exist_ok=True)
    for nama, isi in FILE.items():
        with open(os.path.join(KELUAR, nama), "w", encoding="utf-8") as f:
            f.write(isi)
        print("dibuat", nama)
