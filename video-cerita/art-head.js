/* Video Cerita v1.0.0 - art-head.js: kepala manusia (6 jenis) dan hewan (6 jenis) */
(function (root) {
  'use strict';
  var Art = root.Art, OUT = Art.OUT, ell = Art.ell, fillOut = Art.fillOut, F = Art.face;

  function glasses(g, R, o) {
    g.strokeStyle = OUT; g.lineWidth = 3.5;
    for (var s = -1; s <= 1; s += 2) { g.beginPath(); g.arc(s * o.ex * R, o.ey * R, R * 0.27, 0, Math.PI * 2); g.stroke(); }
    g.beginPath(); g.moveTo(-o.ex * R + R * 0.27, o.ey * R); g.lineTo(o.ex * R - R * 0.27, o.ey * R); g.stroke();
  }
  function capHair(g, R, col, high) { // rambut pendek: tutup kepala + poni
    var top = high ? -1.5 : -1.4;
    g.beginPath(); g.moveTo(-R * 0.99, -R * 0.02);
    g.bezierCurveTo(-R * 1.08, R * top, R * 1.08, R * top, R * 0.99, -R * 0.02);
    g.bezierCurveTo(R * 0.86, -R * 0.42, R * 0.4, -R * 0.55, R * 0.02, -R * 0.45);
    g.bezierCurveTo(-R * 0.4, -R * 0.62, -R * 0.82, -R * 0.38, -R * 0.99, -R * 0.02);
    g.closePath(); fillOut(g, col, 4);
  }

  var HUMAN = { ex: 0.4, ey: -0.05, rx: 0.19, ry: 0.235, mouthY: 0.47, mouthW: 0.2 };
  var KID = { ex: 0.41, ey: 0.0, rx: 0.215, ry: 0.27, mouthY: 0.5, mouthW: 0.19 };

  function human(g, kind, L, R, hs) {
    var kid = kind === 'anak_l' || kind === 'anak_p', o = kid ? KID : HUMAN, hc = L.hair;
    o = { ex: o.ex, ey: o.ey, rx: o.rx, ry: o.ry, mouthY: o.mouthY, mouthW: o.mouthW, brow: (kind === 'kakek' || kind === 'nenek') ? '#cfcad6' : hc, lash: kind === 'anak_p' || kind === 'dewasa_p' };
    // rambut belakang
    if (kind === 'anak_p') {
      for (var s = -1; s <= 1; s += 2) { ell(g, s * R * 1.04, R * 0.12, R * 0.3, R * 0.36); fillOut(g, hc, 4); }
    } else if (kind === 'dewasa_p') {
      g.beginPath(); g.moveTo(-R * 1.0, -R * 0.3); g.bezierCurveTo(-R * 1.35, R * 0.6, -R * 1.2, R * 1.7, -R * 0.7, R * 1.75);
      g.lineTo(R * 0.7, R * 1.75); g.bezierCurveTo(R * 1.2, R * 1.7, R * 1.35, R * 0.6, R * 1.0, -R * 0.3); g.closePath(); fillOut(g, hc, 4);
    } else if (kind === 'nenek') {
      ell(g, 0, -R * 1.02, R * 0.36, R * 0.32); fillOut(g, hc, 4);
    }
    // telinga
    for (var e = -1; e <= 1; e += 2) { ell(g, e * R * 0.97, R * 0.04, R * 0.17, R * 0.22); fillOut(g, L.skin, 3.5); }
    // kepala
    ell(g, 0, 0, R * (kid ? 0.98 : 0.93), R * (kid ? 1.0 : 1.04)); fillOut(g, L.skin, 4.5);
    // rambut depan / topi
    if (kind === 'anak_l') capHair(g, R, hc, false);
    else if (kind === 'dewasa_l') { capHair(g, R, hc, true); }
    else if (kind === 'anak_p' || kind === 'dewasa_p') {
      capHair(g, R, hc, true);
      if (kind === 'anak_p') for (var b = -1; b <= 1; b += 2) { // pita
        g.beginPath(); g.moveTo(b * R * 0.9, -R * 0.55); g.lineTo(b * R * 1.25, -R * 0.78); g.lineTo(b * R * 1.25, -R * 0.32); g.closePath(); fillOut(g, L.shirt, 3);
      }
    } else if (kind === 'nenek') {
      capHair(g, R, hc, false);
    } else if (kind === 'kakek') {
      for (var k = -1; k <= 1; k += 2) { ell(g, k * R * 0.9, -R * 0.1, R * 0.17, R * 0.3); fillOut(g, hc, 3.5); }
      g.beginPath(); g.moveTo(-R * 0.86, -R * 0.42); g.lineTo(-R * 0.74, -R * 1.18); g.lineTo(R * 0.74, -R * 1.18); g.lineTo(R * 0.86, -R * 0.42);
      g.quadraticCurveTo(0, -R * 0.55, -R * 0.86, -R * 0.42); g.closePath(); fillOut(g, '#26222e', 4); // peci
      g.fillStyle = '#d4a017'; g.fillRect(-R * 0.84, -R * 0.52, R * 1.68, R * 0.05);
    }
    // wajah
    F.brows(g, R, hs, o); F.eyes(g, R, hs, o);
    if (kind === 'kakek' || kind === 'nenek') glasses(g, R, o);
    g.beginPath(); g.moveTo(-R * 0.05, R * 0.14); g.quadraticCurveTo(0, R * 0.26, R * 0.07, R * 0.2); g.strokeStyle = 'rgba(43,36,56,0.55)'; g.lineWidth = 3.5; g.lineCap = 'round'; g.stroke(); // hidung
    F.mouth(g, R, hs, o.mouthY * R, o.mouthW * R);
    if (kind === 'kakek') { // kumis putih
      for (var m = -1; m <= 1; m += 2) { ell(g, m * R * 0.16, R * 0.37, R * 0.2, R * 0.09, m * 0.35); fillOut(g, '#f3f1f7', 3); }
    }
    F.fx(g, R, hs, o);
  }

  /* ---------- hewan ---------- */
  function animalFace(g, R, hs, o, mouthY, mouthW) {
    F.brows(g, R, hs, o); F.eyes(g, R, hs, o);
    F.mouth(g, R, hs, mouthY * R, mouthW * R); F.fx(g, R, hs, o);
  }
  function triEar(g, x, y, w, h, tilt, col, inner) {
    g.save(); g.translate(x, y); g.rotate(tilt);
    g.beginPath(); g.moveTo(-w, 0); g.lineTo(0, -h); g.lineTo(w, 0); g.closePath(); fillOut(g, col, 4);
    g.beginPath(); g.moveTo(-w * 0.5, -h * 0.1); g.lineTo(0, -h * 0.68); g.lineTo(w * 0.5, -h * 0.1); g.closePath(); g.fillStyle = inner; g.fill();
    g.restore();
  }
  function nose(g, x, y, w, col) { g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x, y - w * 0.5, x + w, y); g.quadraticCurveTo(x, y + w * 1.1, x - w, y); g.closePath(); fillOut(g, col, 2.5); }

  var ANIMAL = {
    kucing: function (g, R, L, hs) {
      var o = { ex: 0.4, ey: -0.1, rx: 0.17, ry: 0.22 };
      triEar(g, -R * 0.62, -R * 0.62, R * 0.34, R * 0.55, -0.25, L.skin, L.hair); triEar(g, R * 0.62, -R * 0.62, R * 0.34, R * 0.55, 0.25, L.skin, L.hair);
      ell(g, 0, 0, R * 1.02, R * 0.92); fillOut(g, L.skin, 4.5);
      g.strokeStyle = 'rgba(43,36,56,0.45)'; g.lineWidth = 4; g.lineCap = 'round';
      for (var i = -1; i <= 1; i++) { g.beginPath(); g.moveTo(i * R * 0.14, -R * 0.9); g.lineTo(i * R * 0.12, -R * 0.62); g.stroke(); }
      ell(g, 0, R * 0.36, R * 0.42, R * 0.3); g.fillStyle = L.hair; g.fill();
      nose(g, 0, R * 0.2, R * 0.09, '#e87a8b');
      g.strokeStyle = 'rgba(43,36,56,0.6)'; g.lineWidth = 2.5;
      for (var s = -1; s <= 1; s += 2) for (var w = 0; w < 3; w++) { g.beginPath(); g.moveTo(s * R * 0.42, R * (0.28 + w * 0.07)); g.lineTo(s * R * 0.98, R * (0.2 + w * 0.12)); g.stroke(); }
      animalFace(g, R, hs, o, 0.5, 0.15);
    },
    anjing: function (g, R, L, hs) {
      var o = { ex: 0.4, ey: -0.12, rx: 0.17, ry: 0.22 };
      for (var s = -1; s <= 1; s += 2) { g.save(); g.translate(s * R * 0.92, -R * 0.4); g.rotate(s * (0.35 + Math.sin((hs.t || 0) * 2) * 0.03)); ell(g, 0, R * 0.4, R * 0.28, R * 0.55); fillOut(g, L.hair, 4); g.restore(); }
      ell(g, 0, 0, R * 0.98, R * 0.95); fillOut(g, L.skin, 4.5);
      ell(g, R * 0.42, -R * 0.1, R * 0.28, R * 0.3); g.fillStyle = L.hair; g.fill();
      ell(g, 0, R * 0.38, R * 0.52, R * 0.4); fillOut(g, '#f3dcc0', 3.5);
      nose(g, 0, R * 0.22, R * 0.13, '#2b2438');
      animalFace(g, R, hs, o, 0.52, 0.2);
    },
    kelinci: function (g, R, L, hs) {
      var o = { ex: 0.38, ey: -0.05, rx: 0.17, ry: 0.22 };
      for (var s = -1; s <= 1; s += 2) {
        g.save(); g.translate(s * R * 0.42, -R * 0.85); g.rotate(s * 0.16 + Math.sin((hs.t || 0) * 1.6 + s) * 0.03);
        ell(g, 0, -R * 0.62, R * 0.22, R * 0.8); fillOut(g, L.skin, 4); ell(g, 0, -R * 0.62, R * 0.11, R * 0.6); g.fillStyle = L.hair; g.fill(); g.restore();
      }
      ell(g, 0, 0, R * 0.98, R * 0.94); fillOut(g, L.skin, 4.5);
      ell(g, 0, R * 0.38, R * 0.4, R * 0.28); g.fillStyle = '#fff'; g.fill();
      nose(g, 0, R * 0.2, R * 0.08, '#f08fa1');
      animalFace(g, R, hs, o, 0.52, 0.16);
      g.fillStyle = '#fff'; g.lineWidth = 2.5; g.strokeStyle = OUT; g.fillRect(-R * 0.09, R * 0.54 + (hs.open || 0) * R * 0.06, R * 0.08, R * 0.13); g.fillRect(R * 0.01, R * 0.54 + (hs.open || 0) * R * 0.06, R * 0.08, R * 0.13);
    },
    kancil: function (g, R, L, hs) {
      var o = { ex: 0.4, ey: -0.06, rx: 0.2, ry: 0.27 };
      for (var s = -1; s <= 1; s += 2) { g.save(); g.translate(s * R * 0.88, -R * 0.35); g.rotate(s * 0.7); ell(g, 0, -R * 0.2, R * 0.26, R * 0.5); fillOut(g, L.skin, 4); ell(g, 0, -R * 0.2, R * 0.13, R * 0.32); g.fillStyle = L.hair; g.fill(); g.restore(); }
      ell(g, 0, 0, R * 0.92, R * 0.98); fillOut(g, L.skin, 4.5);
      g.beginPath(); g.moveTo(-R * 0.5, R * 0.2); g.quadraticCurveTo(0, R * 0.05, R * 0.5, R * 0.2); g.quadraticCurveTo(R * 0.42, R * 0.92, 0, R * 0.95); g.quadraticCurveTo(-R * 0.42, R * 0.92, -R * 0.5, R * 0.2);
      g.closePath(); g.fillStyle = L.hair; g.fill();
      nose(g, 0, R * 0.28, R * 0.1, '#3b2f2f');
      animalFace(g, R, hs, o, 0.58, 0.17);
    },
    harimau: function (g, R, L, hs) {
      var o = { ex: 0.4, ey: -0.1, rx: 0.17, ry: 0.21 };
      for (var s = -1; s <= 1; s += 2) { ell(g, s * R * 0.7, -R * 0.78, R * 0.26, R * 0.26); fillOut(g, L.skin, 4); ell(g, s * R * 0.7, -R * 0.76, R * 0.12, R * 0.12); g.fillStyle = '#fbd9b0'; g.fill(); }
      ell(g, 0, 0, R * 1.05, R * 0.95); fillOut(g, L.skin, 4.5);
      g.strokeStyle = L.hair; g.lineWidth = 7; g.lineCap = 'round';
      for (var i = -1; i <= 1; i += 2) {
        for (var k = 0; k < 3; k++) { g.beginPath(); g.moveTo(i * R * (0.98 - k * 0.04), R * (-0.25 + k * 0.28)); g.lineTo(i * R * (0.68 - k * 0.04), R * (-0.18 + k * 0.28)); g.stroke(); }
        g.beginPath(); g.moveTo(i * R * 0.16, -R * 0.95); g.lineTo(i * R * 0.12, -R * 0.62); g.stroke();
      }
      g.beginPath(); g.moveTo(0, -R * 0.95); g.lineTo(0, -R * 0.62); g.stroke();
      ell(g, 0, R * 0.4, R * 0.5, R * 0.34); g.fillStyle = '#fff4e6'; g.fill();
      nose(g, 0, R * 0.2, R * 0.12, '#2b2438');
      animalFace(g, R, hs, o, 0.54, 0.2);
    },
    buaya: function (g, R, L, hs) {
      var o = { ex: 0.45, ey: -0.5, rx: 0.15, ry: 0.19 }, open = hs.open || 0;
      for (var s = -1; s <= 1; s += 2) { ell(g, s * R * 0.5, -R * 0.62, R * 0.28, R * 0.28); fillOut(g, L.skin, 4); }
      ell(g, 0, -R * 0.05, R * 0.98, R * 0.82); fillOut(g, L.skin, 4.5);
      // rahang bawah terbuka saat bicara
      Art.rrp(g, -R * 0.72, R * 0.4 + open * R * 0.22, R * 1.44, R * 0.26, R * 0.13); fillOut(g, '#a9d38a', 4);
      Art.rrp(g, -R * 0.78, -R * 0.02, R * 1.56, R * 0.5 + open * R * 0.12, R * 0.22); fillOut(g, L.hair, 4.5);
      g.fillStyle = '#fff'; g.strokeStyle = OUT; g.lineWidth = 2;
      for (var i = 0; i < 6; i++) { var tx = -R * 0.58 + i * R * 0.232; g.beginPath(); g.moveTo(tx, R * 0.48 + open * R * 0.12); g.lineTo(tx + R * 0.07, R * 0.6 + open * R * 0.12); g.lineTo(tx + R * 0.14, R * 0.48 + open * R * 0.12); g.closePath(); g.fill(); g.stroke(); }
      g.fillStyle = '#2b5a3a'; for (var n = -1; n <= 1; n += 2) { ell(g, n * R * 0.18, R * 0.12, R * 0.05, R * 0.04); g.fill(); }
      F.brows(g, R, hs, o); F.eyes(g, R, hs, o); F.fx(g, R, hs, { ex: 0.45, ey: -0.2 });
      for (var d = 0; d < 5; d++) { g.fillStyle = 'rgba(30,80,50,0.35)'; ell(g, -R * 0.4 + d * R * 0.2, -R * 0.82 + (d % 2) * R * 0.08, R * 0.05, R * 0.04); g.fill(); }
    }
  };

  // R = jari-jari kepala; hs = {emotion, open, blink, lookx, looky, t}
  Art.drawHead = function (g, kind, L, R, hs) {
    if (ANIMAL[kind]) ANIMAL[kind](g, R, L, hs); else human(g, kind, L, R, hs);
  };
})(typeof window !== 'undefined' ? window : this);
