/* Video Cerita v2.0.0 - enrich.js: menambahkan benda, efek, hiasan latar, dan suasana musik sesuai isi cerita (aturan kata kunci, tanpa AI) */
(function (root) {
  'use strict';
  var C = root.Cerita, Art = root.Art;
  var NEG = /\b(?:tidak|tak|tanpa|bukan|belum|jangan|nggak)\s+(?:\p{L}+\s+){0,2}$/iu;
  function negated(text, re) { var m = re.exec(text); if (!m) return true; return NEG.test(text.slice(Math.max(0, m.index - 28), m.index)); }
  C.ENRICH_DEFAULT = { benda: true, efek: true, hiasan: true, musik: true, gaya: 'sinematik' };

  // only: daftar kategori yang dihitung ulang (benda, efek, hiasan, musik); kosong = semuanya
  C.enrich = function (story, opts, only) {
    opts = Object.assign({}, C.ENRICH_DEFAULT, opts || {}); story.opts = opts;
    function on(k) { return !only || only.indexOf(k) >= 0; }
    story.scenes.forEach(function (sc) {
      if (on('benda')) sc.props = []; else sc.props = sc.props || [];
      if (on('hiasan')) sc.extras = []; else sc.extras = sc.extras || [];
      if (on('musik') || !sc.mood) sc.mood = 'auto';
      sc.beats.forEach(function (b) { if (on('efek') || !b.fx) b.fx = []; });
      var seen = {}, fxCount = {}, all = '', total = 0;
      sc.beats.forEach(function (b, bi) {
        var text = b.text, who = b.who !== 'narator' ? b.who : (b.focus || null); all += ' ' + text;
        if (opts.benda && on('benda')) Art.PROPORDER.forEach(function (id) {
          var d = Art.PROPDEF[id]; if (seen[id] || sc.props.length >= 4 || !d.re.test(text) || negated(text, d.re)) return;
          seen[id] = 1; sc.props.push({ id: id, owner: d.cls === 'held' ? (who || sc.chars[0] || null) : null, bi: bi });
        });
        if (opts.efek && on('efek')) {
          var n = 0;
          Art.FXORDER.forEach(function (id) {
            var d = Art.FXDEF[id]; if (n >= 2 || total >= 7 || (fxCount[id] || 0) >= (d.scene ? 1 : 2) || !d.re.test(text) || negated(text, d.re)) return;
            fxCount[id] = (fxCount[id] || 0) + 1; n++; total++; b.fx.push(id);
          });
        }
      });
      if (opts.hiasan && on('hiasan')) {
        Art.EXTRAORDER.forEach(function (id) { var d = Art.EXTRADEF[id]; if (d.re.test(all) && !negated(all, d.re)) sc.extras.push(id); });
        Art.extrasFor(sc.setting, sc.time, sc.rain).forEach(function (id) { if (sc.extras.indexOf(id) < 0) sc.extras.push(id); });
      }
    });
    return story;
  };

  // suasana musik satu adegan: 'ceria' | 'sedih' | 'tegang' | 'tenang'
  var SERAM = /\b(?:seram|menyeramkan|merinding|misterius|angker|horor|gelap gulita|bayangan|jeritan|mengetuk|ketukan|tok,? tok|berderit|mencekam|mengintip)/gi;
  C.moodOf = function (sc) {
    if (sc.mood && sc.mood !== 'auto') return sc.mood;
    var happy = 0, sad = 0, tense = 0;
    sc.beats.forEach(function (b) {
      var e = b.emotion; if (e === 'senang') happy++; else if (e === 'sedih') sad++; else if (e === 'takut' || e === 'marah' || e === 'kaget') tense++;
      (b.fx || []).forEach(function (f) { if (f === 'petir' || f === 'ledakan' || f === 'gempa') tense += 2; else if (f === 'tawa' || f === 'nada' || f === 'hati') happy++; });
    });
    if ((sc.extras || []).indexOf('kembangapi') >= 0) happy += 2;
    var seram = 0; sc.beats.forEach(function (b) { var mm = b.text.match(SERAM); if (mm) seram += mm.length; });
    if (sc.time === 'malam' && /^(kolong|loteng|kamar|depan_rumah|hutan|gua)$/.test(sc.setting) && (tense || seram)) seram++;
    if (seram && seram + tense >= happy + 1 && seram >= sad) return 'seram';
    var m = Math.max(happy, sad, tense); if (!m) return 'tenang';
    return tense === m ? 'tegang' : (sad === m ? 'sedih' : 'ceria');
  };

  // bunyi yang harus diputar di sebuah adegan: [{type, bi}] (bi = nomor baris pemicu)
  var KNOCK = /\bmengetuk|\bketukan|\btok,? tok|\bgedor/i, BELL = /\bbel\b|\blonceng/i;
  var MORE = [['jantung', /\bjantung|\bberdebar|\bdeg-degan|\bdeg\b/i], ['klik', /\bsenter\b|\bmenyalakan lampu|\bmematikan lampu|\bsaklar|\bklik\b/i],
    ['srek', /\btirai|\bmenyibak|\bmembuka pintu|\bmembuka jendela|\bsrek/i], ['denting', /\bternyata\b|\brupanya\b/i]];
  C.sfxPlan = function (sc, opts) {
    var out = []; opts = opts || C.ENRICH_DEFAULT; if (!opts.efek) return out;
    (sc.props || []).forEach(function (p) { out.push({ type: 'pop', bi: p.bi }); });
    sc.beats.forEach(function (b, bi) {
      (b.fx || []).forEach(function (f) { var s = Art.FXDEF[f] && Art.FXDEF[f].sfx; if (s) out.push({ type: s, bi: bi }); });
      if (KNOCK.test(b.text)) out.push({ type: 'ketuk', bi: bi }); if (BELL.test(b.text)) out.push({ type: 'bel', bi: bi });
      MORE.forEach(function (m) { if (m[1].test(b.text)) out.push({ type: m[0], bi: bi }); });
      if (/\bangin\b|\bbertiup|\bberhembus/i.test(b.text)) sc.windy = true;
    });
    if ((sc.extras || []).indexOf('kembangapi') >= 0) { var re = Art.EXTRADEF.kembangapi.re; for (var i = 0; i < sc.beats.length; i++) if (re.test(sc.beats[i].text)) { out.push({ type: 'kembangapi', bi: i }); break; } }
    return out;
  };
})(typeof window !== 'undefined' ? window : globalThis);
