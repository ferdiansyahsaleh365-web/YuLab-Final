// frontend/static/js/fw.js
// Tim Front End: suara, timer, animasi, dan mode tanpa muat ulang untuk game Human Firewall Challenge.
// Hanya dimuat di halaman /firewall. Game tetap bisa dimainkan tanpa file ini: form dikirim biasa,
// dan jawaban SELALU diperiksa di server (kunci jawaban tidak pernah dikirim ke browser sebelum menjawab).
//
// Suara, tombol suara, animasi sekali, dan confetti ada di efek.js (dimuat sebelum file ini).
// Isi:
//   2. Gerbang: pintu terbuka, lalu pindah ke peta
//   3. Peta: bidak tokoh berjalan ke level yang baru terbuka
//   4. Timer tantangan
//   5. Main tanpa muat ulang: kirim jawaban lewat fetch, ganti potongan HTML, lalu animasi arena
//   6. Bos hologram 3D (CSS 3D): putar dengan jari/mouse, kena, pecah, ganti wajah
//   7. Hasil: confetti dan skor yang berhitung
(function () {
  "use strict";

  var kurangiGerak = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, akar) { return (akar || document).querySelector(sel); };
  var $$ = function (sel, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(sel)); };

  function gulirKe(el) {
    if (el) el.scrollIntoView({ behavior: kurangiGerak ? "auto" : "smooth", block: "start" });
  }

  // suara, animasi sekali, dan confetti ada di efek.js (dipakai juga oleh kuis.js)
  var Efek = window.YuEfek;
  var Suara = Efek.Suara, animasi = Efek.animasi, rayakan = Efek.rayakan;

  function umumkan(teks) {
    var el = $("[data-pengumuman]");
    if (el) { el.textContent = ""; setTimeout(function () { el.textContent = teks; }, 50); }
  }

  // ---------- 2. Gerbang ----------
  function aturGerbang() {
    $$("[data-gerbang]").forEach(function (a) {
      a.addEventListener("click", function (e) {
        if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return; // buka di tab baru: biarkan
        Suara.main("pintu");
        if (kurangiGerak) return;
        e.preventDefault();
        if (a.classList.contains("terbuka")) return;
        a.classList.add("terbuka");
        setTimeout(function () { window.location.href = a.href; }, 750);
      });
    });
    window.addEventListener("pageshow", function () {
      $$("[data-gerbang].terbuka").forEach(function (a) { a.classList.remove("terbuka"); });
    });
  }

  // ---------- 3. Peta ----------
  function aturPeta() {
    var svg = $("[data-peta]");
    if (!svg || svg.dataset.baru === undefined || kurangiGerak) return;
    var bidak = $("[data-bidak]", svg);
    var no = parseInt(svg.dataset.baru, 10);
    var ruas = $$(".ruas", svg)[no - 1];
    if (!bidak || !ruas || !ruas.getTotalLength) return;
    var panjang = ruas.getTotalLength();
    function taruh(jarak) {
      var p = ruas.getPointAtLength(jarak);
      bidak.setAttribute("transform", "translate(" + p.x.toFixed(1) + " " + (p.y - 30).toFixed(1) + ")");
    }
    ruas.style.strokeDasharray = panjang;
    ruas.style.strokeDashoffset = panjang;
    taruh(0);
    var mulai = null;
    var lama = 1700;
    function langkah(t) {
      if (mulai === null) mulai = t;
      var p = Math.min((t - mulai) / lama, 1);
      var e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2; // pelan-cepat-pelan
      taruh(e * panjang);
      ruas.style.strokeDashoffset = panjang * (1 - e);
      if (p < 1) { requestAnimationFrame(langkah); return; }
      ruas.style.strokeDasharray = "";
      ruas.style.strokeDashoffset = "";
      animasi($$(".peta-simpul .simpul")[no], "baru-buka");
      Suara.main("buka");
    }
    setTimeout(function () { requestAnimationFrame(langkah); }, 600);
  }

  // ---------- 4. Timer ----------
  var timer = null;
  function aturTimer() {
    if (timer) { cancelAnimationFrame(timer.raf); timer = null; }
    var el = $("[data-timer]");
    if (!el) return;
    var sisa = parseFloat(el.dataset.sisa) || 0;
    var waktu = parseFloat(el.dataset.waktu) || 30;
    var isi = $(".timer-isi", el);
    var angka = $("[data-timer-angka]", el);
    var label = $("[data-timer-label]", el);
    var akhir = performance.now() + sisa * 1000;
    var detikTerakhir = Math.ceil(sisa);
    var sudahHabis = sisa <= 0;
    timer = { raf: 0 };
    function langkah(now) {
      var s = Math.max((akhir - now) / 1000, 0);
      isi.style.strokeDashoffset = (100 - 100 * s / waktu).toFixed(2);
      var bulat = Math.ceil(s);
      if (bulat !== detikTerakhir) {
        detikTerakhir = bulat;
        angka.textContent = bulat;
        if (bulat <= 5 && bulat > 0) Suara.main("detak");
      }
      el.classList.toggle("waspada", s <= 10 && s > 5);
      el.classList.toggle("kritis", s <= 5 && s > 0);
      if (s <= 0 && !sudahHabis) {
        sudahHabis = true;
        el.classList.add("habis");
        label.textContent = "Waktu habis, poin tinggal 25%";
        Suara.main("habis");
        umumkan("Waktu habis. Kamu masih bisa menjawab, tapi poinnya tinggal 25 persen.");
      }
      if (s > 0 && timer) timer.raf = requestAnimationFrame(langkah);
    }
    timer.raf = requestAnimationFrame(langkah);
  }

  // ---------- 6. Bos hologram 3D (dipakai bagian 5) ----------
  var Bos = (function () {
    var el = $("[data-bos3d]");
    if (!el) return null;
    var LEBAR = 144, TINGGI = 112; // ukuran layar wajah (12 irisan x 12 px)

    // atur ukuran foto supaya menutupi layar wajah tanpa gepeng (seperti background-size: cover)
    function pasFoto(url) {
      var img = new Image();
      img.onload = function () {
        var s = Math.max(LEBAR / img.naturalWidth, TINGGI / img.naturalHeight);
        var w = img.naturalWidth * s, h = img.naturalHeight * s;
        el.style.setProperty("--fw", w.toFixed(1) + "px");
        el.style.setProperty("--fh", h.toFixed(1) + "px");
        el.style.setProperty("--fx", ((LEBAR - w) / 2).toFixed(1) + "px");
        el.style.setProperty("--fy", ((TINGGI - h) * 0.3).toFixed(1) + "px");
      };
      img.src = url;
    }
    if (el.dataset.foto) pasFoto(el.dataset.foto);

    // putar kepala dengan jari atau mouse
    var tarik = 0, awalX = null, awalTarik = 0;
    el.addEventListener("pointerdown", function (e) {
      awalX = e.clientX; awalTarik = tarik;
      el.classList.add("ditarik");
      if (el.setPointerCapture) el.setPointerCapture(e.pointerId);
    });
    el.addEventListener("pointermove", function (e) {
      if (awalX === null) return;
      tarik = Math.max(-80, Math.min(80, awalTarik + (e.clientX - awalX) * 0.7));
      el.style.setProperty("--tarik", tarik.toFixed(1) + "deg");
    });
    function lepas() {
      if (awalX === null) return;
      awalX = null; tarik = 0;
      el.classList.remove("ditarik");
      el.style.setProperty("--tarik", "0deg");
    }
    el.addEventListener("pointerup", lepas);
    el.addEventListener("pointercancel", lepas);

    function pecahan() {
      if (kurangiGerak) return;
      var wadah = $(".bos3d-pecahan", el);
      for (var i = 0; i < 28; i++) {
        var k = document.createElement("i");
        var sudut = Math.random() * Math.PI * 2, jauh = 70 + Math.random() * 110;
        k.style.setProperty("--dx", (Math.cos(sudut) * jauh).toFixed(0) + "px");
        k.style.setProperty("--dy", (Math.sin(sudut) * jauh - 30).toFixed(0) + "px");
        k.style.setProperty("--rz", (Math.random() * 720 - 360).toFixed(0) + "deg");
        k.style.setProperty("--s", (0.5 + Math.random()).toFixed(2));
        if (i % 3 === 0) k.className = "merah";
        wadah.appendChild(k);
      }
      setTimeout(function () { wadah.innerHTML = ""; }, 1300);
    }

    return {
      kena: function () { animasi(el, "kena"); },
      serang: function () { animasi(el, "serang"); },
      pecah: function () { pecahan(); el.classList.add("terbongkar"); Suara.main("pecah"); },
      lapor: function () { pecahan(); el.classList.add("terbongkar"); },
      gantiWajah: function (data) {
        el.classList.remove("terbongkar");
        if (!data || !data.foto) return;
        animasi(el, "ganti");
        setTimeout(function () {
          el.style.setProperty("--foto", 'url("' + data.foto.replace(/"/g, "%22") + '")');
          el.dataset.foto = data.foto;
          var img = $(".bos3d-cadangan", el);
          if (img) img.src = data.foto;
          pasFoto(data.foto);
        }, 220);
      },
      el: el
    };
  })();

  // ---------- 5. Main tanpa muat ulang ----------
  function aturMain() {
    var akar = $("[data-fw]");
    if (!akar || !window.fetch || !window.FormData) return;
    var medan = $("[data-medan]");
    var pemain = $(".pemain", medan);
    var musuh = $(".musuh", medan);
    var pelKita = $(".peluru-kita", medan);
    var pelMusuh = $(".peluru-musuh", medan);
    var hud = $("#fw-hud");
    var isi = $("#fw-isi");
    var bos = !!Bos;
    var sibuk = false;

    function sasaran() { return bos ? Bos.el : musuh; }

    function arahkan(peluru, dari, ke, kanan) {
      var m = medan.getBoundingClientRect(), a = dari.getBoundingClientRect(), b = ke.getBoundingClientRect();
      var x1 = kanan ? a.right - a.width * 0.2 : a.left + a.width * 0.2;
      var x2 = kanan ? b.left + b.width * 0.3 : b.right - b.width * 0.35;
      peluru.style.left = (x1 - m.left - 9) + "px";
      peluru.style.setProperty("--jarak", (x2 - x1) + "px");
    }

    function poinMelayang(teks, jelek) {
      var p = document.createElement("span");
      p.className = "poin-melayang" + (jelek ? " jelek" : "");
      p.textContent = teks;
      medan.appendChild(p);
      setTimeout(function () { p.remove(); }, 1400);
    }

    function hitungSkor(dari, ke) {
      var el = $("[data-skor]", hud);
      if (!el || dari === ke || kurangiGerak) return;
      var mulai = null;
      el.textContent = dari;
      function langkah(t) {
        if (mulai === null) mulai = t;
        var p = Math.min((t - mulai) / 700, 1);
        el.textContent = Math.round(dari + (ke - dari) * p);
        if (p < 1) requestAnimationFrame(langkah);
        else animasi(el, "naik");
      }
      setTimeout(function () { requestAnimationFrame(langkah); }, 350);
    }

    function seranganKita(efek) {
      animasi(pemain, "serang");
      arahkan(pelKita, pemain, sasaran(), true);
      animasi(medan, "tembak-kita");
      Suara.main("tembak");
      setTimeout(function () {
        Suara.main("pukul");
        Suara.main("benar");
        if (bos) { Bos.kena(); setTimeout(Bos.pecah, 250); }
        else { animasi(musuh, "kena"); setTimeout(function () { animasi(musuh, "kalah", true); }, 450); }
        poinMelayang("+" + efek.poin + (efek.telat ? " (telat)" : ""), efek.telat);
      }, kurangiGerak ? 0 : 380);
    }

    function seranganMusuh(tertahan) {
      if (bos) Bos.serang(); else animasi(musuh, "serang");
      arahkan(pelMusuh, sasaran(), pemain, false);
      animasi(medan, "tembak-musuh");
      Suara.main("serangan");
      setTimeout(function () {
        if (tertahan) { animasi(pemain, "lindung"); Suara.main("perisai"); poinMelayang("Ditahan!", false); }
        else { animasi(pemain, "kena"); animasi(medan, "getar"); Suara.main("salah"); }
      }, kurangiGerak ? 0 : 380);
    }

    // Pemain biasanya menggulir ke bawah untuk memilih jawaban, jadi arena sudah tidak terlihat.
    // Gulir dulu ke arena supaya serangannya kelihatan. Mengembalikan jeda (ms) sebelum animasi dimulai.
    function tampakkanMedan() {
      var r = medan.getBoundingClientRect();
      if (kurangiGerak || (r.top >= 56 && r.bottom <= window.innerHeight)) return 0;
      medan.scrollIntoView({ behavior: "smooth", block: "center" });
      return 500;
    }

    function mainkan(efek) {
      if (!efek) return;
      var jeda = 0;
      if (typeof efek.skor === "number" && typeof efek.skor_lama === "number") hitungSkor(efek.skor_lama, efek.skor);
      if (efek.jenis === "jawab") {
        jeda = tampakkanMedan();
        setTimeout(function () {
          if (efek.tepat) seranganKita(efek);
          else seranganMusuh(efek.perisai);
        }, jeda);
      } else if (efek.jenis === "saring") {
        Suara.main("saring");
        animasi(pemain, "serang");
        animasi($(".btn-pilihan.disaring", isi), "baru-disaring");
      } else if (efek.jenis === "sorot") {
        Suara.main("sorot");
        animasi(medan, "sorot");
        animasi($("[data-sorotan]", isi), "baru-sorot");
      } else if (efek.jenis === "lapor") {
        jeda = tampakkanMedan();
        setTimeout(function () {
          Suara.main("lapor");
          animasi(pemain, "serang");
          if (bos) Bos.lapor();
          else { musuh.classList.add("dilapor"); setTimeout(function () { animasi(musuh, "kalah", true); }, 500); }
          poinMelayang("+" + (efek.skor - efek.skor_lama), false);
        }, jeda);
      }
      var vonis = $("#hasil", isi);
      if (vonis) {
        setTimeout(function () {
          gulirKe(vonis);
          var h = $("h2", vonis);
          if (h) h.focus({ preventScroll: true });
        }, kurangiGerak ? 0 : jeda + 1100);
      }
    }

    function tantanganBaru(j) {
      Suara.main("lanjut");
      if (bos) Bos.gantiWajah(j.bos);
      else {
        musuh.classList.remove("kalah", "dilapor");
        animasi(musuh, "masuk");
      }
      hud.innerHTML = j.hud;
      isi.innerHTML = j.isi;
      aturTimer();
      gulirKe(akar);
      var judul = $("#judul-tantangan", isi);
      if (judul) judul.focus({ preventScroll: true });
    }

    function akhiri(j) {
      if (timer) { cancelAnimationFrame(timer.raf); timer = null; }
      if (j.lulus) {
        Suara.main(bos ? "fanfare" : "lulus");
        rayakan(bos);
      } else {
        Suara.main("gagal");
      }
      setTimeout(function () { window.location.href = j.selesai; }, kurangiGerak ? 200 : 1500);
    }

    function terima(j) {
      if (j.selesai) return akhiri(j);
      if (j.ke) { window.location.href = j.ke; return; }
      if (j.efek && j.efek.jenis === "lanjut") return tantanganBaru(j);
      hud.innerHTML = j.hud;
      isi.innerHTML = j.isi;
      aturTimer();
      mainkan(j.efek);
    }

    document.addEventListener("submit", function (e) {
      var form = e.target;
      if (!form.matches || !form.matches("[data-fw-form]") || !akar.contains(form)) return;
      e.preventDefault();
      if (sibuk) return;
      sibuk = true;
      var data = new FormData(form);
      if (e.submitter && e.submitter.name) data.append(e.submitter.name, e.submitter.value);
      if (e.submitter) e.submitter.classList.add("ditekan");
      $$("button", form).forEach(function (b) { b.disabled = true; });
      Suara.main("klik");
      fetch(form.action, { method: "POST", body: data, headers: { "X-Fw": "1" }, credentials: "same-origin" })
        .then(function (r) {
          if (!r.ok) throw new Error("HTTP " + r.status);
          return r.json();
        })
        .then(function (j) { sibuk = false; terima(j); })
        .catch(function () { window.location.reload(); }); // jaringan bermasalah: tampilkan keadaan dari server
    });

    aturTimer();
  }

  // ---------- 7. Hasil ----------
  function aturHasil() {
    var akar = $("[data-rayakan]");
    if (!akar) return;
    rayakan(akar.dataset.rayakan === "besar");
    var el = $("[data-hitung]", akar);
    if (!el || kurangiGerak) return;
    var ke = parseInt(el.dataset.hitung, 10), mulai = null;
    function langkah(t) {
      if (mulai === null) mulai = t;
      var p = Math.min((t - mulai) / 1100, 1);
      el.textContent = Math.round(ke * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(langkah);
    }
    requestAnimationFrame(langkah);
  }

  document.addEventListener("DOMContentLoaded", function () {
    aturGerbang();
    aturPeta();
    aturMain();
    aturHasil();
  });
})();
