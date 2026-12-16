/* Video Cerita v2.0.0 - art-bg3.js: 12 latar tambahan (kamar, depan rumah, kolong kasur, loteng, dapur, perpustakaan,
   pasar, taman bermain, lapangan sekolah, perkemahan, bawah laut, luar angkasa) beserta efek bergeraknya.
   Lantai/tanah berada di sekitar y 740-900 supaya kaki tokoh (FEET_Y = 896) berdiri di tempat yang wajar. */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H, ell = Art.ell, rng = Art.rng, BG = Art.BG, U = Art.bgUtil, rrp = Art.rrp;
  var INDOOR = Art.INDOOR, FX = Art.BGFX;

  [['kamar', 'Kamar tidur'], ['depan_rumah', 'Depan rumah / halaman'], ['kolong', 'Kolong tempat tidur'], ['loteng', 'Loteng / gudang tua'],
   ['dapur', 'Dapur'], ['perpustakaan', 'Perpustakaan'], ['pasar', 'Pasar'], ['taman_bermain', 'Taman bermain'],
   ['lapangan', 'Lapangan sekolah'], ['kemah', 'Perkemahan'], ['bawah_laut', 'Bawah laut'], ['luar_angkasa', 'Luar angkasa']]
    .forEach(function (s) { if (!Art.SETTINGS.some(function (x) { return x.id === s[0]; })) Art.SETTINGS.push({ id: s[0], label: s[1] }); });
  ['kamar', 'kolong', 'loteng', 'dapur', 'perpustakaan', 'bawah_laut', 'luar_angkasa'].forEach(function (k) { INDOOR[k] = 1; });

  /* ---------- alat bantu ---------- */
  function vgrad(g, y0, y1, stops, x, y, w, h) {
    var gr = g.createLinearGradient(0, y0, 0, y1); stops.forEach(function (s) { gr.addColorStop(s[0], s[1]); });
    g.fillStyle = gr; g.fillRect(x == null ? 0 : x, y == null ? y0 : y, w == null ? W : w, h == null ? y1 - y0 : h);
  }
  function floor(g, y0, c1, c2, step) {
    vgrad(g, y0, H, [[0, c1], [1, c2]]);
    g.strokeStyle = 'rgba(0,0,0,0.14)'; g.lineWidth = 3;
    for (var y = y0 + 30; y < H; y += (step || 36) + (y - y0) * 0.07) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  }
  var WINSKY = { pagi: ['#8ecbf2', '#ffe3b8'], siang: ['#4aa6ee', '#cdeeff'], sore: ['#6b6fc4', '#ffbf85'], malam: ['#0a1030', '#263872'] };
  function winSky(g, x, y, w, h, time) {
    var c = WINSKY[time] || WINSKY.siang; vgrad(g, y, y + h, [[0, c[0]], [1, c[1]]], x, y, w, h);
    if (time === 'malam') {
      g.fillStyle = 'rgba(253,246,211,0.25)'; U.blob(g, x + w * 0.68, y + h * 0.3, Math.min(w, h) * 0.2);
      g.fillStyle = '#fdf6d3'; U.blob(g, x + w * 0.68, y + h * 0.3, Math.min(w, h) * 0.13);
      g.fillStyle = '#fff'; [[0.2, 0.2], [0.35, 0.55], [0.15, 0.7], [0.85, 0.65]].forEach(function (p) { U.blob(g, x + w * p[0], y + h * p[1], 1.8); });
    } else { g.fillStyle = 'rgba(255,255,255,0.85)'; U.blob(g, x + w * 0.3, y + h * 0.4, h * 0.08); U.blob(g, x + w * 0.42, y + h * 0.37, h * 0.11); U.blob(g, x + w * 0.54, y + h * 0.41, h * 0.07); }
  }
  function curtain(g, x, y, w, h, col, side) {   // tirai melengkung, side -1 kiri / 1 kanan
    g.fillStyle = col; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y);
    if (side < 0) { g.quadraticCurveTo(x + w * 0.55, y + h * 0.55, x + w * 0.9, y + h); g.lineTo(x, y + h); }
    else { g.lineTo(x + w, y + h); g.lineTo(x + w * 0.1, y + h); g.quadraticCurveTo(x + w * 0.45, y + h * 0.55, x, y); }
    g.closePath(); g.fill();
    g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 4;
    for (var i = 1; i < 4; i++) { g.beginPath(); g.moveTo(x + w * i / 4, y + 6); g.lineTo(x + w * i / 4 + side * 8, y + h - 10); g.stroke(); }
  }
  function night(g, a) { g.fillStyle = 'rgba(6,12,40,' + a + ')'; g.fillRect(0, 0, W, H); }
  function star(g, x, y, r) { g.beginPath(); for (var i = 0; i < 10; i++) { var a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); }
  function books(g, x, y, w, h, r) {   // satu rak buku berwarna-warni
    var cols = ['#c92a2a', '#1971c2', '#2b8a3e', '#e67700', '#862e9c', '#0b7285', '#f59f00', '#5c940d'], cx = x;
    while (cx < x + w - 8) { var bw = 12 + r() * 14, bh = h * (0.7 + r() * 0.28); g.fillStyle = cols[Math.floor(r() * cols.length)]; g.fillRect(cx, y + h - bh, bw, bh); g.fillStyle = 'rgba(255,255,255,0.25)'; g.fillRect(cx + 3, y + h - bh + 8, bw - 6, 4); cx += bw + 2; }
  }

  /* ---------- 1. kamar tidur ---------- */
  BG.kamar = function (g, r, time) {
    var dark = time === 'malam';
    vgrad(g, 0, 760, dark ? [[0, '#1c2547'], [1, '#2a3563']] : [[0, '#e7f0ff'], [1, '#cfdcf7']]);
    g.fillStyle = dark ? '#243058' : '#b9c9ec'; g.fillRect(0, 600, W, 160);                       // panel dinding bawah
    floor(g, 760, dark ? '#3a3046' : '#c9a27a', dark ? '#231c2d' : '#a07850');
    winSky(g, 60, 170, 250, 300, time); g.strokeStyle = '#fff'; g.lineWidth = 14; g.strokeRect(60, 170, 250, 300); g.fillStyle = '#fff'; g.fillRect(180, 170, 10, 300); g.fillRect(60, 314, 250, 10);
    g.fillStyle = '#8d6e63'; g.fillRect(24, 140, 322, 14);
    curtain(g, 30, 150, 90, 360, dark ? '#4f63a8' : '#7aa2f7', -1); curtain(g, 250, 150, 90, 360, dark ? '#4f63a8' : '#7aa2f7', 1);
    g.fillStyle = dark ? '#3a4a7a' : '#ffd8a8'; rrp(g, 440, 230, 180, 140, 12); g.fill();                  // poster bintang
    g.fillStyle = dark ? '#ffe066' : '#f59f00'; star(g, 530, 300, 46);
    // tempat tidur (di belakang tokoh)
    g.fillStyle = '#6d4c41'; rrp(g, 380, 520, 330, 150, 18); g.fill();                                       // sandaran
    g.fillStyle = dark ? '#d0d8f0' : '#ffffff'; rrp(g, 420, 600, 170, 56, 26); g.fill();                     // bantal
    g.fillStyle = dark ? '#4b3f86' : '#7048e8'; rrp(g, 360, 640, 380, 110, 22); g.fill();                    // selimut
    g.fillStyle = 'rgba(255,230,120,0.55)'; for (var i = 0; i < 14; i++) U.blob(g, 380 + r() * 340, 660 + r() * 80, 3.5);
    g.fillStyle = '#5d4037'; g.fillRect(372, 748, 18, 40); g.fillRect(700, 748, 18, 40);
    g.fillStyle = '#795548'; g.fillRect(250, 640, 100, 110); g.fillStyle = '#5d4037'; g.fillRect(250, 640, 100, 12);   // meja kecil
    g.fillStyle = '#ffd43b'; g.beginPath(); g.moveTo(272, 600); g.lineTo(328, 600); g.lineTo(316, 560); g.lineTo(284, 560); g.closePath(); g.fill();     // lampu tidur
    g.fillStyle = '#495057'; g.fillRect(296, 600, 8, 40);
    g.fillStyle = dark ? 'rgba(120,80,160,0.55)' : 'rgba(250,82,82,0.45)'; ell(g, 360, 1010, 290, 64); g.fill();       // karpet
    if (dark) { night(g, 0.28); U.glow(g, 185, 330, 260, 'rgba(140,170,255,0.30)'); U.glow(g, 300, 590, 170, 'rgba(255,214,120,0.30)'); }
  };

  /* ---------- 2. depan rumah ---------- */
  BG.depan_rumah = function (g, r, time) {
    U.hills(g, 700, 26, '#5f9e5a', 31, 0.8);
    var lit = time === 'malam' || time === 'sore';
    g.fillStyle = '#b5543c'; g.beginPath(); g.moveTo(70, 430); g.lineTo(330, 250); g.lineTo(590, 430); g.closePath(); g.fill();  // atap
    g.fillStyle = '#7a3524'; g.fillRect(430, 250, 44, 110);
    g.fillStyle = '#f3e3c3'; g.fillRect(110, 430, 440, 380);                                                     // dinding
    g.fillStyle = 'rgba(0,0,0,0.08)'; for (var y = 450; y < 800; y += 34) g.fillRect(110, y, 440, 3);
    function win(x, y, w, h) { if (lit) { g.fillStyle = '#ffe28a'; g.fillRect(x, y, w, h); } else winSky(g, x, y, w, h, time); g.strokeStyle = '#ffffff'; g.lineWidth = 9; g.strokeRect(x, y, w, h); g.fillStyle = '#fff'; g.fillRect(x + w / 2 - 3, y, 6, h); g.fillRect(x, y + h / 2 - 3, w, 6); }
    win(150, 470, 110, 100); win(400, 470, 110, 100); win(150, 640, 100, 90);
    g.fillStyle = '#7b4a2b'; g.fillRect(380, 640, 100, 170); g.fillStyle = '#ffd43b'; U.blob(g, 462, 730, 6);       // pintu
    g.fillStyle = '#5c3a21'; g.fillRect(600, 300, 46, 560);                                                       // pohon
    g.strokeStyle = '#5c3a21'; g.lineCap = 'round'; g.lineWidth = 16; g.beginPath(); g.moveTo(620, 420); g.quadraticCurveTo(560, 400, 520, 470); g.stroke();
    g.lineWidth = 8; g.beginPath(); g.moveTo(540, 440); g.lineTo(505, 455); g.moveTo(530, 462); g.lineTo(500, 488); g.stroke();
    g.fillStyle = '#3f8f3f'; U.blob(g, 625, 260, 110); U.blob(g, 560, 300, 70); U.blob(g, 690, 320, 80);
    vgrad(g, 800, H, [[0, '#6fb35f'], [1, '#4b8a43']]);                                                          // halaman
    g.fillStyle = '#d9c9a3'; g.beginPath(); g.moveTo(390, 810); g.lineTo(470, 810); g.lineTo(560, H); g.lineTo(300, H); g.closePath(); g.fill();
    g.fillStyle = '#fff'; for (var x = -10; x < W; x += 46) { g.fillRect(x, 820, 16, 90); g.beginPath(); g.moveTo(x, 820); g.lineTo(x + 8, 806); g.lineTo(x + 16, 820); g.fill(); }
    g.fillRect(0, 846, W, 10); g.fillRect(0, 884, W, 10);
  };

  /* ---------- 3. kolong tempat tidur ---------- */
  BG.kolong = function (g, r, time) {
    vgrad(g, 0, H, [[0, '#0a0b14'], [0.35, '#141826'], [1, '#0c0e17']]);
    g.fillStyle = '#1c1414'; g.fillRect(0, 0, W, 230);                                                              // alas kasur
    for (var i = 0; i < 8; i++) { g.fillStyle = '#2a1d1b'; g.fillRect(i * 96 - 10, 150, 58, 80); }
    g.fillStyle = '#3a2826'; g.fillRect(0, 222, W, 16);
    g.strokeStyle = 'rgba(255,255,255,0.05)'; g.lineWidth = 3;                                                     // lantai perspektif
    for (var k = -10; k <= 10; k++) { g.beginPath(); g.moveTo(W / 2 + k * 30, 380); g.lineTo(W / 2 + k * 150, H); g.stroke(); }
    for (var y = 420; y < H; y += 40 + (y - 380) * 0.25) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    g.fillStyle = 'rgba(180,180,200,0.12)'; ell(g, 120, 980, 60, 22); g.fill(); ell(g, 600, 900, 46, 16); g.fill();   // gumpalan debu
    g.fillStyle = '#6b2a33'; U.blob(g, 590, 1010, 48); g.strokeStyle = 'rgba(255,255,255,0.18)'; g.lineWidth = 9; g.beginPath(); g.arc(590, 1010, 48, -0.6, 0.9); g.stroke();
    g.fillStyle = '#334a7a'; rrp(g, 70, 1070, 120, 46, 20); g.fill(); rrp(g, 150, 1090, 120, 46, 20); g.fill();          // sandal
    var lg = g.createLinearGradient(0, 238, 0, 520); lg.addColorStop(0, 'rgba(120,150,220,0.10)'); lg.addColorStop(1, 'rgba(120,150,220,0)'); g.fillStyle = lg; g.fillRect(0, 238, W, 300);
  };

  /* ---------- 4. loteng / gudang tua ---------- */
  BG.loteng = function (g, r, time) {
    var dark = time === 'malam' || time === 'sore';
    vgrad(g, 0, 780, dark ? [[0, '#1d1820'], [1, '#2e2530']] : [[0, '#5a4636'], [1, '#7b6450']]);
    g.fillStyle = dark ? '#2a2026' : '#4a3828';                                                                    // atap miring
    g.beginPath(); g.moveTo(0, 0); g.lineTo(W, 0); g.lineTo(W, 120); g.lineTo(W / 2, -60); g.lineTo(0, 120); g.closePath(); g.fill();
    g.strokeStyle = dark ? '#3b2d33' : '#6b4f38'; g.lineWidth = 26; g.lineCap = 'butt';
    [[0, 360, W / 2, 20], [W, 360, W / 2, 20], [140, 780, 140, 250], [580, 780, 580, 250]].forEach(function (b) { g.beginPath(); g.moveTo(b[0], b[1]); g.lineTo(b[2], b[3]); g.stroke(); });
    g.fillStyle = dark ? '#3b2d33' : '#6b4f38'; g.fillRect(0, 240, W, 22);
    g.fillStyle = '#2a2026'; g.beginPath(); g.arc(W / 2, 400, 92, 0, Math.PI * 2); g.fill();                        // jendela bulat
    g.save(); g.beginPath(); g.arc(W / 2, 400, 80, 0, Math.PI * 2); g.clip(); winSky(g, W / 2 - 80, 320, 160, 160, time); g.restore();
    g.strokeStyle = '#4a3a40'; g.lineWidth = 12; g.beginPath(); g.arc(W / 2, 400, 84, 0, Math.PI * 2); g.stroke(); g.beginPath(); g.moveTo(W / 2 - 84, 400); g.lineTo(W / 2 + 84, 400); g.moveTo(W / 2, 316); g.lineTo(W / 2, 484); g.stroke();
    floor(g, 780, dark ? '#3a2d2a' : '#8a6a4a', dark ? '#1f1816' : '#5e4630', 30);
    [[40, 640, 150, 140, '#8d6e4f'], [90, 540, 110, 100, '#a0805f'], [520, 600, 170, 180, '#7d5f43'], [560, 520, 100, 80, '#9b7a58']].forEach(function (b) {   // kardus
      g.fillStyle = b[4]; g.fillRect(b[0], b[1], b[2], b[3]); g.fillStyle = 'rgba(0,0,0,0.15)'; g.fillRect(b[0], b[1], b[2], 12); g.fillStyle = 'rgba(255,240,200,0.35)'; g.fillRect(b[0] + b[2] * 0.4, b[1], b[2] * 0.2, b[3]);
    });
    g.fillStyle = dark ? '#cfc8d8' : '#efe7d8'; g.beginPath(); g.moveTo(250, 780); g.quadraticCurveTo(250, 600, 300, 590); g.lineTo(420, 590); g.quadraticCurveTo(470, 600, 470, 780); g.closePath(); g.fill();   // kursi berselubung kain
    g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 4; for (var i = 0; i < 4; i++) { g.beginPath(); g.moveTo(280 + i * 50, 600); g.lineTo(270 + i * 55, 778); g.stroke(); }
    g.strokeStyle = 'rgba(230,230,240,0.35)'; g.lineWidth = 1.5;                                                      // sarang laba-laba
    [[0, 262, 1], [W, 262, -1]].forEach(function (c) { for (var k = 1; k <= 4; k++) { g.beginPath(); g.arc(c[0], c[1], k * 26, c[2] > 0 ? 0 : Math.PI / 2, c[2] > 0 ? Math.PI / 2 : Math.PI); g.stroke(); } for (var a = 0; a <= 4; a++) { var an = (c[2] > 0 ? 0 : Math.PI / 2) + a * Math.PI / 8; g.beginPath(); g.moveTo(c[0], c[1]); g.lineTo(c[0] + Math.cos(an) * 110, c[1] + Math.sin(an) * 110); g.stroke(); } });
    if (time === 'malam') { night(g, 0.3); U.glow(g, W / 2, 400, 280, 'rgba(150,175,255,0.28)'); }
  };

  /* ---------- 5. dapur ---------- */
  BG.dapur = function (g, r, time) {
    vgrad(g, 0, 760, [[0, '#fff8e1'], [1, '#ffecb3']]);
    g.fillStyle = 'rgba(0,0,0,0.06)'; for (var y = 300; y < 640; y += 44) for (var x = 0; x < W; x += 44) { g.fillRect(x, y, 42, 2); g.fillRect(x, y, 2, 42); }   // ubin
    winSky(g, 260, 150, 200, 170, time); g.strokeStyle = '#fff'; g.lineWidth = 12; g.strokeRect(260, 150, 200, 170); g.fillStyle = '#fff'; g.fillRect(356, 150, 8, 170);
    g.fillStyle = '#8d6e63'; g.fillRect(30, 200, 190, 14); g.fillRect(500, 200, 190, 14);                              // rak
    [[50, '#e03131'], [100, '#1c7ed6'], [150, '#f08c00']].forEach(function (s) { g.fillStyle = s[1]; rrp(g, s[0], 150, 40, 50, 8); g.fill(); });
    [[520, '#ffd43b'], [580, '#69db7c'], [640, '#ffa8a8']].forEach(function (s) { g.fillStyle = s[1]; U.blob(g, s[0], 180, 22); });
    g.fillStyle = '#dee2e6'; g.fillRect(0, 560, W, 22); g.fillStyle = '#a0522d'; g.fillRect(0, 582, W, 180);            // meja dapur
    g.fillStyle = '#8b4513'; for (var d = 30; d < W; d += 175) { g.fillRect(d, 600, 150, 140); g.fillStyle = '#a0522d'; g.fillRect(d + 8, 608, 134, 124); g.fillStyle = '#ffd43b'; U.blob(g, d + 75, 625, 5); g.fillStyle = '#8b4513'; }
    g.fillStyle = '#343a40'; g.fillRect(70, 540, 160, 22); g.fillStyle = '#495057'; rrp(g, 90, 470, 110, 72, 14); g.fill();   // kompor + panci
    g.fillStyle = '#868e96'; g.fillRect(80, 466, 130, 12);
    g.fillStyle = '#f1f3f5'; rrp(g, 560, 300, 140, 280, 16); g.fill(); g.strokeStyle = '#adb5bd'; g.lineWidth = 4; g.beginPath(); g.moveTo(560, 400); g.lineTo(700, 400); g.stroke(); g.fillStyle = '#adb5bd'; g.fillRect(676, 330, 8, 50); g.fillRect(676, 420, 8, 70);  // kulkas
    floor(g, 760, '#e9d8b6', '#c7b089', 40);
    if (time === 'malam') { night(g, 0.32); U.glow(g, 360, 240, 220, 'rgba(255,220,140,0.35)'); }
  };

  /* ---------- 6. perpustakaan ---------- */
  BG.perpustakaan = function (g, r, time) {
    vgrad(g, 0, 760, [[0, '#5d4037'], [1, '#6d4c41']]);
    [[20, 120, 220], [480, 120, 220]].forEach(function (s) {
      g.fillStyle = '#4e342e'; g.fillRect(s[0], s[1], s[2], 640);
      for (var k = 0; k < 5; k++) { var y = s[1] + 20 + k * 122; g.fillStyle = '#3e2723'; g.fillRect(s[0] + 10, y + 100, s[2] - 20, 12); books(g, s[0] + 14, y, s[2] - 28, 100, r); }
    });
    winSky(g, 270, 140, 180, 280, time); g.strokeStyle = '#3e2723'; g.lineWidth = 14; g.strokeRect(270, 140, 180, 280); g.beginPath(); g.moveTo(360, 140); g.lineTo(360, 420); g.stroke();
    g.fillStyle = '#ffe8a3'; g.font = '700 30px "Segoe UI", sans-serif'; g.textAlign = 'center'; g.fillText('PERPUSTAKAAN', 360, 100);
    floor(g, 760, '#8d6e63', '#5d4037', 38);
    g.fillStyle = '#795548'; g.fillRect(230, 640, 260, 22); g.fillRect(250, 662, 16, 100); g.fillRect(454, 662, 16, 100);   // meja baca
    books(g, 270, 600, 90, 40, r); g.fillStyle = '#fff3bf'; g.beginPath(); g.moveTo(380, 640); g.lineTo(420, 628); g.lineTo(460, 640); g.closePath(); g.fill();
    g.fillStyle = '#2b8a3e'; g.fillRect(402, 560, 6, 70); g.fillStyle = '#ffd43b'; g.beginPath(); g.moveTo(380, 560); g.lineTo(430, 560); g.lineTo(418, 530); g.lineTo(392, 530); g.closePath(); g.fill();
    U.glow(g, 405, 590, 160, 'rgba(255,214,120,0.35)');
    if (time === 'malam') night(g, 0.3);
  };

  /* ---------- 7. pasar ---------- */
  BG.pasar = function (g, r, time) {
    U.hills(g, 690, 18, '#8fb87a', 41, 0.6);
    g.fillStyle = '#d8c3a5'; g.fillRect(0, 700, W, 200);
    function stall(x, y, w, col1, col2, goods) {
      g.fillStyle = '#8d6e63'; g.fillRect(x + 8, y, 12, 280); g.fillRect(x + w - 20, y, 12, 280);
      for (var i = 0; i < 6; i++) { g.fillStyle = i % 2 ? col1 : col2; g.beginPath(); g.moveTo(x + i * w / 6, y); g.lineTo(x + (i + 1) * w / 6, y); g.lineTo(x + (i + 1) * w / 6, y + 60); g.quadraticCurveTo(x + (i + 0.5) * w / 6, y + 82, x + i * w / 6, y + 60); g.closePath(); g.fill(); }
      g.fillStyle = '#a1887f'; g.fillRect(x, y + 200, w, 80); g.fillStyle = '#8d6e63'; g.fillRect(x, y + 200, w, 12);
      for (var k = 0; k < 9; k++) { g.fillStyle = goods[k % goods.length]; U.blob(g, x + 26 + (k % 5) * (w - 50) / 4, y + 186 - Math.floor(k / 5) * 22, 15); }
    }
    stall(20, 420, 300, '#e03131', '#fff', ['#f76707', '#fab005', '#e03131', '#40c057']);
    stall(400, 400, 300, '#1c7ed6', '#fff', ['#37b24d', '#f59f00', '#ae3ec9', '#e8590c']);
    g.strokeStyle = '#495057'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 330); g.quadraticCurveTo(W / 2, 380, W, 330); g.stroke();      // bendera kecil
    for (var f = 0; f < 12; f++) { var fx = 30 + f * 58, fy = 330 + Math.sin(f / 11 * Math.PI) * 42; g.fillStyle = f % 2 ? '#e03131' : '#fff'; g.beginPath(); g.moveTo(fx - 14, fy); g.lineTo(fx + 14, fy); g.lineTo(fx, fy + 28); g.closePath(); g.fill(); }
    vgrad(g, 880, H, [[0, '#c9b28f'], [1, '#a68d6a']]);
    g.fillStyle = '#8d6e63'; rrp(g, 560, 830, 120, 70, 10); g.fill(); g.fillStyle = '#40c057'; U.blob(g, 590, 826, 18); U.blob(g, 630, 822, 20); U.blob(g, 662, 828, 16);   // keranjang sayur
  };

  /* ---------- 8. taman bermain ---------- */
  BG.taman_bermain = function (g, r, time) {
    U.hills(g, 660, 30, '#7cc46e', 51, 0.9);
    U.roundTree(g, 70, 720, 0.9, '#40a040', '#7a4a28'); U.roundTree(g, 660, 700, 1.0, '#2f9e44', '#6b4423');
    vgrad(g, 720, H, [[0, '#8fd17a'], [1, '#5fa74f']]);
    g.strokeStyle = '#e8590c'; g.lineWidth = 12; g.lineCap = 'round';                                              // ayunan
    g.beginPath(); g.moveTo(80, 820); g.lineTo(150, 520); g.lineTo(220, 820); g.moveTo(340, 820); g.lineTo(270, 520); g.lineTo(200, 820); g.stroke();
    g.beginPath(); g.moveTo(140, 520); g.lineTo(290, 520); g.stroke();
    g.strokeStyle = '#868e96'; g.lineWidth = 4; [[190, 230], [250, 290]].forEach(function (p) { g.beginPath(); g.moveTo(p[0], 525); g.lineTo(p[0], 700); g.moveTo(p[1] - 40, 525); g.stroke(); });
    g.fillStyle = '#fab005'; g.fillRect(180, 700, 70, 14);
    g.fillStyle = '#1c7ed6'; g.fillRect(470, 520, 16, 300); g.fillRect(560, 520, 16, 300); g.fillStyle = '#e03131'; g.fillRect(462, 510, 122, 18);   // perosotan
    g.strokeStyle = '#ffd43b'; g.lineWidth = 6; for (var y = 560; y < 820; y += 40) { g.beginPath(); g.moveTo(470, y); g.lineTo(576, y); g.stroke(); }
    g.fillStyle = '#fab005'; g.beginPath(); g.moveTo(576, 520); g.quadraticCurveTo(640, 640, 700, 800); g.lineTo(700, 830); g.lineTo(670, 830); g.quadraticCurveTo(620, 670, 576, 560); g.closePath(); g.fill();
    g.fillStyle = '#e9c98b'; ell(g, 360, 1060, 220, 60); g.fill(); g.fillStyle = '#f03e3e'; rrp(g, 300, 1030, 40, 30, 6); g.fill();   // bak pasir + ember
    if (time === 'malam') { g.fillStyle = '#495057'; g.fillRect(30, 380, 10, 440); U.glow(g, 35, 380, 160, 'rgba(255,230,150,0.45)'); }
  };

  /* ---------- 9. lapangan sekolah ---------- */
  BG.lapangan = function (g, r, time) {
    g.fillStyle = '#f1e3c4'; g.fillRect(40, 440, 640, 280);                                                           // gedung sekolah
    g.fillStyle = '#c0392b'; g.beginPath(); g.moveTo(20, 450); g.lineTo(360, 330); g.lineTo(700, 450); g.closePath(); g.fill();
    for (var i = 0; i < 6; i++) { var x = 70 + i * 100; winSky(g, x, 490, 60, 70, time); g.strokeStyle = '#fff'; g.lineWidth = 6; g.strokeRect(x, 490, 60, 70); g.fillStyle = '#2f9e44'; g.fillRect(x, 600, 60, 90); }
    g.fillStyle = '#7b4a2b'; g.fillRect(320, 590, 80, 130);
    g.fillStyle = '#2b2d42'; g.font = '800 28px "Segoe UI", sans-serif'; g.textAlign = 'center'; g.fillText('SEKOLAH DASAR', 360, 420);
    g.fillStyle = '#ced4da'; g.fillRect(612, 230, 10, 560);                                                             // tiang bendera
    g.fillStyle = '#e03131'; g.fillRect(622, 236, 90, 30); g.fillStyle = '#ffffff'; g.fillRect(622, 266, 90, 30);
    vgrad(g, 720, H, [[0, '#7fbf6a'], [1, '#4f9443']]);
    g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 860); g.lineTo(W, 860); g.stroke(); g.beginPath(); ell(g, 360, 1060, 160, 60); g.stroke();
  };

  /* ---------- 10. perkemahan ---------- */
  BG.kemah = function (g, r, time) {
    U.hills(g, 640, 30, '#3d7a4a', 61, 0.8);
    for (var i = 0; i < 9; i++) U.pine(g, 20 + i * 88 + r() * 20, 700 + r() * 30, 0.9 + r() * 0.4, i % 2 ? '#2b6a3a' : '#2f7d44');
    vgrad(g, 720, H, [[0, '#6aa35a'], [1, '#3f7a3a']]);
    function tent(x, y, w, h, col) {
      g.fillStyle = col; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w / 2, y - h); g.lineTo(x + w, y); g.closePath(); g.fill();
      g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.moveTo(x + w / 2, y - h); g.lineTo(x + w * 0.38, y); g.lineTo(x + w * 0.62, y); g.closePath(); g.fill();
      g.strokeStyle = '#5c3a21'; g.lineWidth = 6; g.beginPath(); g.moveTo(x + w / 2, y - h - 18); g.lineTo(x + w / 2, y - h + 8); g.stroke();
    }
    tent(40, 820, 260, 220, '#f08c00'); tent(470, 790, 210, 180, '#1c7ed6');
    g.fillStyle = '#6b4423'; g.save(); g.translate(360, 1010); [-0.4, 0.4].forEach(function (a) { g.save(); g.rotate(a); g.fillRect(-70, -12, 140, 24); g.restore(); }); g.restore();   // kayu api unggun
    g.fillStyle = '#868e96'; for (var k = 0; k < 9; k++) { var an = k / 9 * Math.PI * 2; ell(g, 360 + Math.cos(an) * 92, 1022 + Math.sin(an) * 30, 20, 13); g.fill(); }
    g.fillStyle = '#7a4a28'; rrp(g, 90, 1080, 170, 40, 16); g.fill(); rrp(g, 470, 1100, 170, 40, 16); g.fill();        // batang duduk
  };

  /* ---------- 11. bawah laut ---------- */
  BG.bawah_laut = function (g, r, time) {
    vgrad(g, 0, H, [[0, '#4dabf7'], [0.45, '#1971c2'], [1, '#0b3a6e']]);
    g.fillStyle = 'rgba(255,255,255,0.05)'; for (var i = 0; i < 6; i++) { g.beginPath(); var x = 60 + i * 120; g.moveTo(x, 0); g.lineTo(x + 50, 0); g.lineTo(x + 170, 900); g.lineTo(x + 70, 900); g.closePath(); g.fill(); }
    g.fillStyle = '#e9d39b'; g.beginPath(); g.moveTo(0, H); g.lineTo(0, 820); for (var x2 = 0; x2 <= W; x2 += 20) g.lineTo(x2, 820 + Math.sin(x2 / 70) * 18 + Math.sin(x2 / 23) * 5); g.lineTo(W, H); g.closePath(); g.fill();
    g.fillStyle = 'rgba(0,0,0,0.08)'; for (var d = 0; d < 40; d++) U.blob(g, r() * W, 860 + r() * 400, 2 + r() * 4);
    [[90, '#ff6b6b'], [600, '#f783ac'], [520, '#ffa94d']].forEach(function (c, i) {                                   // karang
      g.strokeStyle = c[1]; g.lineCap = 'round'; g.lineWidth = 18;
      for (var b = -2; b <= 2; b++) { g.beginPath(); g.moveTo(c[0], 860 - i * 10); g.quadraticCurveTo(c[0] + b * 18, 780, c[0] + b * 34, 720 - Math.abs(b) * 20 - i * 20); g.stroke(); }
    });
    g.fillStyle = '#fff3bf'; ell(g, 300, 880, 40, 26); g.fill(); g.fillStyle = '#ffd8a8'; ell(g, 300, 876, 30, 16); g.fill();  // kerang
    g.fillStyle = '#868e96'; ell(g, 680, 900, 70, 40); g.fill(); ell(g, 30, 940, 60, 34); g.fill();
    if (time === 'malam') night(g, 0.45);
  };

  /* ---------- 12. luar angkasa ---------- */
  BG.luar_angkasa = function (g, r, time) {
    vgrad(g, 0, H, [[0, '#05030f'], [0.6, '#160d33'], [1, '#2a1a4a']]);
    var neb = g.createRadialGradient(220, 380, 10, 220, 380, 300); neb.addColorStop(0, 'rgba(190,75,219,0.35)'); neb.addColorStop(1, 'rgba(190,75,219,0)'); g.fillStyle = neb; g.fillRect(0, 0, W, H);
    for (var i = 0; i < 160; i++) { g.globalAlpha = 0.3 + r() * 0.7; g.fillStyle = '#fff'; U.blob(g, r() * W, r() * 760, 0.7 + r() * 1.8); } g.globalAlpha = 1;
    g.fillStyle = '#ff922b'; U.blob(g, 540, 300, 92); g.fillStyle = 'rgba(255,255,255,0.15)'; U.blob(g, 510, 270, 40);             // planet bercincin
    g.strokeStyle = '#ffd8a8'; g.lineWidth = 10; ell(g, 540, 300, 170, 34, -0.3); g.stroke();
    g.fillStyle = '#ff922b'; g.beginPath(); g.arc(540, 300, 92, Math.PI * 0.95, Math.PI * 1.95); g.fill();
    g.fillStyle = '#4dabf7'; U.blob(g, 130, 170, 46); g.fillStyle = '#51cf66'; U.blob(g, 118, 160, 18); U.blob(g, 146, 186, 12);  // bumi kecil
    g.fillStyle = '#adb5bd'; g.beginPath(); g.moveTo(0, H); g.lineTo(0, 800); for (var x = 0; x <= W; x += 20) g.lineTo(x, 800 + Math.sin(x / 120) * 26); g.lineTo(W, H); g.closePath(); g.fill();   // permukaan bulan
    [[120, 900, 60], [520, 960, 80], [330, 1120, 50], [640, 1180, 40]].forEach(function (c) { g.fillStyle = '#868e96'; ell(g, c[0], c[1], c[2], c[2] * 0.35); g.fill(); g.fillStyle = 'rgba(255,255,255,0.18)'; ell(g, c[0], c[1] - c[2] * 0.12, c[2] * 0.8, c[2] * 0.2); g.fill(); });
  };

  /* ---------- efek bergerak ---------- */
  FX.kemah = function (g, time, rain, t) {
    var fl = 0.85 + Math.sin(t * 13) * 0.08 + Math.sin(t * 7.7) * 0.07;
    U.glow(g, 360, 980, 330 * fl, time === 'malam' || time === 'sore' ? 'rgba(255,150,50,0.5)' : 'rgba(255,170,60,0.25)');
    for (var k = 0; k < 3; k++) { var h = (70 - k * 16) * fl, w = 38 - k * 9; g.fillStyle = ['#ff6b00', '#ffa94d', '#fff3bf'][k]; g.beginPath(); g.moveTo(360 - w, 1000); g.quadraticCurveTo(360 - w * 0.6 + Math.sin(t * 9 + k) * 6, 1000 - h * 0.6, 360 + Math.sin(t * 7 + k) * 8, 1000 - h); g.quadraticCurveTo(360 + w * 0.6, 1000 - h * 0.5, 360 + w, 1000); g.closePath(); g.fill(); }
    for (var s = 0; s < 6; s++) { var a = (t * 0.7 + s / 6) % 1; g.fillStyle = 'rgba(255,190,90,' + (1 - a) + ')'; U.blob(g, 360 + Math.sin(s * 3 + t) * 30, 960 - a * 260, 3); }
  };
  FX.bawah_laut = function (g, time, rain, t) {
    for (var i = 0; i < 18; i++) { var p = (t * (0.08 + (i % 5) * 0.02) + i * 0.137) % 1, x = (i * 97) % W + Math.sin(t * 2 + i) * 10, y = 900 - p * 900; g.strokeStyle = 'rgba(255,255,255,0.6)'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 3 + (i % 4) * 2, 0, Math.PI * 2); g.stroke(); }
    g.strokeStyle = '#2f9e44'; g.lineWidth = 9; g.lineCap = 'round';
    [[200, 840], [250, 850], [650, 830], [430, 860]].forEach(function (s, i) { g.beginPath(); g.moveTo(s[0], s[1]); for (var k = 1; k <= 6; k++) g.lineTo(s[0] + Math.sin(t * 1.6 + k * 0.7 + i) * 6 * k / 2, s[1] - k * 30); g.stroke(); });
    for (var f = 0; f < 3; f++) { var fx = ((t * (40 + f * 15) + f * 260) % (W + 160)) - 80, fy = 300 + f * 140 + Math.sin(t * 1.5 + f) * 18; g.fillStyle = ['#ffd43b', '#ff8787', '#74c0fc'][f]; ell(g, fx, fy, 26, 15); g.fill(); g.beginPath(); g.moveTo(fx - 22, fy); g.lineTo(fx - 42, fy - 13); g.lineTo(fx - 42, fy + 13); g.closePath(); g.fill(); g.fillStyle = '#212529'; U.blob(g, fx + 13, fy - 3, 3); }
  };
  FX.luar_angkasa = function (g, time, rain, t) {
    for (var i = 0; i < 24; i++) { var a = 0.5 + 0.5 * Math.sin(t * (1.5 + (i % 5) * 0.4) + i * 2.1); g.fillStyle = 'rgba(255,255,255,' + a + ')'; var x = (i * 173) % W, y = (i * 97) % 700; U.blob(g, x, y, 1.4 + a * 1.4); }
    var mx = ((t * 120) % (W + 600)) - 300; if (mx < W + 100) { g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(mx, 120 + mx * 0.15); g.lineTo(mx - 90, 120 + (mx - 90) * 0.15); g.stroke(); }
  };
  FX.loteng = function (g, time, rain, t) {
    for (var i = 0; i < 26; i++) { var x = (i * 61 + t * 6 * (1 + i % 3)) % W, y = 300 + ((i * 47 + Math.sin(t * 0.5 + i) * 30) % 500); g.fillStyle = 'rgba(255,240,210,' + (0.15 + 0.2 * Math.sin(t + i)) + ')'; U.blob(g, x, y, 1.6); }
  };
  FX.kamar = function (g, time, rain, t) {
    if (time !== 'malam') return;
    var a = 0.18 + 0.04 * Math.sin(t * 0.7); g.fillStyle = 'rgba(150,180,255,' + a + ')';
    g.beginPath(); g.moveTo(60, 470); g.lineTo(310, 470); g.lineTo(420, 900); g.lineTo(-40, 900); g.closePath(); g.fill();
  };
  FX.pasar = function (g, time, rain, t) {
    for (var i = 0; i < 12; i++) { var fx = 30 + i * 58, fy = 330 + Math.sin(i / 11 * Math.PI) * 42; g.fillStyle = i % 2 ? '#e03131' : '#fff'; var sw = Math.sin(t * 3 + i) * 5; g.beginPath(); g.moveTo(fx - 14, fy); g.lineTo(fx + 14, fy); g.lineTo(fx + sw, fy + 28); g.closePath(); g.fill(); }
  };
  FX.lapangan = function (g, time, rain, t) {
    g.fillStyle = '#e03131'; g.beginPath(); g.moveTo(622, 236); for (var x = 0; x <= 90; x += 10) g.lineTo(622 + x, 236 + Math.sin(t * 5 - x / 15) * 6 * x / 90); g.lineTo(712, 266 + Math.sin(t * 5 - 6) * 6); g.lineTo(622, 266); g.closePath(); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.moveTo(622, 266); for (var x2 = 0; x2 <= 90; x2 += 10) g.lineTo(622 + x2, 266 + Math.sin(t * 5 - x2 / 15) * 6 * x2 / 90); g.lineTo(712, 296 + Math.sin(t * 5 - 6) * 6); g.lineTo(622, 296); g.closePath(); g.fill();
  };
})(typeof window !== 'undefined' ? window : globalThis);
