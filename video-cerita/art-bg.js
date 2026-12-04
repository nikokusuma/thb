/* Video Cerita v1.0.0 - art-bg.js: langit, alat gambar latar, dan latar luar ruangan */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H, ell = Art.ell, rng = Art.rng;
  var BG = Art.BG = {}, U = Art.bgUtil = {};

  var SKY = {
    pagi: { stops: [[0, '#7fc4f0'], [0.55, '#cfe9f7'], [1, '#ffe3b8']], sun: { x: 150, y: 470, r: 62, c: '#fff0a6' }, cloud: 'rgba(255,255,255,0.85)' },
    siang: { stops: [[0, '#3d9bec'], [0.6, '#8fd0f7'], [1, '#d5efff']], sun: { x: 560, y: 170, r: 58, c: '#fff8bf' }, cloud: 'rgba(255,255,255,0.95)' },
    sore: { stops: [[0, '#4d5fbf'], [0.45, '#d98fb0'], [0.8, '#ffb27a'], [1, '#ffd49a']], sun: { x: 520, y: 580, r: 96, c: '#ffd77a' }, cloud: 'rgba(255,205,190,0.85)' },
    malam: { stops: [[0, '#070b26'], [0.6, '#1b2a63'], [1, '#34457f']], cloud: 'rgba(70,85,150,0.45)' }
  };
  U.cloud = function (g, x, y, s, col) {
    g.fillStyle = col; g.beginPath();
    [[0, 0, 40], [38, -14, 34], [74, 0, 38], [34, 12, 40], [-30, 10, 30], [106, 10, 28]].forEach(function (c) { g.moveTo(x + c[0] * s + c[2] * s, y + c[1] * s); g.arc(x + c[0] * s, y + c[1] * s, c[2] * s, 0, Math.PI * 2); });
    g.fill();
  };
  U.blob = function (g, x, y, r) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); };
  U.hills = function (g, y, amp, col, seed, freq) {
    var r = rng(seed), p1 = r() * 6, p2 = r() * 6, f = freq || 1;
    g.fillStyle = col; g.beginPath(); g.moveTo(0, H);
    for (var x = 0; x <= W; x += 10) g.lineTo(x, y + Math.sin(x / 110 * f + p1) * amp + Math.sin(x / 47 * f + p2) * amp * 0.35);
    g.lineTo(W, H); g.closePath(); g.fill();
  };
  U.sky = function (g, time, seed, bottom) {
    var S = SKY[time] || SKY.siang, gr = g.createLinearGradient(0, 0, 0, bottom || H * 0.62), r = rng(seed + 7), i;
    S.stops.forEach(function (s) { gr.addColorStop(s[0], s[1]); });
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
    if (time === 'malam') {
      for (i = 0; i < 90; i++) { g.globalAlpha = 0.3 + r() * 0.7; g.fillStyle = '#fff'; U.blob(g, r() * W, r() * 600, 0.8 + r() * 1.8); }
      g.globalAlpha = 1;
      var mg = g.createRadialGradient(560, 190, 30, 560, 190, 150); mg.addColorStop(0, 'rgba(255,248,210,0.55)'); mg.addColorStop(1, 'rgba(255,248,210,0)');
      g.fillStyle = mg; g.fillRect(380, 20, 360, 340);
      g.fillStyle = '#fdf6d3'; U.blob(g, 560, 190, 52); g.fillStyle = 'rgba(190,180,140,0.45)'; U.blob(g, 540, 176, 10); U.blob(g, 578, 208, 8); U.blob(g, 566, 168, 6);
    } else {
      var sg = g.createRadialGradient(S.sun.x, S.sun.y, 10, S.sun.x, S.sun.y, S.sun.r * 3); sg.addColorStop(0, 'rgba(255,245,190,0.7)'); sg.addColorStop(1, 'rgba(255,245,190,0)');
      g.fillStyle = sg; g.fillRect(0, 0, W, H * 0.8); g.fillStyle = S.sun.c; U.blob(g, S.sun.x, S.sun.y, S.sun.r);
    }
    for (i = 0; i < 5; i++) U.cloud(g, 40 + r() * 600, 110 + r() * 330, 0.8 + r() * 0.7, S.cloud);
  };
  U.roundTree = function (g, x, y, s, crown, trunk) {
    g.fillStyle = trunk; g.fillRect(x - 9 * s, y - 110 * s, 18 * s, 110 * s);
    g.fillStyle = crown; U.blob(g, x, y - 150 * s, 62 * s); U.blob(g, x - 42 * s, y - 118 * s, 44 * s); U.blob(g, x + 44 * s, y - 122 * s, 46 * s);
    g.fillStyle = 'rgba(255,255,255,0.13)'; U.blob(g, x - 18 * s, y - 172 * s, 30 * s);
  };
  U.pine = function (g, x, y, s, col) {
    g.fillStyle = '#6b4423'; g.fillRect(x - 6 * s, y - 24 * s, 12 * s, 24 * s); g.fillStyle = col;
    for (var i = 0; i < 4; i++) { var w = (70 - i * 14) * s, top = y - (40 + i * 52) * s; g.beginPath(); g.moveTo(x - w, top + 62 * s); g.lineTo(x, top - 20 * s); g.lineTo(x + w, top + 62 * s); g.closePath(); g.fill(); }
  };
  U.palm = function (g, x, y, s, lean) {
    g.strokeStyle = '#8a5a2b'; g.lineWidth = 16 * s; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + lean * 0.2, y - 150 * s, x + lean, y - 290 * s); g.stroke();
    var tx = x + lean, ty = y - 290 * s; g.fillStyle = '#2f9e44';
    for (var i = 0; i < 7; i++) { var a = -Math.PI / 2 + (i - 3) * 0.55, l = 120 * s; g.beginPath(); g.moveTo(tx, ty); g.quadraticCurveTo(tx + Math.cos(a) * l * 0.6, ty + Math.sin(a) * l * 0.6 - 30 * s, tx + Math.cos(a) * l, ty + Math.sin(a) * l + 50 * s); g.quadraticCurveTo(tx + Math.cos(a) * l * 0.5, ty + Math.sin(a) * l * 0.4 + 10 * s, tx, ty); g.fill(); }
    g.fillStyle = '#6b4423'; U.blob(g, tx, ty + 6 * s, 9 * s); U.blob(g, tx + 14 * s, ty + 12 * s, 8 * s);
  };
  U.house = function (g, x, y, w, h, wall, roof) {
    g.fillStyle = wall; g.fillRect(x, y - h, w, h);
    g.fillStyle = roof; g.beginPath(); g.moveTo(x - w * 0.12, y - h); g.lineTo(x + w / 2, y - h - h * 0.62); g.lineTo(x + w * 1.12, y - h); g.closePath(); g.fill();
    g.fillStyle = '#6b4423'; g.fillRect(x + w * 0.4, y - h * 0.55, w * 0.2, h * 0.55);
    g.fillStyle = '#ffe99a'; g.fillRect(x + w * 0.1, y - h * 0.75, w * 0.18, h * 0.22); g.fillRect(x + w * 0.72, y - h * 0.75, w * 0.18, h * 0.22);
  };
  U.glow = function (g, x, y, r, col) {
    var gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(255,200,100,0)');
    g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
  };

  /* ---------- latar luar ruangan (hanya pemandangan; langit digambar terpisah) ---------- */
  BG.padang = function (g, r, time) {
    U.hills(g, 640, 26, '#86cf80', 11, 0.8); U.hills(g, 690, 22, '#63b85f', 12, 1.1);
    U.roundTree(g, 300, 700, 0.5, '#4fa550', '#7a5230'); U.roundTree(g, 440, 696, 0.42, '#58ad56', '#7a5230');
    var gr = g.createLinearGradient(0, 740, 0, H); gr.addColorStop(0, '#58b04f'); gr.addColorStop(1, '#3f8f3d'); g.fillStyle = gr; g.fillRect(0, 738, W, H - 738);
    U.hills(g, 748, 8, '#58b04f', 13, 1.5);
    gr = g.createLinearGradient(0, 760, 0, H); gr.addColorStop(0, '#58b04f'); gr.addColorStop(1, '#3d8a3b'); g.fillStyle = gr; g.fillRect(0, 770, W, H - 770);
    U.roundTree(g, 70, 760, 1.15, '#3f9a45', '#6b4423'); U.roundTree(g, 660, 748, 1.0, '#47a34a', '#6b4423');
    var cols = ['#ff6b6b', '#ffd43b', '#ffffff', '#da77f2', '#ff922b'];
    for (var i = 0; i < 70; i++) { var x = r() * W, y = 790 + r() * 470, s = 4 + (y - 790) / 90; g.fillStyle = '#2f7a2f'; g.fillRect(x - 1, y, 2, s * 1.6); g.fillStyle = cols[i % 5]; U.blob(g, x, y, s); g.fillStyle = '#ffd43b'; U.blob(g, x, y, s * 0.4); }
    g.strokeStyle = '#2f7a2f'; g.lineWidth = 3; for (i = 0; i < 40; i++) { var gx = r() * W, gy = 770 + r() * 500; g.beginPath(); g.moveTo(gx, gy); g.lineTo(gx - 6, gy - 16); g.moveTo(gx, gy); g.lineTo(gx + 6, gy - 18); g.stroke(); }
  };
  BG.desa = function (g, r, time) {
    U.hills(g, 600, 30, '#6fae78', 21, 0.7);
    var bands = ['#a3d14f', '#86bf3e', '#9bcd49', '#7db83a'];
    for (var b = 0; b < 4; b++) U.hills(g, 640 + b * 24, 10, bands[b], 22 + b, 1.6);
    U.house(g, 90, 650, 110, 74, '#f1e0b8', '#c0392b'); U.house(g, 470, 640, 130, 86, '#e9d6a8', '#a8412b'); U.house(g, 330, 628, 80, 56, '#f4e8c4', '#8e3b2e');
    U.palm(g, 650, 760, 0.62, -20); U.palm(g, 40, 770, 0.72, 24);
    var gr = g.createLinearGradient(0, 735, 0, H); gr.addColorStop(0, '#6cb653'); gr.addColorStop(1, '#4a9540'); g.fillStyle = gr; g.fillRect(0, 735, W, H - 735);
    g.fillStyle = '#dcb97c'; g.beginPath(); g.moveTo(300, H); g.lineTo(420, H); g.lineTo(386, 735); g.lineTo(344, 735); g.closePath(); g.fill();
    g.fillStyle = 'rgba(120,80,40,0.25)'; g.beginPath(); g.moveTo(330, H); g.lineTo(350, H); g.lineTo(362, 735); g.lineTo(352, 735); g.closePath(); g.fill();
    g.strokeStyle = '#8a5a2b'; g.lineWidth = 6; for (var i = 0; i < 8; i++) { var fx = 40 + i * 28; g.beginPath(); g.moveTo(fx, 788); g.lineTo(fx, 740); g.stroke(); } g.beginPath(); g.moveTo(30, 760); g.lineTo(270, 760); g.stroke();
    g.strokeStyle = '#2f7a2f'; g.lineWidth = 3; for (i = 0; i < 40; i++) { var gx = r() * W, gy = 800 + r() * 470; g.beginPath(); g.moveTo(gx, gy); g.lineTo(gx - 6, gy - 16); g.moveTo(gx, gy); g.lineTo(gx + 6, gy - 18); g.stroke(); }
  };
  BG.hutan = function (g, r, time) {
    var gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#16402f'); gr.addColorStop(0.55, '#2c7550'); gr.addColorStop(1, '#1f5a35'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    var i;
    g.fillStyle = 'rgba(20,70,50,0.7)'; for (i = 0; i < 9; i++) U.pine(g, i * 90 - 10 + r() * 30, 700, 0.9 + r() * 0.3, 'rgba(24,84,58,0.85)');
    if (time !== 'malam') { g.fillStyle = 'rgba(255,255,200,0.10)'; for (i = 0; i < 4; i++) { var rx = 120 + i * 150 + r() * 40; g.beginPath(); g.moveTo(rx, 0); g.lineTo(rx + 60, 0); g.lineTo(rx - 120, 780); g.lineTo(rx - 230, 780); g.closePath(); g.fill(); } }
    var ground = g.createLinearGradient(0, 720, 0, H); ground.addColorStop(0, '#3a8a47'); ground.addColorStop(1, '#245a2c'); g.fillStyle = ground; g.fillRect(0, 724, W, H - 724); U.hills(g, 730, 10, '#3a8a47', 31, 1.4);
    ground = g.createLinearGradient(0, 760, 0, H); ground.addColorStop(0, '#347f40'); ground.addColorStop(1, '#215329'); g.fillStyle = ground; g.fillRect(0, 780, W, H - 780);
    [[40, 0.9], [215, 0.7], [520, 0.75], [680, 1.0]].forEach(function (t) { var x = t[0], s = t[1]; g.fillStyle = '#5a3a22'; g.beginPath(); g.moveTo(x - 36 * s, 800); g.lineTo(x - 22 * s, 0); g.lineTo(x + 22 * s, 0); g.lineTo(x + 36 * s, 800); g.closePath(); g.fill(); g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(x + 6 * s, 0, 14 * s, 800); });
    g.fillStyle = '#1d6a3a'; for (i = 0; i < 22; i++) U.blob(g, i * 36 + r() * 20, 10 + r() * 60, 40 + r() * 36);
    g.fillStyle = '#2a8049'; for (i = 0; i < 14; i++) U.blob(g, r() * W, r() * 90, 30 + r() * 24);
    g.strokeStyle = '#1d6a3a'; g.lineWidth = 5; g.lineCap = 'round'; for (i = 0; i < 26; i++) { var fx = r() * W, fy = 800 + r() * 460; for (var k = -2; k <= 2; k++) { g.beginPath(); g.moveTo(fx, fy); g.quadraticCurveTo(fx + k * 12, fy - 22, fx + k * 20, fy - 12 - Math.abs(k) * 4); g.stroke(); } }
    g.fillStyle = '#e8d6b0'; for (i = 0; i < 6; i++) { var mx = r() * W, my = 830 + r() * 400; g.fillStyle = '#c92a2a'; ell(g, mx, my, 12, 7); g.fill(); g.fillStyle = '#fff'; U.blob(g, mx - 4, my - 2, 1.8); U.blob(g, mx + 4, my, 1.6); g.fillStyle = '#e8d6b0'; g.fillRect(mx - 2.5, my + 3, 5, 9); }
  };
  BG.pantai = function (g, r, time) {
    var sea = g.createLinearGradient(0, 520, 0, 700); sea.addColorStop(0, '#3fc6d8'); sea.addColorStop(1, '#1b7fb5'); g.fillStyle = sea; g.fillRect(0, 520, W, 190);
    g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 3; for (var i = 0; i < 18; i++) { var wx = r() * W, wy = 545 + r() * 140; g.beginPath(); g.moveTo(wx, wy); g.quadraticCurveTo(wx + 14, wy - 7, wx + 30, wy); g.stroke(); }
    g.fillStyle = '#fff'; g.beginPath(); g.moveTo(520, 560); g.lineTo(560, 480); g.lineTo(560, 560); g.closePath(); g.fill(); g.fillStyle = '#8a5a2b'; g.fillRect(500, 560, 80, 12);
    var foam = g.createLinearGradient(0, 690, 0, 760); foam.addColorStop(0, '#e9fbff'); foam.addColorStop(1, '#f6e3b0');
    g.fillStyle = foam; g.beginPath(); g.moveTo(0, H); g.lineTo(0, 700); for (var x = 0; x <= W; x += 10) g.lineTo(x, 705 + Math.sin(x / 55) * 9 + Math.sin(x / 23) * 3); g.lineTo(W, H); g.closePath(); g.fill();
    var sand = g.createLinearGradient(0, 740, 0, H); sand.addColorStop(0, '#f7e6b4'); sand.addColorStop(1, '#e6c887'); g.fillStyle = sand; g.beginPath(); g.moveTo(0, H); g.lineTo(0, 748); for (x = 0; x <= W; x += 10) g.lineTo(x, 748 + Math.sin(x / 70 + 1) * 8); g.lineTo(W, H); g.closePath(); g.fill();
    U.palm(g, 70, 800, 1.0, 70); U.palm(g, 650, 770, 0.8, -50);
    g.fillStyle = 'rgba(160,120,60,0.35)'; for (i = 0; i < 60; i++) U.blob(g, r() * W, 790 + r() * 470, 1.5 + r() * 2.5);
    g.fillStyle = '#ffb3c1'; for (i = 0; i < 5; i++) { ell(g, 100 + r() * 520, 1000 + r() * 200, 14, 9); g.fill(); }
  };
  BG.sungai = function (g, r, time) {
    U.hills(g, 560, 24, '#5a9c5a', 41, 0.9);
    for (var i = 0; i < 9; i++) U.roundTree(g, 30 + i * 85 + r() * 30, 640, 0.45 + r() * 0.2, i % 2 ? '#3f8f4a' : '#4aa055', '#6b4423');
    var wat = g.createLinearGradient(0, 630, 0, 790); wat.addColorStop(0, '#5cc0ee'); wat.addColorStop(1, '#2f86c8'); g.fillStyle = wat; g.fillRect(0, 640, W, 150);
    g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 3; for (i = 0; i < 22; i++) { var wx = r() * W, wy = 655 + r() * 125; g.beginPath(); g.moveTo(wx, wy); g.quadraticCurveTo(wx + 16, wy - 6, wx + 34, wy); g.stroke(); }
    var bank = g.createLinearGradient(0, 770, 0, H); bank.addColorStop(0, '#5fb04f'); bank.addColorStop(1, '#3f8a3a'); g.fillStyle = bank; g.beginPath(); g.moveTo(0, H); g.lineTo(0, 782);
    for (var x = 0; x <= W; x += 10) g.lineTo(x, 782 + Math.sin(x / 80 + 2) * 9); g.lineTo(W, H); g.closePath(); g.fill();
    g.fillStyle = '#9aa3ad'; [[90, 800, 36, 20], [600, 810, 44, 24], [300, 795, 22, 12]].forEach(function (s) { ell(g, s[0], s[1], s[2], s[3]); g.fill(); });
    g.strokeStyle = '#3f8a3a'; g.lineWidth = 5; g.lineCap = 'round'; for (i = 0; i < 18; i++) { var rx = 20 + i * 40 + r() * 20; g.beginPath(); g.moveTo(rx, 800); g.quadraticCurveTo(rx + 6, 760, rx + 12, 744); g.stroke(); g.fillStyle = '#7a5230'; g.fillRect(rx + 8, 738, 8, 20); }
    g.strokeStyle = '#2f7a2f'; g.lineWidth = 3; for (i = 0; i < 30; i++) { var gx = r() * W, gy = 830 + r() * 440; g.beginPath(); g.moveTo(gx, gy); g.lineTo(gx - 6, gy - 16); g.moveTo(gx, gy); g.lineTo(gx + 6, gy - 18); g.stroke(); }
  };
  BG.gunung = function (g, r, time) {
    var peaks = [[-60, 640, 190, 290, 420, 640, '#7b8fa6'], [220, 640, 500, 230, 790, 640, '#6a7d95'], [60, 640, 330, 380, 600, 640, '#8fa2b8']];
    peaks.forEach(function (p) { g.fillStyle = p[6]; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[2], p[3]); g.lineTo(p[4], p[5]); g.closePath(); g.fill(); g.fillStyle = 'rgba(255,255,255,0.92)'; g.beginPath(); g.moveTo(p[2] - 52, p[3] + 78); g.lineTo(p[2], p[3]); g.lineTo(p[2] + 52, p[3] + 78); g.lineTo(p[2] + 24, p[3] + 66); g.lineTo(p[2], p[3] + 88); g.lineTo(p[2] - 26, p[3] + 68); g.closePath(); g.fill(); });
    U.hills(g, 660, 16, '#4d8a55', 51, 1.0);
    for (var i = 0; i < 9; i++) U.pine(g, 20 + i * 85 + r() * 20, 720 + r() * 20, 0.6 + r() * 0.2, '#2f6b45');
    var gr = g.createLinearGradient(0, 740, 0, H); gr.addColorStop(0, '#6aa56a'); gr.addColorStop(1, '#4c8450'); g.fillStyle = gr; g.fillRect(0, 740, W, H - 740); U.hills(g, 748, 8, '#6aa56a', 52, 1.4);
    g.fillStyle = '#c9b48a'; g.beginPath(); g.moveTo(310, H); g.lineTo(430, H); g.lineTo(392, 745); g.lineTo(350, 745); g.closePath(); g.fill();
    g.fillStyle = '#8d949c'; for (i = 0; i < 12; i++) { ell(g, r() * W, 800 + r() * 460, 10 + r() * 22, 8 + r() * 12); g.fill(); }
  };
})(typeof window !== 'undefined' ? window : this);
