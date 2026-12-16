/* Video Cerita v2.0.0 - art-monster.js: tokoh khusus yang lucu untuk cerita seram anak: monster kecil berbulu dan hantu kecil.
   Digambar dengan aturan yang sama: bentuk menyatu (anggota tubuh masuk ke badan), garis tepi seragam, titik pijak di (x, y). */
(function (root) {
  'use strict';
  var Art = root.Art, OUT = Art.OUT, ell = Art.ell, fillOut = Art.fillOut, F = Art.face;
  Art.KINDS.monster = { label: 'Monster kecil (lucu)', voice: 'kecil', animal: true, fur: '#7a5aa8', alt: '#bba5df', custom: true };
  Art.KINDS.hantu = { label: 'Hantu kecil (lucu)', voice: 'kecil', animal: true, fur: '#f3f3fb', alt: '#cfd5f5', custom: true };
  // ukuran untuk titik acuan efek & gambar kecil (tinggi total = legs + torso + neck + 2R)
  Art.PROP.monster = { legs: 22, torso: 88, R: 72, w: 168, arm: [40, 36], neck: 0, lw: 24, aw: 18 };
  Art.PROP.hantu = { legs: 30, torso: 96, R: 70, w: 150, arm: [40, 36], neck: 0, lw: 24, aw: 18 };
  var CREATURE = Art.CREATURE = {};

  function capsule(g, x0, y0, x1, y1, r0, r1) {
    var a = Math.atan2(y1 - y0, x1 - x0); g.beginPath();
    g.arc(x1, y1, r1, a - Math.PI / 2, a + Math.PI / 2); g.arc(x0, y0, r0, a + Math.PI / 2, a + Math.PI * 1.5); g.closePath();
  }
  function fuzzy(g, cx, cy, R, ph) {
    g.beginPath();
    for (var i = 0; i <= 240; i++) { var th = i / 240 * Math.PI * 2, r = R * (1 + 0.045 * Math.sin(13 * th + ph)); g.lineTo(cx + Math.cos(th) * r, cy + Math.sin(th) * r * 0.93); }
    g.closePath();
  }
  function shadeIn(g, y0, y1, a) {   // bayangan lembut di sisi bawah bentuk yang sedang di-clip
    var gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0.5, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,' + a + ')'); g.fillStyle = gr; g.fillRect(-400, y0, 800, y1 - y0);
  }
  function eyes(g, ex, ey, rx, ry, st, blink, pupil) {
    var em = st.emotion, big = em === 'takut' || em === 'kaget';
    [-1, 1].forEach(function (s) {
      var x = s * ex;
      if (blink > 0.8 || em === 'senang' && st.laugh) { g.beginPath(); g.arc(x, ey + 4, rx * 0.7, Math.PI * 1.15, Math.PI * 1.85); g.lineWidth = 4.5; g.strokeStyle = OUT; g.stroke(); return; }
      ell(g, x, ey, rx * (big ? 1.08 : 1), ry * (big ? 1.1 : 1) * (1 - blink)); fillOut(g, '#ffffff', 3.5);
      var px = x + (st.lookx || 0) * rx * 0.35, py = ey + (em === 'sedih' ? ry * 0.25 : 3);
      ell(g, px, py, rx * 0.52, ry * 0.52 * (1 - blink)); g.fillStyle = pupil; g.fill();
      ell(g, px + rx * 0.2, py - ry * 0.25, rx * 0.18, ry * 0.18 * (1 - blink)); g.fillStyle = '#fff'; g.fill();
    });
    // alis sesuai emosi
    g.strokeStyle = OUT; g.lineWidth = 5; g.lineCap = 'round';
    [-1, 1].forEach(function (s) {
      var x = s * ex, y = ey - ry - 12, inner = { takut: -8, sedih: -8, marah: 8, kaget: -12, senang: 2 }[em] || 0;
      g.beginPath(); g.moveTo(x - s * 14, y + inner); g.lineTo(x + s * 16, y - (em === 'kaget' ? 8 : 0)); g.stroke();
    });
  }
  function mouth(g, y, st, open) {
    var em = st.emotion; g.lineWidth = 4.5; g.strokeStyle = OUT; g.lineCap = 'round';
    if (open > 0.08) { ell(g, 0, y + 2, 12 + open * 4, 5 + open * 12); fillOut(g, '#5a2a4a', 3.5); return; }
    g.beginPath();
    if (em === 'senang') { g.moveTo(-18, y - 4); g.quadraticCurveTo(0, y + 14, 18, y - 4); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(7, y + 2); g.lineTo(10, y + 10); g.lineTo(13, y + 1); g.fill(); }
    else if (em === 'sedih') { g.moveTo(-14, y + 6); g.quadraticCurveTo(0, y - 6, 14, y + 6); g.stroke(); }
    else if (em === 'takut') { g.moveTo(-14, y); for (var i = 1; i <= 7; i++) g.lineTo(-14 + i * 4, y + (i % 2 ? 4 : -3)); g.stroke(); }
    else if (em === 'kaget') { ell(g, 0, y + 2, 9, 12); fillOut(g, '#5a2a4a', 3.5); }
    else if (em === 'marah') { g.moveTo(-14, y + 4); g.lineTo(14, y + 4); g.stroke(); }
    else { g.moveTo(-12, y); g.quadraticCurveTo(0, y + 8, 12, y); g.stroke(); }
  }
  function armPose(em, t, talking) {
    var w = Math.sin(t * 6) * 10;
    if (em === 'takut') return [[-62, -76, -22, -48], [62, -76, 22, -48]];
    if (em === 'senang') return [[-66, -96, -104, -150 + w], [66, -96, 104, -150 - w]];
    if (em === 'kaget') return [[-66, -96, -112, -128], [66, -96, 112, -128]];
    if (em === 'marah') return [[-66, -84, -92, -60], [66, -84, 92, -60]];
    if (talking) return [[-66, -86, -96, -70 + w * 0.6], [66, -86, 96, -76 - w * 0.6]];
    return [[-66, -86, -88, -46], [66, -86, 88, -46]];
  }
  function heldAt(g, st, side, hx, hy, u) {
    (st.holds || []).forEach(function (h) { if (h.side !== side) return; g.save(); g.translate(hx, hy); Art.drawProp(g, h.id, { age: h.age, t: st.t || 0, u: u }); g.restore(); });
  }

  CREATURE.monster = function (g, ch, st) {
    var L = ch.look || {}, fur = L.skin || '#7a5aa8', belly = L.hair || '#bba5df', t = st.t || 0, seed = st.seed || 0, em = st.emotion || 'netral';
    var open = Math.max(st.open || 0, 0), talking = open > 0.02 || (st.env || 0) > 0.05, blink = F.blinkOf(t, seed + 3);
    var s = (st.s || 1) * 1.15, walkAmt = st.walk ? 1 : 0, ph = (st.wt || 0) * 11 + seed;
    var hop = st.walk ? -Math.abs(Math.sin(ph)) * 10 : 0, tremble = em === 'takut' ? Math.sin(t * 46) * 2.2 : 0, breathe = 1 + Math.sin(t * 2.2 + seed) * 0.015;
    g.save();
    g.fillStyle = 'rgba(0,0,0,0.22)'; ell(g, st.x, st.y + 6, 80 * s, 14 * s); g.fill();
    g.translate(st.x + tremble, st.y + hop); g.scale(s, s * breathe);
    g.lineJoin = 'round'; g.lineCap = 'round';
    var arms = armPose(em, t, talking), front = em === 'takut' || em === 'marah';
    // kaki & tanduk dulu: pangkalnya tertutup badan
    [-1, 1].forEach(function (k) { ell(g, k * 32, -10 + Math.sin(ph + k) * 4 * walkAmt, 26, 14); fillOut(g, Art.shade(fur, -0.25), 4.5); });
    [-1, 1].forEach(function (k) {
      g.beginPath(); g.moveTo(k * 20, -150); g.bezierCurveTo(k * 24, -182, k * 42, -196, k * 54, -200); g.bezierCurveTo(k * 50, -184, k * 50, -162, k * 46, -144); g.closePath(); fillOut(g, '#f1dca6', 4.5);
    });
    if (!front) arms.forEach(function (a) { capsule(g, a[0], a[1], a[2], a[3], 14, 12); fillOut(g, fur, 4.5); });
    // badan berbulu + perut + bayangan
    fuzzy(g, 0, -88, 82, t * 0.6); g.fillStyle = fur; g.fill();
    g.save(); fuzzy(g, 0, -88, 82, t * 0.6); g.clip();
    ell(g, 0, -56, 50, 42); g.fillStyle = belly; g.fill(); shadeIn(g, -170, -6, 0.22);
    var hl = g.createRadialGradient(-26, -132, 0, -26, -132, 70); hl.addColorStop(0, 'rgba(255,255,255,0.16)'); hl.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = hl; g.fillRect(-100, -200, 200, 200);
    g.restore(); fuzzy(g, 0, -88, 82, t * 0.6); g.lineWidth = 4.5; g.strokeStyle = OUT; g.stroke();
    // wajah
    eyes(g, 27, -108, 22, 26, Object.assign({ laugh: false }, st), blink, '#2a1d1a');
    [-1, 1].forEach(function (k) { ell(g, k * 50, -80, 10, 6); g.fillStyle = 'rgba(229,143,181,0.45)'; g.fill(); });
    mouth(g, -68, st, open);
    if (front) arms.forEach(function (a) { capsule(g, a[0], a[1], a[2], a[3], 14, 12); fillOut(g, fur, 4.5); });
    heldAt(g, st, 1, arms[1][2], arms[1][3], 0.8); heldAt(g, st, -1, arms[0][2], arms[0][3], 0.8);
    g.restore();
  };

  CREATURE.hantu = function (g, ch, st) {
    var L = ch.look || {}, sheet = L.skin || '#f3f3fb', t = st.t || 0, seed = st.seed || 0, em = st.emotion || 'netral';
    var open = Math.max(st.open || 0, 0), blink = F.blinkOf(t, seed + 5), s = (st.s || 1) * 1.1;
    var fl = Math.sin(t * 2.4 + seed) * 9 - 16, tremble = em === 'takut' ? Math.sin(t * 46) * 2 : 0;
    g.save();
    g.fillStyle = 'rgba(0,0,0,' + (0.16 + fl * 0.004) + ')'; ell(g, st.x, st.y + 6, 62 * s, 11 * s); g.fill();
    g.translate(st.x + tremble, st.y + fl); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round';
    var glow = g.createRadialGradient(0, -110, 20, 0, -110, 170); glow.addColorStop(0, 'rgba(200,215,255,0.35)'); glow.addColorStop(1, 'rgba(200,215,255,0)'); g.fillStyle = glow; g.fillRect(-180, -290, 360, 330);
    var arms = armPose(em, t, open > 0.02).map(function (a) { return [a[0] * 0.9, a[1] - 10, a[2] * 0.85, a[3] - 10]; });
    arms.forEach(function (a) { capsule(g, a[0], a[1], a[2], a[3], 15, 11); fillOut(g, sheet, 4.5); });
    function body(g) {   // kepala bulat, kain melebar, ujung bergelombang yang bergerak
      g.beginPath(); g.moveTo(-74, -20); g.bezierCurveTo(-82, -120, -70, -228, 0, -230); g.bezierCurveTo(70, -228, 82, -120, 74, -20);
      for (var i = 0; i <= 6; i++) { var x = 74 - i * 148 / 6, y = -20 + (i % 2 ? 16 : 0) + Math.sin(t * 4 + i) * 5; g.lineTo(x, y); }
      g.closePath();
    }
    body(g); g.fillStyle = sheet; g.fill();
    g.save(); body(g); g.clip(); shadeIn(g, -230, 0, 0.16); g.restore();
    body(g); g.lineWidth = 4.5; g.strokeStyle = OUT; g.stroke();
    eyes(g, 26, -140, 19, 24, st, blink, '#22223a');
    [-1, 1].forEach(function (k) { ell(g, k * 46, -112, 10, 6); g.fillStyle = 'rgba(244,150,190,0.5)'; g.fill(); });
    mouth(g, -100, st, open);
    heldAt(g, st, 1, arms[1][2], arms[1][3], 0.8); heldAt(g, st, -1, arms[0][2], arms[0][3], 0.8);
    g.restore();
  };
})(typeof window !== 'undefined' ? window : globalThis);
