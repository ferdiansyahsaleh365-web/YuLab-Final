// frontend/static/js/detektif.js
// Tim Front End: interaksi game Detektif Website (halaman game_main.html).
//
// Saat menyelidiki (fase main):
//   1. Tab Pesan / Browser / Profil. Situs dan profil baru tampil setelah tautannya di pesan dibuka,
//      seperti kejadian sungguhan.
//   2. Tiap bagian [data-bag] bisa diketuk: kotak periksa muncul berisi info periksa (alamat asli tautan,
//      alamat pengirim, tentang akun, dan lain-lain) dan tombol tanda. Tautan yang disorot kursor tampil di bilah status.
//   3. Tanda = memilih alasan (atau "kelihatan wajar") di <select name="tanda"> tersembunyi di bagian itu.
//      Select itu ikut terkirim bersama form keputusan (atribut form="form-putusan"), jadi server yang menilai.
//   4. Kotak alat tersembunyi: bagian dengan [data-telur] menyimpan kotak alat berisi 3 alat. Saat bagian itu
//      diperiksa, pemain boleh memakai SATU alat, gratis (POST /game/alat). Hasil alat TIDAK ada di halaman
//      sebelum dipakai, dan server menolak alat kedua.
// Setelah menjawab (fase hasil): animasi vonis, simulasi akibat, saldo yang turun, dan suara.
// Tanpa JavaScript semua tetap bisa dimainkan: pilihan tanda, info periksa, dan tombol alat tampil biasa.
(function () {
  "use strict";

  var kosong = function () {};
  var Efek = window.YuEfek || { Suara: { main: kosong }, animasi: kosong, rayakan: kosong, kurangiGerak: true,
                                ribuan: function (n) { return String(n); } };
  var Suara = Efek.Suara, animasi = Efek.animasi;
  var $ = function (sel, akar) { return (akar || document).querySelector(sel); };
  var $$ = function (sel, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(sel)); };
  var WAJAR = "wajar";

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
    // alasan tanda berurutan: [[kunci, {ikon, nama, arti}], ...] (daftar, supaya urutannya sama dengan di server)
    var urutanAlasan = bacaJson(akar.dataset.jenisTanda, []);
    var jenisTanda = {};
    urutanAlasan.forEach(function (x) { jenisTanda[x[0]] = x[1]; });
    var namaAlat = bacaJson(akar.dataset.alat, []);          // nama 3 alat, tanpa hasilnya
    var alatDipakai = akar.dataset.alatDipakai === "" ? null : Number(akar.dataset.alatDipakai);
    var kotakAlatKetemu = alatDipakai !== null;
    var form = $("#form-putusan");
    var pop = $("[data-pop]", akar);
    var bilahStatus = $("[data-status]", akar);
    var bagian = $$("[data-bag]", akar);
    var aktif = null; // bagian yang sedang diperiksa

    // ---------- 1. Tab Pesan / Browser / Profil ----------
    var tabBar = $("[data-tab-bar]", akar);
    var panel = {};
    $$("[data-panel]", akar).forEach(function (el) { panel[el.dataset.panel] = el; });
    var awalan = "detektif-" + akar.dataset.teka + "-" + akar.dataset.sesi + "-"; // sudah dibuka di kasus ini?
    var terbuka = { pesan: true, situs: !panel.pesan, profil: false };
    ["situs", "profil"].forEach(function (n) {
      try { if (sessionStorage.getItem(awalan + n) === "1") terbuka[n] = true; } catch (e) { /* diblokir: abaikan */ }
    });
    var urutanTab = tabBar ? $$("[role=tab]", tabBar).map(function (t) { return t.dataset.tab; }) : [];

    function tampilTab(nama, fokus) {
      if (!tabBar) return;
      urutanTab.forEach(function (n) {
        var t = $("[data-tab=" + n + "]", tabBar), pilih = n === nama;
        t.setAttribute("aria-selected", String(pilih));
        t.tabIndex = pilih ? 0 : -1;
        panel[n].hidden = !pilih;
      });
      if (fokus) $("[data-tab=" + nama + "]", tabBar).focus();
      tutupPop();
    }

    function bukaPanel(nama) {
      if (!panel[nama]) return;
      if (terbuka[nama]) return tampilTab(nama);
      terbuka[nama] = true;
      try { sessionStorage.setItem(awalan + nama, "1"); } catch (e) { /* abaikan */ }
      tampilTab(nama);
      Suara.main("lanjut");
      var p = panel[nama], muat = $("[data-muat]", p), isi = $("[data-situs], [data-isi-profil]", p);
      if (Efek.kurangiGerak || !muat) return p.classList.remove("belum-dibuka");
      muat.hidden = false;
      setTimeout(function () {
        muat.hidden = true;
        p.classList.remove("belum-dibuka");
        animasi(isi, "masuk");
      }, 650);
    }

    if (tabBar) {
      tabBar.hidden = false;
      urutanTab.forEach(function (n, i) {
        var t = $("[data-tab=" + n + "]", tabBar);
        t.addEventListener("click", function () { Suara.main("klik"); tampilTab(n); });
        t.addEventListener("keydown", function (e) {
          if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
          e.preventDefault();
          var ke = (i + (e.key === "ArrowRight" ? 1 : -1) + urutanTab.length) % urutanTab.length;
          tampilTab(urutanTab[ke], true);
        });
        panel[n].setAttribute("role", "tabpanel");
        panel[n].setAttribute("aria-labelledby", "tab-" + n);
        if (n !== "pesan") panel[n].classList.toggle("belum-dibuka", !terbuka[n]);
      });
      tampilTab(terbuka.situs ? "situs" : "pesan");
    }
    $$("[data-buka]", akar).forEach(function (b) { b.addEventListener("click", function () { bukaPanel(b.dataset.buka); }); });

    // ---------- 2. Bilah status: alamat tautan saat kursor di atasnya ----------
    function tampilStatus(teks) {
      if (!bilahStatus) return;
      bilahStatus.textContent = teks;
      bilahStatus.hidden = !teks;
    }

    // ---------- 3. Tanda bukti dan tanda wajar ----------
    var daftarTanda = $("[data-daftar-tanda]", akar);
    var wadahTanda = $("[data-tanda-saya]", akar);
    if (wadahTanda) wadahTanda.hidden = false;

    function pilihan(el) { return $(".pilih-tanda select", el); }
    function nilaiTanda(el) { // "", kunci alasan, atau "wajar"
      var s = pilihan(el);
      return s && s.value ? s.value.split(":")[1] : "";
    }

    function perbaruiDaftarTanda() {
      var merah = [], hijau = 0;
      bagian.forEach(function (el) {
        var n = nilaiTanda(el);
        if (n === WAJAR) hijau++;
        else if (n) merah.push(el);
      });
      $("[data-jumlah-tanda]", akar).textContent = merah.length;
      $("[data-tanda-kosong]", akar).hidden = merah.length > 0;
      var w = $("[data-jumlah-wajar]", akar);
      w.hidden = !hijau;
      w.textContent = "✅ " + hijau + " bagian kamu anggap wajar (catatan saja, tanpa poin).";
      daftarTanda.innerHTML = "";
      merah.forEach(function (el) {
        var j = jenisTanda[nilaiTanda(el)] || {};
        var li = buat("li");
        var isi = tombol("tanda-item");
        isi.appendChild(buat("strong", "", (j.ikon || "🚩") + " " + (j.nama || "") + ": "));
        isi.appendChild(document.createTextNode(el.dataset.jenis + ", “" + potong($(".isi-bag", el).textContent.trim(), 50) + "”"));
        isi.addEventListener("click", function () { tampilBagian(el); bukaPop(el); });
        var hapus = tombol("hapus-tanda", "×");
        hapus.setAttribute("aria-label", "Hapus tanda: " + el.dataset.jenis);
        hapus.addEventListener("click", function () { setTanda(el, ""); });
        li.appendChild(isi);
        li.appendChild(hapus);
        daftarTanda.appendChild(li);
      });
    }

    function tampilkanTanda(el) { // kelas dan lencana sesuai pilihan di select
      var n = nilaiTanda(el);
      el.classList.toggle("ditandai", !!n && n !== WAJAR);
      el.classList.toggle("diwajarkan", n === WAJAR);
      el.dataset.ikon = n === WAJAR ? "✅" : (n ? (jenisTanda[n] || {}).ikon || "🚩" : "");
      var sr = $(".sr-tanda", el);
      if (!sr) { sr = buat("span", "sr-only sr-tanda"); el.appendChild(sr); }
      sr.textContent = n === WAJAR ? " (kamu tandai wajar)" : (n ? " (ditandai: " + (jenisTanda[n] || {}).nama + ")" : "");
    }

    function setTanda(el, nilai) {
      var s = pilihan(el);
      if (!s) return;
      s.value = nilai ? el.dataset.bag + ":" + nilai : "";
      tampilkanTanda(el);
      Suara.main(nilai && nilai !== WAJAR ? "saring" : "klik");
      animasi(el, nilai ? "tandai" : "lepas");
      perbaruiDaftarTanda();
    }

    function tampilBagian(el) { // pindah ke tab yang memuat bagian ini
      if (!tabBar) return;
      Object.keys(panel).forEach(function (n) { if (panel[n].contains(el) && terbuka[n]) tampilTab(n); });
    }

    // ---------- 4. Kotak periksa dan kotak alat tersembunyi ----------
    var inputTelur = $("[data-telur-ketemu]", akar);
    function catatTelur() { if (inputTelur) inputTelur.value = kotakAlatKetemu ? "1" : "0"; }

    function tampilHasilAlat(j) { // di catatan detektif
      var wadah = $("[data-alat-hasil]", akar);
      wadah.innerHTML = "";
      wadah.className = "telur-isi";
      wadah.appendChild(buat("p", "telur-judul", "🧰 " + j.nama));
      wadah.appendChild(buat("p", "", j.isi));
      wadah.appendChild(buat("p", "meta", "Jatah alat di kasus ini sudah terpakai."));
      var k = $("[data-alat-kosong]", akar);
      if (k) k.hidden = true;
    }

    function pakaiAlat(n, kotak) {
      $$("button", kotak).forEach(function (b) { b.disabled = true; });
      var kirim = new FormData();
      kirim.append("_t", akar.dataset.csrf);
      kirim.append("nomor", n);
      fetch(akar.dataset.alatUrl, { method: "POST", body: kirim, credentials: "same-origin", headers: { "X-Game": "1" } })
        .then(function (r) {
          if (!r.ok) throw new Error("HTTP " + r.status);
          return r.json();
        })
        .then(function (j) {
          alatDipakai = n;
          tampilHasilAlat(j);
          kotak.innerHTML = "";
          kotak.className = "telur-isi";
          kotak.appendChild(buat("p", "telur-judul", "🧰 " + j.nama));
          kotak.appendChild(buat("p", "", j.isi));
          Suara.main("sorot");
          animasi(kotak, "ketemu");
        })
        .catch(function () {
          $$("button", kotak).forEach(function (b) { b.disabled = false; });
          var galat = $(".telur-galat", kotak) || kotak.appendChild(buat("p", "telur-galat"));
          galat.textContent = "Alatnya gagal dipakai. Cek internetmu, lalu coba lagi.";
        });
    }

    function isiTelur(el) {
      var wadah = $("[data-pop-telur]", pop);
      wadah.innerHTML = "";
      wadah.hidden = !el.hasAttribute("data-telur");
      if (wadah.hidden) return;
      var baru = !kotakAlatKetemu;
      kotakAlatKetemu = true;
      catatTelur();
      if (alatDipakai !== null) {
        var lama = buat("div", "telur-isi");
        var hasil = $("[data-alat-hasil]", akar);
        lama.appendChild(buat("p", "telur-judul", "🧰 Kotak alat (sudah kamu pakai: " + namaAlat[alatDipakai] + ")"));
        if (hasil) lama.appendChild(buat("p", "", ($("p:nth-child(2)", hasil) || {}).textContent || ""));
        wadah.appendChild(lama);
        return;
      }
      var kotak = buat("div", "telur-tawaran");
      kotak.appendChild(buat("p", "telur-judul", "🥚 Kotak alat tersembunyi ditemukan!"));
      kotak.appendChild(buat("p", "", "Pilih satu alat. Gratis, tapi cuma bisa satu, jadi pilih yang paling berguna."));
      var aksi = buat("div", "telur-aksi alat-pilihan");
      namaAlat.forEach(function (nama, n) {
        var b = tombol("btn ghost kecil", "🧰 " + nama);
        b.addEventListener("click", function () { pakaiAlat(n, kotak); });
        aksi.appendChild(b);
      });
      kotak.appendChild(aksi);
      wadah.appendChild(kotak);
      if (baru) {
        Suara.main("buka");
        animasi(wadah, "ketemu");
      }
    }

    function isiAksi(el) {
      var wadah = $("[data-pop-aksi]", pop);
      wadah.innerHTML = "";
      var tujuan = { tautan: "situs", tautanprofil: "profil" }[el.dataset.bag];
      if (tujuan) {
        var b = tombol("btn kecil", terbuka[tujuan] ? (tujuan === "situs" ? "Lihat situsnya" : "Lihat profilnya")
                                                   : (tujuan === "situs" ? "Buka tautan ↗" : "Buka profil ↗"));
        b.addEventListener("click", function () { tutupPop(); bukaPanel(tujuan); });
        wadah.appendChild(b);
        wadah.appendChild(buat("p", "meta", "Tautan tidak ditandai. Kalau tujuannya mencurigakan, tandai bagian di halaman yang dibuka."));
        return;
      }
      if (!pilihan(el)) return;
      var sekarang = nilaiTanda(el);
      wadah.appendChild(buat("p", "pop-label", "Tandai mencurigakan karena:"));
      var grid = buat("div", "grid-alasan");
      urutanAlasan.forEach(function (x) {
        var k = x[0], j = x[1];
        var t = tombol("btn-alasan" + (sekarang === k ? " dipilih" : ""));
        t.setAttribute("aria-pressed", String(sekarang === k));
        t.title = j.arti;
        t.appendChild(buat("span", "ikon-alasan", j.ikon));
        t.appendChild(buat("span", "", j.nama));
        t.addEventListener("click", function () { setTanda(el, sekarang === k ? "" : k); tutupPop(true); });
        grid.appendChild(t);
      });
      wadah.appendChild(grid);
      var bawah = buat("div", "aksi-bawah");
      var w = tombol("btn-wajar" + (sekarang === WAJAR ? " dipilih" : ""), "✅ Kelihatan wajar");
      w.setAttribute("aria-pressed", String(sekarang === WAJAR));
      w.addEventListener("click", function () { setTanda(el, sekarang === WAJAR ? "" : WAJAR); tutupPop(true); });
      bawah.appendChild(w);
      if (sekarang) {
        var h = tombol("btn ghost kecil", "Hapus tanda");
        h.addEventListener("click", function () { setTanda(el, ""); tutupPop(true); });
        bawah.appendChild(h);
      }
      wadah.appendChild(bawah);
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
      var pertama = $("[data-pop-telur] button, [data-pop-aksi] button", pop) || $(".pop-tutup", pop);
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
      var label = $(".pilih-tanda", el);
      if (label) label.setAttribute("aria-hidden", "true");
      var s = pilihan(el);
      if (s) {
        s.tabIndex = -1;
        tampilkanTanda(el); // kalau browser mengingat pilihan setelah muat ulang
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
      if (info && /^(tautan|tautanprofil|tombol)$/.test(el.dataset.bag)) {
        el.addEventListener("mouseenter", function () { tampilStatus(info.textContent); });
        el.addEventListener("mouseleave", function () { tampilStatus(""); });
      }
    });
    perbaruiDaftarTanda();
    catatTelur();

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

  // ---------- Timer naik di bilah status (fase main) ----------
  // Menghitung lama menyelidiki sejak kasus dibuka (angka awal dari server) dan sisa waktu bonus cepat.
  // Hanya tampilan: poin dan bonus tetap dihitung server dari waktu saat jawaban dikirim.
  function aturStopwatch(akar) {
    var el = $("[data-stopwatch]", akar);
    if (!el) return;
    var bonus = bacaJson(el.dataset.bonus, []);                  // [[batas detik, persen], ...]
    var mulai = Date.now() - (parseInt(el.dataset.detik, 10) || 0) * 1000;
    var waktu = $("[data-sw-waktu]", el), label = $("[data-sw-label]", el), isi = $(".timer-isi", el);
    function langkah() {
      var d = Math.floor((Date.now() - mulai) / 1000);
      waktu.textContent = Math.floor(d / 60) + ":" + ("0" + (d % 60)).slice(-2);
      var awal = 0, aktif = null;
      for (var i = 0; i < bonus.length; i++) {
        if (d <= bonus[i][0]) { aktif = { persen: bonus[i][1], sisa: bonus[i][0] - d, lebar: bonus[i][0] - awal, pertama: i === 0 }; break; }
        awal = bonus[i][0];
      }
      if (aktif) {
        label.textContent = "bonus +" + aktif.persen + "%: " + aktif.sisa + " dtk lagi";
        isi.style.strokeDashoffset = (100 - 100 * aktif.sisa / aktif.lebar).toFixed(2);
      } else {
        label.textContent = "bonus cepat lewat";
        isi.style.strokeDashoffset = "100";
      }
      el.classList.toggle("waspada", !!aktif && !aktif.pertama);
      el.classList.toggle("habis", !aktif);
    }
    langkah();
    setInterval(langkah, 1000);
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
    else {
      aturMain(akar);
      aturStopwatch(akar);
    }
  });
})();
