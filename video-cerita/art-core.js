/* Video Cerita v1.1.0 - art-core.js: dasar gambar vektor, jenis tokoh, dan warna.
   Semua gambar dibuat dengan kode (tanpa gambar luar), jadi bebas hak cipta. */
(function (root) {
  'use strict';
  var Art = root.Art = root.Art || {};
  Art.W = 720; Art.H = 1280;
  Art.OUT = '#2b2438';
  Art.RAD = Math.PI / 180;

  Art.EMOTIONS = [
    { id: 'netral', label: 'Biasa' }, { id: 'senang', label: 'Senang' }, { id: 'sedih', label: 'Sedih' },
    { id: 'marah', label: 'Marah' }, { id: 'kaget', label: 'Kaget' }, { id: 'takut', label: 'Takut' }
  ];
  Art.SETTINGS = [
    { id: 'padang', label: 'Padang rumput / taman' }, { id: 'desa', label: 'Desa / sawah' }, { id: 'hutan', label: 'Hutan' },
    { id: 'pantai', label: 'Pantai' }, { id: 'sungai', label: 'Sungai' }, { id: 'rumah', label: 'Dalam rumah' },
    { id: 'kelas', label: 'Kelas / sekolah' }, { id: 'kota', label: 'Kota' }, { id: 'istana', label: 'Istana' },
    { id: 'gunung', label: 'Gunung' }, { id: 'gua', label: 'Gua' }
  ];
  Art.TIMES = [{ id: 'pagi', label: 'Pagi' }, { id: 'siang', label: 'Siang' }, { id: 'sore', label: 'Sore' }, { id: 'malam', label: 'Malam' }];

  // jenis tokoh: label, suara bawaan, apakah hewan
  Art.KINDS = {
    anak_l: { label: 'Anak laki-laki', voice: 'anak' },
    anak_p: { label: 'Anak perempuan', voice: 'anak' },
    dewasa_l: { label: 'Bapak / pria dewasa', voice: 'bapak' },
    dewasa_p: { label: 'Ibu / wanita dewasa', voice: 'ibu' },
    kakek: { label: 'Kakek', voice: 'kakek' },
    nenek: { label: 'Nenek', voice: 'nenek' },
    kucing: { label: 'Kucing', voice: 'kecil', animal: true, fur: '#f0a35e', alt: '#fbd9b0' },
    anjing: { label: 'Anjing', voice: 'bapak', animal: true, fur: '#c68b59', alt: '#7a4a28' },
    kelinci: { label: 'Kelinci', voice: 'kecil', animal: true, fur: '#f1ede6', alt: '#f6b4c0' },
    kancil: { label: 'Kancil', voice: 'kecil', animal: true, fur: '#c99a62', alt: '#f6ecd8' },
    harimau: { label: 'Harimau', voice: 'besar', animal: true, fur: '#f28c28', alt: '#2b2438' },
    buaya: { label: 'Buaya', voice: 'besar', animal: true, fur: '#5aa469', alt: '#cbe8a6' }
  };

  var SKINS = ['#f6c89a', '#e8b07d', '#d19a66', '#b87a4b', '#8d5a3a'];
  var HAIRS = ['#2a1b14', '#3a2518', '#1c1c24', '#5a3b22'];
  var SHIRTS = ['#e8590c', '#3b82f6', '#16a34a', '#db2777', '#7c3aed', '#f59e0b', '#0891b2', '#dc2626'];
  var PANTS = ['#334e9a', '#4b5563', '#5b3b8c', '#2f5d3a', '#6b4f3a'];
  Art.defaultLook = function (kind, i) {
    var K = Art.KINDS[kind] || Art.KINDS.anak_l, n = i || 0;
    var look = { shirt: SHIRTS[n % SHIRTS.length], pants: PANTS[(n * 2 + 1) % PANTS.length] };
    if (K.animal) { look.skin = K.fur; look.hair = K.alt; }
    else if (kind === 'kakek' || kind === 'nenek') { look.skin = SKINS[(n + 2) % SKINS.length]; look.hair = '#ece9f0'; }
    else { look.skin = SKINS[(n * 3 + 1) % SKINS.length]; look.hair = HAIRS[(n + 1) % HAIRS.length]; }
    return look;
  };

  /* ---------- alat gambar kecil ---------- */
  Art.rng = function (seed) {
    var a = seed >>> 0;
    return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  };
  Art.hash = function (s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
  Art.mk = function (w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  Art.ell = function (g, x, y, rx, ry, rot) { g.beginPath(); g.ellipse(x, y, Math.max(0.01, rx), Math.max(0.01, ry), rot || 0, 0, Math.PI * 2); };
  Art.fillOut = function (g, col, lw) {
    g.fillStyle = col; g.fill();
    if (lw !== 0) { g.lineWidth = lw || 4; g.strokeStyle = Art.OUT; g.lineJoin = 'round'; g.stroke(); }
  };
  Art.rrp = function (g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  };
  Art.clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  Art.ease = function (p) { p = Art.clamp(p, 0, 1); return p * p * (3 - 2 * p); };
  Art.shade = function (hex, amt) { // amt -1..1: gelapkan / terangkan
    var n = parseInt(hex.slice(1), 16), r = n >> 16 & 255, g = n >> 8 & 255, b = n & 255;
    function f(c) { return Math.round(amt < 0 ? c * (1 + amt) : c + (255 - c) * amt); }
    return 'rgb(' + f(r) + ',' + f(g) + ',' + f(b) + ')';
  };
})(typeof window !== 'undefined' ? window : this);
