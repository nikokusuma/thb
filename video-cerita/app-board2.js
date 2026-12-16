/* Video Cerita v2.0.0 - app-board2.js: panel tambahan di storyboard (benda, efek, hiasan latar, musik) yang bisa diedit */
(function (root) {
  'use strict';
  var App = root.App, Art = root.Art, C = root.Cerita, h = App.ui.h, sel = App.ui.sel;
  var MOOD_LABEL = { auto: 'Otomatis', tenang: 'Tenang', ceria: 'Ceria', sedih: 'Sedih', tegang: 'Tegang', seram: 'Seram (ramah anak)' };

  function chip(text, onDel, extra) {
    var kids = [h('span', {}, [text])].concat(extra || []);
    if (onDel) kids.push(h('button', { class: 'x', type: 'button', title: 'Hapus', onclick: onDel }, ['×']));
    return h('span', { class: 'chip addon' }, kids);
  }
  function adder(label, list, onPick) {
    var s = h('select', { class: 'adder', onchange: function () { if (s.value) { onPick(s.value); } s.value = ''; } }, [h('option', { value: '' }, [label])].concat(list.map(function (o) { return h('option', { value: o[0] }, [o[1]]); })));
    return s;
  }

  // panel tingkat adegan: benda, hiasan latar, musik
  App.sceneAddons = function (sc, i, rerender, redrawThumb, story) {
    var charOpts = story.chars.map(function (c) { return [c.id, c.name]; });
    var rows = [];
    var pChips = (sc.props || []).map(function (p, k) {
      var d = Art.PROPDEF[p.id], extra = [];
      if (d && d.cls === 'held') extra.push(sel(charOpts, p.owner || (sc.chars[0] || ''), function (v) { p.owner = v; redrawThumb(i); }));
      var bs = sc.beats.map(function (b, j) { return [String(j), 'baris ' + (j + 1)]; });
      extra.push(sel(bs, String(Math.min(p.bi, sc.beats.length - 1)), function (v) { p.bi = +v; }));
      return chip(d ? d.label : p.id, function () { sc.props.splice(k, 1); rerender(); }, extra);
    });
    pChips.push(adder('+ benda', Art.PROPORDER.filter(function (id) { return !(sc.props || []).some(function (p) { return p.id === id; }); }).map(function (id) { return [id, Art.PROPDEF[id].label]; }), function (id) {
      (sc.props = sc.props || []).push({ id: id, owner: Art.PROPDEF[id].cls === 'held' ? (sc.chars[0] || null) : null, bi: 0 }); rerender();
    }));
    rows.push(h('div', { class: 'addrow' }, [h('b', {}, ['Benda']), h('div', { class: 'chips' }, pChips)]));
    var eChips = (sc.extras || []).map(function (id, k) { return chip(Art.EXTRADEF[id] ? Art.EXTRADEF[id].label : id, function () { sc.extras.splice(k, 1); rerender(); }); });
    eChips.push(adder('+ hiasan', Art.EXTRAORDER.filter(function (id) { return (sc.extras || []).indexOf(id) < 0; }).map(function (id) { return [id, Art.EXTRADEF[id].label]; }), function (id) { (sc.extras = sc.extras || []).push(id); rerender(); }));
    rows.push(h('div', { class: 'addrow' }, [h('b', {}, ['Hiasan latar']), h('div', { class: 'chips' }, eChips)]));
    var moods = ['auto', 'tenang', 'ceria', 'sedih', 'tegang', 'seram'].map(function (m) { return [m, m === 'auto' ? 'Otomatis (' + MOOD_LABEL[C.moodOf(Object.assign({}, sc, { mood: 'auto' }))] + ')' : MOOD_LABEL[m]]; });
    rows.push(h('div', { class: 'addrow' }, [h('b', {}, ['Suasana']), sel(moods, sc.mood || 'auto', function (v) { sc.mood = v; })]));
    if (story.opts && story.opts.gaya !== 'kartun') {
      var autoCam = root.Cine.autoCam({ kind: 'story', beats: sc.beats, moodNow: C.moodOf(sc), mood: sc.mood }, i);
      var cams = [['auto', 'Otomatis (' + root.Cine.CAMS[autoCam].label.toLowerCase() + ')']].concat(root.Cine.CAM_ORDER.map(function (k) { return [k, root.Cine.CAMS[k].label]; }));
      rows.push(h('div', { class: 'addrow' }, [h('b', {}, ['Kamera']), sel(cams, sc.cam || 'auto', function (v) { sc.cam = v; })]));
    }
    return h('div', { class: 'addons' }, rows);
  };

  // efek di satu baris
  App.beatAddons = function (b, rerender) {
    var chips = (b.fx || []).map(function (id, k) { return chip(Art.FXDEF[id] ? Art.FXDEF[id].label : id, function () { b.fx.splice(k, 1); rerender(); }); });
    chips.push(adder('+ efek', Art.FXORDER.filter(function (id) { return (b.fx || []).indexOf(id) < 0; }).map(function (id) { return [id, Art.FXDEF[id].label]; }), function (id) { (b.fx = b.fx || []).push(id); rerender(); }));
    return h('div', { class: 'chips fxrow' }, chips);
  };

  // pengaturan tambahan otomatis (ceklis di atas storyboard)
  App.renderOpts = function (story, rerender) {
    var box = document.querySelector('#optBox'); if (!box) return; box.innerHTML = '';
    var gs = sel([['sinematik', 'Gaya sinematik (kamera bergerak, warna film)'], ['kartun', 'Gaya kartun cerah (seperti v1)']], story.opts.gaya || 'sinematik', function (v) { story.opts.gaya = v; rerender(); });
    box.appendChild(h('label', { class: 'chip' }, ['Gaya video: ', gs]));
    var cs = sel([['cepat', 'Langsung MP4 (tab boleh disembunyikan)'], ['rekam', 'Rekam real-time (cara lama)']], story.opts.cara || 'cepat', function (v) { story.opts.cara = v; });
    box.appendChild(h('label', { class: 'chip' }, ['Cara membuat: ', cs]));
    var L = [['benda', 'Benda'], ['efek', 'Efek visual dan suara'], ['hiasan', 'Hiasan latar'], ['musik', 'Musik sesuai suasana']];
    L.forEach(function (o) {
      var cb = h('input', { type: 'checkbox', checked: story.opts[o[0]] !== false, onchange: function () {
        story.opts[o[0]] = cb.checked; C.enrich(story, story.opts, [o[0]]); rerender();
      } });
      box.appendChild(h('label', { class: 'chip' }, [cb, o[1]]));
    });
    box.appendChild(h('button', { class: 'small', type: 'button', title: 'Cari ulang benda, efek, dan hiasan dari teks (mengganti hasil edit)', onclick: function () { C.enrich(story, story.opts); rerender(); } }, ['Cari tambahan lagi dari teks']));
  };
})(typeof window !== 'undefined' ? window : globalThis);
