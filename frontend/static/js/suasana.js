// Orb warna dan partikel latar untuk halaman Edukasi, Tools, Tentang.
(function () {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  ['o1', 'o2', 'o3'].forEach(function (c) {
    var o = document.createElement('div'); o.className = 'orb ' + c; o.setAttribute('aria-hidden', 'true'); document.body.prepend(o);
  });
  var cv = document.createElement('canvas'); cv.id = 'partikel'; cv.setAttribute('aria-hidden', 'true'); document.body.prepend(cv);
  var ctx = cv.getContext('2d'), W, H, pts = [], mx = -999, my = -999;
  function ukur() { W = cv.width = innerWidth; H = cv.height = innerHeight; }
  ukur(); addEventListener('resize', ukur, { passive: true });
  addEventListener('pointermove', function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
  var N = Math.min(48, Math.floor(innerWidth * innerHeight / 28000));
  for (var i = 0; i < N; i++) pts.push({ x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.6 + .4, vx: (Math.random() - .5) * .35, vy: (Math.random() - .5) * .35, a: Math.random() * .5 + .15 });
  (function gambar() {
    ctx.clearRect(0, 0, W, H);
    var col = document.documentElement.dataset.theme === 'light' ? '13,128,117' : '45,212,191';
    pts.forEach(function (p, i) {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > W) p.vx *= -1;
      if (p.y < 0 || p.y > H) p.vy *= -1;
      var d = Math.hypot(p.x - mx, p.y - my);
      if (d && d < 120) { p.x -= (p.x - mx) / d * .4; p.y -= (p.y - my) / d * .4; }
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fillStyle = 'rgba(' + col + ',' + p.a + ')'; ctx.fill();
      pts.slice(i + 1).forEach(function (q) {
        var j = Math.hypot(p.x - q.x, p.y - q.y);
        if (j < 110) { ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.strokeStyle = 'rgba(' + col + ',' + .12 * (1 - j / 110) + ')'; ctx.stroke(); }
      });
    });
    requestAnimationFrame(gambar);
  })();
})();
