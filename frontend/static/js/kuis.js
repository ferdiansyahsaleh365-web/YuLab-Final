// frontend/static/js/kuis.js
// Tim Front End: kuis mode kartu (satu soal per layar) untuk kuis awal dan kuis tiap bab.
//
// Cara kerjanya:
//   1. Form kuis biasa tetap ada di halaman dan tetap dipakai kalau JavaScript mati.
//      Di mode kartu, soal-soal di form disembunyikan lalu ditampilkan satu per satu sebagai kartu.
//   2. Saat pilihan diketuk, jawaban dikirim ke /kuis/cek. Server memeriksa dan MENGUNCI jawaban itu,
//      lalu membalas: benar atau tidak, jawaban yang tepat, dan penjelasannya.
//      Kunci jawaban tidak pernah ada di halaman sebelum pengunjung menjawab.
//   3. Radio di form ikut dicentang, jadi di akhir form dikirim seperti biasa dan halaman hasil tidak berubah.
// Suara, animasi, dan confetti memakai efek.js (window.YuEfek), sama seperti game Human Firewall.
(function () {
  "use strict";

  var kosong = function () {};
  var Efek = window.YuEfek || { Suara: { main: kosong }, animasi: kosong, rayakan: kosong, kurangiGerak: true };
  var Suara = Efek.Suara, animasi = Efek.animasi, kurangiGerak = Efek.kurangiGerak;
  var $ = function (sel, akar) { return (akar || document).querySelector(sel); };
  var $$ = function (sel, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(sel)); };
  var HURUF = ["A", "B", "C", "D", "E", "F"];

  function buat(tag, kelas, teks) {
    var el = document.createElement(tag);
    if (kelas) el.className = kelas;
    if (teks !== undefined) el.textContent = teks;
    return el;
  }

  function aturKuisKartu() {
    var form = $("form[data-kuis][data-cek]");
    if (!form || !window.fetch || !window.FormData) return;
    var fieldset = $$("fieldset.soal", form);
    if (!fieldset.length) return;
    var token = ($("input[name=_t]", form) || {}).value || "";
    var kotakNama = $(".kotak", form); // kolom nama panggilan (hanya di kuis awal)

    // ambil isi soal dari form
    var data = fieldset.map(function (fs) {
      var legend = fs.querySelector("legend").cloneNode(true);
      var nomor = legend.querySelector(".nomor");
      if (nomor) nomor.remove();
      return {
        tanya: legend.textContent.trim(),
        opsi: $$("label.opsi", fs).map(function (l) { return l.textContent.trim(); }),
        radio: $$("input[type=radio]", fs),
        terjawab: false
      };
    });
    var n = data.length, ke = 0, skor = 0, combo = 0, comboTerbaik = 0, sibuk = false;

    // ---------- panggung kartu ----------
    var panggung = buat("section", "kuis-panggung");
    panggung.setAttribute("aria-label", "Soal kuis");
    var titik = buat("ol", "kuis-titik");
    titik.setAttribute("aria-hidden", "true");
    data.forEach(function () { titik.appendChild(buat("li")); });
    var atas = buat("div", "kuis-atas");
    var posisi = buat("span", "kuis-posisi");
    var comboEl = buat("span", "kuis-combo");
    comboEl.hidden = true;
    atas.appendChild(posisi);
    atas.appendChild(comboEl);
    var kartu = buat("div", "kartu-soal");
    var judul = buat("h2", "kuis-tanya");
    judul.id = "kuis-tanya";
    judul.tabIndex = -1;
    var opsiWadah = buat("div", "kuis-opsi");
    opsiWadah.setAttribute("role", "group");
    opsiWadah.setAttribute("aria-labelledby", "kuis-tanya");
    var umpan = buat("div", "kuis-umpan");
    umpan.setAttribute("role", "status");
    umpan.hidden = true;
    kartu.appendChild(judul);
    kartu.appendChild(opsiWadah);
    kartu.appendChild(umpan);
    panggung.appendChild(titik);
    panggung.appendChild(atas);
    panggung.appendChild(kartu);
    form.insertBefore(panggung, fieldset[0]);
    form.classList.add("mode-kartu");

    function terlihat(el) {
      var r = el.getBoundingClientRect();
      return r.top >= 60 && r.bottom <= window.innerHeight;
    }

    function tampilSoal() {
      var d = data[ke];
      posisi.textContent = "Soal " + (ke + 1) + " dari " + n;
      judul.textContent = d.tanya;
      opsiWadah.innerHTML = "";
      d.opsi.forEach(function (teks, i) {
        var b = buat("button", "btn-pilihan");
        b.type = "button";
        var huruf = buat("span", "huruf-pilihan", HURUF[i]);
        huruf.setAttribute("aria-hidden", "true");
        b.appendChild(huruf);
        b.appendChild(buat("span", "", teks));
        b.addEventListener("click", function () { pilih(i); });
        opsiWadah.appendChild(b);
      });
      umpan.hidden = true;
      umpan.innerHTML = "";
      umpan.className = "kuis-umpan";
      $$("li", titik).forEach(function (li, i) { li.classList.toggle("sekarang", i === ke); });
    }

    // ---------- menjawab: dikirim ke server, server yang menilai ----------
    function pilih(i) {
      var d = data[ke];
      if (sibuk || d.terjawab) return;
      sibuk = true;
      var tombol = $$(".btn-pilihan", opsiWadah);
      tombol.forEach(function (b) { b.disabled = true; });
      tombol[i].classList.add("dipilih");
      Suara.main("klik");
      var kirim = new FormData();
      kirim.append("_t", token);
      kirim.append("kuis", form.dataset.kuisId);
      kirim.append("nomor", ke);
      kirim.append("pilihan", i);
      fetch(form.dataset.cek, { method: "POST", body: kirim, credentials: "same-origin" })
        .then(function (r) {
          if (!r.ok) throw new Error("HTTP " + r.status);
          return r.json();
        })
        .then(function (j) { sibuk = false; tunjukkan(j); })
        .catch(function () {
          sibuk = false;
          tombol.forEach(function (b) { b.disabled = false; });
          tombol[i].classList.remove("dipilih");
          umpan.className = "kuis-umpan galat";
          umpan.textContent = "Jawabanmu belum terkirim. Cek internetmu, lalu ketuk pilihanmu lagi.";
          umpan.hidden = false;
        });
    }

    function tunjukkan(j) {
      var d = data[ke];
      d.terjawab = true;
      if (d.radio[j.pilihan]) d.radio[j.pilihan].checked = true; // ikut terkirim bersama form di akhir
      $$(".btn-pilihan", opsiWadah).forEach(function (b, k) {
        b.classList.remove("dipilih");
        if (k === j.tepat) b.classList.add("tepat");
        else if (k === j.pilihan) b.classList.add("keliru");
        else b.classList.add("pudar");
      });
      $$("li", titik)[ke].classList.add(j.benar ? "tepat" : "keliru");

      var vonis = buat("strong", "kuis-vonis");
      if (j.benar) {
        skor++;
        combo++;
        comboTerbaik = Math.max(comboTerbaik, combo);
        vonis.textContent = "Benar!";
        if (combo >= 3) vonis.appendChild(buat("span", "sr-only", " " + combo + " jawaban benar beruntun."));
      } else {
        combo = 0;
        vonis.textContent = "Belum tepat. Jawabannya " + HURUF[j.tepat] + ": " + d.opsi[j.tepat];
      }
      umpan.innerHTML = "";
      umpan.appendChild(vonis);
      umpan.appendChild(buat("p", "", j.jelas));
      var tombolLanjut = buat("button", "btn", ke + 1 < n ? "Soal berikutnya" : "Lihat ringkasan");
      tombolLanjut.type = "button";
      tombolLanjut.addEventListener("click", lanjut);
      umpan.appendChild(tombolLanjut);
      umpan.className = "kuis-umpan " + (j.benar ? "benar" : "salah");
      umpan.hidden = false;

      if (j.benar && combo >= 3) {
        comboEl.textContent = "🔥 " + combo + " benar beruntun";
        comboEl.hidden = false;
        animasi(comboEl, "naik");
        Suara.main("combo", combo);
      } else if (j.benar) {
        Suara.main("benar");
      } else {
        comboEl.hidden = true;
        Suara.main("salah");
      }
      animasi(kartu, j.benar ? "berhasil" : "goyang");
      if (kotakNama) kotakNama.classList.add("tersimpan"); // nama panggilan tetap ikut terkirim
      tombolLanjut.focus({ preventScroll: true });
      if (!terlihat(umpan)) umpan.scrollIntoView({ behavior: kurangiGerak ? "auto" : "smooth", block: "nearest" });
    }

    // ---------- pindah soal ----------
    function lanjut() {
      if (ke + 1 >= n) return tamat();
      function ganti() {
        kartu.classList.remove("keluar");
        ke++;
        tampilSoal();
        if (!terlihat(panggung)) panggung.scrollIntoView({ behavior: "auto", block: "start" });
        judul.focus({ preventScroll: true });
      }
      if (kurangiGerak) return ganti();
      Suara.main("lanjut");
      kartu.classList.add("keluar");
      setTimeout(function () { ganti(); animasi(kartu, "masuk"); }, 200);
    }

    function tamat() {
      var bagus = skor / n >= 0.7;
      form.classList.add("tamat");
      posisi.textContent = "Semua soal terjawab";
      comboEl.hidden = true;
      $$("li", titik).forEach(function (li) { li.classList.remove("sekarang"); });
      kartu.innerHTML = "";
      var ringkas = buat("div", "kuis-ringkas");
      ringkas.appendChild(buat("p", "kuis-label", "Selesai!"));
      ringkas.appendChild(buat("p", "kuis-skor-besar", skor + "/" + n));
      ringkas.appendChild(buat("p", "", "jawaban benar" + (comboTerbaik >= 3 ? " · combo terbaik " + comboTerbaik + " beruntun 🔥" : "")));
      ringkas.appendChild(buat("p", "redup", form.classList.contains("form-kuis-awal")
        ? "Kirim jawabanmu buat lihat skor tiap bab, tipe keamananmu, dan materi yang paling kamu butuhkan."
        : "Kirim jawabanmu buat lihat hasil dan penjelasan lengkap tiap soal."));
      kartu.appendChild(ringkas);
      animasi(kartu, "masuk");
      Efek.rayakan(bagus);
      Suara.main(bagus ? "lulus" : "buka");
      var kirim = $(".aksi button[type=submit]", form);
      if (kirim) kirim.focus({ preventScroll: true });
      if (!terlihat(kartu)) panggung.scrollIntoView({ behavior: kurangiGerak ? "auto" : "smooth", block: "start" });
    }

    // pilih dengan keyboard: tombol 1-4 atau A-D
    document.addEventListener("keydown", function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey || /input|textarea|select/i.test((e.target.tagName || ""))) return;
      var i = "1234".indexOf(e.key);
      if (i < 0) i = "abcd".indexOf(e.key.toLowerCase());
      if (i < 0 || form.classList.contains("tamat") || data[ke].terjawab) return;
      if (i < data[ke].opsi.length) { e.preventDefault(); pilih(i); }
    });
    // Enter di kolom nama panggilan jangan mengirim form sebelum kuis selesai
    if (kotakNama) {
      $$("input", kotakNama).forEach(function (inp) {
        inp.addEventListener("keydown", function (e) {
          if (e.key !== "Enter") return;
          e.preventDefault();
          var b = $(".btn-pilihan", opsiWadah);
          if (b) b.focus();
        });
      });
    }

    tampilSoal();
  }

  document.addEventListener("DOMContentLoaded", aturKuisKartu);
})();
