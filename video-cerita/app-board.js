/* Video Cerita v2.0.0 - app-board.js: storyboard yang bisa diedit (tokoh, suara, adegan, baris) */
(function (root) {
  'use strict';
  var App = root.App, Art = root.Art, $ = function (s) { return document.querySelector(s); };

  function h(tag, props, kids) {
    var e = document.createElement(tag);
    Object.keys(props || {}).forEach(function (k) {
      var v = props[k];
      if (k === 'class') e.className = v; else if (k.slice(0, 2) === 'on') e[k] = v;
      else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'hidden') e[k] = v; else e.setAttribute(k, v);
    });
    (kids || []).forEach(function (c) { if (c != null) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  App.ui = { h: h };
  function opts(list, cur) { return list.map(function (o) { var op = h('option', { value: o[0] }, [o[1]]); if (o[0] === cur) op.selected = true; return op; }); }
  function sel(list, cur, onchange) { var s = h('select', { onchange: function () { onchange(s.value); } }, opts(list, cur)); return s; }
  App.ui.sel = sel;
  function fmt(sec) { var m = Math.floor(sec / 60), s = sec % 60; return m ? m + ' menit ' + s + ' detik' : s + ' detik'; }

  /* ---------- cerita siap edit ---------- */
  App.assignVoice = function (story, c) {
    var p = Art.KINDS[c.kind].voice, n = story.chars.filter(function (x) { return x !== c && x.voice && x.voice.preset === p; }).length;
    c.voice = { preset: p, pitch: +(App.VOICES[p].r * App.VOICE_OFFSETS[n % App.VOICE_OFFSETS.length]).toFixed(2) };
  };
  App.prepareStory = function (title, author, parsed, opts) {
    var story = { title: title, author: author, narVoice: { preset: 'narator', pitch: 1 }, chars: [], scenes: parsed.scenes };
    parsed.chars.forEach(function (c, i) { c.look = Object.assign(Art.defaultLook(c.kind, i), c.lookHint || {}); delete c.lookHint; story.chars.push(c); App.assignVoice(story, c); });
    root.Cerita.enrich(story, opts);
    return story;
  };
  App.cleanStory = function (story) { // buang baris kosong dan adegan kosong sebelum direkam
    story.scenes.forEach(function (s) { s.beats = s.beats.filter(function (b) { return b.text && b.text.trim(); }); });
    story.scenes = story.scenes.filter(function (s) { return s.beats.length; });
  };

  /* ---------- suara bersama (dipakai pratinjau dan perekaman) ---------- */
  var tts = null;
  App.getTTS = function () {
    if (!tts) tts = new App.TTS(function (p) { App.onVoiceProgress && App.onVoiceProgress(p); }, function (m) { App.onVoiceStatus && App.onVoiceStatus(m); });
    return tts;
  };
  App.closeTTS = function () { if (tts) { tts.close(); tts = null; } };
  var pac = null, previewing = false;
  async function preview(voice, name) {
    var st = $('#previewStatus'); if (previewing) return; previewing = true;
    App.onVoiceProgress = function (p) { st.textContent = (p.cached ? 'Memuat ' : 'Mengunduh ') + p.label + (p.total ? ' ' + Math.round(p.loaded / p.total * 100) + '%' : ''); };
    App.onVoiceStatus = function (m) { st.textContent = m; };
    try {
      st.textContent = 'Menyiapkan suara… (unduhan pertama ±60 MB)';
      var text = name ? 'Halo, namaku ' + name + '. Senang bertemu denganmu.' : 'Pada suatu hari, ada sebuah cerita yang sangat menarik.';
      var r = await App.synth(App.getTTS(), text, voice, 'netral');
      var AC = window.AudioContext || window.webkitAudioContext; pac = pac || new AC(); if (pac.state !== 'running') await pac.resume();
      var buf = pac.createBuffer(1, r.pcm.length, r.sr); buf.copyToChannel(r.pcm, 0);
      var src = pac.createBufferSource(); src.buffer = buf; src.connect(pac.destination); src.start();
      st.textContent = '';
    } catch (e) { st.textContent = 'Suara belum bisa dibuat: ' + e.message; }
    previewing = false;
  }

  /* ---------- tampilan ---------- */
  var story = null;
  function emotionsOf(sc) {
    var emo = {}; sc.beats.slice(0, 3).forEach(function (b) { var t = b.who !== 'narator' ? b.who : b.focus; if (t) emo[t] = b.emotion || 'netral'; }); return emo;
  }
  function charMap() { var m = {}; story.chars.forEach(function (c) { m[c.id] = c; }); return m; }
  function redrawThumb(i) {
    var cv = document.querySelector('#thumb' + i); if (!cv) return;
    cv.getContext('2d').clearRect(0, 0, cv.width, cv.height);
    Art.drawThumb(cv, story.scenes[i], charMap(), emotionsOf(story.scenes[i]));
  }
  App.updateEstimate = function () {
    if (!story) return;
    var c = JSON.parse(JSON.stringify({ scenes: story.scenes.map(function (s) { return { beats: s.beats.filter(function (b) { return b.text && b.text.trim(); }) }; }) }));
    var sec = root.Cerita.estimate(c), n = c.scenes.length;
    var hb = $('#boardHints'); if (hb) hb.textContent = (story.hints || []).join(' ');
    $('#estimate').textContent = n + ' adegan, ' + story.chars.length + ' tokoh. Perkiraan video ±' + fmt(sec) + '. Di Chrome/Edge terbaru video langsung dibuat sebagai MP4; dengan rekam real-time, waktunya sekitar itu juga.' + (sec > 360 ? ' Video cukup panjang, pertimbangkan membaginya jadi beberapa bagian.' : '');
  };
  function render() {
    var y = window.scrollY; renderChars(); renderScenes(); App.renderOpts && App.renderOpts(story, render); App.updateEstimate(); window.scrollTo(0, y);
  }
  App.renderBoard = render;
  App.showBoard = function (s) { story = App.story = s; render(); };

  function voiceRow(v, label, avatar, extra) {
    var vopts = Object.keys(App.VOICES).map(function (k) { return [k, App.VOICES[k].label]; });
    var pl = h('span', {}, ['nada ×' + (v.pitch || 1).toFixed(2)]);
    var range = h('input', { type: 'range', min: '0.45', max: '1.8', step: '0.01', value: String(v.pitch), oninput: function () { v.pitch = parseFloat(range.value); pl.textContent = 'nada ×' + v.pitch.toFixed(2); } });
    return [
      h('div', {}, [h('label', {}, ['Suara']), sel(vopts, v.preset, function (val) { v.preset = val; v.pitch = App.VOICES[val].r; render(); })]),
      h('div', {}, [h('label', {}, ['Tinggi nada']), h('div', { class: 'pitch' }, [range, pl])]),
      h('div', {}, [h('button', { class: 'small', type: 'button', onclick: function () { preview(v, label); } }, ['▶ Dengar'])])
    ];
  }
  function renderChars() {
    var box = $('#charList'); box.innerHTML = '';
    var nar = h('div', { class: 'chrow' }, [h('div', { style: 'width:56px;height:84px;border-radius:10px;background:#eef;display:flex;align-items:center;justify-content:center;font-size:.7rem;color:#556;text-align:center' }, ['Narator']),
      h('div', { class: 'chgrid' }, [h('div', {}, [h('b', {}, ['Narator']), h('div', { class: 'hint', style: 'margin:0' }, ['Membaca bagian narasi'])])].concat(voiceRow(story.narVoice, '', null)))]);
    box.appendChild(nar);
    var kinds = Object.keys(Art.KINDS).map(function (k) { return [k, Art.KINDS[k].label]; });
    story.chars.forEach(function (c, i) {
      var av = h('canvas', { width: '112', height: '168' }); Art.drawAvatar(av, c);
      var nameIn = h('input', { type: 'text', value: c.name, onchange: function () { c.name = nameIn.value.trim() || 'Tokoh'; render(); } });
      var color = h('input', { type: 'color', value: c.look.shirt, oninput: function () { c.look.shirt = color.value; Art.drawAvatar(av, c); }, onchange: function () { render(); } });
      var del = h('button', { class: 'small danger', type: 'button', onclick: function () { removeChar(c); } }, ['Hapus']);
      var grid = h('div', { class: 'chgrid' }, [
        h('div', {}, [h('label', {}, ['Nama']), nameIn]),
        h('div', {}, [h('label', {}, ['Jenis tokoh']), sel(kinds, c.kind, function (val) { var shirt = c.look.shirt; c.kind = val; c.look = Art.defaultLook(val, i); c.look.shirt = shirt; App.assignVoice(story, c); render(); })]),
        h('div', {}, [h('label', {}, ['Warna baju']), color])
      ].concat(voiceRow(c.voice, c.name, av)).concat([h('div', {}, [del])]));
      box.appendChild(h('div', { class: 'chrow' }, [av, grid]));
    });
  }
  function removeChar(c) {
    story.chars = story.chars.filter(function (x) { return x !== c; });
    story.scenes.forEach(function (s) { s.chars = s.chars.filter(function (id) { return id !== c.id; }); s.beats.forEach(function (b) { if (b.who === c.id) b.who = 'narator'; if (b.focus === c.id) b.focus = null; }); });
    render();
  }
  function addChar() {
    var n = story.chars.length, id = 'c' + Date.now().toString(36);
    var c = { id: id, name: 'Tokoh ' + (n + 1), kind: n % 2 ? 'anak_p' : 'anak_l', look: null };
    c.look = Art.defaultLook(c.kind, n); story.chars.push(c); App.assignVoice(story, c); render();
  }
  function newBeat() { return { who: 'narator', text: '', emotion: 'netral', focus: null }; }

  function sceneCard(sc, i) {
    var th = h('canvas', { id: 'thumb' + i, width: '135', height: '240' });
    var times = Art.TIMES.map(function (t) { return [t.id, t.label]; }), sets = Art.SETTINGS.map(function (t) { return [t.id, t.label]; });
    var rain = h('input', { type: 'checkbox', checked: !!sc.rain, onchange: function () { sc.rain = rain.checked; redrawThumb(i); } });
    var chips = story.chars.map(function (c) {
      var cb = h('input', { type: 'checkbox', checked: sc.chars.indexOf(c.id) >= 0, onchange: function () {
        sc.chars = story.chars.filter(function (x) { return x === c ? cb.checked : sc.chars.indexOf(x.id) >= 0; }).map(function (x) { return x.id; }); redrawThumb(i);
      } });
      return h('label', { class: 'chip' }, [cb, c.name]);
    });
    var head = h('div', { class: 'scenehead' }, [th, h('div', {}, [
      h('div', { class: 'row' }, [h('b', {}, ['Adegan ' + (i + 1)])]),
      h('div', { class: 'chgrid', style: 'margin-top:6px' }, [
        h('div', {}, [h('label', {}, ['Tempat']), sel(sets, sc.setting, function (v) { sc.setting = v; redrawThumb(i); })]),
        h('div', {}, [h('label', {}, ['Waktu']), sel(times, sc.time, function (v) { sc.time = v; redrawThumb(i); })]),
        h('label', { class: 'chip', style: 'justify-self:start' }, [rain, 'Hujan'])
      ]),
      h('div', { class: 'hint', style: 'margin:6px 0 0' }, ['Tokoh di adegan ini (maksimal 4 tampil):']), h('div', { class: 'chips' }, chips)
    ])]);
    var spk = [['narator', 'Narator']].concat(story.chars.map(function (c) { return [c.id, c.name]; }));
    var foc = [['', '—']].concat(story.chars.map(function (c) { return [c.id, c.name]; }));
    var emo = Art.EMOTIONS.map(function (e) { return [e.id, e.label]; });
    var beats = sc.beats.map(function (b, k) {
      var ta = h('textarea', { rows: '2', value: b.text, oninput: function () { b.text = ta.value; App.updateEstimate(); } });
      var row = [sel(spk, b.who, function (v) { b.who = v; b.guess = false; if (v !== 'narator' && sc.chars.indexOf(v) < 0) sc.chars.push(v); render(); }), sel(emo, b.emotion || 'netral', function (v) { b.emotion = v; redrawThumb(i); })];
      if (b.who === 'narator') { var f = sel(foc, b.focus || '', function (v) { b.focus = v || null; }); f.title = 'Tokoh yang bereaksi pada kalimat narasi ini'; row.push(h('span', { class: 'hint', style: 'margin:0' }, ['tokoh yang bereaksi:']), f); }
      if (b.guess) row.push(h('span', { class: 'badge' }, ['cek pembicara']));
      if (b.gen) row.push(h('span', { class: 'badge gen' }, ['otomatis']));
      row.push(h('span', { style: 'flex:1' }));
      if (k > 0) row.push(h('button', { class: 'small', type: 'button', title: 'Mulai adegan baru dari baris ini', onclick: function () { splitScene(i, k); } }, ['Adegan baru di sini']));
      row.push(h('button', { class: 'small danger', type: 'button', onclick: function () { sc.beats.splice(k, 1); (sc.props || []).forEach(function (p) { if (p.bi > k) p.bi--; }); if (!sc.beats.length) story.scenes.splice(i, 1); render(); } }, ['Hapus']));
      return h('div', { class: 'beat' }, [h('div', { class: 'beatsel' }, row), ta, App.beatAddons ? App.beatAddons(b, render) : null]);
    });
    var foot = h('div', { class: 'actions', style: 'margin-top:6px' }, [
      h('button', { class: 'small', type: 'button', onclick: function () { sc.beats.push(newBeat()); render(); } }, ['+ Baris']),
      i > 0 ? h('button', { class: 'small', type: 'button', onclick: function () { mergeUp(i); } }, ['Gabung ke adegan sebelumnya']) : null,
      h('button', { class: 'small danger', type: 'button', onclick: function () { story.scenes.splice(i, 1); render(); } }, ['Hapus adegan'])
    ]);
    return h('div', { class: 'scene' }, [head, App.sceneAddons ? App.sceneAddons(sc, i, render, redrawThumb, story) : null].concat(beats).concat([foot]));
  }
  function splitScene(i, k) {
    var sc = story.scenes[i], rest = sc.beats.splice(k), props = sc.props || [];
    var moved = props.filter(function (p) { return p.bi >= k; }).map(function (p) { return { id: p.id, owner: p.owner, bi: p.bi - k }; }); sc.props = props.filter(function (p) { return p.bi < k; });
    story.scenes.splice(i + 1, 0, { setting: sc.setting, time: sc.time, rain: sc.rain, chars: sc.chars.slice(), beats: rest, props: moved, extras: (sc.extras || []).slice(), mood: sc.mood || 'auto' }); render();
  }
  function mergeUp(i) {
    var a = story.scenes[i - 1], b = story.scenes[i];
    var off = a.beats.length; a.props = (a.props || []); (b.props || []).forEach(function (p) { if (!a.props.some(function (q) { return q.id === p.id; })) a.props.push({ id: p.id, owner: p.owner, bi: p.bi + off }); });
    a.extras = (a.extras || []); (b.extras || []).forEach(function (x) { if (a.extras.indexOf(x) < 0) a.extras.push(x); });
    a.beats = a.beats.concat(b.beats); b.chars.forEach(function (id) { if (a.chars.indexOf(id) < 0) a.chars.push(id); }); story.scenes.splice(i, 1); render();
  }
  function renderScenes() {
    var box = $('#sceneList'); box.innerHTML = '';
    story.scenes.forEach(function (sc, i) { box.appendChild(sceneCard(sc, i)); });
    box.appendChild(h('button', { class: 'small', type: 'button', onclick: function () {
      var last = story.scenes[story.scenes.length - 1] || { setting: 'padang', time: 'siang', rain: false, chars: [] };
      story.scenes.push({ setting: last.setting, time: last.time, rain: last.rain, chars: last.chars.slice(), beats: [newBeat()] }); render();
    } }, ['+ Tambah adegan']));
    story.scenes.forEach(function (s, i) { redrawThumb(i); });
  }
  $('#addChar').onclick = function () { if (story) addChar(); };
})(typeof window !== 'undefined' ? window : globalThis);
