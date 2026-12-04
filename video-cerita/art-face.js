/* Video Cerita v1.1.0 - art-face.js: mata, alis, mulut, dan efek emosi */
(function (root) {
  'use strict';
  var Art = root.Art, OUT = Art.OUT, ell = Art.ell, fillOut = Art.fillOut;
  var F = Art.face = {};

  F.blinkOf = function (t, seed) {
    var period = 3.1 + (seed % 7) * 0.37, ph = (t + seed * 0.77) % period;
    return ph < 0.15 ? Math.sin(ph / 0.15 * Math.PI) : 0;
  };

  // o: {ey, ex, rx, ry, brow, lash, kid}; hs: {emotion, open, blink, lookx, looky, t}
  F.eyes = function (g, R, hs, o) {
    var em = hs.emotion, ex = o.ex * R, ey = o.ey * R, rx = o.rx * R, ry = o.ry * R;
    var sy = (em === 'kaget' || em === 'takut') ? 1.22 : (em === 'sedih' ? 0.88 : (em === 'marah' ? 0.8 : 1));
    for (var s = -1; s <= 1; s += 2) {
      var cx = s * ex;
      if (em === 'senang' && hs.open < 0.5 || em === 'senang' && hs.blink > 0.4) {
        g.strokeStyle = OUT; g.lineWidth = 5; g.lineCap = 'round';
        g.beginPath(); g.arc(cx, ey + ry * 0.35, rx * 0.95, Math.PI * 1.1, Math.PI * 1.9); g.stroke();
        continue;
      }
      if (hs.blink > 0.55) {
        g.strokeStyle = OUT; g.lineWidth = 5; g.lineCap = 'round';
        g.beginPath(); g.moveTo(cx - rx, ey + 2); g.quadraticCurveTo(cx, ey + ry * 0.55, cx + rx, ey + 2); g.stroke();
        continue;
      }
      var h = ry * sy * (1 - hs.blink * 0.8);
      ell(g, cx, ey, rx, h); g.fillStyle = '#fff'; g.fill(); g.lineWidth = 3.5; g.strokeStyle = OUT; g.stroke();
      var pr = R * (em === 'takut' ? 0.075 : (em === 'kaget' ? 0.07 : 0.105));
      var px = cx + (hs.lookx || 0) * rx * 0.42, py = ey + (hs.looky || 0) * ry * 0.3 + (em === 'sedih' ? ry * 0.15 : 0);
      g.beginPath(); g.arc(px, py, pr, 0, Math.PI * 2); g.fillStyle = '#231c2b'; g.fill();
      g.beginPath(); g.arc(px - pr * 0.3, py - pr * 0.35, pr * 0.32, 0, Math.PI * 2); g.fillStyle = '#fff'; g.fill();
      if (o.lash) { g.strokeStyle = OUT; g.lineWidth = 3.5; g.beginPath(); g.moveTo(cx + s * rx * 0.95, ey - h * 0.35); g.lineTo(cx + s * rx * 1.5, ey - h * 0.8); g.stroke(); }
    }
  };

  F.brows = function (g, R, hs, o) {
    var em = hs.emotion, ex = o.ex * R, by = (o.ey - o.ry * 1.55) * R, th = R * 0.075;
    var inY = 0, outY = 0, bow = -R * 0.05;
    if (em === 'senang') { inY = -R * 0.04; outY = -R * 0.05; bow = -R * 0.09; }
    else if (em === 'sedih') { inY = -R * 0.13; outY = R * 0.05; bow = -R * 0.02; }
    else if (em === 'marah') { inY = R * 0.12; outY = -R * 0.07; bow = R * 0.0; }
    else if (em === 'kaget') { inY = -R * 0.2; outY = -R * 0.2; bow = -R * 0.12; }
    else if (em === 'takut') { inY = -R * 0.2; outY = R * 0.0; bow = -R * 0.04; }
    g.strokeStyle = o.brow || OUT; g.lineWidth = th; g.lineCap = 'round';
    for (var s = -1; s <= 1; s += 2) {
      var x1 = s * ex * 0.4, x2 = s * ex * 1.45, y1 = by + inY, y2 = by + outY;
      g.beginPath(); g.moveTo(x1, y1); g.quadraticCurveTo((x1 + x2) / 2, (y1 + y2) / 2 + bow, x2, y2); g.stroke();
    }
  };

  // y0 = tinggi mulut, w = setengah lebar
  F.mouth = function (g, R, hs, y0, w) {
    var em = hs.emotion, open = hs.open || 0, cy = 0, up = R * 0.02, lo = R * 0.05, teeth = false;
    if (em === 'kaget') {
      var rr = R * (0.09 + 0.07 * open) + R * 0.03;
      ell(g, 0, y0 + R * 0.03, rr * 0.85, rr * 1.15); fillOut(g, '#5b1a2e', 4); return;
    }
    if (em === 'senang') { cy = -R * 0.07; up = R * 0.09; lo = R * 0.13; }
    else if (em === 'sedih') { cy = R * 0.07; up = -R * 0.09; lo = -R * 0.05; }
    else if (em === 'marah') { cy = R * 0.03; up = -R * 0.03; lo = R * 0.02; teeth = true; }
    else if (em === 'takut') { cy = R * 0.05; up = -R * 0.04 + Math.sin((hs.t || 0) * 40) * R * 0.012; lo = -R * 0.01; }
    var h = open * R * (em === 'marah' ? 0.3 : 0.36);
    var cornerY = y0 + cy, midUp = y0 + up, midLo = y0 + lo + h;
    var ctlUp = 2 * midUp - cornerY, ctlLo = 2 * midLo - cornerY;
    if (h < 2.5) {
      g.strokeStyle = OUT; g.lineWidth = 5; g.lineCap = 'round';
      g.beginPath(); g.moveTo(-w, cornerY); g.quadraticCurveTo(0, ctlUp, w, cornerY); g.stroke(); return;
    }
    g.beginPath(); g.moveTo(-w, cornerY); g.quadraticCurveTo(0, ctlUp, w, cornerY); g.quadraticCurveTo(0, ctlLo, -w, cornerY); g.closePath();
    g.fillStyle = '#5b1a2e'; g.fill();
    g.save(); g.clip();
    if (teeth || open > 0.55) { g.fillStyle = '#fff'; g.fillRect(-w, midUp - R * 0.05, w * 2, R * 0.12); }
    g.fillStyle = '#e8788a'; ell(g, 0, midLo - h * 0.1, w * 0.55, h * 0.55); g.fill();
    g.restore();
    g.lineWidth = 4; g.strokeStyle = OUT; g.lineJoin = 'round'; g.stroke();
  };

  // efek lucu di sekitar kepala sesuai emosi
  F.fx = function (g, R, hs, base) {
    var em = hs.emotion, t = hs.t || 0;
    if (em === 'senang') {
      g.fillStyle = 'rgba(255,110,130,0.35)';
      for (var s = -1; s <= 1; s += 2) { ell(g, s * base.ex * R * 1.2, base.ey * R + R * 0.34, R * 0.16, R * 0.1); g.fill(); }
    } else if (em === 'sedih') {
      var p = (t * 0.9) % 1; g.fillStyle = 'rgba(110,180,255,0.9)'; g.strokeStyle = OUT; g.lineWidth = 2;
      var tx = base.ex * R * 1.05, ty = base.ey * R + R * 0.2 + p * R * 0.7;
      g.beginPath(); g.moveTo(tx, ty - R * 0.14); g.quadraticCurveTo(tx + R * 0.1, ty, tx, ty + R * 0.08); g.quadraticCurveTo(tx - R * 0.1, ty, tx, ty - R * 0.14); g.fill(); g.stroke();
    } else if (em === 'takut') {
      var tx2 = R * 0.95, ty2 = -R * 0.5 + Math.sin(t * 6) * 3;
      g.fillStyle = 'rgba(120,190,255,0.95)'; g.strokeStyle = OUT; g.lineWidth = 2;
      g.beginPath(); g.moveTo(tx2, ty2 - R * 0.2); g.quadraticCurveTo(tx2 + R * 0.14, ty2 + R * 0.02, tx2, ty2 + R * 0.12); g.quadraticCurveTo(tx2 - R * 0.14, ty2 + R * 0.02, tx2, ty2 - R * 0.2); g.fill(); g.stroke();
    } else if (em === 'marah') {
      var px = R * 0.78, py = -R * 0.98, k = R * 0.16;
      g.strokeStyle = '#e03131'; g.lineWidth = 6; g.lineCap = 'round';
      for (var q = -1; q <= 1; q += 2) {
        g.beginPath(); g.moveTo(px - k, py + q * k * 0.35); g.quadraticCurveTo(px - k * 0.3, py + q * k * 0.35, px - k * 0.3, py + q * k); g.stroke();
        g.beginPath(); g.moveTo(px + k, py + q * k * 0.35); g.quadraticCurveTo(px + k * 0.3, py + q * k * 0.35, px + k * 0.3, py + q * k); g.stroke();
      }
    } else if (em === 'kaget') {
      g.strokeStyle = '#f59f00'; g.lineWidth = 6; g.lineCap = 'round';
      for (var a = -1; a <= 1; a++) {
        var ang = -Math.PI / 2 + a * 0.5, r1 = R * 1.2, r2 = R * 1.55;
        g.beginPath(); g.moveTo(Math.cos(ang) * r1, Math.sin(ang) * r1 - R * 0.1); g.lineTo(Math.cos(ang) * r2, Math.sin(ang) * r2 - R * 0.1); g.stroke();
      }
    }
  };
})(typeof window !== 'undefined' ? window : this);
