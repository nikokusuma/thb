/* Video Cerita v2.0.0 - art-bg2.js: latar dalam ruangan, kota, penyusun latar, dan efek bergerak (hujan, kunang-kunang, obor) */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H, ell = Art.ell, rng = Art.rng, BG = Art.BG, U = Art.bgUtil;

  var WINSKY = { pagi: ['#8ecbf2', '#ffe3b8'], siang: ['#4aa6ee', '#cdeeff'], sore: ['#6b6fc4', '#ffbf85'], malam: ['#0c1233', '#2a3b78'] };
  function windowSky(g, x, y, w, h, time) {
    var c = WINSKY[time] || WINSKY.siang, gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, c[0]); gr.addColorStop(1, c[1]);
    g.fillStyle = gr; g.fillRect(x, y, w, h);
    if (time === 'malam') { g.fillStyle = '#fdf6d3'; U.blob(g, x + w * 0.7, y + h * 0.28, Math.min(w, h) * 0.12); g.fillStyle = '#fff'; U.blob(g, x + w * 0.2, y + h * 0.2, 1.8); U.blob(g, x + w * 0.4, y + h * 0.5, 1.5); }
    else { g.fillStyle = 'rgba(255,255,255,0.85)'; U.blob(g, x + w * 0.3, y + h * 0.4, h * 0.09); U.blob(g, x + w * 0.42, y + h * 0.38, h * 0.12); U.blob(g, x + w * 0.54, y + h * 0.42, h * 0.08); }
    g.fillStyle = '#4f9a4f'; g.fillRect(x, y + h * 0.82, w, h * 0.18);
  }
  function frame(g, x, y, w, h, col, lw) { g.strokeStyle = col; g.lineWidth = lw; g.strokeRect(x, y, w, h); }
  function planks(g, y0, c1, c2) {
    var gr = g.createLinearGradient(0, y0, 0, H); gr.addColorStop(0, c1); gr.addColorStop(1, c2); g.fillStyle = gr; g.fillRect(0, y0, W, H - y0);
    g.strokeStyle = 'rgba(0,0,0,0.13)'; g.lineWidth = 3; for (var y = y0 + 34; y < H; y += 38 + (y - y0) * 0.06) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  }

  BG.rumah = function (g, r, time) {
    var wall = g.createLinearGradient(0, 0, 0, 720); wall.addColorStop(0, '#ffe9cc'); wall.addColorStop(1, '#ffd8a6'); g.fillStyle = wall; g.fillRect(0, 0, W, 740);
    g.fillStyle = '#e4b98a'; g.fillRect(0, 560, W, 190); g.fillStyle = '#f7e0c0'; g.fillRect(0, 552, W, 12);
    planks(g, 740, '#c28a55', '#9b6a3e');
    windowSky(g, 70, 190, 230, 300, time); frame(g, 70, 190, 230, 300, '#fff', 14); g.fillStyle = '#fff'; g.fillRect(180, 190, 10, 300); g.fillRect(70, 335, 230, 10);
    g.fillStyle = '#e8590c'; g.beginPath(); g.moveTo(40, 170); g.lineTo(110, 170); g.quadraticCurveTo(80, 330, 108, 510); g.lineTo(40, 510); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(330, 170); g.lineTo(260, 170); g.quadraticCurveTo(290, 330, 262, 510); g.lineTo(330, 510); g.closePath(); g.fill();
    g.fillStyle = '#fff'; g.fillRect(420, 230, 220, 160); frame(g, 420, 230, 220, 160, '#8d5524', 12); g.fillStyle = '#a5d8ff'; g.fillRect(432, 242, 196, 136);
    g.fillStyle = '#74b972'; g.beginPath(); g.moveTo(432, 378); g.lineTo(500, 290); g.lineTo(560, 378); g.fill(); g.fillStyle = '#5a9e5a'; g.beginPath(); g.moveTo(520, 378); g.lineTo(580, 312); g.lineTo(628, 378); g.fill(); g.fillStyle = '#ffd43b'; U.blob(g, 590, 276, 16);
    g.fillStyle = '#4c6ef5'; Art.rrp(g, 380, 560, 300, 150, 30); g.fill(); Art.rrp(g, 400, 520, 260, 90, 28); g.fill(); g.fillStyle = '#3b5bdb'; g.fillRect(380, 650, 300, 14);
    g.fillStyle = '#ffd43b'; Art.rrp(g, 430, 560, 60, 48, 14); g.fill();
    g.fillStyle = '#8d5524'; g.fillRect(20, 630, 110, 14); g.fillRect(34, 644, 12, 96); g.fillRect(104, 644, 12, 96); g.fillStyle = '#74c0fc'; Art.rrp(g, 52, 585, 32, 45, 8); g.fill(); g.fillStyle = '#51cf66'; U.blob(g, 68, 575, 18); U.blob(g, 56, 566, 12);
    g.fillStyle = 'rgba(200,60,60,0.55)'; ell(g, 360, 1000, 300, 70); g.fill();
    if (time === 'malam') { U.glow(g, 150, 600, 260, 'rgba(255,214,120,0.35)'); }
  };
  BG.kelas = function (g, r, time) {
    var wall = g.createLinearGradient(0, 0, 0, 720); wall.addColorStop(0, '#fff4c4'); wall.addColorStop(1, '#ffe88f'); g.fillStyle = wall; g.fillRect(0, 0, W, 740);
    g.fillStyle = '#69a85e'; g.fillRect(0, 600, W, 150); g.fillStyle = '#4e8a48'; g.fillRect(0, 594, W, 10);
    planks(g, 740, '#d9b07a', '#b58a55');
    g.fillStyle = '#8d5524'; g.fillRect(90, 230, 540, 290); g.fillStyle = '#2f5d4a'; g.fillRect(104, 244, 512, 262);
    g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 5; g.lineCap = 'round'; g.font = '700 54px "Segoe UI", sans-serif'; g.fillStyle = 'rgba(255,255,255,0.85)'; g.textAlign = 'left'; g.fillText('2 + 3 = 5', 140, 330); g.fillText('A  B  C', 140, 420);
    g.beginPath(); g.moveTo(420, 300); g.quadraticCurveTo(480, 250, 540, 300); g.stroke(); g.fillStyle = '#6b4423'; g.fillRect(100, 520, 520, 14);
    g.fillStyle = '#fff'; U.blob(g, 360, 150, 62); g.strokeStyle = '#2b2438'; g.lineWidth = 6; g.beginPath(); g.arc(360, 150, 62, 0, 7); g.stroke(); g.lineWidth = 6; g.beginPath(); g.moveTo(360, 150); g.lineTo(360, 108); g.moveTo(360, 150); g.lineTo(390, 160); g.stroke();
    windowSky(g, 640, 250, 60, 230, time); frame(g, 640, 250, 60, 230, '#fff', 10);
    g.fillStyle = '#e03131'; g.fillRect(20, 250, 56, 76); g.fillStyle = '#1c7ed6'; g.fillRect(20, 342, 56, 76); g.fillStyle = '#fab005'; g.fillRect(20, 434, 56, 76);
    g.fillStyle = '#8d5524'; Art.rrp(g, 500, 600, 190, 26, 6); g.fill(); g.fillRect(512, 626, 14, 120); g.fillRect(664, 626, 14, 120); g.fillStyle = '#e03131'; U.blob(g, 560, 588, 14);
    if (time === 'malam') { g.fillStyle = 'rgba(8,16,60,0.35)'; g.fillRect(0, 0, W, H); }
  };
  BG.istana = function (g, r, time) {
    var wall = g.createLinearGradient(0, 0, 0, 740); wall.addColorStop(0, '#fff1d6'); wall.addColorStop(1, '#f2d9a8'); g.fillStyle = wall; g.fillRect(0, 0, W, 760);
    [180, 360, 540].forEach(function (x) { windowSky(g, x - 50, 230, 100, 230, time); g.fillStyle = 'rgba(0,0,0,0)'; g.strokeStyle = '#c9a227'; g.lineWidth = 10; g.strokeRect(x - 50, 230, 100, 230); g.beginPath(); g.arc(x, 230, 50, Math.PI, 0); g.stroke(); });
    for (var y = 740; y < H; y += 60) for (var x = 0; x < W; x += 80) { var odd = ((y - 740) / 60 + x / 80) % 2 === 0; g.fillStyle = odd ? '#f5e6c8' : '#d7b98a'; g.fillRect(x, y, 80, 60); }
    g.fillStyle = '#c92a2a'; g.beginPath(); g.moveTo(230, H); g.lineTo(490, H); g.lineTo(410, 740); g.lineTo(310, 740); g.closePath(); g.fill(); g.strokeStyle = '#f2b705'; g.lineWidth = 8; g.beginPath(); g.moveTo(230, H); g.lineTo(310, 740); g.moveTo(490, H); g.lineTo(410, 740); g.stroke();
    [[30, 0.95], [690, 0.95]].forEach(function (c) { var cx = c[0], gr = g.createLinearGradient(cx - 40, 0, cx + 40, 0); gr.addColorStop(0, '#e8d3a0'); gr.addColorStop(0.5, '#fff6dc'); gr.addColorStop(1, '#d4bb80'); g.fillStyle = gr; g.fillRect(cx - 40, 120, 80, 640); g.fillStyle = '#c9a227'; g.fillRect(cx - 52, 108, 104, 26); g.fillRect(cx - 52, 746, 104, 22); });
    g.fillStyle = '#c92a2a'; [[100], [620]].forEach(function (b) { g.beginPath(); g.moveTo(b[0] - 34, 140); g.lineTo(b[0] + 34, 140); g.lineTo(b[0] + 34, 380); g.lineTo(b[0], 340); g.lineTo(b[0] - 34, 380); g.closePath(); g.fill(); g.fillStyle = '#f2b705'; U.blob(g, b[0], 220, 14); g.fillStyle = '#c92a2a'; });
    g.fillStyle = '#e9b824'; Art.rrp(g, 310, 470, 100, 160, 16); g.fill(); g.fillRect(296, 600, 128, 160); g.fillStyle = '#c92a2a'; g.fillRect(322, 500, 76, 100);
    g.strokeStyle = '#c9a227'; g.lineWidth = 5; g.beginPath(); g.moveTo(360, 0); g.lineTo(360, 70); g.stroke(); g.fillStyle = '#f2b705'; U.blob(g, 360, 90, 26); g.fillStyle = '#ffe58f'; for (var i = 0; i < 6; i++) U.blob(g, 320 + i * 16, 118, 5);
    if (time === 'malam') { g.fillStyle = 'rgba(8,16,60,0.38)'; g.fillRect(0, 0, W, H); U.glow(g, 360, 90, 300, 'rgba(255,214,120,0.5)'); }
  };
  BG.gua = function (g, r, time) {
    var gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#120d1a'); gr.addColorStop(0.5, '#2a2036'); gr.addColorStop(1, '#3a2c46'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    var i; g.fillStyle = 'rgba(255,255,255,0.04)'; for (i = 0; i < 24; i++) { g.beginPath(); var px = r() * W, py = 200 + r() * 600; g.moveTo(px, py); g.lineTo(px + 60 + r() * 80, py + 20); g.lineTo(px + 30, py + 90 + r() * 60); g.closePath(); g.fill(); }
    g.fillStyle = '#463757'; for (i = 0; i < 14; i++) { var sx = 20 + i * 52 + r() * 20, sl = 90 + r() * 200; g.beginPath(); g.moveTo(sx - 26, 0); g.lineTo(sx + 26, 0); g.lineTo(sx + (r() - 0.5) * 10, sl); g.closePath(); g.fill(); }
    var fl = g.createLinearGradient(0, 760, 0, H); fl.addColorStop(0, '#4a3b58'); fl.addColorStop(1, '#2b2136'); g.fillStyle = fl; g.beginPath(); g.moveTo(0, H); g.lineTo(0, 770); for (var x = 0; x <= W; x += 10) g.lineTo(x, 770 + Math.sin(x / 60) * 10); g.lineTo(W, H); g.closePath(); g.fill();
    g.fillStyle = '#3a2d47'; [[40, 140], [680, 170], [610, 110]].forEach(function (s) { g.beginPath(); g.moveTo(s[0] - 40, 790); g.lineTo(s[0], 790 - s[1]); g.lineTo(s[0] + 40, 790); g.closePath(); g.fill(); });
    g.fillStyle = '#3fd1c4'; [[520, 700, 40], [560, 716, 28], [120, 730, 30]].forEach(function (c) { g.beginPath(); g.moveTo(c[0] - 10, c[1] + 40); g.lineTo(c[0], c[1] - c[2]); g.lineTo(c[0] + 12, c[1] + 40); g.closePath(); g.fill(); });
    g.fillStyle = '#6b4423'; g.fillRect(74, 580, 12, 140);
  };
  BG.kota = function (g, r, time) {
    var i, night = time === 'malam', dusk = time === 'sore';
    g.fillStyle = night ? '#3b4a7a' : '#a9bdd6'; for (i = 0; i < 9; i++) { var h = 140 + r() * 180; g.fillRect(i * 85 - 10, 650 - h, 70, h); }
    var cols = night ? ['#2b3558', '#3a3050', '#2a4048', '#46395a'] : ['#6b7a96', '#8a6b7a', '#6b9a8a', '#c9a66b'];
    var bx = -20; for (i = 0; i < 6; i++) { var bw = 100 + r() * 60, bh = 200 + r() * 260; g.fillStyle = cols[i % 4]; g.fillRect(bx, 700 - bh, bw, bh);
      for (var wy = 700 - bh + 20; wy < 680; wy += 38) for (var wx = bx + 12; wx < bx + bw - 18; wx += 30) { var lit = night ? r() > 0.35 : (dusk ? r() > 0.6 : r() > 0.9); g.fillStyle = lit ? '#ffe08a' : (night ? '#1c2440' : '#cfe6ff'); g.fillRect(wx, wy, 16, 22); }
      bx += bw + 6; }
    g.fillStyle = '#b8bcc6'; g.fillRect(0, 700, W, 70); g.fillStyle = '#9aa0ac'; g.fillRect(0, 764, W, 8);
    var rd = g.createLinearGradient(0, 772, 0, H); rd.addColorStop(0, '#565b66'); rd.addColorStop(1, '#3d4049'); g.fillStyle = rd; g.fillRect(0, 772, W, H - 772);
    g.fillStyle = '#f1f3f5'; for (i = 0; i < 6; i++) g.fillRect(30 + i * 120, 1100, 70, 12);
    g.fillStyle = '#495057'; g.fillRect(630, 420, 12, 290); g.fillRect(600, 420, 50, 10); g.fillStyle = night ? '#ffe08a' : '#dee2e6'; U.blob(g, 600, 440, 14);
    if (night) U.glow(g, 600, 440, 150, 'rgba(255,224,138,0.5)');
  };

  /* ---------- penyusun latar: langit + pemandangan + nuansa waktu (disimpan sekali per kombinasi) ---------- */
  var INDOOR = Art.INDOOR = Art.INDOOR || { rumah: 1, kelas: 1, istana: 1, gua: 1 }, cache = {};
  Art.BGFX = Art.BGFX || {};   // efek bergerak tambahan per latar (diisi art-bg3.js)
  Art.bgCanvas = function (setting, time, rain) {
    var key = setting + '|' + time + '|' + (rain ? 1 : 0);
    if (cache[key]) return cache[key];
    var seed = Art.hash(setting + time), c = Art.mk(Art.W, Art.H), g = c.getContext('2d');
    var fn = BG[setting] || BG.padang;
    if (!INDOOR[setting]) {
      U.sky(g, time, seed, setting === 'pantai' ? 560 : H * 0.62);
      var sc = Art.mk(W, H), sg = sc.getContext('2d'); fn(sg, rng(seed + 3), time);
      var tint = { pagi: 'rgba(255,214,150,0.08)', siang: null, sore: 'rgba(255,120,50,0.15)', malam: 'rgba(8,16,70,0.5)' }[time];
      if (tint) { sg.globalCompositeOperation = 'source-atop'; sg.fillStyle = tint; sg.fillRect(0, 0, W, H); sg.globalCompositeOperation = 'source-over'; }
      g.drawImage(sc, 0, 0);
    } else {
      fn(g, rng(seed + 3), time);
      if (setting === 'rumah' || setting === 'kelas' || setting === 'istana') { if (time === 'sore') { g.fillStyle = 'rgba(255,120,50,0.12)'; g.fillRect(0, 0, W, H); } else if (time === 'malam' && setting === 'rumah') { g.fillStyle = 'rgba(8,16,70,0.25)'; g.fillRect(0, 0, W, H); } }
    }
    if (rain && !INDOOR[setting]) { g.fillStyle = 'rgba(40,55,90,0.28)'; g.fillRect(0, 0, W, H); }
    cache[key] = c; return c;
  };

  // efek bergerak di atas latar
  Art.drawBgFx = function (g, setting, time, rain, t) {
    var i;
    if (rain && !INDOOR[setting]) {
      g.strokeStyle = 'rgba(210,225,255,0.55)'; g.lineWidth = 2.5; g.lineCap = 'round'; g.beginPath();
      for (i = 0; i < 90; i++) { var x = (i * 97.3 + t * 70) % (W + 60) - 30, y = (i * 53.7 + t * 1100) % (H + 60) - 30; g.moveTo(x, y); g.lineTo(x - 7, y + 30); }
      g.stroke();
    }
    if (time === 'malam' && /^(hutan|padang|desa|sungai|depan_rumah|taman_bermain|kemah|lapangan)$/.test(setting)) {
      for (i = 0; i < 14; i++) { var fx = (i * 131) % W + Math.sin(t * 0.8 + i) * 30, fy = 520 + (i * 67) % 420 + Math.cos(t * 0.6 + i * 2) * 24, a = 0.5 + 0.5 * Math.sin(t * 3 + i * 1.7); U.glow(g, fx, fy, 22, 'rgba(230,255,140,' + (0.55 * a).toFixed(2) + ')'); }
    }
    if (setting === 'gua') { var fl = 0.8 + Math.sin(t * 13) * 0.1 + Math.sin(t * 7.3) * 0.1; U.glow(g, 80, 570, 320 * fl, 'rgba(255,170,60,0.55)'); g.fillStyle = '#ffb347'; ell(g, 80, 566, 14, 24 * fl); g.fill(); g.fillStyle = '#fff3b0'; ell(g, 80, 572, 7, 13 * fl); g.fill(); }
    if (setting === 'pantai' || setting === 'sungai') {
      g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 3; g.lineCap = 'round';
      for (i = 0; i < 8; i++) { var wx = (i * 211) % W, wy = (setting === 'pantai' ? 560 : 660) + (i * 37) % 110, a2 = Math.sin(t * 2 + i * 1.3); if (a2 > 0) { g.globalAlpha = a2; g.beginPath(); g.moveTo(wx, wy); g.lineTo(wx + 26, wy); g.stroke(); } }
      g.globalAlpha = 1;
    }
    if (Art.BGFX[setting]) Art.BGFX[setting](g, time, rain, t);
  };
})(typeof window !== 'undefined' ? window : this);
