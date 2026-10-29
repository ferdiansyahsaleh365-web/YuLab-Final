// frontend/static/js/stand.js
// Tim Front End: memutar slide di mode layar stand (/stand) setiap 10 detik.
// Panah kiri/kanan atau klik layar: pindah slide. Tombol "Layar penuh" untuk TV atau laptop stand.
(function () {
  "use strict";

  var LAMA = 10000; // milidetik per slide
  var $ = function (sel) { return document.querySelector(sel); };
  var $$ = function (sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); };

  document.addEventListener("DOMContentLoaded", function () {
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
