// frontend/static/js/kartu.js
// Tim Front End: kartu hasil game untuk story IG/WA (ukuran 1080 x 1920), di akhir Detektif Website
// (game_selesai.html) dan Human Firewall Challenge (fw_hasil.html).
// Gambar dibuat di browser dengan <canvas> dari data di atribut data-* (lihat templates/_kartu.html).
// Tidak ada data yang dikirim ke server, termasuk nama di kartu. Pengunjung bisa membagikan langsung (HP)
// lewat Web Share API, atau menyimpan gambarnya lalu mengunggah dari galeri.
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

  function ribuan(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "."); }

  function gambar(c, d, gbr, nama) {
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

    // label game, nama (opsional), pangkat, dan keterangan
    var y = 330;
    c.fillStyle = WARNA.aksen;
    pasLebar(c, d.label || "", LEBAR, 34, 800);
    if ("letterSpacing" in c) c.letterSpacing = "6px";
    c.fillText(d.label || "", X, y);
    if ("letterSpacing" in c) c.letterSpacing = "0px";
    if (nama) {
      c.fillStyle = WARNA.redup;
      pasLebar(c, nama, LEBAR, 52, 700);
      y += 82;
      c.fillText(nama, X, y);
    }
    c.fillStyle = WARNA.teks;
    huruf(c, 900, 104);
    var baris = bungkus(c, d.judul || "", LEBAR);
    var tinggi = 112;
    if (baris.length > 2) { huruf(c, 900, 84); baris = bungkus(c, d.judul, LEBAR); tinggi = 92; }
    y += 30;
    baris.forEach(function (b) { y += tinggi; c.fillText(b, X, y); });
    if (d.sub) {
      c.fillStyle = WARNA.kuning;
      huruf(c, 700, 46);
      bungkus(c, d.sub, LEBAR).forEach(function (b) { y += 64; c.fillText(b, X, y); });
    }

    // cincin skor (terisi sesuai persentase skor dari skor maksimal)
    var statistik = bacaBaris(d.baris);
    var ATAS_BARIS = 1600 - 40 - statistik.length * 110, R = 165;
    var ruang = ATAS_BARIS - (y + 40);
    var pusat = y + 40 + Math.max((ruang - 2 * R - 60) / 2, 0) + R + 15;
    var persen = Math.max(0, Math.min(100, parseInt(d.persen, 10) || 0));
    c.lineCap = "round";
    c.lineWidth = 30;
    c.strokeStyle = WARNA.garis;
    c.beginPath(); c.arc(W / 2, pusat, R, 0, Math.PI * 2); c.stroke();
    if (persen > 0) {
      c.strokeStyle = WARNA.aksen;
      c.beginPath(); c.arc(W / 2, pusat, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * persen / 100); c.stroke();
    }
    c.textAlign = "center";
    c.fillStyle = WARNA.teks;
    pasLebar(c, ribuan(d.skor || 0), 2 * R - 60, 112, 900);
    c.fillText(ribuan(d.skor || 0), W / 2, pusat + 30);
    c.fillStyle = WARNA.redup;
    huruf(c, 700, 34);
    c.fillText("poin", W / 2, pusat + 82);
    c.textAlign = "left";

    // baris statistik: label di kiri, angka di kanan
    var yy = ATAS_BARIS;
    statistik.slice(0, 4).forEach(function (b) {
      kotakBulat(c, X - 20, yy, LEBAR + 40, 88, 22);
      c.fillStyle = WARNA.kartu;
      c.fill();
      c.fillStyle = WARNA.redup;
      pasLebar(c, String(b[0]), LEBAR - 260, 38, 700);
      c.fillText(String(b[0]), X + 12, yy + 57);
      c.fillStyle = WARNA.teks;
      c.textAlign = "right";
      pasLebar(c, String(b[1]), 230, 46, 900);
      c.fillText(String(b[1]), X + LEBAR - 12, yy + 59);
      c.textAlign = "left";
      yy += 110;
    });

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
    pasLebar(c, "Berani coba?", maks, 56, 900);
    c.fillText("Berani coba?", tx, 1708);
    c.fillStyle = WARNA.redup;
    pasLebar(c, "Scan, main gamenya, lalu pamerin hasilmu.", maks, 34, 600);
    c.fillText("Scan, main gamenya, lalu pamerin hasilmu.", tx, 1760);
    if (d.alamat) {
      c.fillStyle = WARNA.aksen;
      pasLebar(c, d.alamat, maks, 28, 700);
      c.fillText(d.alamat, tx, 1808);
    }
  }

  function bacaBaris(teks) {
    try { var b = JSON.parse(teks || "[]"); return Array.isArray(b) ? b : []; } catch (e) { return []; }
  }

  function aturKartu() {
    var akar = document.querySelector("[data-kartu-hasil]");
    if (!akar || !window.Promise) return;
    var kanvas = akar.querySelector("canvas");
    if (!kanvas || !kanvas.getContext || !kanvas.toBlob) return;
    akar.hidden = false;
    var c = kanvas.getContext("2d");
    var d = akar.dataset;
    var kolomNama = akar.querySelector("[data-nama-kartu]");
    var tombolBagikan = akar.querySelector("[data-bagikan]");
    var tombolSimpan = akar.querySelector("[data-simpan]");
    var gbr = {};
    var berkas = null; // file PNG yang siap dibagikan (dibuat ulang setiap kartu digambar)
    var namaFile = d.namaFile || "hasil-yulab.png";

    function nama() { // nama di kartu: disaring sama seperti nama papan skor, maksimal 20 karakter
      return kolomNama ? kolomNama.value.replace(/[^\w .\-]/g, "").slice(0, 20).trim() : "";
    }

    var jeda = null;
    function gambarUlang() {
      gambar(c, d, gbr, nama());
      clearTimeout(jeda);
      jeda = setTimeout(function () { // tunggu sebentar saat mengetik nama, baru buat file PNG-nya
        kanvas.toBlob(function (b) {
          if (b && window.File) berkas = new File([b], namaFile, { type: "image/png" });
        }, "image/png");
      }, 250);
    }

    gambarUlang(); // tampil dulu, lalu digambar ulang setelah logo, QR, dan huruf siap
    Promise.all([muatGambar(d.logo), muatGambar(d.qr), document.fonts ? document.fonts.ready : null]).then(function (h) {
      gbr.logo = h[0];
      gbr.qr = h[1];
      gambarUlang();
    });
    if (kolomNama) kolomNama.addEventListener("input", gambarUlang);

    // tombol Bagikan hanya muncul kalau browser bisa membagikan file (biasanya di HP)
    try {
      if (navigator.canShare && window.File && navigator.canShare({ files: [new File([""], "cek.png", { type: "image/png" })] })) {
        tombolBagikan.hidden = false;
      }
    } catch (e) { /* tidak didukung: cukup tombol Simpan */ }

    tombolBagikan.addEventListener("click", function () {
      if (!berkas) return;
      navigator.share({ files: [berkas], title: "Hasil game YuLab", text: d.teksBagikan || "" })
        .catch(function () { /* dibatalkan pengguna */ });
    });

    tombolSimpan.addEventListener("click", function () {
      kanvas.toBlob(function (b) {
        if (!b) return;
        var a = document.createElement("a");
        a.href = URL.createObjectURL(b);
        a.download = namaFile;
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 3000);
      }, "image/png");
    });
  }

  document.addEventListener("DOMContentLoaded", aturKartu);
})();
