/* Video Cerita v2.0.0 - app-main.js: input cerita, alur membuat video, hasil, dan tes komponen */
(function (root) {
  'use strict';
  var App = root.App, Art = root.Art, Cerita = root.Cerita, $ = function (s) { return document.querySelector(s); };
  var running = false, lastUrl = null, DRAFT = 'video-cerita-draft-v1';

  $('#ver').textContent = 'v' + App.VERSION;
  function slug(s) { return (s || 'cerita').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'cerita'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fmtMB(b) { return (b / 1048576).toFixed(1) + ' MB'; }
  function show(id) { ['inputCard', 'boardCard', 'workCard', 'doneCard'].forEach(function (k) { $('#' + k).hidden = k !== id; }); window.scrollTo(0, 0); }
  function note(box, cls, text) { var d = document.createElement('div'); d.className = cls; d.textContent = text; $(box).appendChild(d); return d; }

  /* ---------- draft otomatis ---------- */
  var FIELDS = ['#title', '#author', '#story', '#idea', '#notes', '#script'], CHKS = ['#oBenda', '#oEfek', '#oHiasan', '#oMusik'], mode = 'idea';
  function saveDraft() { try { var d = { mode: mode, chk: CHKS.map(function (c) { return $(c).checked; }) }; FIELDS.forEach(function (f) { d[f] = $(f).value; }); localStorage.setItem(DRAFT, JSON.stringify(d)); } catch (e) { } }
  function setMode(m) { mode = m; $('#modeIdea').hidden = m !== 'idea'; $('#modeFull').hidden = m !== 'full'; $('#tabIdea').classList.toggle('on', m === 'idea'); $('#tabFull').classList.toggle('on', m === 'full'); saveDraft(); }
  try { var d = JSON.parse(localStorage.getItem(DRAFT) || 'null'); if (d) { FIELDS.forEach(function (f) { $(f).value = d[f] || (f === '#story' && d.text) || ''; }); (d.chk || []).forEach(function (v, i) { $(CHKS[i]).checked = v !== false; }); if (d.mode === 'full') setMode('full'); } } catch (e) { }
  FIELDS.forEach(function (s) { $(s).addEventListener('input', saveDraft); }); CHKS.forEach(function (s) { $(s).addEventListener('change', saveDraft); });
  $('#tabIdea').onclick = function () { setMode('idea'); }; $('#tabFull').onclick = function () { setMode('full'); };
  function readOpts() { return { benda: $('#oBenda').checked, efek: $('#oEfek').checked, hiasan: $('#oHiasan').checked, musik: $('#oMusik').checked, gaya: $('#oGaya').value || 'sinematik' }; }
  var sampleIdx = 0;
  $('#sample').onclick = function () { var L = Cerita.SAMPLES || [Cerita.SAMPLE], S = L[sampleIdx++ % L.length]; $('#title').value = S.title; $('#author').value = S.author || ''; $('#story').value = S.text; saveDraft(); };
  $('#clear').onclick = function () { $('#title').value = ''; $('#author').value = ''; $('#story').value = ''; saveDraft(); };
  var IDEA = {
    title: 'Budi dan Layang-layang', idea: 'Budi takut gelap, tapi ia harus mengambil layang-layangnya di hutan saat sore. Kunang-kunang membantunya pulang.',
    notes: 'Tokoh: Budi (anak laki-laki, baju merah), Nenek (nenek)\nLatar: hutan, sore\nAdegan 1: Di padang rumput, Budi bermain layang-layang bersama Nenek. Tiba-tiba angin kencang menerbangkan layang-layangnya ke hutan.\nAdegan 2: Budi masuk ke hutan yang mulai gelap sambil membawa senter. Ia gemetar ketakutan.\nAdegan 3: Malam tiba. Kunang-kunang bercahaya dan menuntun Budi pulang. Nenek memeluk Budi.\nPesan: Berani bukan berarti tidak takut.',
    script: 'Budi: Nek, lihat layang-layangku terbang tinggi!\nNenek: Hati-hati, Nak. Anginnya kencang sekali.\nBudi (kaget): Oh tidak! Layang-layangku terbang ke hutan!\n[Adegan 2]\nBudi (takut): Gelap sekali... aku takut.\nBudi: Aku harus berani. Layang-layangku ada di sana.\n[Adegan 3]\nBudi (senang): Terima kasih, kunang-kunang!\nNenek: Syukurlah kamu selamat, Nak. Nenek sayang sekali padamu.'
  };
  $('#ideaSample').onclick = function () { $('#title').value = IDEA.title; $('#idea').value = IDEA.idea; $('#notes').value = IDEA.notes; $('#script').value = IDEA.script; saveDraft(); };
  $('#ideaClear').onclick = function () { ['#title', '#idea', '#notes', '#script'].forEach(function (f) { $(f).value = ''; }); saveDraft(); };

  /* ---------- dari teks ke storyboard ---------- */
  $('#toBoard').onclick = function () {
    var text = $('#story').value.trim(), title = $('#title').value.trim(), author = $('#author').value.trim();
    var old = document.querySelector('#inputCard .err'); if (old) old.remove();
    function err(m) { var e = document.createElement('div'); e.className = 'err'; e.textContent = m; $('#inputCard').appendChild(e); }
    if (text.length < 30) return err('Ceritanya masih terlalu pendek. Tulis atau tempel ceritamu dulu.');
    var parsed;
    try { parsed = Cerita.parse(text); } catch (e) { return err('Cerita belum bisa dibaca: ' + e.message); }
    if (!parsed.scenes.length) return err('Tidak ada kalimat yang bisa dibaca dari cerita ini.');
    if (!title) title = 'Cerita Pendek';
    App.story = App.prepareStory(title, author, parsed, readOpts());
    if ($('#skip').checked) makeVideo(); else { show('boardCard'); App.showBoard(App.story); }
  };
  // dari ide + keterangan + skrip. go: langsung buat video (1 klik) atau tampilkan storyboard dulu
  function fromIdea(go) {
    var old = document.querySelector('#inputCard .err'); if (old) old.remove();
    function err(m) { var e = document.createElement('div'); e.className = 'err'; e.textContent = m; $('#modeIdea').appendChild(e); }
    var r; try { r = Cerita.fromIdea({ title: $('#title').value, idea: $('#idea').value, notes: $('#notes').value, script: $('#script').value }); } catch (e) { return err(e.message); }
    if (!r.parsed.scenes.length) return err('Belum ada kalimat yang bisa dijadikan adegan. Tulis ide atau skripnya lebih lengkap.');
    var st = App.prepareStory(r.title, $('#author').value.trim(), r.parsed, readOpts()); st.hints = r.hints; st.generated = r.generated; App.story = st;
    if (go) makeVideo(); else { show('boardCard'); App.showBoard(st); }
  }
  $('#oneClick').onclick = function () { fromIdea(true); };
  $('#ideaBoard').onclick = function () { fromIdea(false); };
  $('#backBtn').onclick = function () { show('inputCard'); };
  $('#makeBtn').onclick = function () { makeVideo(); };
  $('#editAgain').onclick = function () { show('boardCard'); App.showBoard(App.story); };
  $('#again').onclick = function () { show('inputCard'); };
  window.addEventListener('beforeunload', function (e) { if (running) { e.preventDefault(); e.returnValue = ''; } });

  /* ---------- membuat video ---------- */
  var STEPS = ['Storyboard', 'Suara', 'Buat video', 'Selesai'];
  function setStep(n) { var ol = $('#steps'); ol.innerHTML = ''; STEPS.forEach(function (s, i) { var li = document.createElement('li'); li.textContent = (i + 1) + '. ' + s; li.className = i < n ? 'done' : i === n ? 'on' : ''; ol.appendChild(li); }); }
  function status(t) { $('#status').textContent = t; }
  function bar(p) { $('#pbar').style.width = Math.max(0, Math.min(100, p * 100)) + '%'; }

  async function makeVideo() {
    if (running) return;
    var story = App.story; App.cleanStory(story);
    if (!story.scenes.length) { show('boardCard'); App.showBoard(story); return; }
    running = true; show('workCard'); $('#msgs').innerHTML = ''; bar(0);
    var cv = $('#cv'), c2 = cv.getContext('2d'), tmp = null;
    try {
      setStep(0); status('Menyusun adegan…');
      var bp = App.buildPlan(story), plan = bp.plan, beats = [];
      plan.forEach(function (sc) { sc.beats.forEach(function (b) { beats.push(b); }); });
      Art.bgCanvas && plan.forEach(function (sc) { Art.bgCanvas(sc.setting, sc.time, sc.rain); }); // siapkan latar lebih dulu

      setStep(1);
      var AC = window.AudioContext || window.webkitAudioContext; tmp = new AC();
      var voiceOK = true, done = 0, silent = 0, anyOK = false;
      App.onVoiceProgress = function (p) { status((p.cached ? 'Memuat ' : 'Mengunduh ') + p.label + (p.total ? ' ' + Math.round(p.loaded / p.total * 100) + '%' : '') + ' (sekali saja)'); if (p.total) bar(p.loaded / p.total * 0.5); };
      App.onVoiceStatus = function (m) { status(m); };
      var tts = App.getTTS();
      function noVoice(b) { b.buf = null; b.env = null; b.dur = Math.max(1.4, App.wc(b.text) * 0.4); }
      for (var i = 0; i < beats.length; i++) {
        var b = beats[i];
        if (!voiceOK || !/[\p{L}\p{N}]/u.test(b.text)) { noVoice(b); if (voiceOK) silent++; done++; continue; }
        status('Membuat suara ' + (i + 1) + ' dari ' + beats.length + '…'); bar(0.5 + 0.5 * done / beats.length);
        try {
          var v = b.who === 'narator' ? story.narVoice : (bp.chars[b.who] ? bp.chars[b.who].voice : story.narVoice);
          var r = await App.synth(tts, b.text, v, b.emotion);
          var buf = tmp.createBuffer(1, r.pcm.length, r.sr); buf.copyToChannel(r.pcm, 0);
          b.buf = buf; b.dur = r.dur; b.env = r.env; anyOK = true;
        } catch (e) {
          if (!anyOK) { voiceOK = false; plan.forEach(function (sc) { sc.beats.forEach(noVoice); }); note('#msgs', 'warn', 'Suara tidak bisa dimuat (' + e.message + '). Video dibuat tanpa suara. Periksa koneksi, lalu ulangi.'); }
          else { noVoice(b); silent++; }
        }
        done++;
      }
      if (silent && voiceOK) note('#msgs', 'warn', silent + ' baris tidak bisa disuarakan dan dibuat tanpa suara.');
      App.closeTTS(); try { tmp.close(); } catch (e) { } tmp = null;

      var tl = App.layout(plan);
      plan.forEach(function (sc) { sc.beats.forEach(function (b) { b.chunks = App.chunkWords(c2, b.words); }); });
      var job = {
        plan: plan, chars: bp.chars, timeline: tl, title: story.title, author: story.author, credit: { lines: App.creditLines(c2, story) }, canvas: cv, opts: bp.opts,
        onProgress: function (t, total) { bar(t / total); status('Merekam ' + Math.floor(t) + ' dari ' + Math.ceil(total) + ' detik. Biarkan tab ini tetap terbuka.'); },
        onWarn: function (m) { note('#msgs', 'warn', m); }
      };
      setStep(2); bar(0); status('Mulai membuat video…'); App.renderAt(c2, job, 0);
      var recProgress = job.onProgress, blob = null, caps = bp.opts.cara === 'rekam' ? null : await App.fastCaps();
      if (caps) { // mode cepat: frame digambar satu per satu lalu dijadikan MP4, tidak perlu menunggu real-time
        job.onStage = status;
        job.onProgress = function (t, total) { bar(t / total); status('Membuat video ' + Math.floor(t) + ' dari ' + Math.ceil(total) + ' detik (langsung MP4)…'); };
        try { blob = await App.renderVideoFast(job, caps); job.fast = caps; }
        catch (e) { console.warn('[VideoCerita] mode cepat gagal', e); note('#msgs', 'warn', 'Pembuatan MP4 langsung tidak berhasil (' + e.message + '), jadi video direkam real-time.'); job.onProgress = recProgress; }
      }
      if (!blob) blob = await App.renderVideo(job);
      setStep(3); bar(1); running = false;
      finish(blob, job, story);
    } catch (e) {
      running = false; App.closeTTS(); if (tmp) { try { tmp.close(); } catch (x) { } }
      console.error(e); status('Gagal: ' + e.message);
      note('#msgs', 'err', 'Video gagal dibuat: ' + e.message);
      var back = document.createElement('button'); back.textContent = 'Kembali ke storyboard'; back.onclick = function () { show('boardCard'); App.showBoard(App.story); }; $('#msgs').appendChild(back);
    }
  }

  function finish(blob, job, story) {
    if (lastUrl) URL.revokeObjectURL(lastUrl);
    lastUrl = URL.createObjectURL(blob); $('#out').src = lastUrl;
    var ext = /mp4/.test(blob.type) ? 'mp4' : 'webm', dl = $('#dl');
    dl.href = lastUrl; dl.download = slug(story.title) + '-cerita-v' + App.VERSION + '.' + ext; dl.textContent = 'Unduh video (' + ext.toUpperCase() + ', ' + fmtMB(blob.size) + ')';
    var box = $('#doneMsgs'); box.innerHTML = '';
    var fps = job.frames / Math.max(1, job.recSeconds);
    var lines = [];
    if (job.fast) lines.push(['est', 'Video ' + Math.round(job.timeline.total) + ' detik selesai dalam ' + Math.round(job.renderSeconds) + ' detik (langsung MP4, 30 fps penuh).']);
    if (job.fast && job.fast.acodec === 'opus') lines.push(['warn', 'Browser ini menyimpan suara MP4 dalam format Opus. Bila aplikasi lain (misalnya Instagram) menolak videonya, pilih "Rekam real-time" di storyboard lalu buat ulang.']);
    if (ext === 'webm') lines.push(['warn', 'Browser ini merekam dalam format WebM. Sebagian aplikasi (misalnya Instagram) lebih suka MP4. Bila gagal diunggah, buka di Chrome terbaru atau ubah dulu ke MP4.']);
    if (fps < 22) lines.push(['warn', 'Frame rate rekaman rendah (' + fps.toFixed(0) + ' fps) karena komputer sedang berat. Tutup tab lain lalu ulangi agar gerakan lebih halus.']);
    if (job.audioClockFallback) lines.push(['warn', 'Jam audio tidak berjalan, jadi waktu memakai jam biasa. Suara dan gambar mungkin sedikit tidak pas. Periksa videonya.']);
    (story.hints || []).forEach(function (m) { lines.push(['est', m]); });
    lines.forEach(function (l) { note('#doneMsgs', l[0], l[1]); });
    var out = ['Judul: ' + story.title]; if (story.author) out.push('Penulis: ' + story.author);
    out.push('', 'Naskah:');
    var names = {}; story.chars.forEach(function (c) { names[c.id] = c.name; });
    story.scenes.forEach(function (sc) { sc.beats.forEach(function (b) { out.push((b.who === 'narator' ? 'Narator' : (names[b.who] || 'Tokoh')) + ': ' + b.text); }); });
    out.push('', 'Dibuat dengan Video Cerita (' + App.CFG.repo + ')');
    $('#scriptTxt').textContent = out.join('\n'); show('doneCard');
  }
  $('#copyBtn').onclick = async function () {
    var t = $('#scriptTxt').textContent, b = $('#copyBtn');
    try { await navigator.clipboard.writeText(t); } catch (e) { var ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch (x) { } ta.remove(); }
    b.textContent = 'Tersalin'; setTimeout(function () { b.textContent = 'Salin teks'; }, 1500);
  };

  /* ---------- tes komponen ---------- */
  async function headOK(url) {
    var c = new AbortController(), tm = setTimeout(function () { c.abort(); }, 9000);
    try { var r = await fetch(url, { method: 'HEAD', signal: c.signal }); if (!r.ok) throw new Error('HTTP ' + r.status); return 'terjangkau'; }
    catch (e) { throw new Error(e.name === 'AbortError' ? 'waktu habis' : e.message); } finally { clearTimeout(tm); }
  }
  $('#testBtn').onclick = async function () {
    var ul = $('#testOut'); ul.innerHTML = ''; $('#testBtn').disabled = true;
    function line(ok, name, detail) { var li = document.createElement('li'); li.innerHTML = '<span class="' + (ok ? 'ok' : 'no') + '">' + (ok ? '✓' : '✗') + '</span> ' + esc(name) + (detail ? ' <span style="color:var(--mut)">(' + esc(detail) + ')</span>' : ''); ul.appendChild(li); }
    async function t(name, fn) { try { line(true, name, await fn()); } catch (e) { line(false, name, e.message); } }
    await t('Pembaca cerita', function () {
      var p = Cerita.parse(Cerita.SAMPLE.text);
      if (p.chars.length < 3 || p.scenes.length < 3) throw new Error('hasil tidak sesuai: ' + p.chars.length + ' tokoh, ' + p.scenes.length + ' adegan');
      return p.chars.length + ' tokoh, ' + p.scenes.length + ' adegan';
    });
    await t('Storyboard dari ide', function () {
      var r = Cerita.fromIdea({ title: IDEA.title, idea: IDEA.idea, notes: IDEA.notes, script: IDEA.script }), st = App.prepareStory(r.title, '', r.parsed, { benda: true, efek: true, hiasan: true, musik: true });
      var pr = 0, fx = 0; st.scenes.forEach(function (s) { pr += s.props.length; s.beats.forEach(function (b) { fx += b.fx.length; }); });
      if (st.scenes.length < 3 || pr < 2) throw new Error('hasil tidak sesuai: ' + st.scenes.length + ' adegan, ' + pr + ' benda');
      var r2 = Cerita.fromIdea({ title: '', idea: 'Budi takut gelap, tapi ia harus mengambil layang-layangnya di hutan.', notes: '', script: '' });
      return st.scenes.length + ' adegan, ' + pr + ' benda, ' + fx + ' efek; kerangka dari ide saja: ' + r2.parsed.scenes.length + ' adegan';
    });
    await t('Gambar benda, efek, hiasan', function () {
      var cv = document.createElement('canvas'); cv.width = 180; cv.height = 320; var g = cv.getContext('2d'), n = 0, k;
      var chars = { a: { id: 'a', name: 'A', kind: 'anak_l', look: Art.defaultLook('anak_l', 0) }, b: { id: 'b', name: 'B', kind: 'nenek', look: Art.defaultLook('nenek', 1) } };
      Art.PROPORDER.forEach(function (id) { g.clearRect(0, 0, 180, 320); g.save(); g.scale(0.25, 0.25); Art.drawStage(g, { setting: 'padang', time: 'siang', rain: false, chars: ['a', 'b'] }, chars, { t: 1.1, props: [{ id: id, owner: 'a', age: 9 }], fx: [], extras: [] }); g.restore(); n++; });
      Art.FXORDER.forEach(function (id) { g.save(); g.scale(0.25, 0.25); Art.drawStage(g, { setting: 'padang', time: 'siang', rain: false, chars: ['a', 'b'] }, chars, { t: 1, fx: [{ id: id, who: 'a', age: 0.2, seed: 1 }, { id: id, who: 'b', age: 1.0, seed: 2 }] }); g.restore(); n++; });
      g.save(); g.scale(0.25, 0.25); Art.drawStage(g, { setting: 'sungai', time: 'malam', rain: false, chars: ['a'] }, chars, { t: 2, extras: Art.EXTRAORDER }); g.restore();
      return Art.PROPORDER.length + ' benda, ' + Art.FXORDER.length + ' efek, ' + Art.EXTRAORDER.length + ' hiasan';
    });
    await t('Efek suara dan musik', async function () {
      var AC = window.AudioContext || window.webkitAudioContext, ac = new AC();
      try { App.SFX_TYPES.forEach(function (ty) { var b = App.sfxBuffer(ac, ty), d = b.getChannelData(0), mx = 0; for (var i = 0; i < d.length; i++) { if (!isFinite(d[i])) throw new Error(ty + ' berisi nilai rusak'); mx = Math.max(mx, Math.abs(d[i])); } if (mx < 0.9 || mx > 1.01) throw new Error(ty + ' terlalu pelan atau keras (' + mx.toFixed(2) + ')'); }); } finally { try { ac.close(); } catch (e) { } }
      return App.SFX_TYPES.length + ' bunyi, ' + App.MOODS.length + ' suasana musik';
    });
    await t('Gambar latar dan tokoh', function () {
      var cv = document.createElement('canvas'), n = 0; cv.width = 90; cv.height = 160;
      var kinds = Object.keys(Art.KINDS), chars = {}, ids = [];
      kinds.forEach(function (k, i) { chars['t' + i] = { id: 't' + i, name: k, kind: k, look: Art.defaultLook(k, i) }; ids.push('t' + i); });
      Art.SETTINGS.forEach(function (s) {
        Art.TIMES.forEach(function (tm) {
          var sc = { setting: s.id, time: tm.id, rain: n % 2 === 0, chars: ids.slice(n % 9, n % 9 + 3) }; n++;
          Art.drawThumb(cv, sc, chars, { t0: 'senang' });
        });
      });
      return Art.SETTINGS.length + ' tempat × ' + Art.TIMES.length + ' waktu, ' + kinds.length + ' jenis tokoh';
    });
    await t('Pustaka fonem (CDN)', function () { return headOK(App.CFG.phonemizeBases[0] + 'piper_phonemize.js'); });
    await t('ONNX Runtime (CDN)', function () { return headOK(App.CFG.ortBases[0] + 'ort.min.js'); });
    await t('Model suara Indonesia (Hugging Face)', function () { return headOK(App.CFG.hfBase + App.CFG.voiceFile + '.onnx.json'); });
    await t('Gaya sinematik (kamera, warna film)', function () {
      var cv = document.createElement('canvas'); cv.width = Art.W; cv.height = Art.H; var g = cv.getContext('2d');
      var sc = { kind: 'story', setting: 'kamar', time: 'malam', rain: false, chars: [], beats: [{ text: 'Tok, tok, tok!' }], moodNow: 'seram', start: 0, dur: 4 };
      sc.camNow = Cine.autoCam(sc, 0); Art.drawStage(g, sc, {}, { t: 1, cam: Cine.camAt(sc, 1) }); Cine.applyLook(g, sc, 3);
      return 'kamera "' + Cine.CAMS[sc.camNow].label.toLowerCase() + '", ' + Cine.CAM_ORDER.length + ' gerak kamera';
    });
    await t('Pembuat MP4 langsung', async function () {
      var c = await App.fastCaps(); if (!c) throw new Error('belum didukung browser ini; video akan direkam real-time');
      return 'video H.264, suara ' + (c.acodec === 'aac' ? 'AAC (cocok untuk Instagram)' : 'Opus');
    });
    await t('Perekam video', async function () { var m = App.pickMime(); if (m === null) throw new Error('MediaRecorder tidak didukung'); return /avc1/.test(m) ? 'MP4 (H.264)' : (m ? 'WebM' : 'format dipilih browser'); });
    await t('Web Worker + Web Audio', async function () { if (!window.Worker || !(window.AudioContext || window.webkitAudioContext)) throw new Error('tidak didukung'); return 'ok'; });
    await t('Penyimpanan (cache suara)', async function () { if (!window.caches) throw new Error('Cache Storage tidak tersedia, suara diunduh ulang tiap kali'); return 'ok'; });
    $('#testBtn').disabled = false;
  };
})(typeof window !== 'undefined' ? window : globalThis);
