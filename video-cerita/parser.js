/* Video Cerita v1.0.0 - parser.js (bagian 1): menemukan tokoh dan penanda dialog dari cerita biasa.
   Berbasis aturan (tanpa AI/API). Hasilnya selalu bisa diperbaiki di storyboard. */
(function (root) {
  'use strict';
  var D = root.CeritaData, C = (root.Cerita = root.Cerita || {});
  var VINV = D.VINV.split(' ').join('|'), VACT = D.VACT.split(' ').join('|');
  var ROLEWORDS = Object.keys(D.ROLES).join('|');
  var NAME = '(?:(?:Si|Sang)\\s+)?(?:(?:' + D.TITLE_RE + ')\\s+)?\\p{Lu}\\p{L}+|' + ROLEWORDS;
  var NB = '(?<![\\p{L}])', NA = '(?![\\p{L}])';
  var ADV = '(?:\\s+(?:sambil|dengan|sembari|dalam|penuh|setengah)\\s+[^,.;!?]*)?';
  var ADVERB = '(?:\\s+(?:pun|lalu|kemudian|segera|akhirnya))?';

  C.normalize = function (t) {
    return String(t || '').replace(/\r\n?/g, '\n').replace(/[“”«»„]/g, '"').replace(/[‘’]/g, "'").replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim();
  };
  var ABBR = /(?:\b(?:dr|prof|ir|drs|dra|hj|no|st|jl|sdr|mr|mrs|ny|tn|dll|dsb|tsb|yth|cth|hlm|vol|kh|pt|cv)|\b[A-Z])\.$/i;
  C.splitSentences = function (text) {
    var parts = text.split(/(?<=[.!?…])\s+(?=[\p{Lu}0-9"(])/u), out = [], buf = '';
    parts.forEach(function (p) { buf = buf ? buf + ' ' + p : p; if (ABBR.test(buf)) return; out.push(buf); buf = ''; });
    if (buf) out.push(buf);
    return out.map(function (s) { return s.trim(); }).filter(Boolean);
  };
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function wc(s) { return s.split(/\s+/).filter(Boolean).length; }

  // ubah teks nama/peran menjadi {name, kind} atau null bila bukan tokoh
  function canon(str) {
    var s = String(str || '').trim().replace(/^(?:Si|Sang)\s+/, ''), low = s.toLowerCase();
    if (!s) return null;
    if (D.ROLES[low]) return { name: D.ROLES[low][0], kind: D.ROLES[low][1] };
    var m = s.match(new RegExp('^(' + D.TITLE_RE + ')\\s+(\\p{Lu}\\p{L}+)$', 'u'));
    if (m) { var t = m[1].toLowerCase(); return { name: m[1] + ' ' + m[2], kind: D.TITLES[t] || null, bare: m[2] }; }
    if (!/^\p{Lu}/u.test(s) || /\s/.test(s)) return null;
    if (D.STOP.indexOf(low) >= 0) return null;
    return { name: s, kind: null };
  }
  C._canon = canon;

  /* ---------- daftar tokoh ---------- */
  function Registry() { this.list = []; this.byName = {}; }
  Registry.prototype.add = function (c, pos) {
    var key = c.name.toLowerCase(), e = this.byName[key];
    if (!e) {
      e = { id: 'c' + (this.list.length + 1), name: c.name, kind: c.kind || null, count: 0, first: pos == null ? 1e9 : pos, speaker: false, aliases: [c.name], bare: c.bare || null };
      this.list.push(e); this.byName[key] = e;
      if (c.bare) e.aliases.push(c.bare);
    }
    if (pos != null && pos < e.first) e.first = pos;
    if (!e.kind && c.kind) e.kind = c.kind;
    return e;
  };
  Registry.prototype.get = function (str) {
    var c = canon(str); if (!c) return null;
    var e = this.byName[c.name.toLowerCase()];
    if (!e && c.bare) { var b = this.byName[c.bare.toLowerCase()]; if (b) return b; }
    if (!e) { // nama polos yang ternyata bagian dari nama bergelar (mis. "Budi" -> "Pak Budi")
      var low = c.name.toLowerCase();
      for (var i = 0; i < this.list.length; i++) if (this.list[i].bare && this.list[i].bare.toLowerCase() === low) return this.list[i];
    }
    return e || null;
  };

  function guessKind(e, text) {
    if (e.kind) return e.kind;
    var low = (e.bare || e.name).toLowerCase(), male = D.MALE.indexOf(low) >= 0, female = D.FEMALE.indexOf(low) >= 0;
    var i = text.indexOf(e.name), win = i < 0 ? '' : text.slice(Math.max(0, i - 70), i + e.name.length + 90).toLowerCase();
    if (!male && !female) {
      if (/gadis|anak perempuan|putri|perempuan|cewek|bocah perempuan|kakak perempuan|adik perempuan/.test(win)) female = true;
      else if (/anak laki|laki-laki|pemuda|bocah laki|cowok|lelaki|kakak laki|adik laki/.test(win)) male = true;
    }
    if (male) return 'anak_l'; if (female) return 'anak_p';
    return null;
  }

  C._discover = function (text) {
    var reg = new Registry(), re, m, i;
    // 1. nama bergelar (Pak Budi, Bu Ani)
    re = new RegExp(NB + '(' + D.TITLE_RE + ')\\s+(\\p{Lu}\\p{L}+)', 'gu');
    while ((m = re.exec(text))) { var c = canon(m[0]); if (c && c.bare && D.STOP.indexOf(c.bare.toLowerCase()) < 0) { var e = reg.add(c, m.index); e.count++; } }
    // 2. kata kapital: nama kamus, atau muncul >= 2 kali dan minimal sekali di tengah kalimat
    var counts = {}, mid = {}, first = {};
    re = /\p{Lu}\p{L}+/gu;
    while ((m = re.exec(text))) {
      var w = m[0], low = w.toLowerCase();
      if (D.STOP.indexOf(low) >= 0 || D.ROLES[low]) continue;
      if (D.TITLE_RE.toLowerCase().split('|').indexOf(low) >= 0) continue;
      var before = text.slice(Math.max(0, m.index - 14), m.index);
      if (D.PLACE_PREP.test(before)) continue;
      var prevCh = text.slice(Math.max(0, m.index - 2), m.index), isMid = /[\p{L},]\s*$/u.test(prevCh);
      counts[w] = (counts[w] || 0) + 1; if (isMid) mid[w] = true; if (first[w] == null) first[w] = m.index;
    }
    Object.keys(counts).forEach(function (w) {
      var low = w.toLowerCase(), known = D.MALE.indexOf(low) >= 0 || D.FEMALE.indexOf(low) >= 0;
      if (known || (counts[w] >= 2 && mid[w])) { var e = reg.add({ name: w, kind: null }, first[w]); e.count += counts[w]; }
    });
    // 3. peran dan hewan (huruf kecil atau kapital)
    var rolesCI = Object.keys(D.ROLES).map(function (w) { return '[' + w.charAt(0).toUpperCase() + w.charAt(0) + ']' + w.slice(1); }).join('|');
    var rolesRe = new RegExp(NB + '(' + rolesCI + ')(?:nya|ku|mu)?' + NA + '(?!\\s+\\p{Lu})', 'gu'), rc = {};
    while ((m = rolesRe.exec(text))) { var k = m[1].toLowerCase(); if (!rc[k]) rc[k] = { n: 0, pos: m.index, cap: false }; rc[k].n++; if (/^\p{Lu}/u.test(m[1])) rc[k].cap = true; }
    Object.keys(rc).forEach(function (k) {
      var animal = D.ANIMAL_WORDS.indexOf(k) >= 0;
      if (animal || rc[k].n >= 2 || rc[k].cap) { var e = reg.add({ name: D.ROLES[k][0], kind: D.ROLES[k][1] }, rc[k].pos); e.count += rc[k].n; e.role = k; e.aliases.push(k); if (k === 'nenek') e.aliases.push('nek'); if (k === 'ibu') e.aliases.push('bu'); if (k === 'bapak') e.aliases.push('pak'); }
    });
    // 4. pembicara dari penanda dialog di seluruh teks
    var tagA = new RegExp(NB + '(?:' + VINV + ')\\s+(' + NAME + ')' + NA, 'gu'), tagB = new RegExp(NB + '(' + NAME + ')' + ADVERB + '\\s+(?:' + VACT + ')' + NA, 'gu');
    [tagA, tagB].forEach(function (rx) {
      while ((m = rx.exec(text))) { var c2 = canon(m[1]); if (!c2) continue; var e2 = reg.get(m[1]) || reg.add(c2, m.index); e2.speaker = true; e2.count++; }
    });
    // 4b. baris bergaya naskah: "Budi: Halo!" atau "Budi (marah): Pergi!"
    var rxLine = new RegExp('^((?:(?:' + D.TITLE_RE + ')\\s+)?\\p{Lu}\\p{L}+)\\s*(?:\\([^)]{1,40}\\))?\\s*:\\s*\\S', 'gmu');
    while ((m = rxLine.exec(text))) { if (/^(?:Narator|Narasi)$/i.test(m[1])) continue; var c3 = canon(m[1]); if (!c3) continue; var e3 = reg.get(m[1]) || reg.add(c3, m.index); e3.speaker = true; e3.count++; }
    // 5. jenis, urutan, dan alias
    var n = 0;
    reg.list.forEach(function (e) { e.kind = guessKind(e, text); });
    reg.list.sort(function (a, b) { return a.first - b.first; });
    reg.list = reg.list.filter(function (e, idx) { return idx < 8 || e.speaker; });
    reg.list.forEach(function (e, idx) {
      e.id = 'c' + (idx + 1);
      if (!e.kind) { e.kind = (n++ % 2 === 0) ? 'anak_l' : 'anak_p'; }
      if (e.role) { /* alias peran sudah ada */ } else if (D.ROLES[e.name.toLowerCase()]) e.aliases.push(e.name.toLowerCase());
    });
    // alias nama polos -> nama bergelar
    return reg;
  };

  // regex yang mencari semua penyebutan tokoh di sebuah kalimat
  C._mentionRe = function (reg) {
    var al = [], map = {};
    reg.list.forEach(function (e) { e.aliases.forEach(function (a) { var key = a.toLowerCase(); if (!map[key]) { map[key] = e.id; al.push(a); } }); });
    if (!al.length) return { re: null, map: map };
    al.sort(function (a, b) { return b.length - a.length; });
    return { re: new RegExp(NB + '(' + al.map(esc).join('|') + ')(?:nya|ku|mu)?' + NA, 'giu'), map: map };
  };
  C._mentions = function (mr, text) {
    var out = [], m; if (!mr.re) return out; mr.re.lastIndex = 0;
    while ((m = mr.re.exec(text))) { var id = mr.map[m[1].toLowerCase()]; if (id && out.indexOf(id) < 0) out.push(id); }
    return out;
  };

  /* ---------- penanda dialog ---------- */
  var rxAfterA = new RegExp('^(?:' + VINV + ')\\s+(' + NAME + ')' + NA + ADV, 'u');
  var rxAfterC = new RegExp('^(?:' + VINV + ')nya' + NA + ADV, 'u');
  var rxAfterB = new RegExp('^(' + NAME + ')' + ADVERB + '\\s+(?:' + VACT + ')' + NA + ADV, 'u');
  var rxAfterD = new RegExp('^(?:[Ii]a|[Dd]ia)' + ADVERB + '\\s+(?:' + VACT + ')' + NA + ADV, 'u');
  var rxBefore = new RegExp('(?:' + NB + '(' + NAME + ')' + ADVERB + '\\s+(?:' + VACT + ')|' + NB + '(?:[Ii]a|[Dd]ia)' + ADVERB + '\\s+(?:' + VACT + ')|' +
    NB + '(?:dan|lalu|kemudian)\\s+(?:' + VACT + ')|' + NB + '(?:' + VINV + ')\\s+(' + NAME + '))' + NA + ADV + '\\s*[,:]?\\s*$', 'u');

  // penanda setelah kutipan: kembalikan {name|null, text, rest}
  C._tagAfter = function (s) {
    var lead = s.match(/^[\s,.;:!?\-–—]*/)[0], r = s.slice(lead.length), m;
    if ((m = rxAfterA.exec(r))) return { name: m[1], text: m[0], rest: r.slice(m[0].length) };
    if ((m = rxAfterC.exec(r))) return { name: null, text: m[0], rest: r.slice(m[0].length) };
    if ((m = rxAfterB.exec(r))) return { name: m[1], text: m[0], rest: r.slice(m[0].length) };
    if ((m = rxAfterD.exec(r))) return { name: null, text: m[0], rest: r.slice(m[0].length) };
    return null;
  };
  // penanda sebelum kutipan: {name|null, text, head}
  C._tagBefore = function (s) {
    var m = rxBefore.exec(s); if (!m) return null;
    var name = m[1] || m[2] || null;
    return { name: name, text: m[0], head: s.slice(0, m.index) };
  };
})(typeof window !== 'undefined' ? window : globalThis);
