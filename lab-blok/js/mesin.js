/* Lab Blok — mesin penjalan program, panggung, dan pemeriksa misi.
   Koordinat seperti Scratch: panggung 480 × 360, titik (0,0) di tengah, arah 90 = ke kanan, 0 = ke atas. */
(function () {
'use strict';

const FPS = 30, DT = 1 / FPS;
const LEBAR = 480, TINGGI = 360;
const R_BITO = 20, R_BINTANG = 13;

/* ---------- Nilai ala Scratch ---------- */
function num(v) {
  if (typeof v === 'number') return isFinite(v) ? v : 0;
  if (typeof v === 'boolean') return v ? 1 : 0;
  if (v === null || v === undefined) return 0;
  const s = String(v).trim();
  if (s === '') return 0;
  const n = Number(s.replace(',', '.'));
  return isFinite(n) ? n : 0;
}
function angkaValid(v) {
  if (typeof v === 'number') return isFinite(v);
  if (typeof v === 'boolean') return false;
  const s = String(v).trim();
  return s !== '' && isFinite(Number(s.replace(',', '.')));
}
function bulat6(n) { return Math.round(n * 1e6) / 1e6; }
function teks(v) {
  if (typeof v === 'number') return String(bulat6(v));
  if (typeof v === 'boolean') return v ? 'benar' : 'salah';
  if (v === null || v === undefined) return '';
  return String(v);
}
function bool(v) {
  if (typeof v === 'boolean') return v;
  if (typeof v === 'number') return v !== 0;
  const s = String(v).trim().toLowerCase();
  return !(s === '' || s === '0' || s === 'false' || s === 'salah');
}
function banding(a, op, b) {
  let c;
  if (angkaValid(a) && angkaValid(b)) { const x = num(a), y = num(b); c = Math.abs(x - y) < 1e-9 ? 0 : (x < y ? -1 : 1); }
  else { const x = teks(a).toLowerCase(), y = teks(b).toLowerCase(); c = x === y ? 0 : (x < y ? -1 : 1); }
  switch (op) {
    case 'gt': return c > 0; case 'lt': return c < 0; case 'eq': return c === 0;
    case 'ge': return c >= 0; case 'le': return c <= 0; case 'ne': return c !== 0;
  }
  return false;
}
function normArah(d) { d = ((d + 180) % 360 + 360) % 360 - 180; return d === -180 ? 180 : d; }

/* ---------- Dunia ---------- */
function salinDunia(d) {
  d = d || {};
  const r = d.robot || {};
  return {
    robot: { x: r.x || 0, y: r.y || 0, arah: r.arah === undefined ? 90 : r.arah, kostum: 1, ukuran: 100, tampil: true, gaya: r.gaya || 'semua',
      pena: false, warna: '#1E63D6', tebal: 3, bicara: null },
    bintang: (d.bintang || []).map(s => ({ x: s[0], y: s[1], dapat: false, t: 0 })),
    tembok: (d.tembok || []).map(w => ({ x: w[0], y: w[1], w: w[2], h: w[3], kena: 0 })),
    finis: d.finis ? { x: d.finis[0], y: d.finis[1] } : null,
    grid: !!d.grid,
    latar: d.latar || 'biasa'
  };
}

function jarakTitikSegmen(px, py, x1, y1, x2, y2) {
  const dx = x2 - x1, dy = y2 - y1, l2 = dx * dx + dy * dy;
  let t = l2 ? ((px - x1) * dx + (py - y1) * dy) / l2 : 0;
  t = Math.max(0, Math.min(1, t));
  const qx = x1 + t * dx, qy = y1 + t * dy;
  return Math.hypot(px - qx, py - qy);
}
function lingkaranKotak(cx, cy, r, w) {
  const nx = Math.max(w.x - w.w / 2, Math.min(cx, w.x + w.w / 2));
  const ny = Math.max(w.y - w.h / 2, Math.min(cy, w.y + w.h / 2));
  return Math.hypot(cx - nx, cy - ny) < r;
}

/* ---------- Suara (WebAudio) ---------- */
let AC = null;
function audio() {
  if (!AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { AC = null; } }
  if (AC && AC.state === 'suspended') AC.resume();
  return AC;
}
function nadaFrek(m) { return 440 * Math.pow(2, (m - 69) / 12); }
function bunyi(jenis, durasi, midi) {
  const ac = audio(); if (!ac) return;
  const t0 = ac.currentTime;
  const g = ac.createGain(); g.connect(ac.destination);
  const o = ac.createOscillator(); o.connect(g);
  const tone = (type, f1, f2, dur, vol) => {
    o.type = type; o.frequency.setValueAtTime(f1, t0);
    if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + dur);
    g.gain.setValueAtTime(vol, t0); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.start(t0); o.stop(t0 + dur + 0.02);
  };
  switch (jenis) {
    case 'pop': tone('sine', 600, 1200, 0.12, 0.25); break;
    case 'ding': tone('triangle', 1318, 0, 0.5, 0.25); break;
    case 'lompat': tone('square', 220, 880, 0.25, 0.08); break;
    case 'ups': tone('sawtooth', 500, 120, 0.35, 0.08); break;
    case 'bintang': tone('triangle', 988, 1976, 0.18, 0.15); break;
    case 'hore': {
      o.disconnect();
      [523, 659, 784, 1046].forEach((f, i) => {
        const oo = ac.createOscillator(), gg = ac.createGain();
        oo.type = 'triangle'; oo.frequency.value = f; oo.connect(gg); gg.connect(ac.destination);
        const s = t0 + i * 0.09;
        gg.gain.setValueAtTime(0.0001, s); gg.gain.exponentialRampToValueAtTime(0.2, s + 0.02); gg.gain.exponentialRampToValueAtTime(0.0001, s + 0.3);
        oo.start(s); oo.stop(s + 0.32);
      });
      break;
    }
    case 'nada': {
      const d = Math.max(0.05, durasi || 0.5);
      o.type = 'triangle'; o.frequency.value = nadaFrek(midi || 60);
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.25, t0 + 0.02);
      g.gain.setValueAtTime(0.25, t0 + d * 0.7); g.gain.exponentialRampToValueAtTime(0.0001, t0 + d);
      o.start(t0); o.stop(t0 + d + 0.02);
      break;
    }
  }
}

/* ---------- Satu kali menjalankan program ---------- */
class Jalan {
  /* opsi: {kompil, dunia, mode:'tampil'|'uji', V, D, masukan:[], tombol:[{t,k}], durasi, kecepatan, suara} */
  constructor(opsi) {
    this.opsi = opsi;
    this.mode = opsi.mode || 'tampil';
    this.dunia = salinDunia(opsi.dunia);
    this.r = this.dunia.robot;
    this.segmen = [];
    this.t = 0; this.frameN = 0;
    this.threads = [];
    this.pesan = []; this.nadaLog = []; this.kostumGanti = 0;
    this.tabrak = false; this.pernahFinis = false;
    this.minX = this.r.x; this.maxX = this.r.x; this.minY = this.r.y; this.maxY = this.r.y;
    this.keys = new Set(); this.keysLepas = {};
    this.jadwal = (opsi.tombol || []).map(x => Object.assign({}, x)).sort((a, b) => a.t - b.t);
    this.masukan = (opsi.masukan || []).slice();
    this.tanyaHabis = false;
    this.jawaban = '';
    this.timer0 = 0;
    this.selesai = false; this.henti = false; this.error = null; this.habisWaktu = false;
    this.durasi = opsi.durasi || (this.mode === 'uji' ? 40 : Infinity);
    this.kecepatan = opsi.kecepatan || 'normal';
    this.token = false; this.jeda = false; this.sorotId = null;
    this.menungguJawab = null;
    this.V = opsi.V || {}; this.D = opsi.D || {};
    this.mulaiBendera = opsi.bendera !== false;
    this.suaraAktif = this.mode === 'tampil' && opsi.suara !== false;
    this.berubah = true;
    this.api = this._api();
    const k = opsi.kompil;
    try {
      const prog = k.buat(this.api);
      this.S = prog.S; this.P = prog.P;
    } catch (e) { this.error = 'Program error: ' + e.message; this.selesai = true; this.S = []; this.P = {}; }
    this.spek = k.skrip || [];
    if (this.mulaiBendera) this.spek.forEach(s => { if (s.jenis === 'bendera') this.mulaiSkrip(s); });
    this.adaPendengar = this.spek.some(s => s.jenis === 'tombol' || s.jenis === 'klik' || s.jenis === 'pesan');
  }

  mulaiSkrip(s, restart) {
    const ada = this.threads.find(t => t.spek === s && !t.done);
    if (ada) {
      if (!restart) return ada;
      ada.done = true;
    }
    const th = { spek: s, gen: this.S[s.n](), done: false };
    this.threads.push(th);
    return th;
  }

  tekan(k) {
    if (!this.keys.has(k)) {
      this.keys.add(k);
      this.spek.forEach(s => { if (s.jenis === 'tombol' && s.kunci === k) this.mulaiSkrip(s, false); });
    }
  }
  lepas(k) { this.keys.delete(k); }
  klikRobot() { this.spek.forEach(s => { if (s.jenis === 'klik') this.mulaiSkrip(s, true); }); }
  langkahBerikut() { this.token = true; }
  jawab(teksJawab) {
    if (this.menungguJawab) { this.menungguJawab.jawab = String(teksJawab); }
  }
  hentikan() { this.henti = true; this.selesai = true; this.threads.forEach(t => t.done = true); this.threads = []; }

  frame() {
    if (this.selesai) return;
    this.jmlLangkah = 0;
    // tombol terjadwal (mode uji / tonton tes)
    while (this.jadwal.length && this.jadwal[0].t <= this.t + 1e-9) {
      const j = this.jadwal.shift();
      if (j.klik) this.klikRobot();
      else { this.tekan(j.k); this.keysLepas[j.k] = this.t + 0.1; }
    }
    for (const k in this.keysLepas) { if (this.t >= this.keysLepas[k]) { this.lepas(k); delete this.keysLepas[k]; } }
    const list = this.threads.slice();
    for (const th of list) {
      if (th.done) continue;
      this.th = th;
      try {
        const res = th.gen.next();
        if (res.done) th.done = true;
      } catch (e) {
        this.error = this._pesanError(e);
        this.hentikan();
        break;
      }
      if (this.henti) break;
    }
    this.th = null;
    this.threads = this.threads.filter(t => !t.done);
    this.t += DT; this.frameN++;
    this.dunia.bintang.forEach(s => { if (s.dapat && s.t < 1) s.t += DT * 3; });
    this.dunia.tembok.forEach(w => { if (w.kena > 0) w.kena -= DT; });
    if (this.r.bicara && this.r.bicara.sampai && this.t >= this.r.bicara.sampai) this.r.bicara = null;
    this.berubah = true;
    if (this.henti) { this.selesai = true; return; }
    if (this.mode === 'uji') {
      if (this.threads.length === 0 && this.jadwal.length === 0 && !this.opsi.tungguDurasi) this.selesai = true;
      if (this.t >= this.durasi) { this.selesai = true; if (this.threads.length) this.habisWaktu = true; }
    } else {
      if (this.threads.length === 0 && this.jadwal.length === 0 && !this.adaPendengar) this.selesai = true;
    }
  }

  get berjalan() { return this.threads.length > 0; }

  jalankanSampaiSelesai() {
    let guard = 0;
    while (!this.selesai && guard < FPS * 120) { this.frame(); guard++; }
    if (!this.selesai) { this.habisWaktu = true; this.selesai = true; }
    return this.hasil();
  }

  hasil() {
    return {
      pesan: this.pesan.slice(), segmen: this.segmen.slice(), nada: this.nadaLog.slice(),
      bintangDapat: this.dunia.bintang.filter(s => s.dapat).length, bintangTotal: this.dunia.bintang.length,
      tabrak: this.tabrak, pernahFinis: this.pernahFinis, robot: Object.assign({}, this.r),
      menyentuhAkhir: { tembok: this._kenaTembok(), finis: this._kenaFinis(), tepi: this._kenaTepi() },
      V: JSON.parse(JSON.stringify(this.V)), D: JSON.parse(JSON.stringify(this.D)),
      kostumGanti: this.kostumGanti, waktu: this.t, habisWaktu: this.habisWaktu, error: this.error,
      tanyaHabis: this.tanyaHabis, minX: this.minX, maxX: this.maxX, minY: this.minY, maxY: this.maxY,
      sisaMasukan: this.masukan.length
    };
  }

  _pesanError(e) {
    if (e && (e instanceof RangeError || /call stack/i.test(e.message))) return 'Program terlalu dalam memanggil dirinya sendiri (rekursi tanpa akhir).';
    if (e && e.message === 'LB_MACET') return 'Program macet: terlalu banyak langkah tanpa jeda.';
    return 'Program error: ' + (e && e.message ? e.message : e);
  }

  /* ----- aksi robot ----- */
  _radius() { return R_BITO * this.r.ukuran / 100; }
  _pagar(x, y) {
    return [Math.max(-LEBAR / 2, Math.min(LEBAR / 2, x)), Math.max(-TINGGI / 2, Math.min(TINGGI / 2, y))];
  }
  _pindah(x2, y2, sapu) {
    x2 = num(x2); y2 = num(y2);
    [x2, y2] = this._pagar(x2, y2);
    const x1 = this.r.x, y1 = this.r.y;
    if (this.r.pena && (x1 !== x2 || y1 !== y2)) this.segmen.push([x1, y1, x2, y2, this.r.warna, this.r.tebal]);
    this.r.x = x2; this.r.y = y2;
    this.minX = Math.min(this.minX, x2); this.maxX = Math.max(this.maxX, x2);
    this.minY = Math.min(this.minY, y2); this.maxY = Math.max(this.maxY, y2);
    const rad = this._radius();
    const dekat = (px, py, rr) => sapu ? jarakTitikSegmen(px, py, x1, y1, x2, y2) < rr : Math.hypot(px - x2, py - y2) < rr;
    this.dunia.bintang.forEach(s => {
      if (!s.dapat && dekat(s.x, s.y, rad + R_BINTANG - 4)) { s.dapat = true; s.t = 0; if (this.suaraAktif) bunyi('bintang'); }
    });
    if (this.dunia.finis && dekat(this.dunia.finis.x, this.dunia.finis.y, rad + 12)) this.pernahFinis = true;
    this.dunia.tembok.forEach(w => {
      let kena;
      if (sapu) {
        const L = Math.hypot(x2 - x1, y2 - y1), n = Math.max(1, Math.ceil(L / 4));
        kena = false;
        for (let i = 0; i <= n && !kena; i++) kena = lingkaranKotak(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, rad - 2, w);
      } else kena = lingkaranKotak(x2, y2, rad - 2, w);
      if (kena) { this.tabrak = true; w.kena = 0.6; }
    });
  }
  _kenaTembok() { const rad = this._radius(); return this.dunia.tembok.some(w => lingkaranKotak(this.r.x, this.r.y, rad, w)); }
  _kenaFinis() { const f = this.dunia.finis; return !!f && Math.hypot(this.r.x - f.x, this.r.y - f.y) < this._radius() + 12; }
  _kenaTepi() { const rad = this._radius(); return Math.abs(this.r.x) >= LEBAR / 2 - rad + 0.5 || Math.abs(this.r.y) >= TINGGI / 2 - rad + 0.5; }

  _api() {
    const J = this;
    const api = {
      r: J.r, V: J.V,
      get jawaban() { return J.jawaban; },
      num, teks, bool, bulat6,
      banding,
      op(o, a, b) {
        a = num(a); b = num(b);
        if (o === '+') return a + b; if (o === '-') return a - b; if (o === '*') return a * b;
        if (o === '/') return b === 0 ? (a === 0 ? 0 : (a > 0 ? Infinity : -Infinity)) : a / b;
        return 0;
      },
      acak(a, b) {
        let x = num(a), y = num(b); if (x > y) [x, y] = [y, x];
        if (Number.isInteger(x) && Number.isInteger(y) && !/\./.test(teks(a) + teks(b))) return x + Math.floor(Math.random() * (y - x + 1));
        return x + Math.random() * (y - x);
      },
      huruf(n, s) { s = teks(s); n = Math.round(num(n)); return n >= 1 && n <= s.length ? s[n - 1] : ''; },
      berisi(a, b) { return teks(a).toLowerCase().indexOf(teks(b).toLowerCase()) >= 0; },
      sisa(a, b) { a = num(a); b = num(b); if (b === 0) return 0; const m = a % b; return (m !== 0 && (m < 0) !== (b < 0)) ? m + b : m; },
      mat(fn, a) {
        a = num(a);
        if (fn === 'abs') return Math.abs(a); if (fn === 'akar') return a < 0 ? 0 : Math.sqrt(a);
        if (fn === 'bawah') return Math.floor(a); if (fn === 'atas') return Math.ceil(a);
        return a;
      },
      simpanNilai(v) { return (typeof v === 'boolean') ? teks(v) : v; },
      aturV(n, v) { J.V[n] = api.simpanNilai(v); },
      daftar(n) { if (!Array.isArray(J.D[n])) J.D[n] = []; return J.D[n]; },
      item(n, i) { const d = api.daftar(n); i = Math.round(num(i)); return i >= 1 && i <= d.length ? d[i - 1] : ''; },
      hapusItem(n, i) { const d = api.daftar(n); i = Math.round(num(i)); if (i >= 1 && i <= d.length) d.splice(i - 1, 1); },
      gantiItem(n, i, v) { const d = api.daftar(n); i = Math.round(num(i)); if (i >= 1 && i <= d.length) d[i - 1] = api.simpanNilai(v); },
      daftarBerisi(n, v) { const t = teks(v).toLowerCase(); return api.daftar(n).some(x => teks(x).toLowerCase() === t); },
      isiDaftar(n) { const d = api.daftar(n).map(teks); return d.every(x => x.length === 1) ? d.join('') : d.join(' '); },

      *langkah(id) {
        J.jmlLangkah++;
        if (J.jmlLangkah > 300000) throw new Error('LB_MACET');
        if (J.mode !== 'tampil') return;
        if (J.kecepatan === 'lambat') {
          J.sorotId = id; J.berubah = true;
          const sampai = J.t + 0.35;
          while (J.t < sampai) yield;
        } else if (J.kecepatan === 'langkah') {
          J.sorotId = id; J.jeda = true; J.berubah = true;
          while (!J.token) yield;
          J.token = false; J.jeda = false;
        }
      },
      gerak(n) {
        n = num(n); const a = J.r.arah * Math.PI / 180;
        J._pindah(J.r.x + n * Math.sin(a), J.r.y + n * Math.cos(a), true);
      },
      putar(d) { J.r.arah = normArah(J.r.arah + num(d)); },
      hadap(d) { J.r.arah = normArah(num(d)); },
      pergi(x, y) { J._pindah(x, y, false); },
      *luncur(detik, x, y) {
        detik = num(detik); x = num(x); y = num(y);
        const x0 = J.r.x, y0 = J.r.y, t0 = J.t;
        if (detik <= 0) { J._pindah(x, y, true); return; }
        while (true) {
          const p = Math.min(1, (J.t - t0) / detik);
          J._pindah(x0 + (x - x0) * p, y0 + (y - y0) * p, true);
          if (p >= 1) break;
          yield;
        }
      },
      pantul() {
        const rad = J._radius(); let x = J.r.x, y = J.r.y, ubah = false;
        if (x > LEBAR / 2 - rad) { x = LEBAR / 2 - rad; J.r.arah = normArah(-J.r.arah); ubah = true; }
        else if (x < -LEBAR / 2 + rad) { x = -LEBAR / 2 + rad; J.r.arah = normArah(-J.r.arah); ubah = true; }
        if (y > TINGGI / 2 - rad) { y = TINGGI / 2 - rad; J.r.arah = normArah(180 - J.r.arah); ubah = true; }
        else if (y < -TINGGI / 2 + rad) { y = -TINGGI / 2 + rad; J.r.arah = normArah(180 - J.r.arah); ubah = true; }
        if (ubah) { const p = J.r.pena; J.r.pena = false; J._pindah(x, y, false); J.r.pena = p; }
      },
      katakan(v, pikir) {
        const s = teks(v);
        if (s === '') { J.r.bicara = null; return; }
        J.r.bicara = { teks: s, pikir: !!pikir, sampai: 0 };
        J.pesan.push({ teks: s, t: J.t, pikir: !!pikir });
      },
      *katakanDetik(v, d, pikir) {
        api.katakan(v, pikir);
        const sampai = J.t + num(d);
        while (J.t < sampai - 1e-9) yield;
        if (J.r.bicara && J.r.bicara.teks === teks(v)) J.r.bicara = null;
      },
      kostum(k) { k = ((Math.round(num(k)) - 1) % 4 + 4) % 4 + 1; if (k !== J.r.kostum) J.kostumGanti++; J.r.kostum = k; },
      ukuran(u) { J.r.ukuran = Math.max(10, Math.min(300, num(u))); },
      suara(s) { if (J.suaraAktif) bunyi(s); },
      *nada(m, d) {
        d = num(d); J.nadaLog.push(m);
        if (J.suaraAktif) bunyi('nada', d, m);
        const sampai = J.t + d;
        while (J.t < sampai - 1e-9) yield;
      },
      hapusGambar() { J.segmen.length = 0; J.hapusPena = true; },
      pena(t) { J.r.pena = !!t; if (t) J._pindah(J.r.x, J.r.y, false); },
      *tunggu(d) { const sampai = J.t + num(d); while (J.t < sampai - 1e-9) yield; },
      hentikanSemua() { J.henti = true; },
      menyentuh(b) {
        const rad = J._radius();
        if (b === 'tepi') return J._kenaTepi();
        if (b === 'bintang') return J.dunia.bintang.some(s => Math.hypot(s.x - J.r.x, s.y - J.r.y) < rad + R_BINTANG - 4);
        if (b === 'tembok') return J._kenaTembok();
        if (b === 'finis') return J._kenaFinis();
        return false;
      },
      *tanya(v) {
        const s = teks(v);
        if (J.mode === 'uji' || J.masukanOtomatis) {
          if (s) J.r.bicara = { teks: s, pikir: false, sampai: 0 };
          if (!J.masukan.length) { J.tanyaHabis = true; J.jawaban = ''; }
          else J.jawaban = String(J.masukan.shift());
          yield;
          if (J.r.bicara && J.r.bicara.teks === s) J.r.bicara = null;
          return;
        }
        if (s) J.r.bicara = { teks: s, pikir: false, sampai: 0 };
        const w = { teks: s, jawab: null };
        J.menungguJawab = w; J.berubah = true;
        while (w.jawab === null) yield;
        J.menungguJawab = null;
        J.jawaban = w.jawab;
        if (J.r.bicara && J.r.bicara.teks === s) J.r.bicara = null;
      },
      tombolDitekan(k) { return J.keys.has(k); },
      jarak(b) {
        let ts = [];
        if (b === 'bintang') ts = J.dunia.bintang.filter(s => !s.dapat);
        else if (b === 'finis' && J.dunia.finis) ts = [J.dunia.finis];
        else if (b === 'tembok') return J.dunia.tembok.length ? bulat6(Math.min.apply(null, J.dunia.tembok.map(w => {
          const nx = Math.max(w.x - w.w / 2, Math.min(J.r.x, w.x + w.w / 2)), ny = Math.max(w.y - w.h / 2, Math.min(J.r.y, w.y + w.h / 2));
          return Math.hypot(J.r.x - nx, J.r.y - ny);
        }))) : 0;
        if (!ts.length) return 0;
        return bulat6(Math.min.apply(null, ts.map(p => Math.hypot(p.x - J.r.x, p.y - J.r.y))));
      },
      bintangDapat() { return J.dunia.bintang.filter(s => s.dapat).length; },
      timer() { return bulat6(J.t - J.timer0); },
      resetTimer() { J.timer0 = J.t; },
      siarkan(p) {
        p = String(p).trim().toLowerCase();
        const th = [];
        J.spek.forEach(s => { if (s.jenis === 'pesan' && s.kunci === p) th.push(J.mulaiSkrip(s, true)); });
        return th;
      },
      *siarkanTunggu(p) {
        const th = api.siarkan(p);
        yield;
        while (th.some(t => !t.done)) yield;
      },
      *panggil(P, nama, L) {
        const fn = P[nama];
        if (!fn) return;
        yield* fn(L);
      }
    };
    return api;
  }
}

/* ---------- Gambar Bito (robot asli Lab Blok) ---------- */
function gambarBito(ctx, kostum, skala) {
  ctx.save();
  ctx.scale(skala, skala);
  const kaki = kostum === 2 ? -1 : 1;
  // roda / kaki
  ctx.fillStyle = '#334155';
  ctx.beginPath(); ctx.ellipse(-8, 17 + kaki, 6, 4, 0, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(8, 17 - kaki, 6, 4, 0, 0, Math.PI * 2); ctx.fill();
  // antena
  ctx.strokeStyle = '#334155'; ctx.lineWidth = 2.2; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, -17); ctx.lineTo(kostum === 2 ? 3 : -2, -25); ctx.stroke();
  ctx.fillStyle = '#E63946'; ctx.beginPath(); ctx.arc(kostum === 2 ? 3 : -2, -26, 3.2, 0, Math.PI * 2); ctx.fill();
  // badan
  const grd = ctx.createLinearGradient(0, -18, 0, 18);
  grd.addColorStop(0, '#5BA8FF'); grd.addColorStop(1, '#1E63D6');
  ctx.fillStyle = grd; ctx.strokeStyle = '#173F8A'; ctx.lineWidth = 2;
  ctx.beginPath();
  if (ctx.roundRect) ctx.roundRect(-18, -18, 36, 35, 12); else ctx.rect(-18, -18, 36, 35);
  ctx.fill(); ctx.stroke();
  // perut kuning
  ctx.fillStyle = '#FFC83D';
  ctx.beginPath(); ctx.arc(-3, 9, 5, 0, Math.PI * 2); ctx.fill();
  // layar wajah (menghadap kanan)
  ctx.fillStyle = '#0F172A';
  ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(-4, -12, 20, 14, 6); else ctx.rect(-4, -12, 20, 14); ctx.fill();
  ctx.fillStyle = '#7CF0FF'; ctx.strokeStyle = '#7CF0FF'; ctx.lineWidth = 2;
  if (kostum === 3) {
    ctx.beginPath(); ctx.arc(3, -4, 2.6, Math.PI, 0); ctx.stroke();
    ctx.beginPath(); ctx.arc(11, -4, 2.6, Math.PI, 0); ctx.stroke();
  } else if (kostum === 4) {
    ctx.beginPath(); ctx.arc(3, -5, 3.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(11, -5, 3.2, 0, Math.PI * 2); ctx.fill();
  } else {
    ctx.beginPath(); ctx.ellipse(3, -5, 2.2, 3, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(11, -5, 2.2, 3, 0, 0, Math.PI * 2); ctx.fill();
  }
  // hidung penunjuk arah
  ctx.fillStyle = '#FFC83D'; ctx.strokeStyle = '#B7791F'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(18, -4); ctx.lineTo(25, 0); ctx.lineTo(18, 4); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.restore();
}

function gambarBintang(ctx, x, y, r, isi, garis) {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r;
    const px = x + rr * Math.cos(a), py = y + rr * Math.sin(a);
    if (i) ctx.lineTo(px, py); else ctx.moveTo(px, py);
  }
  ctx.closePath();
  if (isi) { ctx.fillStyle = isi; ctx.fill(); }
  if (garis) { ctx.strokeStyle = garis; ctx.stroke(); }
}

/* ---------- Panggung (menggambar ke kanvas) ---------- */
class Panggung {
  constructor(kanvas) {
    this.kanvas = kanvas;
    this.ctx = kanvas.getContext('2d');
    this.pena = document.createElement('canvas');
    this.penaDigambar = 0; this.penaJalan = null;
    this.ukur();
  }
  ukur() {
    const rect = this.kanvas.getBoundingClientRect();
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.max(240, Math.round((rect.width || 480) * dpr));
    if (this.kanvas.width !== w) {
      this.kanvas.width = w; this.kanvas.height = Math.round(w * 0.75);
      this.pena.width = this.kanvas.width; this.pena.height = this.kanvas.height;
      this.penaDigambar = 0;
    }
    this.s = this.kanvas.width / LEBAR;
  }
  px(x) { return (x + LEBAR / 2) * this.s; }
  py(y) { return (TINGGI / 2 - y) * this.s; }
  dariLayar(cx, cy) {
    const rect = this.kanvas.getBoundingClientRect();
    return { x: Math.round((cx - rect.left) / rect.width * LEBAR - LEBAR / 2), y: Math.round(TINGGI / 2 - (cy - rect.top) / rect.height * TINGGI) };
  }
  render(jalan, dunia) {
    const ctx = this.ctx, s = this.s, W = this.kanvas.width, H = this.kanvas.height;
    const d = jalan ? jalan.dunia : dunia;
    const r = d.robot;
    // latar
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 0, W, H);
    ctx.lineWidth = 1;
    if (d.grid) {
      for (let x = -240; x <= 240; x += 20) {
        ctx.strokeStyle = x === 0 ? '#9AA9C7' : (x % 100 === 0 ? '#D3DCEC' : '#EEF2F8');
        ctx.lineWidth = x === 0 ? 1.5 : 1;
        ctx.beginPath(); ctx.moveTo(this.px(x), 0); ctx.lineTo(this.px(x), H); ctx.stroke();
      }
      for (let y = -180; y <= 180; y += 20) {
        ctx.strokeStyle = y === 0 ? '#9AA9C7' : (y % 100 === 0 ? '#D3DCEC' : '#EEF2F8');
        ctx.lineWidth = y === 0 ? 1.5 : 1;
        ctx.beginPath(); ctx.moveTo(0, this.py(y)); ctx.lineTo(W, this.py(y)); ctx.stroke();
      }
      ctx.fillStyle = '#7C8AA5'; ctx.font = `${Math.round(9 * s)}px Nunito, sans-serif`;
      for (let x = -200; x <= 200; x += 100) if (x) ctx.fillText(String(x), this.px(x) + 2 * s, this.py(0) - 3 * s);
      for (let y = -100; y <= 100; y += 100) if (y) ctx.fillText(String(y), this.px(0) + 3 * s, this.py(y) - 2 * s);
    } else {
      ctx.fillStyle = '#F6F9FF'; ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = '#E8EEF9';
      for (let x = -220; x <= 220; x += 40) for (let y = -160; y <= 160; y += 40) { ctx.beginPath(); ctx.arc(this.px(x), this.py(y), 1.4 * s, 0, Math.PI * 2); ctx.fill(); }
    }
    // tembok
    d.tembok.forEach(w => {
      const x = this.px(w.x - w.w / 2), y = this.py(w.y + w.h / 2), ww = w.w * s, hh = w.h * s;
      ctx.fillStyle = w.kena > 0 ? '#E63946' : '#8D6E63';
      ctx.fillRect(x, y, ww, hh);
      ctx.strokeStyle = w.kena > 0 ? '#9B1C24' : '#5D4037'; ctx.lineWidth = 2 * s; ctx.strokeRect(x, y, ww, hh);
      ctx.strokeStyle = 'rgba(255,255,255,.25)'; ctx.lineWidth = 1 * s;
      for (let yy = y + 10 * s; yy < y + hh; yy += 10 * s) { ctx.beginPath(); ctx.moveTo(x, yy); ctx.lineTo(x + ww, yy); ctx.stroke(); }
    });
    // finis
    if (d.finis) {
      const fx = this.px(d.finis.x), fy = this.py(d.finis.y);
      ctx.fillStyle = 'rgba(22,163,74,.12)'; ctx.beginPath(); ctx.arc(fx, fy, 18 * s, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#374151'; ctx.lineWidth = 2.5 * s;
      ctx.beginPath(); ctx.moveTo(fx - 6 * s, fy + 14 * s); ctx.lineTo(fx - 6 * s, fy - 16 * s); ctx.stroke();
      for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) {
        ctx.fillStyle = (i + j) % 2 ? '#111827' : '#FFFFFF';
        ctx.fillRect(fx - 5 * s + i * 6 * s, fy - 16 * s + j * 5 * s, 6 * s, 5 * s);
      }
      ctx.strokeStyle = '#111827'; ctx.lineWidth = 1; ctx.strokeRect(fx - 5 * s, fy - 16 * s, 18 * s, 10 * s);
    }
    // gambar pena
    const segs = jalan ? jalan.segmen : [];
    if (this.penaJalan !== jalan || (jalan && jalan.hapusPena) || segs.length < this.penaDigambar) {
      this.pena.getContext('2d').clearRect(0, 0, this.pena.width, this.pena.height);
      this.penaDigambar = 0; this.penaJalan = jalan; if (jalan) jalan.hapusPena = false;
    }
    if (segs.length > this.penaDigambar) {
      const pc = this.pena.getContext('2d'); pc.lineCap = 'round'; pc.lineJoin = 'round';
      for (let i = this.penaDigambar; i < segs.length; i++) {
        const g = segs[i];
        pc.strokeStyle = g[4]; pc.lineWidth = g[5] * s;
        pc.beginPath(); pc.moveTo(this.px(g[0]), this.py(g[1])); pc.lineTo(this.px(g[2]), this.py(g[3])); pc.stroke();
      }
      this.penaDigambar = segs.length;
    }
    ctx.drawImage(this.pena, 0, 0);
    // bintang
    d.bintang.forEach(b => {
      const x = this.px(b.x), y = this.py(b.y);
      if (!b.dapat) {
        ctx.lineWidth = 2 * s; gambarBintang(ctx, x, y, R_BINTANG * s, '#FFC83D', '#E39B00');
      } else {
        ctx.lineWidth = 1.5 * s; ctx.setLineDash([3 * s, 3 * s]);
        gambarBintang(ctx, x, y, R_BINTANG * s, null, 'rgba(227,155,0,.45)'); ctx.setLineDash([]);
        if (b.t < 1) {
          ctx.globalAlpha = 1 - b.t;
          gambarBintang(ctx, x, y - b.t * 24 * s, R_BINTANG * s * (1 + b.t), '#FFE28A', null);
          ctx.globalAlpha = 1;
        }
      }
    });
    // robot
    if (r.tampil) {
      ctx.save();
      ctx.translate(this.px(r.x), this.py(r.y));
      if (r.gaya === 'semua') ctx.rotate((r.arah - 90) * Math.PI / 180);
      else if (r.gaya === 'kirikanan' && r.arah < 0) ctx.scale(-1, 1);
      gambarBito(ctx, r.kostum, s * r.ukuran / 100);
      ctx.restore();
    }
    // balon kata
    if (r.bicara && r.tampil !== false) this._balon(r);
    // sorot langkah
  }
  _balon(r) {
    const ctx = this.ctx, s = this.s;
    const fs = 12 * s;
    ctx.font = `700 ${fs}px Nunito, "Segoe UI", sans-serif`;
    const maxW = 170 * s;
    const kata = r.bicara.teks.split(/\s+/);
    const baris = []; let cur = '';
    kata.forEach(w => {
      const coba = cur ? cur + ' ' + w : w;
      if (ctx.measureText(coba).width > maxW && cur) { baris.push(cur); cur = w; } else cur = coba;
    });
    if (cur) baris.push(cur);
    if (baris.length > 5) { baris.length = 5; baris[4] += '…'; }
    const lebar = Math.min(maxW, Math.max.apply(null, baris.map(b => ctx.measureText(b).width))) + 18 * s;
    const tinggi = baris.length * fs * 1.25 + 12 * s;
    const rx = this.px(r.x), ry = this.py(r.y);
    let bx = rx + 14 * s, by = ry - 30 * s * r.ukuran / 100 - tinggi;
    let kiri = false;
    if (bx + lebar > this.kanvas.width - 4) { bx = rx - 14 * s - lebar; kiri = true; }
    if (by < 4) by = 4; if (bx < 4) bx = 4;
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#B5BFD3'; ctx.lineWidth = 2 * s;
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(bx, by, lebar, tinggi, 12 * s); else ctx.rect(bx, by, lebar, tinggi);
    ctx.fill(); ctx.stroke();
    if (r.bicara.pikir) {
      [[0.3, 5], [0.55, 3.5]].forEach(([p, rr], i) => {
        const cx = (kiri ? bx + lebar - 18 * s : bx + 18 * s) + (kiri ? 1 : -1) * i * 8 * s, cy = by + tinggi + (6 + i * 8) * s;
        ctx.beginPath(); ctx.arc(cx, cy, rr * s, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      });
    } else {
      const ex = kiri ? bx + lebar - 22 * s : bx + 18 * s;
      ctx.beginPath(); ctx.moveTo(ex, by + tinggi - 1); ctx.lineTo(ex + (kiri ? 10 : -6) * s, by + tinggi + 10 * s); ctx.lineTo(ex + (kiri ? -4 : 10) * s, by + tinggi - 1);
      ctx.fill(); ctx.stroke();
      ctx.fillRect(ex - 6 * s, by + tinggi - 4 * s, 18 * s, 4 * s);
    }
    ctx.fillStyle = '#2B3245';
    baris.forEach((b, i) => ctx.fillText(b, bx + 9 * s, by + 6 * s + fs + i * fs * 1.25 - 2 * s));
  }
}

/* ---------- Pemeriksa misi ---------- */
const NAMA_BLOK = {
  lb_bendera: 'ketika 🏁 diklik', lb_ulangi: 'ulangi … kali', lb_selamanya: 'selamanya', lb_jika: 'jika … maka',
  lb_jika_lain: 'jika … maka … lainnya', lb_ulangi_sampai: 'ulangi sampai', lb_tunggu: 'tunggu … detik',
  lb_tunggu_sampai: 'tunggu sampai', lb_pena_turun: 'pena turun', lb_var_atur: 'atur variabel', lb_var_ubah: 'ubah variabel',
  lb_tanya: 'tanya … dan tunggu', lb_daftar_tambah: 'tambahkan … ke daftar', lb_daftar_item: 'item ke … dari daftar',
  lb_pergi: 'pergi ke x: y:', lb_luncur: 'meluncur', lb_tombol: 'ketika tombol … ditekan', lb_kostum_lanjut: 'kostum berikutnya',
  lb_menyentuh: 'menyentuh …?', lb_sisa: 'sisa bagi', lb_huruf: 'huruf ke … dari', lb_panjang: 'panjang …',
  procedures_defnoreturn: 'definisikan (Blok Saya)', procedures_callnoreturn: 'blok buatanmu', lb_dan: 'dan', lb_atau: 'atau',
  lb_daftar_kosong: 'hapus semua isi daftar', lb_katakan: 'katakan', lb_gerak: 'gerak … langkah'
};

function norm(s) { return teks(s).toLowerCase().replace(/[.,!?;:'"“”‘’]/g, '').replace(/\s+/g, ' ').trim(); }
function angkaTerakhir(s) { const m = teks(s).replace(/(\d),(\d)/g, '$1.$2').match(/-?\d+(\.\d+)?/g); return m ? Number(m[m.length - 1]) : null; }
function samaTeks(dikatakan, harap) {
  if (angkaValid(harap)) {
    if (angkaValid(dikatakan)) return Math.abs(num(dikatakan) - num(harap)) < 1e-6;
    const n = angkaTerakhir(dikatakan); return n !== null && Math.abs(n - num(harap)) < 1e-6 && /\d/.test(dikatakan);
  }
  return norm(dikatakan) === norm(harap);
}
function daftarPesan(h) { return h.pesan.filter(p => !p.pikir || true).map(p => p.teks); }
function tampilkanList(a) { return a.length ? a.map(x => '“' + x + '”').join(', ') : '(tidak ada)'; }

/* kura-kura acuan untuk menggambar bentuk */
function kuraKura(robot, fn, cermin) {
  const t = { x: robot.x, y: robot.y, arah: robot.arah === undefined ? 90 : robot.arah, pena: true, seg: [] };
  const api = {
    maju(n) { const a = t.arah * Math.PI / 180, x2 = t.x + n * Math.sin(a), y2 = t.y + n * Math.cos(a); if (t.pena) t.seg.push([t.x, t.y, x2, y2]); t.x = x2; t.y = y2; },
    kanan(d) { t.arah += cermin ? -d : d; }, kiri(d) { t.arah += cermin ? d : -d; },
    naik() { t.pena = false; }, turun() { t.pena = true; },
    ke(x, y) { if (t.pena) t.seg.push([t.x, t.y, x, y]); t.x = x; t.y = y; }
  };
  fn(api);
  return t.seg;
}
function sampel(segs, step) {
  const pts = [];
  segs.forEach(g => {
    const L = Math.hypot(g[2] - g[0], g[3] - g[1]), n = Math.max(1, Math.ceil(L / step));
    for (let i = 0; i <= n; i++) pts.push([g[0] + (g[2] - g[0]) * i / n, g[1] + (g[3] - g[1]) * i / n]);
  });
  return pts;
}
function tercakup(pts, segs, tol) {
  let gagal = 0;
  pts.forEach(p => { if (!segs.some(g => jarakTitikSegmen(p[0], p[1], g[0], g[1], g[2], g[3]) <= tol)) gagal++; });
  return gagal;
}
function cocokGambar(digambar, acuan) {
  if (!digambar.length) return { ok: false, pesan: 'Belum ada garis yang digambar. Jangan lupa “pena turun”.' };
  const a = tercakup(sampel(acuan, 4), digambar, 4.5);
  const b = tercakup(sampel(digambar, 4), acuan, 4.5);
  if (a === 0 && b === 0) return { ok: true };
  if (a > 0 && b === 0) return { ok: false, pesan: 'Gambarnya belum lengkap — ada bagian yang belum tergambar.' };
  if (b > 0 && a === 0) return { ok: false, pesan: 'Ada garis tambahan yang tidak seharusnya ada.' };
  return { ok: false, pesan: 'Gambarnya belum sesuai dengan bentuk yang diminta.' };
}
/* gabungkan garis segaris yang bertumpuk/bersambung menjadi satu sisi */
function sisiUnik(segs) {
  let L = segs.filter(g => Math.hypot(g[2] - g[0], g[3] - g[1]) > 0.5).map(g => [g[0], g[1], g[2], g[3]]);
  let ubah = true;
  while (ubah) {
    ubah = false;
    outer: for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
      const a = L[i], b = L[j];
      const dx = a[2] - a[0], dy = a[3] - a[1], la = Math.hypot(dx, dy);
      const ux = dx / la, uy = dy / la;
      const jarak = (px, py) => Math.abs((px - a[0]) * uy - (py - a[1]) * ux);
      if (jarak(b[0], b[1]) > 1.5 || jarak(b[2], b[3]) > 1.5) continue;
      const pr = (px, py) => (px - a[0]) * ux + (py - a[1]) * uy;
      const ta = [0, la], tb = [pr(b[0], b[1]), pr(b[2], b[3])].sort((p, q) => p - q);
      if (tb[0] > ta[1] + 1.5 || tb[1] < ta[0] - 1.5) continue;
      const lo = Math.min(ta[0], tb[0]), hi = Math.max(ta[1], tb[1]);
      L[i] = [a[0] + ux * lo, a[1] + uy * lo, a[0] + ux * hi, a[1] + uy * hi];
      L.splice(j, 1); ubah = true; break outer;
    }
  }
  return L;
}
function cekPoligon(segs, n, panjang) {
  if (!segs.length) return 'Belum ada garis yang digambar. Jangan lupa “pena turun”.';
  const S = sisiUnik(segs);
  if (S.length !== n) return `Gambarmu punya ${S.length} sisi, seharusnya ${n} sisi.`;
  for (const g of S) {
    const l = Math.hypot(g[2] - g[0], g[3] - g[1]);
    if (Math.abs(l - panjang) > 3) return `Ada sisi yang panjangnya ${Math.round(l)} langkah, seharusnya ${panjang}.`;
  }
  // tertutup: tiap titik sudut dipakai tepat 2 sisi
  const titik = [];
  S.forEach(g => { titik.push([g[0], g[1]]); titik.push([g[2], g[3]]); });
  for (const p of titik) {
    const c = titik.filter(q => Math.hypot(q[0] - p[0], q[1] - p[1]) < 3).length;
    if (c !== 2) return 'Bentuknya belum tertutup rapat — ujung garis belum bertemu.';
  }
  return null;
}

function cekHarap(harap, h, ctx) {
  if (h.error) return h.error;
  if (h.tanyaHabis) return 'Program bertanya lebih banyak dari yang diperlukan.';
  if (harap.selesai !== false && h.habisWaktu) return 'Programnya tidak berhenti-berhenti (mungkin perulangan tanpa akhir).';
  const pesan = daftarPesan(h);
  if (harap.semuaBintang && h.bintangDapat < h.bintangTotal) return `Baru ${h.bintangDapat} dari ${h.bintangTotal} bintang yang terkumpul.`;
  if (harap.finis && !(h.pernahFinis || h.menyentuhAkhir.finis)) return 'Bito belum sampai di bendera finis.';
  if (harap.tanpaTabrak && h.tabrak) return 'Bito menabrak tembok.';
  if (harap.menyentuhTembok && !h.menyentuhAkhir.tembok) return 'Di akhir program, Bito seharusnya sedang menyentuh tembok.';
  if (harap.posisi) {
    const p = harap.posisi, tol = p.tol === undefined ? 3 : p.tol;
    if (Math.abs(h.robot.x - p.x) > tol || Math.abs(h.robot.y - p.y) > tol)
      return `Posisi akhir Bito (x: ${Math.round(h.robot.x)}, y: ${Math.round(h.robot.y)}), seharusnya (x: ${p.x}, y: ${p.y}).`;
  }
  if (harap.x !== undefined && Math.abs(h.robot.x - harap.x) > (harap.tol || 3)) return `Posisi x akhir Bito ${Math.round(h.robot.x)}, seharusnya ${harap.x}.`;
  if (harap.katakan) {
    const k = harap.katakan, akhir = pesan.slice(-k.length);
    const ok = akhir.length === k.length && k.every((x, i) => samaTeks(akhir[i], x));
    if (!ok) return `Bito mengatakan ${tampilkanList(pesan.slice(-Math.max(k.length, 1) - 2))}. Seharusnya ${tampilkanList(k.map(teks))}.`;
  }
  if (harap.akhir !== undefined) {
    const last = pesan[pesan.length - 1];
    if (last === undefined) return `Bito belum mengatakan apa pun. Seharusnya “${harap.akhir}”${ctx.ket ? ' ' + ctx.ket : ''}.`;
    if (!samaTeks(last, harap.akhir)) return `Bito mengatakan “${last}”${ctx.ket ? ' ' + ctx.ket : ''}, seharusnya “${harap.akhir}”.`;
  }
  if (harap.tidakKatakan) {
    const x = pesan.find(p => samaTeks(p, harap.tidakKatakan));
    if (x) return `Bito tidak seharusnya mengatakan “${harap.tidakKatakan}”${ctx.ket ? ' ' + ctx.ket : ''}.`;
  }
  if (harap.var) {
    for (const n in harap.var) {
      if (!(n in h.V)) return `Variabel “${n}” belum ada. Buat variabel dengan nama “${n}”.`;
      if (!banding(h.V[n], 'eq', harap.var[n])) return `Nilai variabel “${n}” adalah ${teks(h.V[n])}, seharusnya ${harap.var[n]}.`;
    }
  }
  if (harap.gambar) {
    const robot0 = ctx.robot0;
    const segs = h.segmen.map(g => g.slice(0, 4));
    const r1 = cocokGambar(segs, kuraKura(robot0, harap.gambar, false));
    if (!r1.ok) {
      const r2 = cocokGambar(segs, kuraKura(robot0, harap.gambar, true));
      if (!r2.ok) return r1.pesan;
    }
  }
  if (harap.poligon) {
    const e = cekPoligon(h.segmen.map(g => g.slice(0, 4)), harap.poligon.sisi, harap.poligon.panjang);
    if (e) return e;
  }
  if (harap.waktuMin && h.waktu < harap.waktuMin) return `Program selesai terlalu cepat (${h.waktu.toFixed(1)} detik). Gunakan blok tunggu agar gerakannya terlihat.`;
  if (harap.kostumGanti && h.kostumGanti < harap.kostumGanti) return `Kostum Bito baru berganti ${h.kostumGanti} kali, seharusnya minimal ${harap.kostumGanti} kali.`;
  if (harap.nada) {
    const ok = harap.nada.length === h.nada.length && harap.nada.every((m, i) => m === h.nada[i]);
    if (!ok) return 'Urutan nada yang dimainkan belum sesuai.';
  }
  if (harap.custom) { const e = harap.custom(h, ctx); if (e) return e; }
  return null;
}

function acakVar(kompil, ws, bersih) {
  const V = {}, D = {};
  LB.varsOfType(ws, '').forEach(v => { V[v.getName()] = bersih ? 0 : 3 + Math.floor(Math.random() * 90); });
  LB.varsOfType(ws, 'daftar').forEach(v => { D[v.getName()] = bersih ? [] : ['lama1', 'lama2']; });
  return { V, D };
}

function jalankanUji(kompil, item, tes, ws, bersih) {
  const dunia = Object.assign({}, item.dunia || {}, tes.dunia || {});
  const sv = acakVar(kompil, ws, bersih);
  const j = new Jalan({ kompil, dunia, mode: 'uji', V: sv.V, D: sv.D, masukan: tes.masukan, tombol: tes.tombol, durasi: tes.durasi || item.durasi || 40, tungguDurasi: !!tes.durasi });
  return j.jalankanSampaiSelesai();
}

function namaBlok(t) {
  if (NAMA_BLOK[t]) return NAMA_BLOK[t];
  const d = LB.DEF_MAP[t]; return d ? d.message0.replace(/%\d/g, '…').replace(/\s+/g, ' ').trim() : t;
}

function periksa(item, kompil, ws) {
  if (kompil.error) return { lulus: false, tes: [], pesan: kompil.error };
  const syarat = [];
  if (item.wajib) item.wajib.forEach(t => { if (!kompil.pakai.has(t)) syarat.push(`Misi ini harus memakai blok “${namaBlok(t)}”.`); });
  if (item.wajibSalah && !item.wajibSalah.some(g => g.every(t => kompil.pakai.has(t)))) {
    syarat.push('Misi ini harus memakai ' + item.wajibSalah.map(g => g.map(t => '“' + namaBlok(t) + '”').join(' + ')).join(' atau ') + '.');
  }
  if (item.bersarang && !kompil.bersarang) syarat.push('Misi ini harus memakai perulangan di dalam perulangan (bersarang).');
  if (item.blokSaya) {
    const p = kompil.procs.filter(x => x.params >= item.blokSaya.masukan);
    if (!p.length) syarat.push(`Buat blok sendiri (Blok Saya) dengan minimal ${item.blokSaya.masukan} masukan.`);
    else if (!kompil.pakai.has('procedures_callnoreturn')) syarat.push('Blok buatanmu sudah didefinisikan, tetapi belum dipakai (dipanggil).');
  }
  if (!kompil.skrip.some(s => s.jenis === 'bendera') && !(item.uji || []).some(t => t.tombol)) {
    syarat.push('Belum ada blok “ketika 🏁 diklik” yang tersambung, jadi programmu tidak berjalan.');
  }
  const hasilTes = [];
  (item.uji || [{ harap: item.harap }]).forEach((tes, i) => {
    const robot0 = Object.assign({ x: 0, y: 0, arah: 90 }, (Object.assign({}, item.dunia || {}, tes.dunia || {})).robot || {});
    const ctx = { robot0, ket: tes.masukan && tes.masukan.length ? `untuk masukan ${tes.masukan.map(m => '“' + m + '”').join(', ')}` : '' };
    const h = jalankanUji(kompil, item, tes, ws, false);
    let e = cekHarap(tes.harap || {}, h, ctx);
    if (e && (LB.varsOfType(ws, '').length || LB.varsOfType(ws, 'daftar').length)) {
      const h2 = jalankanUji(kompil, item, tes, ws, true);
      if (!cekHarap(tes.harap || {}, h2, ctx)) e = 'Program hanya benar jika dijalankan pertama kali. Atur nilai awal variabel (misalnya “atur … ke 0”) atau kosongkan daftar di awal program.';
    }
    hasilTes.push({ nama: tes.nama || `Tes ${i + 1}`, ok: !e, pesan: e, ket: tes.ket || ctx.ket });
  });
  const lulusTes = hasilTes.every(t => t.ok);
  return { lulus: lulusTes && !syarat.length, tes: hasilTes, syarat, jumlahBlok: kompil.jumlah };
}

window.LB = window.LB || {};
Object.assign(window.LB, { Jalan, Panggung, periksa, salinDunia, gambarBito, gambarBintang, bunyi, audio, teks, num, FPS, kuraKura, cekPoligon, sisiUnik, cocokGambar });
})();
