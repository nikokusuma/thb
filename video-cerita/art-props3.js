/* Video Cerita v1.1.0 - art-props3.js: benda di tanah dan di langit */
(function (root) {
  'use strict';
  var Art = root.Art, ell = Art.ell, fillOut = Art.fillOut, rrp = Art.rrp, OUT = Art.OUT, U = Art.propUtil, line = U.line, W = Art.W;

  Art.defProp('apiunggun', 'Api unggun', 'ground', '\\bapi unggun|\\bunggun|\\bberkemah', function (g, t) {
    U.glow(g, 0, -40, 190 + Math.sin(t * 9) * 8, 0.5);
    g.save(); g.rotate(0.35); rrp(g, -64, -14, 128, 22, 10); fillOut(g, '#7a4a28', 4); g.restore(); g.save(); g.rotate(-0.35); rrp(g, -64, -14, 128, 22, 10); fillOut(g, '#6b3f20', 4); g.restore();
    U.flame(g, 0, -20, 34, t); U.flame(g, -26, -16, 20, t + 1); U.flame(g, 26, -16, 22, t + 2);
    for (var i = 0; i < 4; i++) { var p = ((t * 0.6 + i * 0.25) % 1); ell(g, Math.sin(i * 3 + t) * 22, -60 - p * 90, 2.6, 2.6); g.fillStyle = 'rgba(255,200,80,' + (1 - p) + ')'; g.fill(); }
  });
  Art.defProp('peti', 'Peti harta', 'ground', '\\bpeti\\b|\\bharta karun|\\bhartakarun|\\bpeti harta', function (g, t) {
    rrp(g, -64, -62, 128, 62, 6); fillOut(g, '#8a5a2b', 4); g.beginPath(); g.moveTo(-64, -62); g.quadraticCurveTo(0, -128, 64, -62); g.closePath(); fillOut(g, '#a06a35', 4);
    g.fillStyle = '#d4a017'; g.fillRect(-64, -50, 128, 8); g.fillRect(-10, -62, 20, 62); rrp(g, -11, -44, 22, 26, 4); fillOut(g, '#ffd84d', 3);
    var s = 0.5 + 0.5 * Math.sin(t * 4); g.fillStyle = 'rgba(255,255,255,' + (0.4 + 0.5 * s) + ')'; g.beginPath(); for (var i = 0; i < 8; i++) { var r = i % 2 ? 4 : 13; g.lineTo(54 + Math.cos(i * Math.PI / 4) * r, -100 + Math.sin(i * Math.PI / 4) * r); } g.closePath(); g.fill();
  });
  Art.defProp('tenda', 'Tenda', 'ground', '\\btenda\\b|\\btendanya', function (g, t) {
    g.beginPath(); g.moveTo(-100, 0); g.lineTo(0, -134); g.lineTo(100, 0); g.closePath(); fillOut(g, '#ef7a1a', 4);
    g.beginPath(); g.moveTo(-26, 0); g.lineTo(0, -80); g.lineTo(26, 0); g.closePath(); fillOut(g, '#3a2a1a', 3); g.beginPath(); g.moveTo(0, -134); g.lineTo(0, -80); g.strokeStyle = OUT; g.lineWidth = 3; g.stroke();
    g.beginPath(); g.moveTo(-60, 0); g.lineTo(-18, -92); g.moveTo(60, 0); g.lineTo(18, -92); g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 5; g.stroke();
  });
  Art.defProp('sepeda', 'Sepeda', 'ground', '\\bsepeda|\\bbersepeda', function (g, t) {
    [-62, 62].forEach(function (x) { ell(g, x, -42, 42, 42); g.strokeStyle = OUT; g.lineWidth = 8; g.stroke(); g.strokeStyle = '#555'; g.lineWidth = 3; g.stroke(); for (var i = 0; i < 4; i++) { var a = i * Math.PI / 4 + t * 2; g.beginPath(); g.moveTo(x + Math.cos(a) * 40, -42 + Math.sin(a) * 40); g.lineTo(x - Math.cos(a) * 40, -42 - Math.sin(a) * 40); g.lineWidth = 1.5; g.stroke(); } });
    g.beginPath(); g.moveTo(-62, -42); g.lineTo(-14, -98); g.lineTo(40, -98); g.lineTo(62, -42); g.moveTo(-14, -98); g.lineTo(0, -42); g.lineTo(40, -98); g.moveTo(-62, -42); g.lineTo(0, -42);
    g.strokeStyle = OUT; g.lineWidth = 11; g.stroke(); g.strokeStyle = '#2e86de'; g.lineWidth = 6; g.stroke(); rrp(g, -30, -112, 34, 12, 5); fillOut(g, '#222', 2.5); line(g, 40, -98, 50, -118, 6, '#2e86de'); line(g, 44, -118, 62, -118, 6, '#222');
  });
  Art.defProp('perahu', 'Perahu', 'ground', '\\bperahu|\\bsampan|\\bberlayar|\\bkapal', function (g, t) {
    var b = Math.sin(t * 1.8) * 3; g.translate(0, b); line(g, 0, -20, 0, -150, 6, '#6b4423'); g.beginPath(); g.moveTo(4, -146); g.lineTo(76, -40); g.lineTo(4, -40); g.closePath(); fillOut(g, '#fffaf0', 3.5);
    g.beginPath(); g.moveTo(-96, -34); g.quadraticCurveTo(-70, 10, 0, 10); g.quadraticCurveTo(70, 10, 96, -34); g.closePath(); fillOut(g, '#b5651d', 4); g.fillStyle = '#e53935'; g.fillRect(-84, -26, 168, 8);
  });
  Art.defProp('jamur', 'Jamur', 'ground', '\\bjamur', function (g, t) {
    rrp(g, -17, -64, 34, 64, 12); fillOut(g, '#f6ead8', 4); g.beginPath(); g.moveTo(-62, -58); g.quadraticCurveTo(0, -150, 62, -58); g.closePath(); fillOut(g, '#e53935', 4);
    g.fillStyle = '#fff'; [[-26, -84, 9], [8, -104, 11], [30, -78, 8]].forEach(function (d) { ell(g, d[0], d[1], d[2], d[2]); g.fill(); });
  });
  Art.defProp('pelangi', 'Pelangi', 'sky', '\\bpelangi', function (g, t) {
    var cols = ['#e53935', '#fb8c00', '#fdd835', '#43a047', '#1e88e5', '#3949ab', '#8e24aa'];
    cols.forEach(function (c, i) { g.beginPath(); g.arc(0, 0, 300 - i * 22, Math.PI, 0); g.strokeStyle = c; g.globalAlpha = 0.62; g.lineWidth = 24; g.stroke(); }); g.globalAlpha = 1;
  });
  Art.defProp('pesawat', 'Pesawat', 'sky', '\\bpesawat|\\bhelikopter', function (g, t) {
    g.rotate(-0.05); ell(g, 0, 0, 62, 15); fillOut(g, '#f4f6f8', 3.5); g.beginPath(); g.moveTo(-8, 0); g.lineTo(-38, -44); g.lineTo(-18, -44); g.lineTo(20, 0); g.closePath(); fillOut(g, '#cfd8dc', 3);
    g.beginPath(); g.moveTo(-52, -4); g.lineTo(-70, -28); g.lineTo(-56, -28); g.lineTo(-38, -4); g.closePath(); fillOut(g, '#e53935', 3); for (var i = 0; i < 5; i++) { ell(g, 6 + i * 11, -3, 3.4, 3.4); g.fillStyle = '#4a90d9'; g.fill(); }
  });
  // lokasi benda non-genggam: x (pecahan lebar), y (piksel), skala
  Art.propSpot = function (cls, k, nChars, t) {
    if (cls === 'sky') return { x: W * 0.5, y: Art.H * 0.4, u: 1, fixed: true };
    var xs = nChars <= 1 ? [0.76, 0.22] : [0.5, 0.14, 0.86];
    return { x: W * xs[k % xs.length], y: Art.FEET_Y - 6, u: 1.05 };
  };
})(typeof window !== 'undefined' ? window : globalThis);
