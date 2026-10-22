// frontend/static/js/yulab.js
// Tim Front End: semua interaksi di website. Setiap fitur memeriksa dulu apakah elemennya ada di halaman,
// dan halaman tetap bisa dipakai walaupun JavaScript mati (isi utama selalu dikirim dari server).
(function () {
  "use strict";

  var kurangiGerak = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, akar) { return (akar || document).querySelector(sel); };
  var $$ = function (sel, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(sel)); };

  function gulirKe(el) {
    if (!el) return;
    el.scrollIntoView({ behavior: kurangiGerak ? "auto" : "smooth", block: "start" });
  }

  // ---------- 0. Animasi pembuka: bisa dilewati, lalu dibuang dari halaman ----------
  function aturPembuka() {
    var akar = document.documentElement;
    // tombol "Mulai ulang" di stand: pengunjung berikutnya melihat animasi pembuka lagi
    $$("form[data-pembuka-ulang]").forEach(function (f) {
      f.addEventListener("submit", function () { try { sessionStorage.removeItem("pembuka"); } catch (e) { /* abaikan */ } });
    });
    var layar = $(".layar-pembuka");
    if (!layar) return;
    if (!akar.classList.contains("pembuka-aktif")) { layar.remove(); return; }
    function lewati() { akar.classList.add("pembuka-lewat"); }
    function buang() {
      if (layar.parentNode) layar.remove();
      document.removeEventListener("keydown", lewati);
    }
    layar.addEventListener("click", lewati);
    document.addEventListener("keydown", lewati);
    layar.addEventListener("animationend", function (e) { if (e.target === layar) buang(); });
    setTimeout(buang, 2500); // cadangan kalau animationend tidak sempat tertangkap
  }

  // ---------- 1. Tema gelap / terang ----------
  function aturTema() {
    var tombol = $("#tema");
    if (!tombol) return;
    function tampil() {
      var gelap = document.documentElement.dataset.theme !== "light";
      tombol.setAttribute("aria-label", gelap ? "Ganti ke tema terang" : "Ganti ke tema gelap");
    }
    tombol.addEventListener("click", function () {
      var baru = document.documentElement.dataset.theme === "light" ? "dark" : "light";
      document.documentElement.dataset.theme = baru;
      try { localStorage.setItem("tema", baru); } catch (e) { /* mode privat: tema tidak diingat */ }
      tampil();
    });
    tampil();
  }

  // ---------- 2. Menu HP dan panel karakter (hanya satu yang terbuka) ----------
  function aturMenu() {
    var toggle = $("#menu-toggle"), menu = $("#nav-menu"), btn = $("#avatar-btn"), panel = $("#panel");
    if (!toggle || !menu || !btn || !panel) return;
    function tutupMenu() {
      menu.classList.remove("menu-terbuka");
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-label", "Buka menu");
    }
    function tutupPanel() { panel.hidden = true; btn.setAttribute("aria-expanded", "false"); }
    toggle.addEventListener("click", function () {
      var buka = menu.classList.toggle("menu-terbuka");
      toggle.setAttribute("aria-expanded", String(buka));
      toggle.setAttribute("aria-label", buka ? "Tutup menu" : "Buka menu");
      if (buka) tutupPanel();
    });
    btn.addEventListener("click", function () {
      panel.hidden = !panel.hidden;
      btn.setAttribute("aria-expanded", String(!panel.hidden));
      if (!panel.hidden) tutupMenu();
    });
    $$("a", menu).forEach(function (a) { a.addEventListener("click", tutupMenu); });
    document.addEventListener("click", function (e) {
      if (!e.target.closest(".profil")) tutupPanel();
      if (!e.target.closest("#nav-menu") && !e.target.closest("#menu-toggle")) tutupMenu();
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") { tutupMenu(); tutupPanel(); } });
    window.addEventListener("resize", function () { if (window.innerWidth > 700) tutupMenu(); });
  }

  // ---------- 3. Pesan singkat jadi toast yang hilang sendiri ----------
  function aturToast() {
    var asal = $(".pesan-flash");
    if (!asal) return;
    var wadah = document.createElement("div");
    wadah.className = "toast-wadah";
    wadah.setAttribute("role", "status");
    $$(".pesan", asal).forEach(function (p) {
      wadah.appendChild(p);
      p.addEventListener("click", function () { p.remove(); });
      setTimeout(function () {
        p.classList.add("hilang");
        setTimeout(function () { p.remove(); }, 400);
      }, 5000);
    });
    asal.remove();
    document.body.appendChild(wadah);
  }

  // ---------- 4. Beranda: latihan "baca alamat" ----------
  function aturPeriksaLink() {
    $$("[data-periksa]").forEach(function (kotak) {
      var umpan = $(".umpan", kotak);
      $$(".bagian", kotak).forEach(function (b) {
        b.addEventListener("click", function () {
          $$(".bagian", kotak).forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
          b.setAttribute("aria-pressed", "true");
          var benar = b.dataset.bagian === "domain";
          kotak.classList.toggle("ketemu", benar);
          umpan.classList.toggle("benar", benar);
          umpan.innerHTML = "";
          var judul = document.createElement("strong");
          judul.textContent = b.dataset.judul || "";
          var isi = document.createElement("span");
          isi.textContent = b.dataset.pesan || "";
          umpan.appendChild(judul);
          umpan.appendChild(isi);
        });
      });
    });
  }

  // ---------- 5. Kuis: progres, tandai soal terjawab, lompat ke soal kosong ----------
  function aturKuis() {
    var form = $("form[data-kuis]");
    if (!form) return;
    form.noValidate = true; // validasi diambil alih di bawah; tanpa JavaScript, atribut required tetap bekerja
    var soal = $$("fieldset.soal", form);
    var progres = $(".kuis-progres");
    var angka = progres && $("[data-terjawab]", progres);
    var bar = progres && $(".isi i", progres);
    function hitung() {
      var n = 0;
      soal.forEach(function (fs) {
        var ok = !!$("input:checked", fs);
        fs.classList.toggle("terjawab", ok);
        if (ok) { n++; fs.classList.remove("belum"); }
      });
      if (angka) angka.textContent = n;
      if (bar) bar.style.width = (100 * n / soal.length) + "%";
      if (progres) progres.classList.toggle("penuh", n === soal.length);
      var sisa = progres && $("[data-sisa]", progres);
      if (sisa && n === soal.length) sisa.textContent = "";
    }
    form.addEventListener("change", hitung);
    form.addEventListener("submit", function (e) {
      var kosong = soal.filter(function (fs) { return !$("input:checked", fs); });
      if (!kosong.length) return;
      e.preventDefault();
      var pertama = kosong[0];
      pertama.classList.remove("belum");
      void pertama.offsetWidth; // ulangi animasi getar
      pertama.classList.add("belum");
      gulirKe(pertama);
      var radio = $("input", pertama);
      if (radio) setTimeout(function () { radio.focus({ preventScroll: true }); }, kurangiGerak ? 0 : 350);
      var sisa = progres && $("[data-sisa]", progres);
      if (sisa) sisa.textContent = kosong.length + " soal belum dijawab";
    });
    hitung();
  }

  // ---------- 6. Hasil kuis: tampilkan hanya jawaban yang salah ----------
  function aturSaringHasil() {
    var saring = $("[data-saring]");
    if (!saring) return;
    var target = $(saring.dataset.saring);
    saring.addEventListener("change", function () { target.classList.toggle("hanya-salah", saring.checked); });
  }

  // ---------- 7. Materi: penanda posisi baca dan progres baca ----------
  function aturMateri() {
    var isi = $(".isi-materi");
    if (!isi) return;
    var tautan = $$(".daftar-isi a[href^='#']");
    var bagian = tautan.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); }).filter(Boolean);
    function tandai(id) {
      tautan.forEach(function (a) { a.classList.toggle("aktif", a.getAttribute("href") === "#" + id); });
    }
    if ("IntersectionObserver" in window && bagian.length) {
      var terlihat = {};
      var io = new IntersectionObserver(function (entri) {
        entri.forEach(function (en) { terlihat[en.target.id] = en.isIntersecting; });
        var aktif = bagian.filter(function (b) { return terlihat[b.id]; })[0];
        if (aktif) tandai(aktif.id);
      }, { rootMargin: "-80px 0px -55% 0px" });
      bagian.forEach(function (b) { io.observe(b); });
    }
    var garis = $(".progres-baca i");
    if (garis) {
      var jalan = false;
      var perbarui = function () {
        var kotak = isi.getBoundingClientRect();
        var total = kotak.height - window.innerHeight;
        var p = total > 0 ? Math.min(Math.max(-kotak.top / total, 0), 1) : 1;
        garis.style.transform = "scaleX(" + p + ")";
        jalan = false;
      };
      window.addEventListener("scroll", function () { if (!jalan) { jalan = true; requestAnimationFrame(perbarui); } }, { passive: true });
      perbarui();
    }
  }

  // ---------- 8. Hasil: cincin skor dan bar yang terisi saat dibuka ----------
  function aturHasil() {
    var cincin = $(".cincin .isi");
    if (cincin && !kurangiGerak) {
      var target = cincin.style.strokeDashoffset;
      cincin.style.transition = "none";
      cincin.style.strokeDashoffset = cincin.getAttribute("stroke-dasharray");
      void cincin.getBoundingClientRect();
      cincin.style.transition = "";
      requestAnimationFrame(function () { cincin.style.strokeDashoffset = target; });
    }
    $$(".animasi-bar").forEach(function (el) {
      requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.remove("animasi-bar"); }); });
    });
    var tombol = $("[data-akordeon]");
    if (tombol) {
      var semua = $$(tombol.dataset.akordeon);
      tombol.hidden = semua.length < 2;
      tombol.addEventListener("click", function () {
        var buka = semua.some(function (d) { return !d.open; });
        semua.forEach(function (d) { d.open = buka; });
        tombol.textContent = buka ? "Tutup semua" : "Buka semua";
      });
    }
  }

  // ---------- 9. Versi aplikasi (PWA): pasang service worker dan tombol "Instal aplikasi" ----------
  // Chrome Android mengirim event beforeinstallprompt kalau website ini bisa diinstal.
  // Event-nya disimpan, lalu dipakai saat tombol "Instal aplikasi" diketuk.
  var tawaranInstal = null;
  function modeAplikasi() { // true kalau sedang dibuka dari ikon aplikasi, bukan dari browser
    return (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) || window.navigator.standalone === true;
  }
  function tampilTombolPasang(ada) {
    $$("[data-pasang]").forEach(function (b) { b.hidden = !ada; });
  }
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault(); // tahan pop-up bawaan browser, pakai tombol kita sendiri
    if (modeAplikasi()) return;
    tawaranInstal = e;
    tampilTombolPasang(true);
  });

  function aturAplikasi() {
    if ("serviceWorker" in navigator) {
      window.addEventListener("load", function () {
        navigator.serviceWorker.register("/sw.js").catch(function () { /* ditolak browser: website tetap jalan biasa */ });
      });
    }
    var kartu = $("[data-kartu-pasang]");
    if (modeAplikasi()) { // sedang dibuka dari ikon aplikasi: ajakan instal tidak perlu
      if (kartu) kartu.hidden = true;
      tampilTombolPasang(false);
      return;
    }
    tampilTombolPasang(!!tawaranInstal);
    $$("[data-pasang]").forEach(function (b) {
      b.addEventListener("click", function () {
        if (!tawaranInstal) return;
        tawaranInstal.prompt();
        tawaranInstal.userChoice.then(function () { tawaranInstal = null; tampilTombolPasang(false); });
      });
    });
    window.addEventListener("appinstalled", function () {
      tawaranInstal = null;
      tampilTombolPasang(false);
      var teks = $("[data-pasang-teks]");
      if (teks) teks.textContent = "YuLab sudah terpasang. Buka dari ikon YuLab di layar utama HP-mu.";
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    aturPembuka();
    aturTema();
    aturMenu();
    aturToast();
    aturPeriksaLink();
    aturKuis();
    aturSaringHasil();
    aturMateri();
    aturHasil();
    aturAplikasi();
  });
})();
