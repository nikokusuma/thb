/* Video Cerita v2.0.0 - idea.js: menyusun storyboard dari ide + keterangan + skrip (aturan saja, tanpa AI). Bagian yang kosong dilengkapi pola cerita. */
(function (root) {
  'use strict';
  var C = root.Cerita, D = root.CeritaData;
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function sent(s) { s = String(s || '').replace(/\s+/g, ' ').trim().replace(/^[,;:\-–—\s]+/, ''); if (!s) return ''; s = cap(s); return /[.!?…]$/.test(s) ? s : s + '.'; }
  function norm(s) { return String(s || '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim(); }
  var COLOR = { merah: '#e53935', biru: '#2f6fdb', hijau: '#2e9d57', kuning: '#f2c230', oranye: '#f08a1c', jingga: '#f08a1c', ungu: '#8e44ad', pink: '#f27aa8', 'merah muda': '#f27aa8', putih: '#f5f5f5', hitam: '#2b2b33', coklat: '#7a4a28', cokelat: '#7a4a28', abu: '#8a8f98', 'abu-abu': '#8a8f98' };
  var HAIR = { hitam: '#2b2430', coklat: '#6b4423', cokelat: '#6b4423', pirang: '#e0b84a', kuning: '#e0b84a', putih: '#e6e6e6', uban: '#e6e6e6', merah: '#b5392b', abu: '#9aa0a8' };
  var SET_PHRASE = { padang: 'di padang rumput', desa: 'di sebuah desa', hutan: 'di dalam hutan', pantai: 'di tepi pantai', sungai: 'di tepi sungai', rumah: 'di dalam rumah', kelas: 'di dalam kelas', kota: 'di tengah kota', istana: 'di dalam istana', gunung: 'di kaki gunung', gua: 'di dalam gua',
    kamar: 'di kamar tidur', depan_rumah: 'di depan rumah', kolong: 'di kolong tempat tidur', loteng: 'di loteng tua', dapur: 'di dapur', perpustakaan: 'di perpustakaan',
    pasar: 'di pasar', taman_bermain: 'di taman bermain', lapangan: 'di lapangan sekolah', kemah: 'di perkemahan', bawah_laut: 'di bawah laut', luar_angkasa: 'di luar angkasa' };

  function kindFromHint(h) {
    h = h.toLowerCase(); var adult = /dewasa/.test(h);
    if (/kakek/.test(h)) return 'kakek'; if (/nenek/.test(h)) return 'nenek';
    if (/monster|makhluk/.test(h)) return 'monster'; if (/hantu|arwah|ghost/.test(h)) return 'hantu';
    var an = ['kucing', 'anjing', 'kelinci', 'kancil', 'harimau', 'buaya']; for (var i = 0; i < an.length; i++) if (h.indexOf(an[i]) >= 0) return an[i];
    if (/macan/.test(h)) return 'harimau';
    if (/\bibu\b|bunda|mama|ibunya|wanita|bu guru|guru perempuan/.test(h) || (adult && /perempuan|wanita/.test(h))) return 'dewasa_p';
    if (/bapak|ayah|pria|paman|raja|pak guru|guru laki|lelaki dewasa/.test(h) || (adult && /laki|lelaki/.test(h))) return 'dewasa_l';
    if (/perempuan|gadis|putri|siswi|adik perempuan|kakak perempuan/.test(h)) return 'anak_p';
    if (/laki|lelaki|bocah|putra|siswa|adik laki|kakak laki|anak/.test(h)) return 'anak_l';
    return null;
  }
  function colorAfter(h, words, map) { var re = new RegExp('(?:' + words + ')\\s+(?:warna\\s+)?(merah muda|abu-abu|[a-z]+)', 'i'), m = re.exec(h); return m && map[m[1].toLowerCase()] || null; }
  function parseTokoh(v) {
    var out = [], parts = v.split(/[;\n]|,(?![^(]*\))/);
    parts.forEach(function (p) {
      p = p.trim(); if (!p) return; var m = /^([^()\-–:]+?)\s*(?:[(\-–:]\s*(.*?)\)?)?$/.exec(p); if (!m) return;
      var name = m[1].trim().replace(/\s+dan$/i, ''), hint = (m[2] || '').replace(/\)$/, '').trim(); if (!name || name.split(' ').length > 3) return;
      var look = {}, sh = colorAfter(hint, 'baju|kaos|seragam|gaun|kemeja', COLOR), pa = colorAfter(hint, 'celana|rok', COLOR), ha = colorAfter(hint, 'rambut', HAIR);
      if (sh) look.shirt = sh; if (pa) look.pants = pa; if (ha) look.hair = ha;
      out.push({ name: cap(name), kind: kindFromHint(hint || ''), look: look });
    });
    return out;
  }
  function parseNotes(notes) {
    var r = { chars: [], setting: null, time: null, rain: false, moral: '', title: '', blocks: [], general: [] }, cur = null;
    String(notes || '').split('\n').forEach(function (raw) {
      var l = raw.trim(); if (!l) return; var m;
      if ((m = /^(?:tokoh|karakter|pemeran)\s*[:\-]\s*(.+)$/i.exec(l))) { r.chars = r.chars.concat(parseTokoh(m[1])); cur = null; return; }
      if ((m = /^(?:latar|tempat|lokasi|setting)\s*[:\-]\s*(.+)$/i.exec(l))) { r.setting = C.detectSetting(m[1]) || r.setting; r.time = C.detectTime(m[1]) || r.time; if (D.RAIN_ON.test(m[1])) r.rain = true; cur = null; return; }
      if ((m = /^waktu\s*[:\-]\s*(.+)$/i.exec(l))) { r.time = C.detectTime(m[1]) || r.time; cur = null; return; }
      if ((m = /^(?:pesan|moral|amanat|pelajaran)\s*[:\-]\s*(.+)$/i.exec(l))) { r.moral = m[1].trim(); cur = null; return; }
      if ((m = /^judul\s*[:\-]\s*(.+)$/i.exec(l))) { r.title = m[1].trim(); cur = null; return; }
      if ((m = /^(?:adegan|scene|babak)\s*\d*\s*[:.\-]\s*(.*)$/i.exec(l)) || (m = /^(?:adegan|scene|babak)\s*\d+\s*$/i.exec(l))) { cur = { text: m[1] || '' }; r.blocks.push(cur); return; }
      if (cur) cur.text += ' ' + l; else r.general.push(l);
    });
    return r;
  }
  // skrip: baris "Nama: ucapan" atau cerita biasa; penanda [Adegan N] membagi adegan
  function parseScript(script) {
    var out = [], idx = 0, marked = false;
    String(script || '').split('\n').forEach(function (raw) {
      var l = raw.trim(); if (!l) return; var m;
      if ((m = /^[\[(]?\s*(?:adegan|scene|babak)\s*(\d+)?\s*[\])]?\s*[:.\-]?\s*$/i.exec(l))) { marked = true; idx = m[1] ? +m[1] - 1 : idx + 1; return; }
      if (/^[*\-_=~#]{3,}$/.test(l)) { marked = true; idx++; return; }
      out.push({ at: idx, line: l });
    });
    return { lines: out, marked: marked };
  }

  var T = {
    problem: { takut: ['Aku takut sekali... tapi aku harus berani.', 'Aduh, menakutkan sekali!'], sedih: ['Aduh, aku sedih sekali...', 'Kenapa harus begini?'], marah: ['Kesal sekali aku!', 'Ini tidak boleh terjadi!'], kaget: ['Wah, apa yang terjadi?!'], netral: ['Aduh, bagaimana ini?', 'Hmm, apa yang harus kulakukan?'] },
    help: ['Tenang, {P}. Aku akan membantumu!', 'Jangan menyerah, {P}. Kita coba bersama!'], thanks: ['Terima kasih, {Q}. Kamu baik sekali!'], welcome: ['Sama-sama, {P}!'],
    win: ['Hore! Akhirnya berhasil!', 'Syukurlah, semuanya baik-baik saja.']
  };
  function pick(a, h) { return a[h % a.length]; }

  function clausesOf(idea) {
    var out = [];
    C.splitSentences(idea).forEach(function (s) {
      s.replace(/[.!?]+$/, '').split(/,\s*(?=(?:tetapi|tapi|namun|lalu|kemudian|akhirnya|sehingga|hingga|maka|dan akhirnya)\b)|\s+(?:tetapi|tapi|namun|lalu|kemudian)\s+/i).forEach(function (c) {
        c = c.replace(/^(?:tetapi|tapi|namun|lalu|kemudian|dan)\s+/i, '').trim(); if (c.split(/\s+/).length >= 2) out.push(c);
      });
    });
    return out;
  }

  // inp: {title, idea, notes, script}. Hasil: {title, parsed:{chars,scenes}, generated:n, hints:[...]}
  C.fromIdea = function (inp) {
    var idea = String(inp.idea || '').trim(), N = parseNotes(inp.notes), S = parseScript(inp.script), hints = [], gen = [], genN = 0;
    if (!idea && !N.blocks.length && !S.lines.length) throw new Error('Isi dulu ide cerita, keterangan, atau skripnya.');
    N.chars.forEach(function (c) { var low = c.name.toLowerCase(); if (c.kind === 'dewasa_p' || c.kind === 'anak_p' || c.kind === 'nenek') { if (D.FEMALE.indexOf(low) < 0) D.FEMALE.push(low); } else if (D.MALE.indexOf(low) < 0 && D.FEMALE.indexOf(low) < 0) D.MALE.push(low); });
    function G(text) { gen.push(norm(text)); genN++; return text; }
    var parts = [];
    var ctxText = [idea, N.general.join(' '), S.lines.map(function (x) { return x.line; }).join('\n')].join('\n');
    if (N.blocks.length) { // Mode 1: keterangan per adegan + skrip
      var k = N.blocks.length, per = S.marked ? 0 : Math.ceil(S.lines.length / k);
      N.blocks.forEach(function (b, i) {
        var mine = S.lines.filter(function (x, j) { return S.marked ? Math.min(x.at, k - 1) === i : Math.floor(j / Math.max(1, per)) === i; }).map(function (x) { return x.line; });
        parts.push([b.text.trim()].concat(mine).filter(Boolean).join('\n'));
      });
      hints.push(k + ' adegan dari keterangan' + (S.lines.length ? (S.marked ? ', skrip dibagi menurut penanda adegan' : ', skrip dibagi rata ke adegan') : ''));
    } else if (S.lines.length) { // Mode 2: skrip (+ ide sebagai pembuka)
      var first = S.lines[0].line, startsTalk = /^["“]|^[\p{Lu}][\p{L} ]{0,24}(?:\([^)]*\))?\s*:/u.test(first);
      var open = (idea && startsTalk) ? C.splitSentences(idea).slice(0, 2).map(sent).join(' ') : '';
      var cur = -1, acc = [];
      if (open) acc.push(open);
      S.lines.forEach(function (x) { if (x.at !== cur && cur !== -1 && acc.length) { parts.push(acc.join('\n')); acc = []; } cur = x.at; acc.push(x.line); });
      if (acc.length) parts.push(acc.join('\n'));
      hints.push('skrip dipakai apa adanya' + (open ? ', ide dijadikan kalimat pembuka' : ''));
    } else { // Mode 3: hanya ide -> kerangka cerita
      var reg = C._discover(idea + '\n' + N.general.join(' ')), names = N.chars.map(function (c) { return c.name; });
      reg.list.forEach(function (e) { if (names.indexOf(e.name) < 0) names.push(e.name); });
      if (!names.length) throw new Error('Sebutkan minimal satu nama tokoh di ide (contoh: "Budi takut gelap, tapi ...").');
      var P = names[0], Q = names[1] || null, h = 0; for (var q = 0; q < idea.length; q++) h = (h * 31 + idea.charCodeAt(q)) >>> 0;
      var cl = clausesOf(idea); if (!cl.length) cl = [idea.replace(/[.!?]+$/, '')];
      var setting = N.setting || C.detectSetting(idea + ' ' + N.general.join(' ')), time = N.time || C.detectTime(idea + ' ' + N.general.join(' ')) || 'hari';
      var hdr = 'Pada suatu ' + time + (setting ? ', ' + SET_PHRASE[setting] : '') + '.';
      var A = [G(hdr), sent(cl[0])].concat(N.general.slice(0, 2).map(sent));
      if (/^Pada suatu/.test(cl[0])) A.shift();
      parts.push(A.join('\n'));
      if (cl.length >= 2) {
        var emo = C.emotionOf(cl[1]), tp = T.problem[emo] || T.problem.netral, B = [sent(cl[1]), P + ': ' + G(pick(tp, h))];
        parts.push(B.join('\n'));
        var mid = cl.slice(2, -1), Cc = mid.map(sent); Cc.unshift(G(P + ' tidak menyerah dan terus berusaha.'));
        if (Q) { Cc.push(Q + ': ' + G(pick(T.help, h).replace('{P}', P))); Cc.push(P + ': ' + G(pick(T.thanks, h).replace('{Q}', Q))); Cc.push(Q + ': ' + G(pick(T.welcome, h).replace('{P}', P))); }
        if (cl.length >= 3) { var last = cl[cl.length - 1], E = [sent(/^akhirnya/i.test(last) ? last : 'Akhirnya ' + last.charAt(0).toLowerCase() + last.slice(1)), P + ': ' + G(pick(T.win, h))]; if (N.moral) E.push(G('Pesan dari cerita ini: ' + N.moral.replace(/[.!?]+$/, '') + '.')); parts.push(Cc.join('\n')); parts.push(E.join('\n')); }
        else { if (N.moral) Cc.push(G('Pesan dari cerita ini: ' + N.moral.replace(/[.!?]+$/, '') + '.')); parts.push(Cc.join('\n')); }
      } else if (N.moral) parts[0] += '\n' + G('Pesan dari cerita ini: ' + N.moral.replace(/[.!?]+$/, '') + '.');
      hints.push('Kerangka cerita disusun otomatis dari ide (' + cl.length + ' bagian). Kalimat templat ditandai "otomatis" di storyboard, silakan ubah.');
      if (cl.length < 2) hints.push('Ide masih pendek, jadi hanya satu adegan. Tambahkan keterangan "Adegan 1: ..., Adegan 2: ..." agar cerita lebih panjang.');
    }
    var text = parts.join('\n***\n'), parsed = C.parse(text);
    // tokoh yang dideklarasikan: pakai jenis dan warna dari keterangan
    N.chars.forEach(function (d, i) {
      var f = parsed.chars.filter(function (c) { return c.name.toLowerCase() === d.name.toLowerCase(); })[0];
      if (!f) { f = { id: 'x' + (i + 1), name: d.name, kind: d.kind || 'anak_l' }; parsed.chars.push(f); }
      if (d.kind) f.kind = d.kind; f.lookHint = d.look;
    });
    // latar bawaan dari keterangan untuk adegan yang teksnya tidak menyebut tempat/waktu
    parsed.scenes.forEach(function (sc) {
      var nar = sc.beats.filter(function (b) { return b.who === 'narator'; }).map(function (b) { return b.text; }).join(' ');
      if (N.setting && !C.detectSetting(nar)) sc.setting = N.setting;
      if (N.time && !C.detectTime(nar)) sc.time = N.time;
      if (N.rain && !D.RAIN_OFF.test(nar)) sc.rain = true;
      sc.beats.forEach(function (b) { var nb = norm(b.text); if (nb.length >= 6 && gen.some(function (g) { return g.indexOf(nb) >= 0; })) b.gen = true; });
    });
    var title = String(inp.title || '').trim() || N.title || ('Cerita ' + (parsed.chars[0] ? parsed.chars[0].name : 'Pendek'));
    return { title: title, parsed: parsed, generated: genN, hints: hints };
  };
})(typeof window !== 'undefined' ? window : globalThis);
