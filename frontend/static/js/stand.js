// frontend/static/js/stand.js
// Tim Front End: memutar slide di mode layar stand (/stand) setiap 10 detik.
// Panah kiri/kanan atau klik layar: pindah slide. Tombol "Layar penuh" untuk TV atau laptop stand.
// Angka dan papan skor diambil ulang dari /stand/data tiap 5 detik, jadi skor baru langsung tampil tanpa refresh.
(function () {
  "use strict";

  var LAMA = 10000; // milidetik per slide
  var SEGARKAN = 5000; // milidetik antar pengambilan data terbaru
  var $ = function (sel) { return document.querySelector(sel); };
  var $$ = function (sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); };

  function el(tag, kelas, teks) {
    var e = document.createElement(tag);
    if (kelas) e.className = kelas;
    e.textContent = teks; // textContent, bukan innerHTML: nama pemain tidak pernah dibaca sebagai HTML
    return e;
  }

  function isiStat(nama, nilai) {
    var e = $('[data-stat="' + nama + '"]');
    if (e) e.textContent = nilai === null || nilai === undefined ? "-" : String(nilai);
  }

  function gambarPapan(papan) {
    var wadah = $("[data-papan]");
    if (!wadah) return;
    wadah.textContent = "";
    if (!papan.length) { wadah.appendChild(el("p", "stand-catatan", "Belum ada skor. Jadilah yang pertama!")); return; }
    var ol = el("ol", "stand-papan", "");
    papan.forEach(function (r) {
      var li = document.createElement("li");
      li.appendChild(el("span", "stand-peringkat", r.peringkat));
      li.appendChild(el("span", "stand-nama", r.nama));
      li.appendChild(el("span", "stand-waktu-skor", r.waktu));
      li.appendChild(el("strong", "", r.skor));
      ol.appendChild(li);
    });
    wadah.appendChild(ol);
  }

  function terapkan(d) {
    isiStat("pengunjung", d.pengunjung);
    isiStat("detektif_selesai", d.detektif_selesai);
    isiStat("rata", d.rata);
    isiStat("persen_bukti", d.persen_bukti === null ? null : d.persen_bukti + "%");
    var k = $("[data-keliru]");
    if (k) {
      k.textContent = "";
      if (d.kasus_keliru) { k.appendChild(document.createTextNode("Kasus yang paling sering bikin tertipu hari ini: ")); k.appendChild(el("strong", "", d.kasus_keliru)); }
      else k.textContent = "Belum ada yang tertipu hari ini. Kamu bisa bertahan?";
    }
    gambarPapan(d.papan || []);
  }

  var terakhir = ""; // isi data terakhir, supaya layar hanya digambar ulang kalau ada yang berubah
  function segarkan() {
    fetch("/stand/data", { cache: "no-store", credentials: "same-origin" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (t) { if (t !== terakhir) { terakhir = t; terapkan(JSON.parse(t)); } })
      .catch(function () { /* koneksi putus sebentar: tampilan lama dipertahankan, dicoba lagi 5 detik lagi */ });
  }

  document.addEventListener("DOMContentLoaded", function () {
    if ($("[data-papan]")) setInterval(segarkan, SEGARKAN); // jalan juga kalau slide kurang dari 2
    var slide = $$("[data-slide]");
    if (slide.length < 2) return;
    document.documentElement.classList.add("stand-putar"); // CSS: hanya slide aktif yang tampil
    var titik = $$(".stand-titik li");
    var garis = $(".stand-waktu i");
    var ke = 0, jam = null;

    function tampil(i) {
      ke = (i + slide.length) % slide.length;
      slide.forEach(function (s, k) { s.classList.toggle("aktif", k === ke); });
      titik.forEach(function (t, k) { t.classList.toggle("aktif", k === ke); });
      if (garis) {
        garis.classList.remove("jalan");
        void garis.offsetWidth; // ulangi animasi garis waktu
        garis.style.setProperty("--lama", LAMA / 1000 + "s");
        garis.classList.add("jalan");
      }
      clearTimeout(jam);
      jam = setTimeout(function () { tampil(ke + 1); }, LAMA);
    }

    document.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); tampil(ke + 1); }
      if (e.key === "ArrowLeft") { e.preventDefault(); tampil(ke - 1); }
    });
    $(".stand-panggung").addEventListener("click", function () { tampil(ke + 1); });

    var penuh = $("[data-layar-penuh]");
    if (penuh && document.documentElement.requestFullscreen) {
      penuh.hidden = false;
      penuh.addEventListener("click", function () { document.documentElement.requestFullscreen().catch(function () {}); });
      document.addEventListener("fullscreenchange", function () { penuh.hidden = !!document.fullscreenElement; });
    }

    tampil(0);
  });
})();
