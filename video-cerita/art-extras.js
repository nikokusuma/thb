/* Video Cerita v1.1.0 - art-extras.js: hiasan latar dan figuran (burung, kupu-kupu, ikan, kelelawar, warga, kembang api) */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H, ell = Art.ell, clamp = Art.clamp, OUT = Art.OUT;
  var OUTDOOR = ['padang', 'desa', 'hutan', 'pantai', 'sungai', 'gunung', 'kota'];
  function has(a, v) { return a.indexOf(v) >= 0; }
  Art.EXTRADEF = {
    burung: { label: 'Burung', re: /\bburung|\bkicau|\bterbang\b/i, auto: function (s, t, r) { return !r && has(OUTDOOR, s) && t !== 'malam'; } },
    kupu: { label: 'Kupu-kupu', re: /\bkupu|\bkumbang|\bkunang-kunang/i, auto: function (s, t, r) { return !r && has(['padang', 'hutan', 'desa'], s) && (t === 'pagi' || t === 'siang'); } },
    ikan: { label: 'Ikan', re: /\bikan\b|\bmemancing|\bpancing|\bberenang/i, auto: function (s, t, r) { return !r && has(['sungai', 'pantai'], s) && t !== 'malam'; } },
    kelelawar: { label: 'Kelelawar', re: /\bkelelawar|\bkalong/i, auto: function (s, t) { return t === 'malam' && has(['gua', 'hutan'], s); } },
    warga: { label: 'Warga', re: /\bwarga|\bpenduduk|\bkerumunan|\borang-orang|\bpasar\b|\bmurid-murid|\bpengunjung/i, auto: function (s, t, r) { return s === 'kota' && !r && t !== 'malam'; } },
    kembangapi: { label: 'Kembang api', re: /\bkembang api|\bpesta\b|\bperayaan|\bulang tahun|\btahun baru|\bmeriah/i, auto: function () { return false; } }
  };
  Art.EXTRAORDER = Object.keys(Art.EXTRADEF);

  function bird(g, x, y, s, ph) { var f = Math.sin(ph) * 0.6; g.beginPath(); g.moveTo(x - 20 * s, y - 10 * s * (1 + f)); g.quadraticCurveTo(x - 9 * s, y - 14 * s * (1 + f) , x, y); g.quadraticCurveTo(x + 9 * s, y - 14 * s * (1 + f), x + 20 * s, y - 10 * s * (1 + f)); g.strokeStyle = 'rgba(43,36,56,0.8)'; g.lineWidth = 3.5 * s; g.lineCap = 'round'; g.stroke(); }
  function bat(g, x, y, s, ph) { var f = Math.sin(ph); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x - 14 * s, y - 20 * s * f, x - 34 * s, y - 4 * s * f); g.quadraticCurveTo(x - 22 * s, y + 4 * s, x - 14 * s, y + 8 * s); g.quadraticCurveTo(x - 6 * s, y + 3 * s, x, y + 8 * s); g.quadraticCurveTo(x + 6 * s, y + 3 * s, x + 14 * s, y + 8 * s); g.quadraticCurveTo(x + 22 * s, y + 4 * s, x + 34 * s, y - 4 * s * f); g.quadraticCurveTo(x + 14 * s, y - 20 * s * f, x, y); g.fillStyle = '#14101e'; g.fill(); ell(g, x, y + 2 * s, 6 * s, 8 * s); g.fill(); }
  function butterfly(g, x, y, s, ph, col) { var w = Math.abs(Math.sin(ph)) * 0.8 + 0.2; [-1, 1].forEach(function (d) { ell(g, x + d * 10 * s * w, y - 6 * s, 11 * s * w, 14 * s, d * 0.5); g.fillStyle = col; g.fill(); ell(g, x + d * 8 * s * w, y + 8 * s, 8 * s * w, 10 * s, -d * 0.4); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fill(); }); g.beginPath(); g.moveTo(x, y - 12 * s); g.lineTo(x, y + 12 * s); g.strokeStyle = OUT; g.lineWidth = 3 * s; g.stroke(); }
  function fish(g, x, y, s, ang) { g.save(); g.translate(x, y); g.rotate(ang); ell(g, 0, 0, 26 * s, 12 * s); g.fillStyle = '#ff8a3d'; g.fill(); g.beginPath(); g.moveTo(-22 * s, 0); g.lineTo(-40 * s, -12 * s); g.lineTo(-40 * s, 12 * s); g.closePath(); g.fill(); ell(g, 12 * s, -3 * s, 3 * s, 3 * s); g.fillStyle = '#222'; g.fill(); g.restore(); }
  function person(g, x, y, s, ph, col) { var sw = Math.sin(ph) * 6 * s; g.strokeStyle = '#3a2f3f'; g.lineWidth = 7 * s; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 4 * s, y - 30 * s); g.lineTo(x - 4 * s + sw, y); g.moveTo(x + 4 * s, y - 30 * s); g.lineTo(x + 4 * s - sw, y); g.stroke(); g.fillStyle = col; g.beginPath(); g.roundRect ? g.roundRect(x - 11 * s, y - 62 * s, 22 * s, 36 * s, 8 * s) : g.rect(x - 11 * s, y - 62 * s, 22 * s, 36 * s); g.fill(); ell(g, x, y - 72 * s, 10 * s, 10 * s); g.fillStyle = '#e6b087'; g.fill(); }

  function fireworks(g, t, night) {
    var cols = ['#ff5a5f', '#ffd84d', '#4dd2ff', '#9b6bff', '#6bff9b'];
    for (var k = 0; k < 3; k++) {
      var per = 1.9, ph = ((t + k * 0.63) % per) / per, n = Math.floor((t + k * 0.63) / per), r = Art.rng(n * 7 + k * 31), cx = W * (0.18 + 0.64 * r()), cy = H * (0.1 + 0.18 * r());
      if (ph < 0.12) { g.fillStyle = '#fff'; ell(g, cx, cy + (0.12 - ph) * 900, 4, 10); g.fill(); continue; }
      var q = (ph - 0.12) / 0.88, col = cols[Math.floor(r() * cols.length)]; g.globalAlpha = (night ? 1 : 0.8) * (1 - q * q);
      for (var i = 0; i < 20; i++) { var a = i * Math.PI / 10, d = 130 * Math.sqrt(q) + 6, px = cx + Math.cos(a) * d, py = cy + Math.sin(a) * d + q * q * 60; ell(g, px, py, 5 * (1 - q * 0.6), 5 * (1 - q * 0.6)); g.fillStyle = col; g.fill(); }
      g.globalAlpha = 1;
    }
  }
  // list: id yang aktif; t: waktu; ctx: {setting, time}
  Art.drawExtras = function (g, list, t, ctx) {
    var ids = list || [], st = ctx.setting, i, n;
    g.save();
    if (has(ids, 'burung')) for (i = 0; i < 3; i++) bird(g, ((t * (46 + i * 14) + i * 260) % (W + 200)) - 100, H * (0.16 + i * 0.045) + Math.sin(t * 1.3 + i) * 12, 0.9 - i * 0.12, t * 9 + i * 2);
    if (has(ids, 'kelelawar')) for (i = 0; i < 4; i++) bat(g, ((t * (70 + i * 22) + i * 190) % (W + 160)) - 80, H * (0.2 + i * 0.07) + Math.sin(t * 2 + i) * 22, 0.8, t * 12 + i);
    if (has(ids, 'kupu')) for (i = 0; i < 3; i++) butterfly(g, W * (0.2 + i * 0.3) + Math.sin(t * 0.9 + i * 2) * 80, H * (0.5 + i * 0.03) + Math.sin(t * 1.7 + i) * 40, 1.1, t * 14 + i, ['#ff9ad5', '#ffd84d', '#8ec5ff'][i]);
    if (has(ids, 'ikan')) { var wy = st === 'pantai' ? 660 : 735; for (i = 0; i < 2; i++) { var per = 3.2 + i, ph = ((t + i * 1.6) % per) / per, x0 = W * (0.22 + i * 0.5);
      if (ph < 0.3) { var q = ph / 0.3, ang = (q - 0.5) * 2.2; fish(g, x0 + q * 120, wy - Math.sin(q * Math.PI) * 120, 1, ang); } else if (ph < 0.5) { var rq = (ph - 0.3) / 0.2; g.strokeStyle = 'rgba(255,255,255,' + (0.8 * (1 - rq)) + ')'; g.lineWidth = 4; ell(g, x0 + 120, wy + 4, 20 + rq * 50, 6 + rq * 12); g.stroke(); } } }
    if (has(ids, 'warga')) { var cols = ['#ef5b5b', '#4a90d9', '#f5a623', '#7ed6a1', '#b07cd8', '#e8e8e8']; for (n = 0; n < 6; n++) { var dir = n % 2 ? 1 : -1, x = (((t * 24 * dir + n * 130) % (W + 120)) + (W + 120)) % (W + 120) - 60; person(g, x, 812 + (n % 3) * 9, 0.4, t * 6 + n, cols[n]); } }
    if (has(ids, 'kembangapi')) fireworks(g, t, ctx.time === 'malam' || ctx.time === 'sore');
    g.restore();
  };
  Art.extrasFor = function (setting, time, rain) { return Art.EXTRAORDER.filter(function (k) { return Art.EXTRADEF[k].auto(setting, time, rain); }); };
})(typeof window !== 'undefined' ? window : globalThis);
