/* Video Cerita v1.1.0 - art-props2.js: benda yang dipegang tokoh (bagian 2: makanan, hadiah, mainan) */
(function (root) {
  'use strict';
  var Art = root.Art, ell = Art.ell, fillOut = Art.fillOut, rrp = Art.rrp, OUT = Art.OUT, U = Art.propUtil, line = U.line;

  Art.defProp('kue', 'Kue', 'held', '\\bkue\\b|\\bkuenya|\\bpuding|\\btart\\b', function (g, t) {
    ell(g, 0, 8, 50, 10); fillOut(g, '#f2f2f2', 3); rrp(g, -36, -36, 72, 46, 6); fillOut(g, '#f5a3c0', 4);
    g.beginPath(); g.moveTo(-36, -28); for (var i = 0; i < 5; i++) g.quadraticCurveTo(-36 + i * 18 + 9, -8, -36 + (i + 1) * 18, -28); g.lineTo(36, -36); g.lineTo(-36, -36); g.closePath(); fillOut(g, '#fff4f8', 2.5);
    line(g, 0, -36, 0, -58, 5, '#4da3ff'); U.flame(g, 0, -62, 6, t);
  });
  Art.defProp('kado', 'Kado', 'held', '\\bkado|\\bhadiah|\\bbingkisan', function (g, t) {
    rrp(g, -36, -56, 72, 62, 5); fillOut(g, '#8e44ad', 4); g.fillStyle = '#ffd84d'; g.fillRect(-6, -56, 12, 62); g.fillRect(-36, -30, 72, 11);
    ell(g, -13, -66, 13, 9, -0.5); fillOut(g, '#ffd84d', 2.5); ell(g, 13, -66, 13, 9, 0.5); fillOut(g, '#ffd84d', 2.5); ell(g, 0, -62, 6, 6); fillOut(g, '#f0b400', 2);
  });
  Art.defProp('surat', 'Surat', 'held', '\\bsurat|\\bamplop|\\bundangan', function (g, t) {
    g.save(); g.rotate(-0.1); rrp(g, -40, -52, 80, 54, 4); fillOut(g, '#fffaf0', 4); g.beginPath(); g.moveTo(-40, -52); g.lineTo(0, -20); g.lineTo(40, -52); g.strokeStyle = OUT; g.lineWidth = 3; g.stroke();
    g.beginPath(); g.moveTo(0, -10); g.bezierCurveTo(-12, -22, -8, -32, 0, -26); g.bezierCurveTo(8, -32, 12, -22, 0, -10); g.fillStyle = '#e53935'; g.fill(); g.restore();
  });
  Art.defProp('peta', 'Peta', 'held', '\\bpeta\\b|\\bpetanya|\\bgulungan', function (g, t) {
    rrp(g, -46, -68, 92, 64, 3); fillOut(g, '#f1dfb0', 4); g.setLineDash([5, 5]); g.beginPath(); g.moveTo(-32, -18); g.bezierCurveTo(-14, -60, 6, -10, 30, -52); g.strokeStyle = '#8a5a2b'; g.lineWidth = 3; g.stroke(); g.setLineDash([]);
    g.strokeStyle = '#d7263d'; g.lineWidth = 5; g.beginPath(); g.moveTo(24, -58); g.lineTo(36, -46); g.moveTo(36, -58); g.lineTo(24, -46); g.stroke();
    rrp(g, -52, -72, 12, 72, 6); fillOut(g, '#c9a15f', 3); rrp(g, 40, -72, 12, 72, 6); fillOut(g, '#c9a15f', 3);
  });
  Art.defProp('mentimun', 'Mentimun', 'held', '\\bmentimun', function (g, t) {
    ell(g, 6, -26, 46, 15, -0.6); fillOut(g, '#4caf50', 4); g.fillStyle = '#2e7d32'; for (var i = 0; i < 6; i++) { ell(g, -18 + i * 9, -8 - i * 9, 2.4, 2.4); g.fill(); }
  });
  Art.defProp('pisang', 'Pisang', 'held', '\\bpisang', function (g, t) {
    g.beginPath(); g.moveTo(-34, -52); g.quadraticCurveTo(-20, 10, 36, -6); g.quadraticCurveTo(-4, -10, -22, -56); g.closePath(); fillOut(g, '#ffd93b', 4); rrp(g, -36, -62, 10, 12, 3); fillOut(g, '#7a5a1e', 2.5);
  });
  Art.defProp('apel', 'Apel', 'held', '\\bapel\\b|\\bapelnya', function (g, t) {
    ell(g, 0, -28, 29, 27); fillOut(g, '#e53935', 4); line(g, 0, -54, 4, -66, 4, '#6b4423'); ell(g, 14, -64, 11, 5, -0.4); fillOut(g, '#58b85f', 2); ell(g, -10, -38, 6, 9, 0.5); g.fillStyle = 'rgba(255,255,255,0.4)'; g.fill();
  });
  Art.defProp('buah', 'Buah', 'held', '\\bbuah\\b|\\bbuah-buahan|\\bjeruk|\\bmangga|\\banggur|\\bsemangka', function (g, t) {
    ell(g, 0, -28, 29, 27); fillOut(g, '#ff9f1c', 4); ell(g, 10, -62, 12, 6, -0.5); fillOut(g, '#58b85f', 2); ell(g, -10, -38, 6, 9, 0.5); g.fillStyle = 'rgba(255,255,255,0.4)'; g.fill();
  });
  Art.defProp('roti', 'Roti', 'held', '\\broti\\b|\\bsandwich|\\bburger', function (g, t) {
    ell(g, 0, -26, 46, 26); fillOut(g, '#dba15a', 4); g.strokeStyle = '#a56a27'; g.lineWidth = 3; for (var i = 0; i < 3; i++) { g.beginPath(); g.moveTo(-18 + i * 16, -44); g.lineTo(-8 + i * 16, -14); g.stroke(); }
  });
  Art.defProp('pancing', 'Pancing', 'held', '\\bpancing|\\bmemancing|\\bjala\\b', function (g, t) {
    line(g, 0, 44, 70, -170, 5, '#8a5a2b'); g.beginPath(); g.moveTo(70, -170); g.lineTo(70 + Math.sin(t * 3) * 3, -20); g.strokeStyle = '#555'; g.lineWidth = 1.8; g.stroke();
    ell(g, 70 + Math.sin(t * 3) * 3, -16, 7, 9); fillOut(g, '#e53935', 2.5);
  });
  Art.defProp('tongkatsihir', 'Tongkat sihir', 'held', '\\btongkat sihir|\\btongkat ajaib|\\bsihir', function (g, t) {
    line(g, 0, 38, 0, -86, 7, '#3a2f4f'); g.save(); g.translate(0, -102); g.rotate(t * 1.5); g.beginPath();
    for (var i = 0; i < 10; i++) { var r = i % 2 ? 11 : 24, a = -Math.PI / 2 + i * Math.PI / 5; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); fillOut(g, '#ffd84d', 3); g.restore();
  });
  Art.defProp('kunci', 'Kunci', 'held', '\\bkunci\\b|\\bkuncinya', function (g, t) {
    ell(g, 0, -56, 15, 15); fillOut(g, '#f0b400', 4); ell(g, 0, -56, 6, 6); g.fillStyle = 'rgba(0,0,0,0.5)'; g.fill(); line(g, 0, -42, 0, 6, 7, '#f0b400'); line(g, 0, -4, 14, -4, 6, '#f0b400'); line(g, 0, 8, 12, 8, 6, '#f0b400');
  });
  Art.defProp('koin', 'Koin', 'held', '\\bkoin|\\buang\\b|\\bduit|\\bemas\\b', function (g, t) {
    for (var i = 0; i < 3; i++) { ell(g, -14 + i * 14, -30 - i * 6, 22, 22); fillOut(g, '#ffd84d', 3.5); ell(g, -14 + i * 14, -30 - i * 6, 14, 14); g.strokeStyle = '#c99700'; g.lineWidth = 2.5; g.stroke(); }
  });
  Art.defProp('balon', 'Balon', 'held', '\\bbalon\\b|\\bbalonnya', function (g, t) {
    var sw = Math.sin(t * 2) * 8; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(10 + sw, -70, 14 + sw, -128); g.strokeStyle = '#555'; g.lineWidth = 2; g.stroke();
    ell(g, 14 + sw, -176, 36, 46); fillOut(g, '#e53935', 4); g.beginPath(); g.moveTo(14 + sw, -130); g.lineTo(6 + sw, -118); g.lineTo(22 + sw, -118); g.closePath(); fillOut(g, '#c62828', 2.5); ell(g, 2 + sw, -192, 8, 14, 0.5); g.fillStyle = 'rgba(255,255,255,0.45)'; g.fill();
  });
  Art.defProp('layangan', 'Layang-layang', 'held', '\\blayang-layang|\\blayangan|\\blayangnya', function (g, t) {
    var sw = Math.sin(t * 1.6) * 12; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(10, -100, 30 + sw, -190); g.strokeStyle = '#555'; g.lineWidth = 1.8; g.stroke();
    g.save(); g.translate(34 + sw, -236); g.rotate(0.3 + Math.sin(t * 1.6) * 0.12);
    g.beginPath(); g.moveTo(0, -48); g.lineTo(32, 0); g.lineTo(0, 54); g.lineTo(-32, 0); g.closePath(); fillOut(g, '#3fa7f5', 3.5);
    g.beginPath(); g.moveTo(0, -48); g.lineTo(32, 0); g.lineTo(0, 0); g.closePath(); g.fillStyle = '#ff5a5f'; g.fill(); g.beginPath(); g.moveTo(0, 54); g.lineTo(-32, 0); g.lineTo(0, 0); g.closePath(); g.fillStyle = '#ffd84d'; g.fill();
    g.beginPath(); g.moveTo(0, 54); for (var i = 1; i <= 4; i++) g.lineTo(Math.sin(t * 4 + i) * 9, 54 + i * 16); g.strokeStyle = '#ff5a5f'; g.lineWidth = 4; g.stroke(); g.restore();
  });
  Art.defProp('bendera', 'Bendera', 'held', '\\bbendera', function (g, t) {
    line(g, 0, 40, 0, -160, 6, '#8a8a8a'); g.beginPath(); g.moveTo(3, -158);
    for (var i = 0; i <= 8; i++) g.lineTo(3 + i * 12, -158 + Math.sin(t * 6 + i * 0.8) * 4); for (var j = 8; j >= 0; j--) g.lineTo(3 + j * 12, -108 + Math.sin(t * 6 + j * 0.8) * 4); g.closePath(); fillOut(g, '#fff', 3);
    g.beginPath(); g.moveTo(3, -158); for (var k = 0; k <= 8; k++) g.lineTo(3 + k * 12, -158 + Math.sin(t * 6 + k * 0.8) * 4); for (var m = 8; m >= 0; m--) g.lineTo(3 + m * 12, -133 + Math.sin(t * 6 + m * 0.8) * 4); g.closePath(); g.fillStyle = '#e53935'; g.fill();
  });
})(typeof window !== 'undefined' ? window : globalThis);
