/* Susun Kalimat Mandarin v1.0.0 — pengolah kalimat:
   memotong kalimat per kata, membuat pinyin tiap potongan, mengacak, dan memeriksa jawaban.
   Butuh: lib/pinyin-pro.min.js (window.pinyinPro) dan lib/kamus-hsk.js (window.SK_KAMUS). */
(function (root) {
  'use strict';

  const PP = () => root.pinyinPro;

  /* ---------- kamus ---------- */
  let KAMUS = null; // Map kata -> pinyin per suku kata (array) atau null bila bacaannya lebih dari satu
  let LANJUT = null; // kata tingkat lanjut (HSK 7–9): tidak dipakai untuk memecah/menggabung
  function kamus() {
    if (KAMUS) return KAMUS;
    KAMUS = new Map(); LANJUT = new Set();
    const src = root.SK_KAMUS || '';
    for (let it of src.split(' ')) {
      if (!it) continue;
      let lanjut = false;
      if (it[0] === '~') { lanjut = true; it = it.slice(1); }
      const i = it.indexOf(':');
      const w = i < 0 ? it : it.slice(0, i);
      KAMUS.set(w, i < 0 ? null : it.slice(i + 1).split('_'));
      if (lanjut) LANJUT.add(w);
    }
    return KAMUS;
  }
  const adaKata = w => kamus().has(w);
  const kataDasar = w => kamus().has(w) && !LANJUT.has(w);

  /* ---------- jenis karakter ---------- */
  const reHan = /[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/;
  const isHan = c => reHan.test(c);
  const AKHIR = '。．.！!？?…~～';
  const TUTUP = '，,、；;：:”’」』》〉）)】]';
  const BUKA = '“‘「『《〈（(【[';
  const isPunct = c => AKHIR.includes(c) || TUTUP.includes(c) || BUKA.includes(c) || c === '"' || c === "'";
  const ANGKA = '零〇一二三四五六七八九十百千万亿两';
  const isAngka = w => w.length > 0 && [...w].every(c => ANGKA.includes(c) || /[0-9]/.test(c));
  const SATUAN = new Set('个本杯只张件条口位岁块点次天年月号分元斤瓶双家辆把节碗层遍种支门篇首份台座匹头棵朵套部场周'.split(''));
  // huruf "fungsi" yang dipisahkan dari gabungan yang tidak ada di kamus (mis. 我有 → 我 / 有)
  const FUNGSI = new Set('我你他她它您是有在的了吗呢吧很也都不没会想要去来说和跟给对把被就还又再才太真最更着过得地'.split(''));

  /* ---------- kalimat: pisahkan tanda baca akhir ---------- */
  function pisahAkhir(s) {
    s = String(s || '').replace(/\s+/g, ' ').trim();
    let akhir = '';
    while (s.length) {
      const c = s[s.length - 1];
      if (AKHIR.includes(c) || ((c === '”' || c === '’' || c === '"') && akhir === '' && AKHIR.includes(s[s.length - 2] || ''))) {
        akhir = c + akhir; s = s.slice(0, -1).trimEnd();
      } else break;
    }
    return { isi: s, akhir };
  }
  // teks pembanding: tanpa spasi dan tanpa tanda baca
  const inti = s => [...String(s || '')].filter(c => !/\s/.test(c) && !isPunct(c)).join('');

  /* ---------- pemotongan ---------- */
  // pecah teks menjadi unit dasar: deretan Han, deretan non-Han (huruf latin/angka), tanda baca
  function unit(s) {
    const out = [];
    let cur = '', jenis = '';
    const push = () => { if (cur) out.push({ t: cur, j: jenis }); cur = ''; jenis = ''; };
    for (const c of s) {
      if (/\s/.test(c)) { push(); out.push({ t: ' ', j: 's' }); continue; }
      const j = isPunct(c) ? 'p' : isHan(c) ? 'h' : 'l';
      if (j === 'p') { push(); out.push({ t: c, j: 'p' }); continue; }
      if (j !== jenis) push();
      jenis = j; cur += c;
    }
    push();
    return out;
  }

  // potong satu deretan Han per kata
  let SEG = null;
  function segmenter() {
    if (SEG !== null) return SEG;
    try { SEG = new Intl.Segmenter('zh', { granularity: 'word' }); } catch (e) { SEG = false; }
    return SEG;
  }
  function pecahKamus(w) { // DP: jumlah potongan paling sedikit memakai kata kamus + huruf tunggal
    const n = w.length, best = new Array(n + 1).fill(null);
    best[0] = [];
    for (let i = 0; i < n; i++) {
      if (!best[i]) continue;
      for (let L = Math.min(6, n - i); L >= 1; L--) {
        const sub = w.substr(i, L);
        if (L > 1 && !kataDasar(sub)) continue;
        const cand = best[i].concat([sub]);
        if (!best[i + L] || cand.length < best[i + L].length) best[i + L] = cand;
      }
    }
    return best[n];
  }
  function potongHan(run) {
    let segs;
    const S = segmenter();
    if (S) segs = [...S.segment(run)].map(x => x.segment);
    else segs = pecahKamus(run); // peramban lama: pakai kamus saja
    // 1) perbaiki tiap potongan yang tidak ada di kamus
    let toks = [];
    for (const s of segs) {
      if (s.length < 2 || adaKata(s)) { toks.push(s); continue; }
      const p = pecahKamus(s);
      const adaKataPanjang = p.some(x => x.length > 1);
      const adaFungsi = [...s].some(c => FUNGSI.has(c));
      if (adaKataPanjang) { toks.push(...p); continue; }
      if (adaFungsi) {
        // pisahkan huruf fungsi, sisanya tetap bergabung (mis. nama)
        let buf = '';
        for (const c of s) {
          if (FUNGSI.has(c)) { if (buf) toks.push(buf); buf = ''; toks.push(c); }
          else buf += c;
        }
        if (buf) toks.push(buf);
        continue;
      }
      toks.push(s); // nama/kata baru: biarkan utuh
    }
    // 2) gabungkan potongan bersebelahan yang membentuk kata kamus (mis. 图书 + 馆)
    for (let i = 0; i < toks.length; i++) {
      for (let k = 3; k >= 2; k--) {
        if (i + k > toks.length) continue;
        const parts = toks.slice(i, i + k);
        const w = parts.join('');
        if (w.length <= 6 && kataDasar(w)) {
          toks.splice(i, k, w); break;
        }
      }
    }
    // 3) pola A-不-A / A-没-A: 要 + 不要 → 要 / 不 / 要
    for (let i = 1; i < toks.length; i++) {
      const t = toks[i];
      if (t.length >= 2 && (t[0] === '不' || t[0] === '没') && toks[i - 1] === t.slice(1)) toks.splice(i, 1, t[0], t.slice(1));
    }
    // 4) gabungkan bilangan (二 + 十五 → 二十五) lalu bilangan + kata satuan (两 + 个 → 两个)
    const out = [];
    for (const t of toks) {
      const prev = out[out.length - 1];
      if (prev && isAngka(prev) && isAngka(t)) out[out.length - 1] = prev + t;
      else if (prev && isAngka(prev) && t.length === 1 && SATUAN.has(t)) out[out.length - 1] = prev + t;
      else out.push(t);
    }
    return out;
  }

  /** Potong isi kalimat (tanpa tanda baca akhir) menjadi potongan.
   *  mode: 'kata' (bawaan) | 'huruf'. Bila teks berisi spasi, spasi dipakai sebagai batas. */
  function potong(isi, mode) {
    isi = String(isi || '').replace(/\s+/g, ' ').trim();
    if (!isi) return [];
    const pakaiSpasi = / /.test(isi) && mode !== 'huruf';
    const us = unit(isi);
    const toks = [];
    let bukaTunda = '';
    let sambung = false; // dalam mode spasi: gabungkan unit sampai bertemu spasi
    const tambah = t => {
      if (bukaTunda) { t = bukaTunda + t; bukaTunda = ''; }
      if (sambung && toks.length) toks[toks.length - 1] += t; else toks.push(t);
      sambung = pakaiSpasi;
    };
    for (const u of us) {
      if (u.j === 's') { sambung = false; continue; }
      if (u.j === 'p') {
        if (BUKA.includes(u.t)) { bukaTunda += u.t; continue; }
        if (toks.length) toks[toks.length - 1] += u.t; else bukaTunda += u.t;
        continue;
      }
      if (u.j === 'l') { tambah(u.t); continue; }
      // Han
      if (pakaiSpasi) { tambah(u.t); continue; }
      const parts = mode === 'huruf' ? [...u.t] : potongHan(u.t);
      for (const p of parts) { tambah(p); sambung = false; }
    }
    if (bukaTunda && toks.length) toks[toks.length - 1] += bukaTunda;
    return toks.filter(Boolean);
  }

  /* ---------- pinyin ---------- */
  const NADA = { a: 'āáǎàa', e: 'ēéěèe', i: 'īíǐìi', o: 'ōóǒòo', u: 'ūúǔùu', 'ü': 'ǖǘǚǜü' };
  function sukuAngka(s, n) { // ni3 → nǐ
    s = s.toLowerCase().replace(/u:|v/g, 'ü');
    n = +n;
    if (!n || n === 5) return s;
    let idx = -1;
    if (s.includes('a')) idx = s.indexOf('a');
    else if (s.includes('e')) idx = s.indexOf('e');
    else if (s.includes('ou')) idx = s.indexOf('o');
    else {
      for (let i = s.length - 1; i >= 0; i--) if ('aeiouü'.includes(s[i])) { idx = i; break; }
    }
    if (idx < 0) return s;
    const v = s[idx];
    return s.slice(0, idx) + NADA[v][n - 1] + s.slice(idx + 1);
  }
  /** ubah pinyin berangka (wo3 xi3huan5) menjadi bertanda nada (wǒ xǐhuan) */
  function angkaKeNada(t) {
    return String(t || '').replace(/([a-zü:]+?)([1-5])/gi, (m, s, n) => {
      const out = sukuAngka(s, n);
      return /^[A-Z]/.test(s) ? out.charAt(0).toUpperCase() + out.slice(1) : out;
    });
  }
  const PUNCT_LATIN = { '，': ',', '、': ',', '；': ';', '：': ':', '。': '.', '．': '.', '！': '!', '？': '?', '“': '"', '”': '"', '‘': "'", '’': "'", '「': '"', '」': '"', '『': '"', '』': '"', '《': '«', '》': '»', '（': '(', '）': ')', '…': '…', '～': '~' };
  const tanpaNada = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  function gabungSuku(sukus) { // [xǐ, huan] → xǐhuan ; [nǚ, ér] → nǚ'ér
    let out = '';
    sukus.forEach((s, i) => {
      if (!s) return;
      if (i > 0 && out && /^[aoe]/.test(tanpaNada(s)) && s !== 'r') out += "'";
      out += s;
    });
    return out;
  }

  /** pinyin untuk setiap potongan, memperhitungkan konteks kalimat (nada 一/不, polifon). */
  function pinyinPotongan(toks) {
    const pp = PP();
    const gabung = toks.join('');
    let perHuruf = [];
    try { perHuruf = pp ? pp.pinyin(gabung, { type: 'all' }) : []; } catch (e) { perHuruf = []; }
    // perHuruf sejajar per karakter (kode unit). Bangun indeks per karakter.
    let pos = 0;
    const hasil = [];
    for (const tk of toks) {
      const chars = [...tk];
      const ppTk = [];
      for (const c of chars) {
        const it = perHuruf[pos] || {};
        ppTk.push({ c, py: it.isZh ? it.pinyin : '' });
        pos += 1;
      }
      // kata kamus (tanpa tanda baca) → pakai pinyin baku, kecuali 一/不 (ikut konteks)
      const hanSaja = ppTk.filter(x => isHan(x.c)).map(x => x.c).join('');
      const baku = kamus().get(hanSaja);
      if (baku && baku.length === hanSaja.length) {
        let k = 0;
        for (const x of ppTk) {
          if (!isHan(x.c)) continue;
          if (x.c !== '一' && x.c !== '不') x.py = baku[k];
          k++;
        }
      } else if (hanSaja.length > 1 && hanSaja.endsWith('儿') && !/^(女|婴|幼|孤|男|胎|健|宠|少|新生|混血)儿$/.test(hanSaja)) {
        const last = [...ppTk].reverse().find(x => x.c === '儿');
        if (last) last.py = 'r';
      }
      // bilangan + kata satuan ditulis terpisah: 两个 → liǎng gè
      const satuan = !baku && hanSaja.length > 1 && SATUAN.has(hanSaja.slice(-1)) && isAngka(hanSaja.slice(0, -1));
      // susun teks pinyin potongan
      let teks = '', suku = [];
      const flush = () => { if (suku.length) { teks += gabungSuku(suku); suku = []; } };
      let hke = 0;
      for (const x of ppTk) {
        if (isHan(x.c)) {
          hke++;
          if (satuan && hke === hanSaja.length) { flush(); teks += ' '; }
          suku.push(x.py || x.c); continue;
        }
        flush();
        teks += PUNCT_LATIN[x.c] !== undefined ? PUNCT_LATIN[x.c] : x.c;
      }
      flush();
      hasil.push(teks);
    }
    return hasil;
  }
  /** pinyin satu kalimat utuh untuk ditampilkan: huruf awal kapital + tanda baca akhir */
  function pinyinKalimat(pys, akhir) {
    let s = pys.filter(Boolean).join(' ');
    s = s.charAt(0).toUpperCase() + s.slice(1);
    const a = [...(akhir || '')].map(c => PUNCT_LATIN[c] !== undefined ? PUNCT_LATIN[c] : c).join('');
    return s + a;
  }

  /* ---------- kalimat lengkap ---------- */
  /** buat data kalimat dari teks hanzi guru */
  function siapkan(hz, mode) {
    const { isi, akhir } = pisahAkhir(hz);
    const t = potong(isi, mode || 'kata');
    return { hz: isi.replace(/ /g, '') + akhir, t, p: pinyinPotongan(t), e: akhir };
  }

  /* ---------- acak & periksa ---------- */
  function semuaJawaban(k) {
    const set = new Set([inti(k.t.join(''))]);
    (k.alt || []).forEach(a => { const x = inti(a); if (x) set.add(x); });
    return set;
  }
  function benar(urutanTeks, k) { return semuaJawaban(k).has(inti(urutanTeks.join(''))); }
  /** urutan acak indeks potongan yang dijamin bukan jawaban benar (bila memungkinkan) */
  function acak(k, rnd) {
    rnd = rnd || Math.random;
    const n = k.t.length, idx = [...Array(n).keys()];
    if (n < 2) return idx;
    const beda = new Set(k.t).size > 1;
    for (let coba = 0; coba < 60; coba++) {
      for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
      if (!beda) break;
      if (!benar(idx.map(i => k.t[i]), k)) break;
    }
    return idx;
  }
  /** jumlah potongan yang sudah di posisi benar (dibandingkan dengan jawaban yang paling mirip) */
  function posisiBenar(urutanTeks, k) {
    const kandidat = [k.t.slice()];
    (k.alt || []).forEach(a => { const s = susunDari(a, k.t); if (s) kandidat.push(s); });
    let best = null;
    for (const c of kandidat) {
      const tanda = urutanTeks.map((t, i) => inti(t) === inti(c[i] || ''));
      const n = tanda.filter(Boolean).length;
      if (!best || n > best.n) best = { n, tanda, kunci: c };
    }
    return best;
  }
  /** coba susun teks alternatif dari potongan yang ada (untuk petunjuk & pengecekan guru) */
  function susunDari(teks, toks) {
    const target = inti(teks);
    const sisa = toks.map((t, i) => ({ t, i, k: inti(t) }));
    const hasil = [];
    const cari = (pos, pakai) => {
      if (pos === target.length) return pakai.length === toks.length;
      for (let j = 0; j < sisa.length; j++) {
        const s = sisa[j];
        if (s.pakai || !s.k || !target.startsWith(s.k, pos)) continue;
        s.pakai = true; pakai.push(s.t);
        if (cari(pos + s.k.length, pakai)) return true;
        s.pakai = false; pakai.pop();
      }
      return false;
    };
    const ok = cari(0, hasil);
    return ok ? hasil : null;
  }

  const api = { pisahAkhir, potong, pinyinPotongan, pinyinKalimat, siapkan, acak, benar, posisiBenar, susunDari, inti, angkaKeNada, isHan, adaKata };
  root.SKOlah = api;
  if (typeof module === 'object' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
