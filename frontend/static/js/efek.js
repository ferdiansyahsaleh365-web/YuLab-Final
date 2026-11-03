// frontend/static/js/efek.js
// Tim Front End: efek bersama untuk game Human Firewall (fw.js) dan Detektif Website (detektif.js).
// Dimuat SEBELUM fw.js dan detektif.js, lalu dipakai lewat window.YuEfek.
// Isi:
//   1. animasi(): jalankan animasi CSS (class) sekali
//   2. Suara: bunyi dibuat dengan Web Audio API (tanpa file mp3), bisa dimatikan lewat tombol speaker di menu atas
//   3. rayakan(): confetti saat lulus
//   4. Halaman hasil kedua game: confetti untuk [data-rayakan] dan angka skor yang menghitung naik [data-hitung]
// Semua efek gerak mati kalau pengguna memilih "kurangi gerak" di sistemnya.
(function () {
  "use strict";

  var kurangiGerak = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, akar) { return (akar || document).querySelector(sel); };

  // ---------- 1. Animasi sekali ----------
  // Jalankan animasi CSS (class) sekali. tetap=true: class dibiarkan setelah animasi selesai.
  function animasi(el, kelas, tetap) {
    if (!el) return;
    el.classList.remove(kelas);
    void el.offsetWidth; // paksa browser menghitung ulang supaya animasi bisa diulang
    el.classList.add(kelas);
    if (tetap) return;
    var ke = (el["_animasi_" + kelas] || 0) + 1;
    el["_animasi_" + kelas] = ke;
    function lepas() {
      el.removeEventListener("animationend", selesai);
      if (el["_animasi_" + kelas] === ke) el.classList.remove(kelas);
    }
    function selesai(e) { if (e.target === el) lepas(); }
    el.addEventListener("animationend", selesai);
    setTimeout(lepas, 2000); // cadangan kalau animasinya tidak jalan (misalnya mode kurangi gerak)
  }

  // ---------- 2. Suara ----------
  var Suara = (function () {
    var ctx = null;
    var nyala = true;
    try { nyala = localStorage.getItem("yulab-suara") !== "mati"; } catch (e) { /* mode privat */ }

    function siapkan() {
      if (!nyala) return null;
      if (!ctx) {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return null;
        ctx = new AC();
      }
      if (ctx.state === "suspended") ctx.resume();
      return ctx;
    }

    // satu nada: frekuensi (Hz), mulai (detik dari sekarang), lama (detik)
    function nada(frek, mulai, lama, o) {
      o = o || {};
      var c = siapkan();
      if (!c) return;
      var t = c.currentTime + (mulai || 0);
      var osc = c.createOscillator();
      var g = c.createGain();
      osc.type = o.tipe || "sine";
      osc.frequency.setValueAtTime(frek, t);
      if (o.ke) osc.frequency.exponentialRampToValueAtTime(o.ke, t + lama);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(o.vol || 0.15, t + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t + lama);
      osc.connect(g);
      g.connect(c.destination);
      osc.start(t);
      osc.stop(t + lama + 0.03);
    }

    // desis (noise) yang disaring, untuk bunyi pukulan, pintu, dan pecahan
    function desis(mulai, lama, o) {
      o = o || {};
      var c = siapkan();
      if (!c) return;
      var t = c.currentTime + (mulai || 0);
      var buf = c.createBuffer(1, Math.max(1, Math.floor(c.sampleRate * lama)), c.sampleRate);
      var data = buf.getChannelData(0);
      for (var i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      var src = c.createBufferSource();
      src.buffer = buf;
      var saring = c.createBiquadFilter();
      saring.type = "bandpass";
      saring.frequency.setValueAtTime(o.frek || 1000, t);
      if (o.sapu) saring.frequency.exponentialRampToValueAtTime((o.frek || 1000) / 4, t + lama);
      var g = c.createGain();
      g.gain.setValueAtTime(o.vol || 0.15, t);
      g.gain.exponentialRampToValueAtTime(0.0001, t + lama);
      src.connect(saring);
      saring.connect(g);
      g.connect(c.destination);
      src.start(t);
    }

    function melodi(nadaNada, jeda, lama, o) {
      nadaNada.forEach(function (f, i) { nada(f, i * jeda, lama, o); });
    }

    var bunyi = {
      klik: function () { nada(720, 0, 0.05, { tipe: "square", vol: 0.04 }); },
      benar: function () { nada(660, 0, 0.12, { tipe: "triangle" }); nada(990, 0.09, 0.24, { tipe: "triangle" }); },
      salah: function () { nada(190, 0, 0.34, { tipe: "sawtooth", ke: 85, vol: 0.1 }); },
      tembak: function () { nada(480, 0, 0.18, { ke: 1500, vol: 0.07 }); },
      serangan: function () { nada(320, 0, 0.22, { tipe: "sawtooth", ke: 120, vol: 0.06 }); },
      pukul: function () { desis(0, 0.18, { frek: 900, vol: 0.22 }); nada(160, 0, 0.15, { tipe: "square", ke: 60, vol: 0.08 }); },
      perisai: function () { nada(1200, 0, 0.3, { tipe: "triangle", vol: 0.1 }); nada(1800, 0.02, 0.35, { vol: 0.07 }); desis(0, 0.12, { frek: 3500, vol: 0.06 }); },
      saring: function () { nada(880, 0, 0.06, { tipe: "square", vol: 0.05 }); nada(1320, 0.07, 0.09, { tipe: "square", vol: 0.05 }); },
      sorot: function () { nada(400, 0, 0.5, { ke: 1600, vol: 0.07 }); },
      lapor: function () { desis(0, 0.09, { frek: 400, vol: 0.3 }); nada(110, 0, 0.2, { tipe: "square", vol: 0.1 }); },
      detak: function () { nada(1100, 0, 0.035, { tipe: "square", vol: 0.035 }); },
      habis: function () { melodi([880, 660, 440], 0.12, 0.14, { tipe: "square", vol: 0.05 }); },
      lanjut: function () { desis(0, 0.3, { frek: 2400, vol: 0.05, sapu: true }); },
      pintu: function () {
        desis(0, 0.85, { frek: 600, vol: 0.18, sapu: true });
        nada(90, 0, 0.7, { tipe: "sawtooth", ke: 55, vol: 0.05 });
        melodi([523, 784], 0.13, 0.3, { tipe: "triangle", vol: 0.08 });
      },
      buka: function () { melodi([523, 659, 784], 0.08, 0.2, { tipe: "triangle", vol: 0.09 }); },
      pecah: function () { desis(0, 0.5, { frek: 2600, vol: 0.18 }); nada(700, 0, 0.5, { tipe: "sawtooth", ke: 80, vol: 0.06 }); },
      lulus: function () { melodi([523, 659, 784, 1047], 0.11, 0.26, { tipe: "triangle", vol: 0.11 }); },
      gagal: function () { melodi([392, 330, 262], 0.18, 0.3, { tipe: "triangle", vol: 0.09 }); },
      combo: function (n) {  // makin panjang combo, makin tinggi nadanya
        var dasar = 523 * Math.pow(1.06, Math.min(n || 3, 12));
        melodi([dasar, dasar * 1.25, dasar * 1.5], 0.07, 0.16, { tipe: "triangle", vol: 0.09 });
      },
      fanfare: function () {   // dua potong melodi: "ta-ta-ta-taa", lalu naik ke nada tinggi
        melodi([523, 523, 523, 659], 0.13, 0.14, { tipe: "square", vol: 0.06 });
        setTimeout(function () { melodi([784, 659, 784, 1047], 0.17, 0.32, { tipe: "triangle", vol: 0.1 }); }, 560);
      }
    };

    function main(nama, nilai) {
      if (!nyala || !bunyi[nama]) return;
      try { bunyi[nama](nilai); } catch (e) { /* suara tidak penting sampai merusak game */ }
    }

    function setNyala(v) {
      nyala = v;
      try { localStorage.setItem("yulab-suara", v ? "nyala" : "mati"); } catch (e) { /* abaikan */ }
      if (!v && ctx) ctx.suspend();
    }

    return { main: main, siapkan: siapkan, nyala: function () { return nyala; }, setNyala: setNyala };
  })();

  function aturTombolSuara() {
    var tombol = $("[data-suara]");
    if (!tombol) return;
    function tampil() {
      var n = Suara.nyala();
      tombol.classList.toggle("mati", !n);
      tombol.setAttribute("aria-pressed", String(n));
      tombol.setAttribute("aria-label", n ? "Suara: nyala. Ketuk untuk mematikan" : "Suara: mati. Ketuk untuk menyalakan");
    }
    tombol.hidden = false;
    tombol.addEventListener("click", function () {
      Suara.setNyala(!Suara.nyala());
      tampil();
      Suara.main("klik");
    });
    tampil();
    // browser baru mengizinkan suara setelah pengguna menyentuh halaman
    var buka = function () { Suara.siapkan(); };
    document.addEventListener("pointerdown", buka, { once: true });
    document.addEventListener("keydown", buka, { once: true });
  }

  // ---------- 3. Confetti ----------
  function rayakan(besar) {
    if (kurangiGerak) return;
    var wadah = document.createElement("div");
    wadah.className = "konfeti";
    wadah.setAttribute("aria-hidden", "true");
    var warna = ["#2dd4bf", "#f5b544", "#f472b6", "#60a5fa", "#34d399"];
    var n = besar ? 90 : 50;
    for (var i = 0; i < n; i++) {
      var k = document.createElement("i");
      k.style.left = (Math.random() * 100).toFixed(1) + "%";
      k.style.background = warna[i % warna.length];
      k.style.animationDelay = (Math.random() * 0.7).toFixed(2) + "s";
      k.style.animationDuration = (2.2 + Math.random() * 1.6).toFixed(2) + "s";
      k.style.setProperty("--putar", (Math.random() * 900 - 450).toFixed(0) + "deg");
      k.style.setProperty("--geser", (Math.random() * 140 - 70).toFixed(0) + "px");
      wadah.appendChild(k);
    }
    document.body.appendChild(wadah);
    setTimeout(function () { wadah.remove(); }, 4600);
  }

  // ---------- 4. Halaman hasil ----------
  function ribuan(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "."); } // 1240 -> 1.240

  function aturRayakan() {
    var akar = $("[data-rayakan]");
    if (!akar) return;
    rayakan(akar.dataset.rayakan === "besar");
    var el = $("[data-hitung]", akar);
    if (!el || kurangiGerak) return;
    var ke = parseInt(el.dataset.hitung, 10), mulai = null;
    function langkah(t) {
      if (mulai === null) mulai = t;
      var p = Math.min((t - mulai) / 1100, 1);
      el.textContent = ribuan(Math.round(ke * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(langkah);
    }
    requestAnimationFrame(langkah);
  }

  window.YuEfek = { Suara: Suara, animasi: animasi, rayakan: rayakan, kurangiGerak: kurangiGerak, ribuan: ribuan };
  document.addEventListener("DOMContentLoaded", function () {
    aturTombolSuara();
    aturRayakan();
  });
})();
