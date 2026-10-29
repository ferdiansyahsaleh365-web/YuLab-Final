// frontend/static/js/kartu.js
// Tim Front End: kartu hasil kuis untuk story IG/WA (ukuran 1080 x 1920), di halaman Hasilku.
// Gambar dibuat di browser dengan <canvas> dari data di atribut data-* (lihat hasil.html).
// Tidak ada data yang dikirim ke server. Pengunjung bisa membagikan langsung (HP) atau menyimpan gambarnya.
(function () {
  "use strict";

  var W = 1080, H = 1920, X = 90, LEBAR = 900;
  var FONT = 'Nunito, ui-rounded, "Segoe UI", Roboto, system-ui, sans-serif';
  // warna kartu tetap gelap (warna tema gelap YuLab), apa pun tema yang dipakai pengunjung
  var WARNA = { latar: "#081416", kartu: "#0e1d20", garis: "#1d3539", teks: "#e7f2f0", redup: "#94aba9",
                aksen: "#2dd4bf", kuning: "#f5b544", salah: "#f87171" };

  function muatGambar(src) {
    return new Promise(function (selesai) {
      if (!src) return selesai(null);
      var img = new Image();
      img.onload = function () { selesai(img); };
      img.onerror = function () { selesai(null); };
      img.src = src;
    });
  }

  function huruf(c, tebal, ukuran) { c.font = tebal + " " + ukuran + "px " + FONT; }

  // pecah teks jadi beberapa baris supaya tidak lebih lebar dari maks
  function bungkus(c, teks, maks) {
    var baris = [], sekarang = "";
    teks.split(" ").forEach(function (kata) {
      var coba = sekarang ? sekarang + " " + kata : kata;
      if (c.measureText(coba).width > maks && sekarang) { baris.push(sekarang); sekarang = kata; }
      else sekarang = coba;
    });
    if (sekarang) baris.push(sekarang);
    return baris;
  }

  // kecilkan huruf sampai teks muat dalam satu baris
  function pasLebar(c, teks, maks, ukuran, tebal) {
    huruf(c, tebal, ukuran);
    while (c.measureText(teks).width > maks && ukuran > 14) huruf(c, tebal, --ukuran);
  }

  function kotakBulat(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }

  function gambar(c, d, gbr, pakaiNama) {
    c.textAlign = "left";
    c.textBaseline = "alphabetic";
    if ("letterSpacing" in c) c.letterSpacing = "0px";

    // latar dan hiasan garis sirkuit (bentuk logo Jalur YL)
    c.fillStyle = WARNA.latar;
    c.fillRect(0, 0, W, H);
    var cahaya = c.createRadialGradient(900, 240, 0, 900, 240, 760);
    cahaya.addColorStop(0, "rgba(45, 212, 191, 0.22)");
    cahaya.addColorStop(1, "rgba(45, 212, 191, 0)");
    c.fillStyle = cahaya;
    c.fillRect(0, 0, W, H);
    c.save();
    c.globalAlpha = 0.25;
    c.strokeStyle = WARNA.aksen;
    c.fillStyle = WARNA.aksen;
    c.lineWidth = 8;
    c.lineCap = "round";
    c.lineJoin = "round";
    c.beginPath();
    c.moveTo(1080, 120); c.lineTo(900, 120); c.lineTo(840, 180); c.lineTo(840, 280);
    c.moveTo(1080, 200); c.lineTo(980, 200); c.lineTo(950, 230); c.lineTo(950, 330);
    c.stroke();
    [[840, 280], [950, 330]].forEach(function (t) { c.beginPath(); c.arc(t[0], t[1], 14, 0, Math.PI * 2); c.fill(); });
    c.restore();

    // logo
    if (gbr.logo) c.drawImage(gbr.logo, X, 110, 380, 380 * gbr.logo.height / gbr.logo.width);
    else { c.fillStyle = WARNA.aksen; huruf(c, 900, 80); c.fillText("YuLab", X, 190); }

    // judul kecil, nama panggilan, tipe keamanan
    var y = 330;
    c.fillStyle = WARNA.aksen;
    huruf(c, 800, 34);
    if ("letterSpacing" in c) c.letterSpacing = "6px";
    c.fillText("HASIL KUIS KEAMANANKU", X, y);
    if ("letterSpacing" in c) c.letterSpacing = "0px";
    if (pakaiNama && d.panggilan) {
      c.fillStyle = WARNA.redup;
      pasLebar(c, d.panggilan, LEBAR, 52, 700);
      y += 82;
      c.fillText(d.panggilan, X, y);
    }
    var bagian = d.judul.split(": ");
    var tipe = bagian.length > 1 ? bagian.slice(1).join(": ") : bagian[0];
    var level = bagian.length > 1 ? bagian[0] : "";
    c.fillStyle = WARNA.teks;
    huruf(c, 900, 104);
    var baris = bungkus(c, tipe, LEBAR);
    var tinggi = 112;
    if (baris.length > 2) { huruf(c, 900, 84); baris = bungkus(c, tipe, LEBAR); tinggi = 92; }
    y += 30;
    baris.forEach(function (b) { y += tinggi; c.fillText(b, X, y); });
    if (level) {
      c.fillStyle = WARNA.kuning;
      huruf(c, 700, 46);
      bungkus(c, level, LEBAR).forEach(function (b) { y += 64; c.fillText(b, X, y); });
    }

    // cincin skor, di tengah ruang kosong antara teks dan bar bab
    var ATAS_BAR = 1270, R = 150;
    var ruang = ATAS_BAR - (y + 40);
    var pusat = y + 40 + Math.max((ruang - 400) / 2, 0) + R + 15;
    var skor = Math.max(0, Math.min(100, parseInt(d.skor, 10) || 0));
    c.lineCap = "round";
    c.lineWidth = 30;
    c.strokeStyle = WARNA.garis;
    c.beginPath(); c.arc(W / 2, pusat, R, 0, Math.PI * 2); c.stroke();
    if (skor > 0) {
      c.strokeStyle = WARNA.aksen;
      c.beginPath(); c.arc(W / 2, pusat, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * skor / 100); c.stroke();
    }
    c.textAlign = "center";
    c.fillStyle = WARNA.teks;
    huruf(c, 900, 120);
    c.fillText(String(skor), W / 2, pusat + 34);
    c.fillStyle = WARNA.redup;
    huruf(c, 700, 34);
    c.fillText("dari 100", W / 2, pusat + 84);
    huruf(c, 600, 36);
    c.fillText(d.benar + " benar dari " + d.n + " soal", W / 2, pusat + R + 80);
    c.textAlign = "left";

    // bab terkuat dan bab yang perlu dipelajari
    function barisBab(label, warna, nama, persen, yy) {
      persen = Math.max(0, Math.min(100, parseInt(persen, 10) || 0));
      c.fillStyle = warna;
      huruf(c, 800, 30);
      c.fillText(label, X, yy);
      c.fillStyle = WARNA.teks;
      pasLebar(c, nama, LEBAR - 170, 42, 800);
      c.fillText(nama, X, yy + 54);
      huruf(c, 900, 42);
      c.textAlign = "right";
      c.fillText(persen + "%", X + LEBAR, yy + 54);
      c.textAlign = "left";
      kotakBulat(c, X, yy + 76, LEBAR, 16, 8);
      c.fillStyle = WARNA.garis;
      c.fill();
      if (persen > 0) {
        kotakBulat(c, X, yy + 76, Math.max(16, LEBAR * persen / 100), 16, 8);
        c.fillStyle = warna;
        c.fill();
      }
    }
    barisBab("PALING KUAT", WARNA.aksen, d.kuat, d.kuatPersen, ATAS_BAR + 30);
    barisBab("PERLU DIPELAJARI", WARNA.kuning, d.lemah, d.lemahPersen, ATAS_BAR + 190);

    // ajakan dan QR code
    kotakBulat(c, 60, 1600, 960, 260, 36);
    c.fillStyle = WARNA.kartu;
    c.fill();
    c.strokeStyle = WARNA.garis;
    c.lineWidth = 3;
    c.stroke();
    var tx = 110;
    if (gbr.qr) {
      kotakBulat(c, 88, 1624, 212, 212, 20);
      c.fillStyle = "#ffffff";
      c.fill();
      c.drawImage(gbr.qr, 96, 1632, 196, 196);
      tx = 336;
    }
    var maks = 1000 - tx;
    c.fillStyle = WARNA.teks;
    huruf(c, 900, 56);
    c.fillText("Coba juga!", tx, 1708);
    c.fillStyle = WARNA.redup;
    pasLebar(c, "Scan, ikut kuis, lalu pamerin tipemu.", maks, 34, 600);
    c.fillText("Scan, ikut kuis, lalu pamerin tipemu.", tx, 1760);
    if (d.alamat) {
      c.fillStyle = WARNA.aksen;
      pasLebar(c, d.alamat, maks, 28, 700);
      c.fillText(d.alamat, tx, 1808);
    }
  }

  function aturKartu() {
    var akar = document.querySelector("[data-kartu-hasil]");
    if (!akar || !window.Promise) return;
    var kanvas = akar.querySelector("canvas");
    if (!kanvas || !kanvas.getContext || !kanvas.toBlob) return;
    akar.hidden = false;
    var c = kanvas.getContext("2d");
    var d = akar.dataset;
    var centang = akar.querySelector("[data-tampil-nama]");
    var tombolBagikan = akar.querySelector("[data-bagikan]");
    var tombolSimpan = akar.querySelector("[data-simpan]");
    var gbr = {};
    var berkas = null; // file PNG yang siap dibagikan (dibuat ulang setiap kartu digambar)

    function gambarUlang() {
      gambar(c, d, gbr, centang ? centang.checked : false);
      kanvas.toBlob(function (b) {
        if (b && window.File) berkas = new File([b], "hasil-kuis-yulab.png", { type: "image/png" });
      }, "image/png");
    }

    gambarUlang(); // tampil dulu, lalu digambar ulang setelah logo, QR, dan huruf siap
    Promise.all([muatGambar(d.logo), muatGambar(d.qr), document.fonts ? document.fonts.ready : null]).then(function (h) {
      gbr.logo = h[0];
      gbr.qr = h[1];
      gambarUlang();
    });
    if (centang) centang.addEventListener("change", gambarUlang);

    // tombol Bagikan hanya muncul kalau browser bisa membagikan file (biasanya di HP)
    try {
      if (navigator.canShare && window.File && navigator.canShare({ files: [new File([""], "cek.png", { type: "image/png" })] })) {
        tombolBagikan.hidden = false;
      }
    } catch (e) { /* tidak didukung: cukup tombol Simpan */ }

    tombolBagikan.addEventListener("click", function () {
      if (!berkas) return;
      navigator.share({ files: [berkas], title: "Hasil kuis YuLab", text: "Tipe keamananku: " + d.judul + ". Kamu tipe apa? Coba kuis YuLab!" })
        .catch(function () { /* dibatalkan pengguna */ });
    });

    tombolSimpan.addEventListener("click", function () {
      kanvas.toBlob(function (b) {
        if (!b) return;
        var a = document.createElement("a");
        a.href = URL.createObjectURL(b);
        a.download = "hasil-kuis-yulab.png";
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 3000);
      }, "image/png");
    });
  }

  document.addEventListener("DOMContentLoaded", aturKartu);
})();
