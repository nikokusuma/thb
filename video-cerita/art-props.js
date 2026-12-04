/* Video Cerita v1.1.0 - art-props.js: pustaka benda (daftar, kata pemicu, penggambar) dan benda yang dipegang tokoh (bagian 1) */
(function (root) {
  'use strict';
  var Art = root.Art, ell = Art.ell, fillOut = Art.fillOut, rrp = Art.rrp, OUT = Art.OUT;
  Art.PROPDEF = {}; Art.PROPORDER = [];
  // cls: 'held' (dipegang, titik asal = genggaman), 'ground' (di tanah, titik asal = alas), 'sky' (di langit)
  Art.defProp = function (id, label, cls, re, draw) { Art.PROPDEF[id] = { id: id, label: label, cls: cls, re: new RegExp(re, 'iu'), draw: draw }; Art.PROPORDER.push(id); };
  // o: {age (detik sejak muncul), t (waktu), u (skala)}
  Art.drawProp = function (g, id, o) {
    var d = Art.PROPDEF[id]; if (!d) return;
    var age = o.age == null ? 9 : o.age, p = Art.ease(age / 0.35); if (p <= 0.01) return;
    var s = (o.u || 1) * p * (1 + 0.14 * Math.sin(p * Math.PI));
    g.save(); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round'; d.draw(g, o.t || 0); g.restore();
  };
  function flame(g, x, y, sz, t) {
    var f = 1 + Math.sin(t * 17 + x) * 0.12 + Math.sin(t * 29) * 0.07;
    g.beginPath(); g.moveTo(x, y - sz * 1.5 * f); g.quadraticCurveTo(x + sz, y - sz * 0.2, x, y + sz * 0.3); g.quadraticCurveTo(x - sz, y - sz * 0.2, x, y - sz * 1.5 * f); fillOut(g, '#ff8a1f', 2.5);
    g.beginPath(); g.moveTo(x, y - sz * 0.8 * f); g.quadraticCurveTo(x + sz * 0.5, y - sz * 0.1, x, y + sz * 0.2); g.quadraticCurveTo(x - sz * 0.5, y - sz * 0.1, x, y - sz * 0.8 * f); g.fillStyle = '#ffe36e'; g.fill();
  }
  function glow(g, x, y, r, a) { var gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,220,120,' + a + ')'); gr.addColorStop(1, 'rgba(255,220,120,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
  Art.propUtil = { flame: flame, glow: glow };
  function line(g, x1, y1, x2, y2, w, col) { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.strokeStyle = OUT; g.lineWidth = w + 5; g.stroke(); g.strokeStyle = col; g.lineWidth = w; g.stroke(); }
  Art.propUtil.line = line;

  Art.defProp('payung', 'Payung', 'held', '\\bpayung', function (g, t) {
    line(g, 0, 36, 0, -150, 6, '#6b4423'); g.beginPath(); g.arc(8, 38, 10, Math.PI * 0.5, Math.PI * 1.3); g.strokeStyle = '#6b4423'; g.lineWidth = 6; g.stroke();
    g.beginPath(); g.moveTo(-100, -138); g.quadraticCurveTo(0, -270, 100, -138);
    for (var i = 0; i < 4; i++) g.quadraticCurveTo(100 - 25 - i * 50, -122, 100 - 50 - i * 50, -138); g.closePath(); fillOut(g, '#e84a5f', 4);
    g.beginPath(); g.moveTo(0, -205); g.quadraticCurveTo(-30, -170, -50, -138); g.moveTo(0, -205); g.quadraticCurveTo(30, -170, 50, -138); g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 3; g.stroke();
  });
  Art.defProp('senter', 'Senter', 'held', '\\bsenter', function (g, t) {
    g.save(); g.rotate(-0.5); var gr = g.createLinearGradient(0, -70, 0, -300); gr.addColorStop(0, 'rgba(255,245,170,0.5)'); gr.addColorStop(1, 'rgba(255,245,170,0)');
    g.beginPath(); g.moveTo(-16, -66); g.lineTo(-95, -300); g.lineTo(95, -300); g.lineTo(16, -66); g.closePath(); g.fillStyle = gr; g.fill();
    rrp(g, -11, -40, 22, 70, 5); fillOut(g, '#444b57', 3.5); rrp(g, -17, -66, 34, 28, 6); fillOut(g, '#f5c542', 3.5); ell(g, 0, -66, 15, 5); fillOut(g, '#fffbd0', 2); g.restore();
  });
  Art.defProp('lentera', 'Lentera', 'held', '\\blentera|\\blampion|\\blampu minyak', function (g, t) {
    g.beginPath(); g.arc(0, 4, 22, Math.PI, 0); g.strokeStyle = OUT; g.lineWidth = 7; g.stroke(); glow(g, 0, 56, 130 + Math.sin(t * 9) * 6, 0.45);
    rrp(g, -22, 8, 44, 8, 3); fillOut(g, '#555', 3); rrp(g, -22, 16, 44, 64, 8); fillOut(g, 'rgba(255,240,170,0.85)', 3.5); flame(g, 0, 64, 8, t); rrp(g, -24, 78, 48, 9, 3); fillOut(g, '#555', 3);
  });
  Art.defProp('obor', 'Obor', 'held', '\\bobor', function (g, t) {
    glow(g, 0, -90, 150 + Math.sin(t * 11) * 8, 0.5); line(g, 0, 40, 0, -66, 11, '#6b4423'); rrp(g, -11, -76, 22, 14, 3); fillOut(g, '#3a3a3a', 3); flame(g, 0, -80, 20, t);
  });
  Art.defProp('buku', 'Buku', 'held', '\\bbuku|\\bkitab', function (g, t) {
    g.save(); g.rotate(0.14); rrp(g, -30, -76, 60, 82, 5); fillOut(g, '#3b82c4', 4); g.fillStyle = '#fff'; g.fillRect(24, -72, 5, 74); g.fillStyle = 'rgba(255,255,255,0.85)';
    rrp(g, -19, -62, 38, 22, 3); g.fill(); g.fillStyle = '#3b82c4'; g.fillRect(-13, -54, 26, 4); g.fillRect(-13, -46, 18, 3); g.restore();
  });
  Art.defProp('tas', 'Tas', 'held', '\\btas\\b|\\bransel|\\bkoper', function (g, t) {
    g.beginPath(); g.moveTo(-22, 12); g.quadraticCurveTo(0, -46, 22, 12); g.strokeStyle = OUT; g.lineWidth = 10; g.stroke(); g.strokeStyle = '#7a4a28'; g.lineWidth = 5; g.stroke();
    rrp(g, -42, 8, 84, 70, 12); fillOut(g, '#b8693a', 4); g.beginPath(); g.moveTo(-42, 28); g.quadraticCurveTo(0, 56, 42, 28); g.lineTo(42, 14); g.lineTo(-42, 14); g.closePath(); fillOut(g, '#9a5428', 3); ell(g, 0, 40, 7, 7); fillOut(g, '#ffd84d', 2.5);
  });
  Art.defProp('bunga', 'Bunga', 'held', '\\bbunga\\b|\\bmawar|\\bmelati|\\bbunganya|\\btulip', function (g, t) {
    line(g, 0, 42, 0, -62, 5, '#3f9a4a'); ell(g, 14, -8, 16, 7, -0.6); fillOut(g, '#58b85f', 2.5);
    for (var i = 0; i < 6; i++) { var a = i * Math.PI / 3; ell(g, Math.cos(a) * 19, -78 + Math.sin(a) * 19, 14, 9, a); fillOut(g, '#ff7eb6', 2.5); }
    ell(g, 0, -78, 11, 11); fillOut(g, '#ffd84d', 2.5);
  });
  Art.defProp('keranjang', 'Keranjang', 'held', '\\bkeranjang|\\bbakul', function (g, t) {
    g.beginPath(); g.arc(0, 18, 46, Math.PI, 0); g.strokeStyle = OUT; g.lineWidth = 9; g.stroke(); g.strokeStyle = '#a8742f'; g.lineWidth = 5; g.stroke();
    for (var i = 0; i < 3; i++) { ell(g, -20 + i * 20, 16, 12, 12); fillOut(g, ['#e53935', '#ffb300', '#7cb342'][i], 2.5); }
    g.beginPath(); g.moveTo(-52, 22); g.lineTo(52, 22); g.lineTo(40, 76); g.lineTo(-40, 76); g.closePath(); fillOut(g, '#c98a3c', 4);
    g.strokeStyle = 'rgba(80,45,10,0.5)'; g.lineWidth = 2; for (var k = 0; k < 3; k++) { g.beginPath(); g.moveTo(-48 + k * 6, 34 + k * 17); g.lineTo(48 - k * 6, 34 + k * 17); g.stroke(); }
  });
  Art.defProp('bola', 'Bola', 'held', '\\bbola\\b|\\bbolanya', function (g, t) {
    ell(g, 0, -34, 35, 35); fillOut(g, '#f7f7f7', 4); g.beginPath(); for (var i = 0; i < 5; i++) { var a = -Math.PI / 2 + i * Math.PI * 0.4; g.lineTo(Math.cos(a) * 13, -34 + Math.sin(a) * 13); } g.closePath(); g.fillStyle = '#2b2438'; g.fill();
    g.strokeStyle = '#2b2438'; g.lineWidth = 2.5; for (var j = 0; j < 5; j++) { var b = -Math.PI / 2 + j * Math.PI * 0.4; g.beginPath(); g.moveTo(Math.cos(b) * 13, -34 + Math.sin(b) * 13); g.lineTo(Math.cos(b) * 33, -34 + Math.sin(b) * 33); g.stroke(); }
  });
})(typeof window !== 'undefined' ? window : globalThis);
