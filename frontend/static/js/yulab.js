// frontend/static/js/yulab.js
// Tim Front End: semua interaksi di website. Setiap fitur memeriksa dulu apakah elemennya ada di halaman,
// dan halaman tetap bisa dipakai walaupun JavaScript mati (isi utama selalu dikirim dari server).
(function () {
  "use strict";

  var $ = function (sel, akar) { return (akar || document).querySelector(sel); };
  var $$ = function (sel, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(sel)); };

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
  // Tinggi bilah navigasi disimpan di CSS (--tinggi-nav), supaya bilah status game menempel tepat di bawahnya.
  function aturTinggiNav() {
    var nav = $(".nav");
    if (!nav) return;
    function ukur() { document.documentElement.style.setProperty("--tinggi-nav", nav.offsetHeight + "px"); }
    ukur();
    window.addEventListener("resize", ukur);
  }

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
    window.addEventListener("resize", function () { if (window.innerWidth > 1080) tutupMenu(); });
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

  // ---------- 5. Materi: penanda posisi baca dan progres baca ----------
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

  // ---------- 6. Versi aplikasi (PWA): pasang service worker dan tombol "Instal aplikasi" ----------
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

  // tombol lihat/sembunyikan password di halaman masuk dan daftar akun
  function aturSandi() {
    $$(".kartu-akun input[type=password]").forEach(function (input) {
      var bungkus = document.createElement("div");
      var tombol = document.createElement("button");
      bungkus.className = "kolom-sandi";
      tombol.type = "button";
      tombol.className = "btn ghost kecil";
      var mata = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>';
      var mataBuka = mata + "</svg>";
      var mataCoret = mata + '<path d="M4 4l16 16"/></svg>';
      tombol.innerHTML = mataBuka;
      tombol.setAttribute("aria-label", "Lihat password");
      input.parentNode.insertBefore(bungkus, input);
      bungkus.appendChild(input);
      bungkus.appendChild(tombol);
      tombol.addEventListener("click", function () {
        var tersembunyi = input.type === "password";
        input.type = tersembunyi ? "text" : "password";
        tombol.innerHTML = tersembunyi ? mataCoret : mataBuka;
        tombol.setAttribute("aria-label", (tersembunyi ? "Sembunyikan" : "Lihat") + " password");
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    aturSandi();
    aturPembuka();
    aturTema();
    aturMenu();
    aturTinggiNav();
    aturToast();
    aturPeriksaLink();
    aturMateri();
    aturAplikasi();
  });
})();
