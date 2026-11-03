// frontend/static/js/detektif.js
// Tim Front End: interaksi game Detektif Website (halaman game_main.html).
//
// Saat menyelidiki (fase main):
//   1. Tab Pesan / Browser. Situsnya baru tampil setelah tautan di pesan dibuka, seperti kejadian sungguhan.
//   2. Tiap bagian [data-bag] bisa diketuk: kotak periksa muncul berisi info periksa (alamat asli tautan,
//      alamat pengirim, dan lain-lain) dan tombol Tandai. Tautan yang diarahkan kursor tampil di bilah status.
//   3. Tandai = mencentang kotak centang tersembunyi di bagian itu. Kotak centang itu ikut terkirim bersama
//      form keputusan (atribut form="form-putusan"), jadi server yang menghitung bukti benar atau salah.
//   4. Petunjuk tersembunyi: bagian dengan [data-telur] menyimpan petunjuk. Saat bagian itu diperiksa,
//      tawaran "Buka? -X poin" muncul. Kalau dibuka, isinya diambil dari server (POST /game/petunjuk).
//      Kunci jawaban dan isi petunjuk TIDAK ada di halaman sebelum dibuka.
// Setelah menjawab (fase hasil): animasi vonis, simulasi akibat, saldo yang turun, dan suara.
// Tanpa JavaScript semua tetap bisa dimainkan: kotak centang, info periksa, dan daftar petunjuk tampil biasa.
(function () {
  "use strict";

  var kosong = function () {};
  var Efek = window.YuEfek || { Suara: { main: kosong }, animasi: kosong, rayakan: kosong, kurangiGerak: true,
                                ribuan: function (n) { return String(n); } };
  var Suara = Efek.Suara, animasi = Efek.animasi;
  var $ = function (sel, akar) { return (akar || document).querySelector(sel); };
  var $$ = function (sel, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(sel)); };

  function buat(tag, kelas, teks) {
    var el = document.createElement(tag);
    if (kelas) el.className = kelas;
    if (teks !== undefined) el.textContent = teks;
    return el;
  }
  function tombol(kelas, teks) {
    var b = buat("button", kelas, teks);
    b.type = "button";
    return b;
  }
  function potong(teks, maks) { return teks.length > maks ? teks.slice(0, maks - 1) + "…" : teks; }
  function bacaJson(teks, cadangan) { try { return JSON.parse(teks); } catch (e) { return cadangan; } }

  // ================= Fase main: menyelidiki =================
  function aturMain(akar) {
    var infoPetunjuk = bacaJson(akar.dataset.petunjuk, []);   // [{nama, biaya}] tanpa isi
    var dibuka = bacaJson(akar.dataset.dibuka, []);            // nomor petunjuk yang sudah dibuka
    var ketemu = {};                                            // nomor petunjuk tersembunyi yang sudah ditemukan
    dibuka.forEach(function (n) { ketemu[n] = true; });
    var form = $("#form-putusan");
    var pop = $("[data-pop]", akar);
    var bilahStatus = $("[data-status]", akar);
    var bagian = $$("[data-bag]", akar);
    var aktif = null; // bagian yang sedang diperiksa

    // ---------- 1. Tab Pesan / Browser ----------
    var tabBar = $("[data-tab-bar]", akar);
    var panelPesan = $("[data-panel=pesan]", akar), panelSitus = $("[data-panel=situs]", akar);
    var muat = $("[data-muat]", akar);
    var kunci = "detektif-" + akar.dataset.teka + "-" + akar.dataset.sesi; // sudah membuka tautan di kasus ini?
    var sudahBuka = !panelPesan;
    try { if (sessionStorage.getItem(kunci) === "1") sudahBuka = true; } catch (e) { /* diblokir: abaikan */ }

    function tampilTab(nama, fokus) {
      if (!tabBar) return;
      [["pesan", panelPesan], ["situs", panelSitus]].forEach(function (x) {
        var t = $("[data-tab=" + x[0] + "]", tabBar), pilih = x[0] === nama;
        t.setAttribute("aria-selected", String(pilih));
        t.tabIndex = pilih ? 0 : -1;
        x[1].hidden = !pilih;
      });
      if (fokus) $("[data-tab=" + nama + "]", tabBar).focus();
      tutupPop();
    }

    function bukaSitus() {
      if (sudahBuka) return tampilTab("situs");
      sudahBuka = true;
      try { sessionStorage.setItem(kunci, "1"); } catch (e) { /* abaikan */ }
      tampilTab("situs");
      Suara.main("lanjut");
      var situs = $("[data-situs]", panelSitus);
      if (Efek.kurangiGerak || !muat) return panelSitus.classList.remove("belum-dibuka");
      muat.hidden = false;
      setTimeout(function () {
        muat.hidden = true;
        panelSitus.classList.remove("belum-dibuka");
        animasi(situs, "masuk");
      }, 650);
    }

    if (tabBar) {
      tabBar.hidden = false;
      $$("[role=tab]", tabBar).forEach(function (t) {
        t.setAttribute("role", "tab");
        t.addEventListener("click", function () { Suara.main("klik"); tampilTab(t.dataset.tab); });
        t.addEventListener("keydown", function (e) {
          if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
            e.preventDefault();
            tampilTab(t.dataset.tab === "pesan" ? "situs" : "pesan", true);
          }
        });
      });
      panelPesan.setAttribute("role", "tabpanel");
      panelSitus.setAttribute("role", "tabpanel");
      panelPesan.setAttribute("aria-labelledby", "tab-pesan");
      panelSitus.setAttribute("aria-labelledby", "tab-situs");
      panelSitus.classList.toggle("belum-dibuka", !sudahBuka);
      tampilTab(sudahBuka ? "situs" : "pesan");
    }
    $$("[data-buka-situs]", akar).forEach(function (b) { b.addEventListener("click", bukaSitus); });

    // ---------- 2. Bilah status: alamat tautan saat kursor di atasnya ----------
    function tampilStatus(teks) {
      if (!bilahStatus) return;
      bilahStatus.textContent = teks;
      bilahStatus.hidden = !teks;
    }

    // ---------- 3. Tanda bukti ----------
    var daftarTanda = $("[data-daftar-tanda]", akar);
    var wadahTanda = $("[data-tanda-saya]", akar);
    if (wadahTanda) wadahTanda.hidden = false;

    function kotakCentang(el) { return $(".cek-tanda input", el); }

    function perbaruiDaftarTanda() {
      var ditandai = bagian.filter(function (el) { var c = kotakCentang(el); return c && c.checked; });
      $("[data-jumlah-tanda]", akar).textContent = ditandai.length;
      $("[data-tanda-kosong]", akar).hidden = ditandai.length > 0;
      daftarTanda.innerHTML = "";
      ditandai.forEach(function (el) {
        var li = buat("li");
        var isi = buat("button", "tanda-item");
        isi.type = "button";
        isi.appendChild(buat("strong", "", el.dataset.jenis + ": "));
        isi.appendChild(document.createTextNode(potong($(".isi-bag", el).textContent.trim(), 60)));
        isi.addEventListener("click", function () { tampilBagian(el); bukaPop(el); });
        var hapus = tombol("hapus-tanda", "×");
        hapus.setAttribute("aria-label", "Hapus tanda: " + el.dataset.jenis);
        hapus.addEventListener("click", function () { setTanda(el, false); });
        li.appendChild(isi);
        li.appendChild(hapus);
        daftarTanda.appendChild(li);
      });
    }

    function setTanda(el, nilai) {
      var cek = kotakCentang(el);
      if (!cek) return;
      cek.checked = nilai;
      el.classList.toggle("ditandai", nilai);
      var sr = $(".sr-tanda", el);
      if (nilai && !sr) el.appendChild(buat("span", "sr-only sr-tanda", " (ditandai mencurigakan)"));
      if (!nilai && sr) sr.remove();
      Suara.main(nilai ? "saring" : "klik");
      animasi(el, nilai ? "tandai" : "lepas");
      perbaruiDaftarTanda();
    }

    function tampilBagian(el) { // pindah ke tab yang memuat bagian ini
      if (!tabBar) return;
      if (panelPesan.contains(el)) tampilTab("pesan");
      else if (sudahBuka) tampilTab("situs");
    }

    // ---------- 4. Kotak periksa dan petunjuk tersembunyi ----------
    var telurDiTemukan = $("[data-telur-ketemu]", akar);
    function catatTelur() { if (telurDiTemukan) telurDiTemukan.value = Object.keys(ketemu).length; }

    function tambahDaftarPetunjuk(j) {
      var daftar = $("[data-daftar-petunjuk]", akar);
      var li = buat("li", "terbuka");
      li.dataset.dibuka = j.nomor;
      li.appendChild(buat("strong", "", j.nama));
      li.appendChild(document.createTextNode(" "));
      li.appendChild(buat("span", "meta", "−" + j.biaya + " poin"));
      li.appendChild(buat("p", "", j.isi));
      daftar.appendChild(li);
      var kosongEl = $("[data-petunjuk-kosong]", akar);
      if (kosongEl) kosongEl.hidden = true;
      var terpakai = $("[data-terpakai]", akar);
      terpakai.textContent = "(terpakai " + j.terpakai + " poin)";
      terpakai.hidden = false;
    }

    function bukaPetunjuk(n, kotak, tombolBuka) {
      tombolBuka.disabled = true;
      var kirim = new FormData();
      kirim.append("_t", akar.dataset.csrf);
      kirim.append("nomor", n);
      fetch(akar.dataset.petunjukUrl, { method: "POST", body: kirim, credentials: "same-origin", headers: { "X-Game": "1" } })
        .then(function (r) {
          if (!r.ok) throw new Error("HTTP " + r.status);
          return r.json();
        })
        .then(function (j) {
          if (dibuka.indexOf(n) < 0) { dibuka.push(n); tambahDaftarPetunjuk(j); }
          kotak.innerHTML = "";
          kotak.className = "telur-isi";
          kotak.appendChild(buat("p", "telur-judul", "🥚 " + j.nama + " (−" + j.biaya + " poin)"));
          kotak.appendChild(buat("p", "", j.isi));
          Suara.main("sorot");
          animasi(kotak, "ketemu");
        })
        .catch(function () {
          tombolBuka.disabled = false;
          var galat = $(".telur-galat", kotak) || kotak.appendChild(buat("p", "telur-galat"));
          galat.textContent = "Petunjuknya gagal dibuka. Cek internetmu, lalu coba lagi.";
        });
    }

    function isiTelur(el) {
      var wadah = $("[data-pop-telur]", pop);
      wadah.innerHTML = "";
      var nomor = (el.dataset.telur || "").split(" ").filter(Boolean).map(Number);
      var baru = false;
      nomor.forEach(function (n) {
        if (!ketemu[n]) { ketemu[n] = true; baru = true; }
        if (dibuka.indexOf(n) >= 0) { // sudah dibuka: tampilkan lagi isinya
          var li = $("[data-daftar-petunjuk] [data-dibuka='" + n + "'] p", akar);
          var lama = buat("div", "telur-isi");
          lama.appendChild(buat("p", "telur-judul", "🥚 " + infoPetunjuk[n].nama + " (sudah kamu buka)"));
          if (li) lama.appendChild(buat("p", "", li.textContent));
          wadah.appendChild(lama);
          return;
        }
        var p = infoPetunjuk[n];
        var kotak = buat("div", "telur-tawaran");
        kotak.appendChild(buat("p", "telur-judul", "🥚 Petunjuk tersembunyi ditemukan!"));
        kotak.appendChild(buat("p", "", p.nama + ". Mau dibuka? Poinmu dipotong " + p.biaya + "."));
        var aksi = buat("div", "telur-aksi");
        var ya = tombol("btn kecil", "Buka (−" + p.biaya + " poin)");
        var tidak = tombol("btn ghost kecil", "Nggak usah");
        ya.addEventListener("click", function () { bukaPetunjuk(n, kotak, ya); });
        tidak.addEventListener("click", function () {
          kotak.remove();
          wadah.hidden = !wadah.children.length;
          Suara.main("klik");
        });
        aksi.appendChild(ya);
        aksi.appendChild(tidak);
        kotak.appendChild(aksi);
        wadah.appendChild(kotak);
      });
      wadah.hidden = !wadah.children.length;
      catatTelur();
      if (baru) {
        Suara.main("buka");
        animasi(wadah, "ketemu");
      }
    }

    function isiAksi(el) {
      var wadah = $("[data-pop-aksi]", pop);
      wadah.innerHTML = "";
      if (el.dataset.bag === "tautan") {
        var b = tombol("btn kecil", sudahBuka ? "Lihat situsnya" : "Buka tautan ↗");
        b.addEventListener("click", function () { tutupPop(); bukaSitus(); });
        wadah.appendChild(b);
        wadah.appendChild(buat("p", "meta", "Tautan tidak ditandai. Kalau alamatnya mencurigakan, tandai alamat di bilah browser."));
        return;
      }
      var cek = kotakCentang(el);
      if (!cek) return;
      var t = tombol(cek.checked ? "btn ghost kecil" : "btn kecil tombol-tandai", cek.checked ? "Hapus tanda" : "🚩 Tandai mencurigakan");
      t.addEventListener("click", function () { setTanda(el, !cek.checked); tutupPop(true); });
      wadah.appendChild(t);
    }

    function posisikan(el) {
      if (window.innerWidth < 700) { // HP: kotak periksa jadi lembar di bawah layar
        pop.classList.add("lembar");
        pop.style.left = pop.style.top = "";
        // geser halaman kalau bagian yang diperiksa tertutup lembar
        var tertutup = el.getBoundingClientRect().bottom - (window.innerHeight - pop.offsetHeight - 12);
        if (tertutup > 0) window.scrollBy({ top: tertutup, behavior: Efek.kurangiGerak ? "auto" : "smooth" });
        return;
      }
      pop.classList.remove("lembar");
      var rA = akar.getBoundingClientRect(), rB = el.getBoundingClientRect();
      var lebar = pop.offsetWidth;
      var x = Math.min(Math.max(rB.left - rA.left, 8), rA.width - lebar - 8);
      pop.style.left = Math.max(x, 0) + "px";
      pop.style.top = (rB.bottom - rA.top + 8) + "px";
      var r = pop.getBoundingClientRect();
      if (r.bottom > window.innerHeight) window.scrollBy({ top: r.bottom - window.innerHeight + 16, behavior: Efek.kurangiGerak ? "auto" : "smooth" });
    }

    function bukaPop(el) {
      if (aktif) aktif.classList.remove("diperiksa");
      aktif = el;
      el.classList.add("diperiksa");
      Suara.main("klik");
      $("[data-pop-jenis]", pop).textContent = "Periksa: " + el.dataset.jenis;
      $("[data-pop-kutip]", pop).textContent = "“" + potong($(".isi-bag", el).textContent.trim(), 120) + "”";
      var info = $(".info-periksa", el), popInfo = $("[data-pop-info]", pop);
      popInfo.textContent = info ? "🔍 " + info.textContent
                                 : "Tidak ada info tambahan di bagian ini. Nilai dari isinya: wajar, atau ada yang janggal?";
      popInfo.classList.toggle("tanpa-info", !info);
      isiTelur(el);
      isiAksi(el);
      pop.hidden = false;
      posisikan(el);
      var pertama = $("button:not(.pop-tutup)", pop) || $(".pop-tutup", pop);
      pertama.focus({ preventScroll: true });
    }

    function tutupPop(kembalikanFokus) {
      if (!pop || pop.hidden) return;
      pop.hidden = true;
      if (aktif) {
        aktif.classList.remove("diperiksa");
        if (kembalikanFokus === true) aktif.focus({ preventScroll: true });
      }
      aktif = null;
    }

    bagian.forEach(function (el) {
      el.tabIndex = 0;
      el.setAttribute("role", "button");
      el.setAttribute("aria-haspopup", "dialog");
      var label = $(".cek-tanda", el);
      if (label) label.setAttribute("aria-hidden", "true");
      var cek = kotakCentang(el);
      if (cek) {
        cek.tabIndex = -1;
        el.classList.toggle("ditandai", cek.checked); // kalau browser mengingat centang setelah muat ulang
      }
      el.addEventListener("click", function (e) {
        e.preventDefault();
        if (aktif === el) return tutupPop();
        bukaPop(el);
      });
      el.addEventListener("keydown", function (e) {
        if (e.target !== el || (e.key !== "Enter" && e.key !== " ")) return;
        e.preventDefault();
        bukaPop(el);
      });
      var info = $(".info-periksa", el);
      if (info && (el.dataset.bag === "tautan" || el.dataset.bag === "tombol")) {
        el.addEventListener("mouseenter", function () { tampilStatus(info.textContent); });
        el.addEventListener("mouseleave", function () { tampilStatus(""); });
      }
    });
    perbaruiDaftarTanda();

    $("[data-pop-tutup]", pop).addEventListener("click", function () { tutupPop(true); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") tutupPop(true); });
    document.addEventListener("click", function (e) {
      if (!pop.hidden && !pop.contains(e.target) && !e.target.closest("[data-bag]") && !e.target.closest(".daftar-tanda")) tutupPop();
    });
    window.addEventListener("resize", function () { if (aktif) posisikan(aktif); });

    if (form) form.addEventListener("submit", catatTelur);
  }

  // ================= Fase hasil: vonis dan simulasi akibat =================
  function hitungTurun(el) {
    var angka = el.dataset.saldo.split(" ").map(Number), awal = angka[0], akhir = angka[1], mulai = null;
    el.textContent = "Rp" + Efek.ribuan(awal);
    function langkah(t) {
      if (mulai === null) mulai = t;
      var p = Math.min((t - mulai) / 1600, 1);
      el.textContent = "Rp" + Efek.ribuan(Math.round(awal - (awal - akhir) * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(langkah);
      else animasi(el, "habis");
    }
    setTimeout(function () { requestAnimationFrame(langkah); }, 700);
  }

  function aturVonis(akar) {
    var vonis = $("[data-vonis]", akar);
    if (!vonis) return;
    var jenis = vonis.dataset.vonis;
    if (jenis === "tepat") {
      Efek.rayakan(false);
      Suara.main("lulus");
    } else if (jenis === "nyaris") {
      Suara.main("buka");
      animasi(vonis, "berhasil");
    } else {
      var akibat = $("[data-akibat]", vonis);
      Suara.main("pecah");
      setTimeout(function () { Suara.main("gagal"); }, 450);
      animasi(akibat, "guncang");
      var saldo = akibat && $("[data-saldo]", akibat);
      if (saldo && !Efek.kurangiGerak) hitungTurun(saldo);
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var akar = $("[data-detektif]");
    if (!akar || !document.body.closest) return;
    if (akar.dataset.fase === "hasil") aturVonis(akar);
    else aturMain(akar);
  });
})();
