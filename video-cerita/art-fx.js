/* Video Cerita v1.1.0 - art-fx.js: efek visual (petir, ledakan, hati, tanda tanya, bintang, debu, dan lain-lain) */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H, ell = Art.ell, fillOut = Art.fillOut, clamp = Art.clamp, ease = Art.ease;
  var FONT = '900 76px "Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif';
  // scene: efek untuk seluruh adegan (tanpa tokoh). life: lama tampil (detik)
  Art.FXDEF = {
    petir: { label: 'Petir', life: 1.0, scene: true, re: /\bpetir|\bguntur|\bkilat|\bgeledek/i, sfx: 'petir' },
    ledakan: { label: 'Ledakan', life: 1.2, scene: true, re: /\bledakan|\bmeledak|\bdentuman|\bbom\b/i, sfx: 'ledakan' },
    gempa: { label: 'Gempa', life: 2.2, scene: true, re: /\bgempa|\bbergetar hebat|\bbumi berguncang/i, sfx: 'gemuruh' },
    hati: { label: 'Hati', life: 2.2, re: /\bcinta|\bsayang\b|\bmenyayangi|\bmencintai|\bmemeluk|\bpelukan|\brindu/i, sfx: 'ting' },
    tanya: { label: 'Tanda tanya', life: 1.8, re: /\bbingung|\bheran|\bbertanya-tanya|\btidak mengerti|\bmengapa\b|\bkenapa\b/i, sfx: 'tanya' },
    seru: { label: 'Tanda seru', life: 1.2, re: /\btiba-tiba|\bmendadak|\bterkejut|\bkaget/i, sfx: 'seru' },
    bintang: { label: 'Bintang', life: 1.9, re: /\bajaib|\bsihir|\bberhasil|\bmenang\b|\bjuara|\bberkilau|\bbercahaya|\bkunang/i, sfx: 'ting' },
    debu: { label: 'Debu', life: 1.1, re: /\bberlari|\bmelompat|\bjatuh|\bterjatuh|\bmengejar|\bkabur|\bmeloncat/i },
    zzz: { label: 'Tidur', life: 2.8, re: /\btidur|\bmengantuk|\bterlelap|\bmendengkur|\bmenguap/i },
    tawa: { label: 'Tertawa', life: 1.8, re: /\btertawa|\bterbahak|\bgembira|\bcekikikan|\bhaha/i },
    nada: { label: 'Nada musik', life: 2.6, re: /\bbernyanyi|\bmenyanyi|\bnyanyian|\bbersenandung|\bmenari\b/i }
  };
  Art.FXORDER = Object.keys(Art.FXDEF);

  function heart(g, x, y, s) { g.beginPath(); g.moveTo(x, y + s * 0.9); g.bezierCurveTo(x - s * 1.6, y - s * 0.2, x - s * 0.7, y - s * 1.3, x, y - s * 0.4); g.bezierCurveTo(x + s * 0.7, y - s * 1.3, x + s * 1.6, y - s * 0.2, x, y + s * 0.9); fillOut(g, '#ff4d79', 3); }
  function star(g, x, y, r, rot, col) { g.beginPath(); for (var i = 0; i < 8; i++) { var rr = i % 2 ? r * 0.28 : r, a = rot + i * Math.PI / 4; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fillStyle = col; g.fill(); }
  function text(g, s, x, y, col, size) { g.font = FONT.replace('76px', size + 'px'); g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = size / 5; g.strokeStyle = Art.OUT; g.strokeText(s, x, y); g.fillStyle = col; g.fillText(s, x, y); }
  function note(g, x, y, s, rot) { g.save(); g.translate(x, y); g.rotate(rot); ell(g, 0, 0, 11 * s, 8 * s, -0.4); fillOut(g, '#7c4dff', 3); g.beginPath(); g.moveTo(9 * s, -2 * s); g.lineTo(9 * s, -34 * s); g.quadraticCurveTo(24 * s, -28 * s, 20 * s, -14 * s); g.strokeStyle = Art.OUT; g.lineWidth = 5; g.stroke(); g.strokeStyle = '#7c4dff'; g.lineWidth = 2.5; g.stroke(); g.restore(); }

  // satu efek. f: {id, age, x, y (di atas kepala), feet, size, seed}
  function one(g, f) {
    var a = f.age, life = Art.FXDEF[f.id].life, p = clamp(a / life, 0, 1), fade = p > 0.7 ? 1 - (p - 0.7) / 0.3 : 1, k = f.size || 1, i;
    g.save(); g.globalAlpha = fade;
    if (f.id === 'hati') { for (i = 0; i < 3; i++) { var q = clamp((a - i * 0.35) / 1.5, 0, 1); if (q > 0 && q < 1) { g.globalAlpha = fade * (1 - q * 0.6); heart(g, f.x + (i - 1) * 36 * k + Math.sin(q * 6 + i) * 10, f.y - q * 120 * k, (14 + i * 3) * k * ease(q * 4)); } } }
    else if (f.id === 'tanya') { var s = ease(a / 0.3) * (1 + 0.1 * Math.sin(a * 9)); g.translate(f.x + 40 * k, f.y - 30 * k); g.rotate(Math.sin(a * 7) * 0.12); g.scale(s, s); text(g, '?', 0, 0, '#ffd84d', 84 * k); }
    else if (f.id === 'seru') { var s2 = ease(a / 0.2) * (1 + 0.14 * Math.sin(a * 16)); g.translate(f.x + 44 * k, f.y - 20 * k); g.scale(s2, s2); text(g, '!', 0, 0, '#ff5a3c', 90 * k); }
    else if (f.id === 'bintang') { for (i = 0; i < 6; i++) { var an = i * 1.05 + a * 2.2, rr = (60 + 22 * Math.sin(a * 5 + i)) * k, sy = f.y + 50 * k + Math.sin(an) * rr * 0.9; star(g, f.x + Math.cos(an) * rr, sy, (11 + (i % 3) * 4) * k * (0.6 + 0.4 * Math.sin(a * 9 + i)), a * 3 + i, i % 2 ? '#fff6a8' : '#ffd84d'); } }
    else if (f.id === 'debu') { for (i = 0; i < 5; i++) { var d = (i % 2 ? 1 : -1) * (30 + i * 16) * k, q2 = clamp(a / 1.0, 0, 1); g.globalAlpha = fade * (1 - q2) * 0.7; ell(g, f.x + d * (0.6 + q2), f.feet - 14 * k - q2 * 22 * k, (14 + q2 * 22) * k, (10 + q2 * 14) * k); g.fillStyle = '#d9c9a8'; g.fill(); } }
    else if (f.id === 'zzz') { for (i = 0; i < 3; i++) { var q3 = clamp((a - i * 0.55) / 1.6, 0, 1); if (q3 > 0 && q3 < 1) { g.globalAlpha = fade * (1 - q3); g.save(); g.translate(f.x + 48 * k + i * 22 * k + Math.sin(q3 * 5) * 6, f.y - 8 * k - q3 * 90 * k); text(g, 'Z', 0, 0, '#9fd3ff', (34 + i * 14) * k); g.restore(); } } }
    else if (f.id === 'tawa') { var bob = Math.abs(Math.sin(a * 9)) * 14 * k; text(g, 'ha ha', f.x + 6 * k, f.y - 18 * k - bob, '#fff3a0', 46 * k); }
    else if (f.id === 'nada') { for (i = 0; i < 3; i++) { var q4 = clamp((a - i * 0.45) / 1.6, 0, 1); if (q4 > 0 && q4 < 1) { g.globalAlpha = fade * (1 - q4 * 0.7); note(g, f.x + (i - 1) * 42 * k + Math.sin(q4 * 7 + i) * 14, f.y - 10 * k - q4 * 120 * k, 1.1 * k, Math.sin(q4 * 5) * 0.3); } } }
    g.restore();
  }
  // efek adegan: kilat dan ledakan (gambar di atas latar)
  function sceneFx(g, f) {
    var a = f.age, rnd = Art.rng(Art.hash('fx' + f.seed)), i;
    g.save();
    if (f.id === 'petir') {
      var on = (a < 0.14) || (a > 0.22 && a < 0.36); if (on) {
        var x = W * (0.2 + rnd() * 0.6), y = 0; g.beginPath(); g.moveTo(x, y);
        while (y < H * 0.52) { y += 50 + rnd() * 40; x += (rnd() - 0.5) * 120; g.lineTo(x, y); }
        g.lineJoin = 'miter'; g.lineCap = 'round'; g.strokeStyle = 'rgba(255,255,200,0.35)'; g.lineWidth = 34; g.stroke(); g.strokeStyle = '#fffbd0'; g.lineWidth = 9; g.stroke(); g.strokeStyle = '#fff'; g.lineWidth = 3; g.stroke();
      }
    } else if (f.id === 'ledakan') {
      var q = clamp(a / 1.1, 0, 1), cx = W * 0.5, cy = H * 0.5; g.globalAlpha = 1 - q * q;
      var gr = g.createRadialGradient(cx, cy, 0, cx, cy, 80 + q * 330); gr.addColorStop(0, 'rgba(255,250,200,1)'); gr.addColorStop(0.35, 'rgba(255,170,40,0.9)'); gr.addColorStop(1, 'rgba(255,80,0,0)');
      g.fillStyle = gr; g.fillRect(0, 0, W, H); g.strokeStyle = '#fff3b0'; g.lineWidth = 8; for (i = 0; i < 12; i++) { var an = i * Math.PI / 6 + rnd(), r1 = 60 + q * 180, r2 = r1 + 60 + rnd() * 60; g.beginPath(); g.moveTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); g.lineTo(cx + Math.cos(an) * r2, cy + Math.sin(an) * r2); g.stroke(); }
    }
    g.restore();
  }
  // list: [{id, age, x, y, feet, size, seed}]
  Art.drawFx = function (g, list) {
    list.forEach(function (f) { if (Art.FXDEF[f.id] && Art.FXDEF[f.id].scene) sceneFx(g, f); else one(g, f); });
  };
  // tenaga kilat putih layar penuh dan getaran kamera untuk satu waktu (dipakai penggambar frame)
  Art.fxScreen = function (list) {
    var flash = 0, shake = 0;
    list.forEach(function (f) {
      var a = f.age;
      if (f.id === 'petir') { if (a < 0.14) flash = Math.max(flash, 0.85 * (1 - a / 0.14)); else if (a > 0.22 && a < 0.36) flash = Math.max(flash, 0.6 * (1 - (a - 0.22) / 0.14)); shake = Math.max(shake, a < 0.5 ? 8 * (1 - a / 0.5) : 0); }
      else if (f.id === 'ledakan') { flash = Math.max(flash, a < 0.12 ? 0.7 : 0); shake = Math.max(shake, a < 0.9 ? 16 * (1 - a / 0.9) : 0); }
      else if (f.id === 'gempa') { shake = Math.max(shake, a < 2.2 ? 10 * (a < 0.3 ? a / 0.3 : (2.2 - a) / 1.9) : 0); }
    });
    return { flash: flash, shake: shake };
  };
})(typeof window !== 'undefined' ? window : globalThis);
