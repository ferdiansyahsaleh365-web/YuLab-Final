// frontend/static/js/sw.js
// Tim Front End: service worker untuk versi aplikasi (PWA). Disajikan di /sw.js oleh backend/app.py.
//
// Service worker adalah skrip kecil yang dipasang browser dan berjalan di antara aplikasi dan server.
// Aturannya dibuat sederhana dan aman:
//   - Halaman SELALU diambil dari server (game dan Tools memang diperiksa di server).
//     Kalau internet putus atau server mati, yang tampil halaman /offline yang sudah disimpan.
//   - File tampilan (/static/: CSS, JS, gambar) diambil dari server dulu, salinannya disimpan.
//     Salinan hanya dipakai kalau internet putus, jadi setelah update-yulab tampilan baru langsung terpakai.
//   - Halaman yang berisi data pengunjung (hasil game, skor, admin) dan foto upload TIDAK disimpan di HP.
//   - Permintaan selain GET (kirim jawaban, login) tidak disentuh sama sekali.

var VERSI = "yulab-v2"; // naikkan angkanya kalau daftar SIAPKAN diubah, supaya simpanan lama dibuang
var SIAPKAN = [
  "/offline",
  "/static/css/style.css",
  "/static/js/yulab.js",
  "/static/img/logo/ikon-192.png",
  "/static/img/logo/yulab-ikon.svg"
];

self.addEventListener("install", function (e) {
  e.waitUntil(
    caches.open(VERSI)
      .then(function (simpanan) { return simpanan.addAll(SIAPKAN); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys()
      .then(function (nama) {
        return Promise.all(nama.filter(function (n) { return n !== VERSI; }).map(function (n) { return caches.delete(n); }));
      })
      .then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // halaman: dari server, cadangannya halaman offline
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then(function (res) {
          // 502/503/504: jalur ke server putus (misalnya laptop server mati), tampilkan halaman offline juga
          if (res.status >= 502 && res.status <= 504) {
            return caches.match("/offline").then(function (simpan) { return simpan || res; });
          }
          return res;
        })
        .catch(function () { return caches.match("/offline"); })
    );
    return;
  }

  // file tampilan: dari server dulu, salinan disimpan untuk saat offline (foto upload tidak ikut)
  if (url.pathname.indexOf("/static/") === 0 && url.pathname.indexOf("/static/uploads/") !== 0) {
    e.respondWith(
      fetch(req)
        .then(function (res) {
          if (res.ok) {
            var salinan = res.clone();
            caches.open(VERSI).then(function (simpanan) { simpanan.put(req, salinan); });
          }
          return res;
        })
        .catch(function () {
          return caches.match(req).then(function (ada) { return ada || caches.match(req, { ignoreSearch: true }); });
        })
    );
  }
});
