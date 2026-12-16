/* Video Cerita v2.0.0 - cine.js: gaya sinematik. Gerak kamera per adegan (dengan parallax latar), warna film sesuai
   suasana, vignette, cahaya berpendar, butiran film, dan transisi gelap antar adegan. */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H, clamp = Art.clamp;
  var Cine = root.Cine = {};

  // gerak kamera: dz = perubahan zoom, x/y = geser (px) dari awal ke akhir adegan
  Cine.CAMS = {
    dorong: { label: 'Mendekat (tegang/penting)', z0: 1.0, z1: 1.10, x0: 0, x1: 0, y0: 0, y1: -14 },
    tarik: { label: 'Menjauh (memperlihatkan)', z0: 1.12, z1: 1.0, x0: 0, x1: 0, y0: -16, y1: 0 },
    geser_kanan: { label: 'Geser ke kanan', z0: 1.05, z1: 1.05, x0: 36, x1: -36, y0: 0, y1: 0 },
    geser_kiri: { label: 'Geser ke kiri', z0: 1.05, z1: 1.05, x0: -36, x1: 36, y0: 0, y1: 0 },
    naik: { label: 'Naik pelan', z0: 1.06, z1: 1.06, x0: 0, x1: 0, y0: -34, y1: 30 },
    turun: { label: 'Turun pelan', z0: 1.06, z1: 1.08, x0: 0, x1: 0, y0: 30, y1: -34 },
    diam: { label: 'Diam', z0: 1.02, z1: 1.02, x0: 0, x1: 0, y0: 0, y1: 0 }
  };
  Cine.CAM_ORDER = ['dorong', 'tarik', 'geser_kanan', 'geser_kiri', 'naik', 'turun', 'diam'];
  var REVEAL = /\bternyata\b|\brupanya\b|\bsebenarnya\b|\bmuncul\b/i;

  // kamera otomatis: adegan seram/tegang/sedih mendekat, adegan "ternyata" menjauh, sisanya bergantian geser
  Cine.autoCam = function (sc, idx) {
    if (sc.kind === 'title') return 'dorong';
    if (sc.kind === 'tamat') return 'tarik';
    var txt = (sc.beats || []).map(function (b) { return b.text; }).join(' ');
    if (REVEAL.test(txt)) return 'tarik';
    var m = sc.moodNow || sc.mood;
    if (m === 'seram' || m === 'tegang' || m === 'sedih') return 'dorong';
    return ['geser_kanan', 'dorong', 'geser_kiri', 'naik'][idx % 4];
  };
  function ease(p) { p = clamp(p, 0, 1); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
  Cine.camAt = function (sc, tt) {
    var c = Cine.CAMS[sc.camNow] || Cine.CAMS.diam, k = ease(tt / Math.max(0.5, sc.dur));
    return { z: c.z0 + (c.z1 - c.z0) * k, x: c.x0 + (c.x1 - c.x0) * k, y: c.y0 + (c.y1 - c.y0) * k };
  };

  // warna film per suasana & waktu: [warna soft-light, kekuatan, gelap (multiply), vignette]
  var GRADE = {
    seram: ['#1b2f6e', 0.55, 'rgb(150,160,205)', 0.62],
    tegang: ['#3b2a5e', 0.35, 'rgb(215,205,225)', 0.5],
    sedih: ['#3d5a8c', 0.4, 'rgb(215,222,238)', 0.45],
    ceria: ['#ffb45a', 0.22, null, 0.3],
    tenang: ['#ffcf8a', 0.14, null, 0.32]
  };
  var TIMEGRADE = { malam: ['#1f3270', 0.35], sore: ['#ff8a3d', 0.28], pagi: ['#ffd9a0', 0.14], siang: null };
  var vigCache = {}, noise = null, bloomC = null;
  function vignette(a) {
    var k = a.toFixed(2); if (vigCache[k]) return vigCache[k];
    var c = Art.mk(W, H), g = c.getContext('2d'), gr = g.createRadialGradient(W / 2, H * 0.48, H * 0.22, W / 2, H * 0.5, H * 0.78);
    gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,' + a + ')'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    return (vigCache[k] = c);
  }
  function noiseTiles() {
    if (noise) return noise; noise = [];
    for (var n = 0; n < 4; n++) {
      var c = Art.mk(256, 256), g = c.getContext('2d'), im = g.createImageData(256, 256), r = Art.rng(91 + n * 7);
      for (var i = 0; i < im.data.length; i += 4) { var v = 128 + (r() - 0.5) * 120; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
      g.putImageData(im, 0, 0); noise.push(c);
    }
    return noise;
  }
  function fill(ctx, op, col, a) { ctx.save(); ctx.globalCompositeOperation = op; ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); }

  // look film untuk gambar panggung (dipanggil sebelum teks/caption)
  Cine.applyLook = function (ctx, sc, frame) {
    var mood = sc.kind === 'story' ? (sc.moodNow || 'tenang') : (sc.lookMood || 'tenang'), G = GRADE[mood] || GRADE.tenang, T = TIMEGRADE[sc.time];
    if (T) fill(ctx, 'soft-light', T[0], T[1]);
    fill(ctx, 'soft-light', G[0], G[1]);
    if (G[2]) fill(ctx, 'multiply', G[2], 1);
    // cahaya berpendar: bagian terang diperkecil, diburamkan, lalu ditambahkan dengan "screen"
    if (!bloomC) bloomC = Art.mk(W / 4, H / 4);
    var bg = bloomC.getContext('2d'); bg.save(); bg.clearRect(0, 0, W / 4, H / 4);
    bg.filter = 'brightness(0.9) contrast(2.4) blur(5px)'; bg.drawImage(ctx.canvas, 0, 0, ctx.canvas.width, ctx.canvas.height, 0, 0, W / 4, H / 4); bg.restore();
    ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = sc.time === 'malam' || mood === 'seram' ? 0.32 : 0.2; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(bloomC, 0, 0, W, H); ctx.restore();
    ctx.drawImage(vignette(G[3] + (sc.time === 'malam' ? 0.1 : 0)), 0, 0);
    var tiles = noiseTiles(), tile = tiles[frame % tiles.length];
    ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.07;
    var ox = (frame * 73) % 256, oy = (frame * 151) % 256; ctx.translate(-ox, -oy);
    ctx.fillStyle = ctx.createPattern(tile, 'repeat'); ctx.fillRect(0, 0, W + 256, H + 256); ctx.restore();
  };

  // tingkat gelap transisi (0..1) di awal/akhir adegan
  Cine.dipAt = function (sc, tt, isLast) {
    var fin = sc.kind === 'title' ? 0.7 : 0.35, fout = isLast ? 0.6 : 0.3;
    var a = 0; if (tt < fin) a = 1 - ease(tt / fin);
    if (tt > sc.dur - fout) a = Math.max(a, ease((tt - (sc.dur - fout)) / fout));
    return a;
  };

  // judul sinematik: huruf merapat pelan, naik, dan terang
  Cine.drawTitle = function (ctx, title, author, tt, font, accent) {
    var a = clamp(tt / 1.2, 0, 1), e = ease(a);
    ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var gr = ctx.createLinearGradient(0, 0, 0, H * 0.6); gr.addColorStop(0, 'rgba(3,5,15,0.7)'); gr.addColorStop(1, 'rgba(3,5,15,0)'); ctx.fillStyle = gr; ctx.fillRect(0, 0, W, H * 0.6);
    ctx.globalAlpha = e;
    ctx.font = '700 26px ' + font; ctx.fillStyle = accent; if ('letterSpacing' in ctx) ctx.letterSpacing = (10 - 4 * e) + 'px';
    ctx.fillText('CERITA PENDEK', W / 2, 170 + (1 - e) * 14);
    // ukuran huruf dipilih dengan jarak huruf akhir supaya semua baris muat; jarak huruf awal dibatasi agar kata panjang tidak keluar layar
    var fs = 84, lines, T = title.toUpperCase(), hasLS = 'letterSpacing' in ctx;
    if (hasLS) ctx.letterSpacing = '2px';
    for (; fs >= 40; fs -= 4) { ctx.font = '900 ' + fs + 'px ' + font; lines = wrap(ctx, T, W * 0.86); if (lines.length <= 2 && lines.every(function (l) { return ctx.measureText(l).width <= W * 0.9; })) break; }
    lines = lines.slice(0, 3);
    var wmax = 0, cmax = 1; lines.forEach(function (l) { wmax = Math.max(wmax, ctx.measureText(l).width); cmax = Math.max(cmax, l.length); });
    if (hasLS) ctx.letterSpacing = (2 + Math.max(0, Math.min(16, (W * 0.94 - wmax) / cmax)) * (1 - e)) + 'px';
    var lh = fs * 1.1, y0 = 240 + fs * 0.5 + (1 - e) * 22;
    ctx.shadowColor = 'rgba(0,0,0,0.65)'; ctx.shadowBlur = 18; ctx.fillStyle = '#ffffff';
    lines.forEach(function (l, i) { ctx.fillText(l, W / 2, y0 + i * lh); });
    ctx.shadowBlur = 0;
    if (author) { ctx.font = '600 30px ' + font; if ('letterSpacing' in ctx) ctx.letterSpacing = '2px'; ctx.globalAlpha = clamp((tt - 0.6) / 0.8, 0, 1); ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fillText('oleh ' + author, W / 2, y0 + (lines.length - 1) * lh + fs * 0.9); }
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
    ctx.restore();
  };
  function wrap(ctx, text, maxW) {
    var words = text.split(/\s+/), lines = [], cur = '';
    words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; });
    if (cur) lines.push(cur); return lines;
  }
  Cine.drawTamat = function (ctx, tt, font) {
    var e = ease(clamp(tt / 1.0, 0, 1)); ctx.save(); ctx.globalAlpha = e; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = '900 110px ' + font; if ('letterSpacing' in ctx) ctx.letterSpacing = (30 * (1 - e) + 10) + 'px';
    ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 24; ctx.fillStyle = '#fff'; ctx.fillText('TAMAT', W / 2, H * 0.32);
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px'; ctx.restore();
  };
})(typeof window !== 'undefined' ? window : globalThis);
