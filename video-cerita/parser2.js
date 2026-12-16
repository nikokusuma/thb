/* Video Cerita v2.0.0 - parser2.js (bagian 2): memecah cerita menjadi adegan dan baris (narasi/dialog) lengkap dengan emosi */
(function (root) {
  'use strict';
  var D = root.CeritaData, C = root.Cerita;
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function wc(s) { return s.split(/\s+/).filter(Boolean).length; }

  // kata kunci yang lebih panjang dihitung lebih dulu, dan bagian teks yang sudah cocok tidak dihitung lagi
  // (mis. "taman bermain" tidak ikut menambah "taman", "depan rumah" tidak ikut menambah "rumah")
  var kwCache = {}, PREP = '(?:di|ke|dari|menuju|tiba di|sampai di|masuk ke|memasuki|dalam|tengah|tepi|pinggir|dekat|seberang)';
  var PREP_END = new RegExp('(?:^|[^\\p{L}])' + PREP + '\\s+(?:(?!balik)\\p{L}+\\s+)?$', 'iu');
  function scoreAll(map, text, usePrep) {
    var all = [], taken = [], score = {}, last = {};
    Object.keys(map).forEach(function (k) { map[k].forEach(function (kw) { all.push([k, kw]); }); });
    all.sort(function (a, b) { return b[1].length - a[1].length; });
    function free(s, e) { for (var i = 0; i < taken.length; i++) if (s < taken[i][1] && e > taken[i][0]) return false; return true; }
    all.forEach(function (p) {
      var re = kwCache[p[1]] || (kwCache[p[1]] = new RegExp('(?<![\\p{L}])' + esc(p[1]), 'giu')), m; re.lastIndex = 0;
      while ((m = re.exec(text))) {
        var s = m.index, e = s + m[0].length; if (!free(s, e)) continue; taken.push([s, e]);
        score[p[0]] = (score[p[0]] || 0) + 1; if (last[p[0]] == null || s > last[p[0]]) last[p[0]] = s;
        if (usePrep && PREP_END.test(text.slice(Math.max(0, s - 40), s))) score[p[0]]++;   // "di tepi sungai" bernilai dobel
      }
    });
    var best = null, bs = 0, bp = -1;
    Object.keys(score).forEach(function (k) { if (score[k] > bs || (score[k] === bs && last[k] > bp)) { best = k; bs = score[k]; bp = last[k]; } });
    return { key: best, score: bs };
  }
  function detect(map, text) { return scoreAll(map, text, false).key; }
  function detectScored(map, text) { return scoreAll(map, text, true); }
  C.detectSetting = function (t) { return detect(D.SETTING_KW, t.replace(/"[^"]*"/g, ' ')); };
  C.detectTime = function (t) { return detect(D.TIME_KW, t); };

  var emoRe = {};
  D.EMO_ORDER.forEach(function (k) { emoRe[k] = new RegExp(D.EMO[k].source, 'gi'); });
  C.emotionOf = function (text) {
    var best = 'netral', bs = 0;
    text = String(text).replace(/\b(?:jangan|tidak|tak|nggak|belum)\s+(?:perlu\s+|usah\s+)?(?:takut|sedih|marah|khawatir|cemas|menangis|kecewa)/gi, ' ');
    D.EMO_ORDER.forEach(function (k) { var m = String(text).match(emoRe[k]), n = m ? m.length : 0; if (n > bs) { bs = n; best = k; } });
    return best;
  };

  function splitQuotes(p) {
    var out = [], re = /"([^"]*)"/g, last = 0, m;
    while ((m = re.exec(p))) { if (m.index > last) out.push({ q: false, s: p.slice(last, m.index) }); out.push({ q: true, s: m[1] }); last = re.lastIndex; }
    if (last < p.length) out.push({ q: false, s: p.slice(last) });
    return out;
  }
  function cleanRest(r) {
    r = r.replace(/^[\s,;.:!?\-–—]+/, '').replace(/^(?:tetapi|namun|lalu|kemudian|dan)\s+/i, '');
    return wc(r) >= 2 ? r : '';
  }
  function tidyNarr(s) {
    s = s.replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').replace(/^[\s,;.:!?\-–—]+/, '').replace(/\s+(?:dan|lalu|kemudian|sambil|dengan)\s*[,;:]?$/i, '').trim();
    if (!/\p{L}{2}/u.test(s)) return '';
    s = cap(s); return /[.!?…]$/.test(s) ? s : s + '.';
  }
  function tidyQuote(q) { q = q.replace(/[,;:\-–—]+$/, '.'); return /[.!?…]$/.test(q) ? q : q + '.'; }
  function splitLong(s, max) {
    if (s.length <= max) return [s];
    var idx = [], re = /[,;]\s+/g, m; while ((m = re.exec(s))) idx.push(m.index + 1);
    if (!idx.length) return [s];
    var mid = s.length / 2, b = idx[0]; idx.forEach(function (i) { if (Math.abs(i - mid) < Math.abs(b - mid)) b = i; });
    var a = s.slice(0, b).trim().replace(/[,;]$/, '.'), r = cap(s.slice(b).trim());
    return splitLong(a, max).concat(splitLong(r, max));
  }
  var rxSep = /^\s*(?:[*\-_=~#]{3,}|\[?\s*adegan[^\]\n]*\]?)\s*$/i;
  function lines(text) {
    var raw = text.split('\n'), out = [];
    raw.forEach(function (l) {
      l = l.trim(); if (!l) return;
      if (rxSep.test(l)) { out.push({ sep: true }); return; }
      var prev = out[out.length - 1];
      if (prev && !prev.sep && /^\p{Ll}/u.test(l) && !/[.!?"…:]$/.test(prev.text)) prev.text += ' ' + l; else out.push({ text: l });
    });
    return out;
  }
  var rxScript = new RegExp('^((?:(?:' + D.TITLE_RE + ')\\s+)?\\p{Lu}\\p{L}+)\\s*(?:\\(([^)]{1,40})\\))?\\s*:\\s*(\\S.*)$', 'u');

  C.parse = function (raw) {
    var text = C.normalize(raw), reg = C._discover(text), mr = C._mentionRe(reg);
    var defaultSetting = C.detectSetting(text) || 'padang';
    var st = { scenes: [], cur: null, setting: null, time: null, rain: false, recent: [], last: null, lastSpeaker: null, mood: {} };

    function startScene() { st.cur = { setting: st.setting, time: st.time, rain: st.rain, chars: st.last ? [st.last] : [], beats: [] }; st.scenes.push(st.cur); }
    function addChar(id) { if (id && id !== 'narator' && st.cur.chars.indexOf(id) < 0) st.cur.chars.push(id); }
    function sceneFor(par) {
      var nar = par.replace(/"[^"]*"/g, ' '), ds = detectScored(D.SETTING_KW, nar), dt = detectScored(D.TIME_KW, nar);
      var det = ds.key, tm = dt.key;
      var rainNow = D.RAIN_OFF.test(nar) ? false : (D.RAIN_ON.test(nar) ? true : st.rain);
      if (!st.cur) { st.setting = det || defaultSetting; st.time = tm || 'siang'; st.rain = rainNow; startScene(); return; }
      var changed = (det && det !== st.setting && ds.score >= 2) || (tm && tm !== st.time) || rainNow !== st.rain;
      if (changed) {
        if (det && ds.score >= 2) st.setting = det; if (tm) st.time = tm; st.rain = rainNow;
        if (st.cur.beats.length < 2) { st.cur.setting = st.setting; st.cur.time = st.time; st.cur.rain = st.rain; } else startScene();
      } else if (st.cur.beats.length >= 12) startScene();
    }
    function noteSpeaker(id) { st.lastSpeaker = id; st.recent = [id].concat(st.recent.filter(function (x) { return x !== id; })).slice(0, 2); }
    function otherChar(not) { var sc = st.cur.chars; for (var k = sc.length - 1; k >= 0; k--) if (sc[k] !== not) return sc[k]; return null; }
    function setMood(id, emo) { if (emo !== 'netral') st.mood[id] = { emo: emo, left: 2 }; }
    function useMood(id, emo) {
      if (emo !== 'netral') return emo;
      var m = st.mood[id]; if (m && m.left > 0) { m.left--; return m.emo; }
      return 'netral';
    }

    function narrate(s, seg) {
      s = tidyNarr(s); if (!s) return false;
      C.splitSentences(s).forEach(function (sent) {
        splitLong(sent, 190).forEach(function (piece) {
          var ms = C._mentions(mr, piece), focus = ms[0] || null, emo = focus ? C.emotionOf(piece) : 'netral'; if (focus) setMood(focus, emo);
          ms.forEach(addChar); if (focus) st.last = focus; if (seg) seg.focus = focus;
          st.cur.beats.push({ who: 'narator', text: piece, emotion: emo, focus: focus });
        });
      });
      return true;
    }
    function say(who, text, emo, guess) {
      var sents = C.splitSentences(text), parts = [], buf = '';
      sents.forEach(function (s) { buf = buf ? buf + ' ' + s : s; if (wc(buf) >= 3) { parts.push(buf); buf = ''; } });
      if (buf) { if (parts.length) parts[parts.length - 1] += ' ' + buf; else parts.push(buf); }
      var e = who === 'narator' ? emo : useMood(who, emo);
      parts.forEach(function (p) { splitLong(p, 190).forEach(function (pp, k) { st.cur.beats.push({ who: who, text: pp, emotion: e, guess: !!guess && k === 0 }); }); });
      if (who !== 'narator') { addChar(who); noteSpeaker(who); }
    }

    function paragraph(p) {
      var segs = splitQuotes(p), i;
      for (i = 0; i < segs.length; i++) {
        var sg = segs[i], nx = segs[i + 1];
        if (!sg.q) {
          if (nx && nx.q) { var tb = C._tagBefore(sg.s); if (tb) { nx.tagB = tb; sg.s = tb.head; } }
          var had = narrate(sg.s, sg); sg.emptyAfterTag = !had && !!sg.consumed;
          continue;
        }
        var q = sg.s.replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim(); if (!/\p{L}/u.test(q)) continue; q = tidyQuote(q);
        var tag = sg.tagB || null;
        if (!tag && nx && !nx.q) { var ta = C._tagAfter(nx.s); if (ta) { tag = ta; nx.s = cleanRest(ta.rest); nx.consumed = true; } }
        var who = null, guess = false, prev = segs[i - 1];
        if (tag) { if (tag.name) { var e = reg.get(tag.name); if (e) who = e.id; } if (!who) who = st.last; }
        if (!who && prev && !prev.q && prev.emptyAfterTag && st.lastSpeaker) who = st.lastSpeaker;
        if (!who && prev && !prev.q && prev.focus) who = prev.focus;
        if (!who) {
          var r = st.recent; guess = true;
          if (r.length >= 2) who = r[1]; else if (r.length === 1) who = otherChar(r[0]);
        }
        if (!who) who = 'narator';
        say(who, q, C.emotionOf(q + ' ' + (tag ? tag.text : '')), guess || who === 'narator');
      }
    }

    lines(text).forEach(function (ln) {
      if (ln.sep) { if (st.cur && st.cur.beats.length) startScene(); return; }
      var m = rxScript.exec(ln.text);
      if (m) {
        var nm = m[1], isNar = /^(?:Narator|Narasi)$/i.test(nm), e = isNar ? null : reg.get(nm);
        if (isNar || e) {
          sceneFor(isNar ? ln.text : '');
          var body = m[3].trim(), hint = m[2] || '';
          if (isNar) { narrate(body); return; }
          say(e.id, tidyQuote(body.replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim()), C.emotionOf(body + ' ' + hint), false); return;
        }
      }
      sceneFor(ln.text); paragraph(ln.text);
    });

    // rapikan: buang adegan kosong, isi tokoh yang kosong dari adegan sebelumnya
    var order = {}; reg.list.forEach(function (e, i) { order[e.id] = i; });
    var scenes = st.scenes.filter(function (s) { return s.beats.length; });
    scenes.forEach(function (s, i) { if (!s.chars.length && i > 0) s.chars = scenes[i - 1].chars.slice(0, 3); });
    if (scenes.length && !scenes[0].chars.length && reg.list.length) scenes[0].chars = [reg.list[0].id];
    scenes.forEach(function (s) { s.chars.sort(function (a, b) { return order[a] - order[b]; }); });
    var used = {}; scenes.forEach(function (s) { s.chars.forEach(function (id) { used[id] = 1; }); s.beats.forEach(function (b) { if (b.who !== 'narator') used[b.who] = 1; }); });
    var chars = reg.list.filter(function (e) { return used[e.id]; }).map(function (e) { return { id: e.id, name: e.name, kind: e.kind }; });
    return { chars: chars, scenes: scenes };
  };

  // perkiraan lama video (detik)
  C.estimate = function (story) {
    var words = 0, beats = 0; story.scenes.forEach(function (s) { s.beats.forEach(function (b) { words += wc(b.text); beats++; }); });
    return Math.round(words / 2.25 + beats * 0.3 + story.scenes.length * 1.2 + 3 + 1.5 + 4.5);
  };

  C.SAMPLE = {
    title: 'Kancil dan Buaya',
    author: '',
    text: 'Siang itu matahari bersinar terik di tengah hutan. Kancil berjalan sambil mencari buah yang manis.\n\n' +
      '"Aduh, perutku lapar sekali," kata Kancil.\n\n' +
      'Tak lama kemudian ia tiba di tepi sungai. Di seberang sungai terlihat kebun mentimun yang subur. Namun sungai itu dipenuhi buaya yang sedang berjemur.\n\n' +
      'Kancil berpikir sejenak, lalu ia tersenyum. "Hai, Buaya!" serunya. "Raja hutan mengundang kalian makan besar!"\n\n' +
      'Buaya menyembul dari dalam air. "Benarkah itu?" tanya Buaya dengan curiga.\n\n' +
      '"Tentu saja," jawab Kancil. "Tetapi aku harus menghitung kalian dulu supaya makanannya cukup. Berbarislah sampai ke seberang!"\n\n' +
      'Buaya pun berbaris di sepanjang sungai. Kancil melompat di atas punggung mereka sambil berhitung dengan riang. Satu, dua, tiga, empat, sampai ia tiba di seberang.\n\n' +
      '"Terima kasih, Buaya!" teriak Kancil sambil tertawa. "Tidak ada pesta, aku hanya ingin menyeberang!"\n\n' +
      'Buaya sangat marah. "Awas kamu, Kancil!" bentaknya, tetapi Kancil sudah menghilang di balik pepohonan.\n\n' +
      'Sore harinya, di padang rumput, Kelinci menyambut Kancil.\n\n' +
      '"Kamu dari mana saja?" tanya Kelinci.\n\n' +
      'Kancil membawa banyak mentimun. "Aku baru saja menyeberangi sungai," katanya bangga. "Ayo kita makan bersama!"\n\n' +
      'Kelinci tertawa senang. Mereka makan mentimun sampai kenyang.'
  };

  C.SAMPLE_HOROR = {
    title: 'Yang Mengetuk di Malam Hari',
    author: '',
    text: 'Malam itu bulan purnama bersinar terang. Di depan rumah Dimas, pohon tua bergoyang tertiup angin.\n\n***\n\n' +
      'Setiap tengah malam, Dimas mendengar ketukan di jendela kamarnya. Tok, tok, tok! Padahal, kamar Dimas ada di lantai dua.\n\n***\n\n' +
      'Di balik tirai kamar, tampak bayangan jari yang panjang dan kurus. Dimas gemetar di bawah selimut.\n\n' +
      '"Aku harus berani," bisik Dimas. Ia menyalakan senter, lalu melangkah pelan. Jantungnya berdebar kencang.\n\n***\n\n' +
      'Srek! Dimas membuka tirai. Ternyata, hanya ranting pohon yang tertiup angin. Dimas tertawa lega.\n\n***\n\n' +
      'Dimas kembali tidur di kasurnya. Tapi tak lama kemudian, ketukan itu terdengar lagi. Tok, tok, tok! Kali ini dari dekat kasurnya!\n\n***\n\n' +
      'Dimas mengintip ke kolong. Sepasang mata kuning berkedip di dalam gelap. Ternyata ada monster kecil yang sedang gemetar.\n\n' +
      '"Ma... maaf," kata Monster dengan suara kecil. "Aku takut gelap. Boleh pinjam sentermu?"\n\n***\n\n' +
      'Dimas tersenyum, lalu mengajak Monster duduk di atas kasur. "Tentu saja boleh. Ayo kita nyalakan bersama," kata Dimas.\n\n' +
      'Sejak malam itu, Dimas dan Monster bersahabat. Kadang, yang kita takuti juga sedang ketakutan.'
  };
  C.SAMPLES = [C.SAMPLE, C.SAMPLE_HOROR];
})(typeof window !== 'undefined' ? window : globalThis);
