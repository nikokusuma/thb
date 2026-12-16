/* Video Cerita v2.0.0 - app-sfx.js: efek suara buatan sendiri (disintesis dengan rumus, tanpa berkas suara) */
(function (root) {
  'use strict';
  var App = root.App, TAU = Math.PI * 2, cache = new WeakMap();
  function lcg(seed) { var a = seed >>> 0; return function () { a = (Math.imul(a, 1664525) + 1013904223) >>> 0; return a / 4294967296 * 2 - 1; }; }
  function mk(ac, dur, fn) { var sr = ac.sampleRate, n = Math.floor(dur * sr), b = ac.createBuffer(1, n, sr), d = b.getChannelData(0); for (var i = 0; i < n; i++) d[i] = fn(i / sr, i); return b; }
  function lpNoise(seed, a) { var r = lcg(seed), y = 0; return function () { y += a * (r() - y); return y; }; }
  var exp = Math.exp, sin = Math.sin;

  var MAKE = {
    pop: function (ac) { return mk(ac, 0.2, function (t) { return 0.55 * sin(TAU * (260 * t + 440 * (1 - exp(-30 * t)) / 30)) * exp(-t * 26); }); },
    ting: function (ac) { return mk(ac, 1.0, function (t) { return 0.3 * (sin(TAU * 1318.5 * t) * exp(-t * 5) + 0.5 * sin(TAU * 1975.5 * t) * exp(-t * 7) + 0.25 * sin(TAU * 2637 * t) * exp(-t * 9)); }); },
    tanya: function (ac) { return mk(ac, 0.45, function (t) { var f = t < 0.14 ? 523 : 784, e = t < 0.14 ? exp(-t * 14) : exp(-(t - 0.14) * 9); return 0.3 * sin(TAU * f * t) * e; }); },
    seru: function (ac) { var n = lcg(7); return mk(ac, 0.5, function (t) { var f = t < 0.1 ? 400 + 9000 * t : 1300; return (0.34 * sin(TAU * f * t) + 0.08 * n()) * exp(-t * 9); }); },
    petir: function (ac) { var a = lpNoise(3, 0.03), b = lpNoise(5, 0.16), c = lcg(9); return mk(ac, 2.6, function (t) { var crack = c() * exp(-t * 38) * 0.9, roll = a() * 9 * (1 - exp(-t * 30)) * exp(-t * 1.5) * (1 + 0.5 * sin(TAU * 6 * t)); return crack + roll * 0.8 + b() * 4 * exp(-t * 7) * 0.5; }); },
    ledakan: function (ac) { var a = lpNoise(11, 0.12); return mk(ac, 1.8, function (t) { return 0.9 * sin(TAU * (35 * t + 105 * (1 - exp(-5 * t)) / 5)) * exp(-t * 3.2) + 6 * a() * exp(-t * 6) * 0.7; }); },
    gemuruh: function (ac) { var a = lpNoise(13, 0.025); return mk(ac, 2.6, function (t) { return 9 * a() * Math.pow(sin(Math.PI * t / 2.6), 1.2) * (1 + 0.4 * sin(TAU * 11 * t)) * 0.8; }); },
    ketuk: function (ac) { var n = lpNoise(17, 0.3); return mk(ac, 0.8, function (t) { var s = 0; [0, 0.22, 0.44].forEach(function (o) { var u = t - o; if (u >= 0) s += 0.7 * sin(TAU * 190 * u) * exp(-u * 38) + 3 * n() * exp(-u * 90) * 0.5; }); return s; }); },
    jantung: function (ac) { return mk(ac, 1.7, function (t) { var s = 0; [0, 0.22, 0.85, 1.07].forEach(function (o, k) { var u = t - o; if (u >= 0) s += (k % 2 ? 0.65 : 1) * sin(TAU * (42 * u + 22 * (1 - exp(-20 * u)) / 20)) * exp(-u * 14); }); return s; }); },
    angin: function (ac) { var a = lpNoise(29, 0.02), b = lpNoise(31, 0.08); return mk(ac, 6, function (t) { var m = 0.55 + 0.45 * sin(TAU * 0.13 * t + 1) * sin(TAU * 0.07 * t); return (a() * 9 * (1 - m) + b() * 3 * m) * Math.min(1, t / 0.4, (6 - t) / 0.4); }); },
    klik: function (ac) { var n = lcg(37); return mk(ac, 0.12, function (t) { return n() * exp(-t * 300) * 0.8 + 0.3 * sin(TAU * 3200 * t) * exp(-t * 120); }); },
    srek: function (ac) { var n = lpNoise(41, 0.5); return mk(ac, 0.7, function (t) { return n() * 3 * Math.pow(sin(Math.PI * t / 0.7), 2) * (0.6 + 0.4 * sin(TAU * 9 * t)); }); },
    denting: function (ac) { return mk(ac, 2.4, function (t) { var s = 0; [523.25, 659.25, 783.99, 1046.5].forEach(function (f, i) { var u = t - i * 0.12; if (u >= 0) s += (1 - i * 0.15) * sin(TAU * f * u) * exp(-u * 2.4); }); return 0.5 * s; }); },
    bel: function (ac) { return mk(ac, 1.4, function (t) { var am = 0.55 + 0.45 * sin(TAU * 28 * t); return 0.17 * (sin(TAU * 2400 * t) + 0.7 * sin(TAU * 3150 * t)) * am * exp(-t * 2.4); }); },
    kembangapi: function (ac) { var n = lpNoise(19, 0.4); return mk(ac, 1.9, function (t) { var s = 0; [0, 0.55, 1.1].forEach(function (o) { var u = t - o; if (u >= 0 && u < 0.25) s += 0.12 * sin(TAU * (800 * u + 2800 * u * u)) * (1 - u / 0.25); else if (u >= 0.25) s += 5 * n() * exp(-(u - 0.25) * 9) * 0.45; }); return s; }); },
    hujan: function (ac) { var r = lcg(23), lp1 = 0, lp2 = 0; return mk(ac, 4, function (t) { var x = r(); lp1 += 0.05 * (x - lp1); lp2 += 0.55 * ((x - lp1) - lp2); return lp2 * 0.5 * (0.8 + 0.2 * sin(TAU * 0.7 * t)); }); },
    jangkrik: function (ac) { return mk(ac, 4, function (t) { var u = t % 0.5, s = 0; for (var k = 0; k < 3; k++) { var v = u - k * 0.075; if (v >= 0 && v < 0.045) s += sin(TAU * 4600 * t) * sin(Math.PI * v / 0.045); } return s * 0.3; }); }
  };
  var GAIN = { pop: 0.5, ting: 0.55, tanya: 0.5, seru: 0.6, petir: 0.85, ledakan: 0.8, gemuruh: 0.7, ketuk: 0.8, bel: 0.7, kembangapi: 0.6, hujan: 0.16, jangkrik: 0.06,
    jantung: 0.7, angin: 0.13, klik: 0.5, srek: 0.4, denting: 0.38 };
  // setiap bunyi disamakan puncaknya ke 1.0, jadi GAIN = tingkat puncak sebenarnya
  function norm(b) { var d = b.getChannelData(0), mx = 0, i; for (i = 0; i < d.length; i++) { var v = Math.abs(d[i]); if (v > mx) mx = v; } if (mx > 0) for (i = 0; i < d.length; i++) d[i] /= mx; return b; }
  function buf(ac, type) { var m = cache.get(ac); if (!m) { m = {}; cache.set(ac, m); } return m[type] || (m[type] = norm(MAKE[type](ac))); }
  App.sfxBuffer = buf; App.SFX_TYPES = Object.keys(MAKE);

  var OUTDOOR = ['padang', 'desa', 'hutan', 'pantai', 'sungai', 'gunung', 'kota', 'depan_rumah', 'pasar', 'taman_bermain', 'lapangan', 'kemah'];
  var INSIDE = ['rumah', 'kelas', 'istana', 'gua', 'kamar', 'kolong', 'loteng', 'dapur', 'perpustakaan'];
  // jadwalkan efek suara dan suara latar (hujan, jangkrik) ke tujuan `out`
  App.scheduleSfx = function (ac, out, t0, plan, opts) {
    if (!opts || !opts.efek) return;
    function shot(type, at, mult) { if (!MAKE[type]) return; var s = ac.createBufferSource(), g = ac.createGain(); s.buffer = buf(ac, type); g.gain.value = (GAIN[type] || 0.5) * (mult || 1); s.connect(g); g.connect(out); s.start(Math.max(ac.currentTime, at)); }
    function bed(type, from, to, mult) {
      var s = ac.createBufferSource(), g = ac.createGain(), gain = (GAIN[type] || 0.1) * (mult || 1); s.buffer = buf(ac, type); s.loop = true;
      g.gain.setValueAtTime(0.0001, from); g.gain.linearRampToValueAtTime(gain, from + 0.6); g.gain.setValueAtTime(gain, Math.max(from + 0.6, to - 0.6)); g.gain.linearRampToValueAtTime(0.0001, to);
      s.connect(g); g.connect(out); s.start(from); s.stop(to + 0.1);
    }
    plan.forEach(function (sc) {
      if (sc.kind !== 'story') return; var base = t0 + sc.start;
      (sc.sfx || []).forEach(function (e) { var b = sc.beats[e.bi]; if (b) shot(e.type, base + b.offset + 0.12); });
      if (sc.rain) bed('hujan', base, base + sc.dur, INSIDE.indexOf(sc.setting) >= 0 ? 0.6 : 1);
      else if (sc.time === 'malam' && OUTDOOR.indexOf(sc.setting) >= 0) bed('jangkrik', base, base + sc.dur, 1);
      if (!sc.rain && (sc.moodNow === 'seram' || sc.windy)) bed('angin', base, base + sc.dur, INSIDE.indexOf(sc.setting) >= 0 ? 0.55 : 1);
    });
  };
})(typeof window !== 'undefined' ? window : globalThis);
