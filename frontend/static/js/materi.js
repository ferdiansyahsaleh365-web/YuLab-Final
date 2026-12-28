// frontend/static/js/materi.js
// Tim Front End: interaksi halaman Edukasi dan materi. Semua berjalan di browser, tidak ada yang dikirim ke server.
(function () {
  "use strict";
  function semua(q, el) { return Array.prototype.slice.call((el || document).querySelectorAll(q)); }
  function baca(k) { try { return JSON.parse(localStorage.getItem(k)) || []; } catch (e) { return []; } }
  function simpan(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* diblokir: abaikan */ } }

  function aturCoba(kotak) {
    var jenis = kotak.dataset.jenis;
    if (jenis === "tandai") {
      var tombol = semua(".pesan-tiruan button", kotak);
      var daftar = kotak.querySelector(".temuan");
      var hitung = kotak.querySelector(".hitung");
      var total = tombol.filter(function (b) { return b.dataset.curiga === "1"; }).length;
      var tulis = function () {
        var n = tombol.filter(function (b) { return b.dataset.curiga === "1" && b.classList.contains("dibuka"); }).length;
        hitung.textContent = n === total ? "Semua " + total + " tanda ditemukan!" : "Tanda ditemukan: " + n + " dari " + total;
      };
      tombol.forEach(function (b) {
        b.addEventListener("click", function () {
          if (b.classList.contains("dibuka")) return;
          var curiga = b.dataset.curiga === "1";
          b.classList.add("dibuka", curiga ? "curiga" : "wajar");
          b.setAttribute("aria-pressed", "true");
          var li = document.createElement("li");
          li.className = curiga ? "curiga" : "wajar";
          var j = document.createElement("strong");
          j.textContent = (curiga ? "Mencurigakan: " : "Wajar: ") + b.textContent;
          var s = document.createElement("span");
          s.textContent = b.dataset.sebab;
          li.appendChild(j); li.appendChild(s);
          daftar.insertBefore(li, daftar.firstChild);
          tulis();
        });
      });
      tulis();
      return function () {
        tombol.forEach(function (b) { b.classList.remove("dibuka", "curiga", "wajar"); b.setAttribute("aria-pressed", "false"); });
        daftar.textContent = ""; tulis();
      };
    }
    if (jenis === "pilih") {
      var situasi = semua(".situasi", kotak);
      situasi.forEach(function (st) {
        var balas = st.querySelector(".balasan");
        semua("button", st).forEach(function (b) {
          b.addEventListener("click", function () {
            semua("button", st).forEach(function (x) { x.classList.remove("benar", "salah"); x.setAttribute("aria-pressed", "false"); });
            var tepat = b.dataset.tepat === "1";
            b.classList.add(tepat ? "benar" : "salah");
            b.setAttribute("aria-pressed", "true");
            balas.hidden = false;
            balas.className = "balasan " + (tepat ? "benar" : "salah");
            balas.textContent = (tepat ? "Tepat. " : "Coba pikir lagi. ") + b.dataset.sebab;
          });
        });
      });
      return function () {
        semua("button", kotak).forEach(function (x) { x.classList.remove("benar", "salah"); x.setAttribute("aria-pressed", "false"); });
        semua(".balasan", kotak).forEach(function (p) { p.hidden = true; });
      };
    }
    if (jenis === "langkah") {
      var butir = semua(".alur li", kotak);
      var buka = kotak.querySelector("[data-buka]");
      var ke = 0;
      var teks = function () {
        buka.textContent = ke === 0 ? "Buka langkah pertama" : "Langkah berikutnya (" + ke + "/" + butir.length + ")";
        buka.hidden = ke >= butir.length;
      };
      buka.addEventListener("click", function () { if (ke < butir.length) { butir[ke].hidden = false; ke++; teks(); } });
      return function () { butir.forEach(function (l) { l.hidden = true; }); ke = 0; teks(); };
    }
    if (jenis === "banding") {
      var opsi = semua(".pilihan-coba button", kotak);
      var isi = kotak.querySelector(".meter i");
      var balasan = kotak.querySelector(".balasan");
      opsi.forEach(function (b) {
        b.addEventListener("click", function () {
          opsi.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
          var n = Number(b.dataset.nilai);
          isi.style.width = n + "%";
          isi.className = n < 40 ? "lemah" : n < 80 ? "sedang" : "kuat";
          balasan.hidden = false;
          balasan.textContent = (n < 40 ? "Lemah. " : n < 80 ? "Lumayan. " : "Kuat. ") + b.dataset.sebab;
        });
      });
      return function () {
        opsi.forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        isi.style.width = "0"; balasan.hidden = true;
      };
    }
  }

  function aturLangkah(artikel) {
    var bagian = semua("section.level", artikel);
    var bilah = artikel.querySelector(".bilah-langkah");
    var arah = artikel.querySelector(".arah-langkah");
    if (!bagian.length || !bilah || !arah) return;
    var wadah = bilah.querySelector(".titik-langkah");
    var tombolMode = bilah.querySelector("[data-mode]");
    var posisi = arah.querySelector("[data-posisi]");
    var mundur = arah.querySelector('[data-arah="-1"]');
    var maju = arah.querySelector('[data-arah="1"]');
    var kunci = "yulab-materi-" + artikel.dataset.bab;
    var dibaca = baca(kunci);
    var kini = 0;

    var titik = bagian.map(function (s, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = String(i + 1);
      b.setAttribute("aria-label", "Sub-bab " + (i + 1));
      b.addEventListener("click", function () { pindah(i, true); });
      wadah.appendChild(b);
      return b;
    });

    function tampil(i) {
      kini = i;
      bagian.forEach(function (s, n) { s.classList.toggle("tampil", n === i); });
      if (dibaca.indexOf(bagian[i].id) < 0) { dibaca.push(bagian[i].id); simpan(kunci, dibaca); }
      titik.forEach(function (b, n) {
        b.classList.toggle("sudah", dibaca.indexOf(bagian[n].id) >= 0);
        if (n === i) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
      });
      semua(".daftar-isi a").forEach(function (a) { a.classList.toggle("aktif", a.getAttribute("href") === "#" + bagian[i].id); });
      posisi.textContent = (i + 1) + " dari " + bagian.length;
      mundur.disabled = i === 0;
      maju.textContent = i === bagian.length - 1 ? "Praktikkan di game" : "Lanjut";
    }
    function pindah(i, gulir) {
      tampil(i);
      if (history.replaceState) history.replaceState(null, "", "#" + bagian[i].id);
      if (gulir) (artikel.classList.contains("mode-langkah") ? bilah : bagian[i]).scrollIntoView({ block: "start" });
    }
    function dariAlamat() {
      var id = location.hash.slice(1);
      var i = bagian.map(function (s) { return s.id; }).indexOf(id);
      if (i >= 0) { tampil(i); bagian[i].scrollIntoView({ block: "start" }); }
      return i >= 0;
    }

    mundur.addEventListener("click", function () { if (kini > 0) pindah(kini - 1, true); });
    maju.addEventListener("click", function () {
      if (kini < bagian.length - 1) pindah(kini + 1, true);
      else document.getElementById("praktik").scrollIntoView({ block: "start" });
    });
    tombolMode.addEventListener("click", function () {
      var semuaTampil = artikel.classList.contains("mode-langkah");
      artikel.classList.toggle("mode-langkah", !semuaTampil);
      arah.hidden = semuaTampil;
      tombolMode.setAttribute("aria-pressed", String(semuaTampil));
      tombolMode.textContent = semuaTampil ? "Satu per satu" : "Tampilkan semua";
    });

    artikel.classList.add("mode-langkah");
    bilah.hidden = false;
    arah.hidden = false;
    window.addEventListener("hashchange", dariAlamat);
    if (!dariAlamat()) tampil(0);
  }

  function aturKemajuan() {
    semua("[data-dibaca]").forEach(function (el) {
      var total = Number(el.dataset.jumlah);
      var n = Math.min(baca("yulab-materi-" + el.dataset.dibaca).length, total);
      if (!n) return;
      el.textContent = n + " dari " + total + " sub-bab dibuka";
      var batang = el.closest(".kartu").querySelector(".batang-baca i");
      if (batang) batang.style.width = (n / total * 100) + "%";
    });
  }

  semua(".coba").forEach(function (kotak) {
    var ulang = aturCoba(kotak);
    if (ulang) kotak.querySelector("[data-ulang]").addEventListener("click", ulang);
  });
  semua(".daftar-cek").forEach(function (f) {
    f.addEventListener("change", function () {
      f.querySelector(".cek-selesai").hidden = !semua("input", f).every(function (i) { return i.checked; });
    });
  });
  var artikel = document.querySelector(".isi-materi[data-bab]");
  if (artikel) aturLangkah(artikel);
  aturKemajuan();
})();
