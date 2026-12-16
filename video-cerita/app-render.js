/* Video Cerita v2.0.0 - app-render.js: rencana adegan, tata waktu, dan menggambar tiap frame (gaya sama untuk semua video) */
(function (root) {
  'use strict';
  var App = root.App, Art = root.Art, W = Art.W, H = Art.H, clamp = Art.clamp, rrp = Art.rrp;
  var S = App.STYLE = {
    accent: '#FFD84D', text: '#FFFFFF', font: '"Segoe UI", system-ui, -apple-system, Roboto, "Helvetica Neue", Arial, sans-serif',
    lead: 0.45, gap: 0.28, tail: 0.55, xfade: 0.35, credits: 4.5, musicGain: 0.07
  };
  function wc(s) { return s.split(/\s+/).filter(Boolean).length; }
  function weightOf(w) { var n = w.replace(/[^\p{L}\p{N}]/gu, '').length + 2; if (/[,;:]$/.test(w)) n += 3; if (/[.!?]$/.test(w)) n += 6; return n; }
  App.wc = wc;

  // rencana: judul + adegan cerita + "Tamat"
  App.buildPlan = function (story) {
    var chars = {}, opts = Object.assign({}, root.Cerita.ENRICH_DEFAULT, story.opts || {}); story.chars.forEach(function (c) { chars[c.id] = c; });
    var first = story.scenes[0] || { setting: 'padang', time: 'siang', rain: false, chars: [] }, last = story.scenes[story.scenes.length - 1] || first;
    var plan = [{ kind: 'title', setting: first.setting, time: first.time, rain: first.rain, chars: first.chars.slice(0, 3), beats: [{ who: 'narator', text: story.title, emotion: 'netral' }] }];
    story.scenes.forEach(function (sc, si) {
      var pb = { kind: 'story', setting: sc.setting, time: sc.time, rain: sc.rain, chars: sc.chars.slice(), props: opts.benda ? (sc.props || []).map(function (p) { return { id: p.id, owner: p.owner, bi: p.bi }; }) : [], extras: opts.hiasan ? (sc.extras || []).slice() : [], mood: sc.mood,
        beats: sc.beats.map(function (b) { return { who: b.who, text: b.text, emotion: b.emotion || 'netral', focus: b.focus || null, fx: opts.efek ? (b.fx || []).slice() : [] }; }) };
      pb.moodNow = opts.musik ? root.Cerita.moodOf(pb) : 'tenang'; pb.sfx = opts.efek ? root.Cerita.sfxPlan(pb, opts) : [];
      if (opts.musik === false) pb.moodNow = root.Cerita.moodOf(Object.assign({}, pb, { mood: sc.mood }));   // warna film tetap ikut suasana
      pb.cam = sc.cam || 'auto'; pb.camNow = pb.cam !== 'auto' && root.Cine.CAMS[pb.cam] ? pb.cam : root.Cine.autoCam(pb, si);
      plan.push(pb);
    });
    plan.push({ kind: 'tamat', setting: last.setting, time: last.time, rain: last.rain, chars: last.chars.slice(0, 3), beats: [{ who: 'narator', text: 'Tamat.', emotion: 'netral' }] });
    var stories = plan.filter(function (p) { return p.kind === 'story'; });
    plan[0].camNow = 'dorong'; plan[0].lookMood = stories.length ? stories[0].moodNow : 'tenang';
    plan[plan.length - 1].camNow = 'tarik'; plan[plan.length - 1].lookMood = 'tenang';
    return { plan: plan, chars: chars, opts: opts };
  };

  function beatWords(b) {
    var toks = b.text.split(/\s+/).filter(Boolean), tw = toks.reduce(function (a, w) { return a + weightOf(w); }, 0), acc = 0;
    b.words = toks.map(function (w) { var wt = weightOf(w), o = { w: w, t0: b.dur * acc / tw, t1: b.dur * (acc + wt) / tw }; acc += wt; return o; });
  }
  App.layout = function (plan) {
    var t = 0;
    plan.forEach(function (sc) {
      var cur = sc.kind === 'story' ? S.lead : 0.5;
      sc.beats.forEach(function (b, i) { if (i) cur += S.gap; b.offset = cur; beatWords(b); cur += b.dur; });
      sc.voiceEnd = cur; sc.start = t;
      sc.dur = sc.kind === 'story' ? cur + S.tail : Math.max(cur + 0.9, sc.kind === 'title' ? 2.8 : 2.0);
      t += sc.dur;
    });
    return { total: t + S.credits, creditsAt: t };
  };

  /* ---------- gambar ---------- */
  function strokeFill(ctx, text, x, y, fill, lw) {
    ctx.lineJoin = 'round'; ctx.lineWidth = lw; ctx.strokeStyle = 'rgba(0,0,0,0.88)'; ctx.strokeText(text, x, y); ctx.fillStyle = fill; ctx.fillText(text, x, y);
  }
  function wrapLines(ctx, text, maxW) {
    var words = text.split(/\s+/), lines = [], cur = '';
    words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; });
    if (cur) lines.push(cur); return lines;
  }
  var shade = null;
  function drawShade(ctx) {
    if (!shade) {
      var b = ctx.createLinearGradient(0, H * 0.6, 0, H); b.addColorStop(0, 'rgba(5,8,20,0)'); b.addColorStop(1, 'rgba(5,8,20,0.82)');
      var t = ctx.createLinearGradient(0, 0, 0, 220); t.addColorStop(0, 'rgba(5,8,20,0.55)'); t.addColorStop(1, 'rgba(5,8,20,0)');
      shade = { b: b, t: t };
    }
    ctx.fillStyle = shade.t; ctx.fillRect(0, 0, W, 220); ctx.fillStyle = shade.b; ctx.fillRect(0, H * 0.6, W, H * 0.4);
  }
  function drawTopPill(ctx, title) {
    ctx.font = '700 28px ' + S.font; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
    var t = title; while (ctx.measureText(t).width > 520 && t.length > 4) t = t.slice(0, -2);
    if (t !== title) t = t.trim() + '…';
    var w = ctx.measureText(t).width + 56, x = (W - w) / 2, y = 58;
    ctx.fillStyle = 'rgba(255,255,255,0.16)'; rrp(ctx, x, y, w, 52, 26); ctx.fill();
    ctx.fillStyle = S.accent; ctx.beginPath(); ctx.arc(x + 26, y + 26, 7, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.fillText(t, x + 42, y + 27);
  }
  App.chunkWords = function (ctx, words) {
    ctx.font = '800 60px ' + S.font;
    var chunks = [], cur = [], width = 0, sp = ctx.measureText(' ').width;
    words.forEach(function (wd, i) {
      var w = ctx.measureText(wd.w).width;
      if (cur.length && (width + sp + w > W * 0.86 || cur.length >= 5)) { chunks.push(cur); cur = []; width = 0; }
      cur.push(i); width += (cur.length > 1 ? sp : 0) + w;
      if (/[,.;:!?]$/.test(wd.w) && cur.length >= 2) { chunks.push(cur); cur = []; width = 0; }
    });
    if (cur.length) chunks.push(cur); return chunks;
  };
  function drawCaption(ctx, b, u) {
    if (!b.chunks || u < -0.02) return;
    var cur = 0; for (var i = 0; i < b.words.length; i++) { if (b.words[i].t0 <= u) cur = i; else break; }
    var chunk = null; for (var c = 0; c < b.chunks.length; c++) { if (b.chunks[c].indexOf(cur) >= 0) { chunk = b.chunks[c]; break; } }
    if (!chunk) return;
    ctx.font = '800 60px ' + S.font; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
    var sp = ctx.measureText(' ').width, widths = chunk.map(function (k) { return ctx.measureText(b.words[k].w).width; });
    var total = widths.reduce(function (a, v) { return a + v; }, 0) + sp * (chunk.length - 1), x = (W - total) / 2, y = H * 0.845;
    chunk.forEach(function (k, n) { strokeFill(ctx, b.words[k].w, x, y, k === cur ? S.accent : S.text, 12); x += widths[n] + sp; });
  }
  function drawSpeaker(ctx, ch) {
    ctx.font = '800 32px ' + S.font; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
    var w = ctx.measureText(ch.name).width + 78, x = (W - w) / 2, y = H * 0.772;
    ctx.fillStyle = 'rgba(0,0,0,0.55)'; rrp(ctx, x, y - 26, w, 52, 26); ctx.fill();
    ctx.fillStyle = (ch.look && ch.look.shirt) || S.accent; ctx.beginPath(); ctx.arc(x + 28, y, 12, 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = '#fff'; ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.fillText(ch.name, x + 52, y + 1);
  }
  function drawTitleHero(ctx, title, author, tt) {
    var a = clamp(tt / 0.6, 0, 1); ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(5,8,20,0.38)'; ctx.fillRect(0, 0, W, H);
    ctx.font = '800 32px ' + S.font; ctx.fillStyle = S.accent; ctx.fillText('CERITA PENDEK', W / 2, 160 + (1 - a) * 16);
    var fs = 88, lines; // ukuran huruf mengecil bila judul panjang, supaya blok judul tetap di atas tokoh
    for (; fs >= 56; fs -= 8) { ctx.font = '900 ' + fs + 'px ' + S.font; lines = wrapLines(ctx, title, W * 0.86); if (lines.length <= 2) break; }
    lines = lines.slice(0, 4); var lh = fs * 1.12, y0 = 218 + fs * 0.5 + (1 - a) * 20;
    lines.forEach(function (l, i) { strokeFill(ctx, l, W / 2, y0 + i * lh, '#fff', fs / 5.5); });
    var yb = y0 + (lines.length - 1) * lh + fs * 0.62;
    ctx.fillStyle = S.accent; rrp(ctx, W / 2 - 60, yb, 120, 9, 4.5); ctx.fill();
    if (author) { ctx.font = '700 32px ' + S.font; strokeFill(ctx, 'oleh ' + author, W / 2, yb + 48, '#fff', 8); }
    ctx.restore();
  }
  function drawTamat(ctx, tt) {
    var p = Art.ease(tt / 0.5), s = 0.6 + 0.4 * p + Math.sin(Math.min(tt, 1.2) * 6) * 0.015;
    ctx.save(); ctx.globalAlpha = clamp(tt / 0.3, 0, 1); ctx.translate(W / 2, H * 0.3); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = '900 150px ' + S.font; strokeFill(ctx, 'TAMAT', 0, 0, S.accent, 26); ctx.restore();
  }
  function drawCredits(ctx, tt, info) {
    var g = ctx.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#0b1020'); g.addColorStop(1, '#1c2c52'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    var a = clamp(tt / 0.6, 0, 1); ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; var cy = H * 0.34;
    ctx.fillStyle = S.accent; ctx.beginPath(); ctx.arc(W / 2, cy, 70, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#0b1020'; ctx.beginPath(); ctx.moveTo(W / 2 - 22, cy - 34); ctx.lineTo(W / 2 + 40, cy); ctx.lineTo(W / 2 - 22, cy + 34); ctx.closePath(); ctx.fill();
    ctx.font = '800 54px ' + S.font; ctx.fillStyle = '#fff'; ctx.fillText('Dibuat dengan', W / 2, cy + 130);
    ctx.font = '900 66px ' + S.font; ctx.fillStyle = S.accent; ctx.fillText(App.CFG.appName, W / 2, cy + 200);
    ctx.font = '700 36px ' + S.font; ctx.fillStyle = '#fff'; ctx.fillText(App.CFG.repo, W / 2, cy + 275);
    ctx.font = '500 22px ' + S.font; ctx.fillStyle = 'rgba(255,255,255,0.78)'; var y = H * 0.7; info.lines.forEach(function (l) { ctx.fillText(l, W / 2, y); y += 31; });
    ctx.restore();
  }
  App.creditLines = function (ctx, story) {
    ctx.font = '500 22px ' + S.font; var raw = [];
    if (story.author) raw.push('Cerita: ' + story.author);
    raw.push('Suara: Piper TTS (id_ID news_tts), nada per tokoh');
    raw.push('Gambar, efek suara, dan musik: dibuat otomatis dengan kode');
    return raw.map(function (r) { var l = r; while (ctx.measureText(l).width > W - 70 && l.length > 8) l = l.slice(0, -2); return l === r ? r : l.trim() + '…'; });
  };
  function drawProgress(ctx, p) { ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(0, H - 10, W, 10); ctx.fillStyle = S.accent; ctx.fillRect(0, H - 10, W * clamp(p, 0, 1), 10); }

  function mouthOpen(b, tt) {
    var u = tt - b.offset; if (u < 0 || u > b.dur) return 0;
    if (b.env) { var x = u * 30, i = Math.floor(x), f = x - i, e = (b.env[i] || 0) * (1 - f) + (b.env[i + 1] || 0) * f; return e < 0.12 ? 0 : Math.min(1, e * 1.1); }
    var v = Math.sin(u * 22); return v > -0.2 ? 0.45 + 0.4 * Math.sin(u * 17 + 1) : 0;
  }
  // keadaan panggung pada waktu tt di dalam satu adegan
  function stateAt(sc, tt) {
    var bi = -1, i, emo = {}, ids = sc.chars;
    for (i = 0; i < sc.beats.length; i++) { if (sc.beats[i].offset <= tt) bi = i; else break; }
    if (sc.kind === 'tamat') ids.forEach(function (id) { emo[id] = 'senang'; });
    else for (i = 0; i <= bi; i++) { var b = sc.beats[i], target = b.who !== 'narator' ? b.who : b.focus; if (target) emo[target] = b.emotion || 'netral'; }
    var st = { bi: bi, emo: emo, speaker: null, open: 0, bt: 9, props: [], fx: [] };
    if (sc.kind === 'story' && bi >= 0) {
      (sc.props || []).forEach(function (p) { if (p.bi <= bi && sc.beats[p.bi]) st.props.push({ id: p.id, owner: p.owner, age: tt - sc.beats[p.bi].offset }); });
      for (i = 0; i <= bi; i++) { var fb = sc.beats[i], fwho = fb.who !== 'narator' ? fb.who : fb.focus; (fb.fx || []).forEach(function (id) { var a = tt - fb.offset - 0.1, d = Art.FXDEF[id]; if (d && a >= 0 && a < d.life) st.fx.push({ id: id, who: fwho, age: a, seed: i }); }); }
    }
    if (bi >= 0) {
      var cb = sc.beats[bi]; st.bt = tt - cb.offset;
      if (cb.who !== 'narator' && tt <= cb.offset + cb.dur + 0.05) { st.speaker = cb.who; st.open = mouthOpen(cb, tt); }
    }
    return st;
  }
  App.cinematic = function (job) { return !job.opts || job.opts.gaya !== 'kartun'; };
  function drawSeg(ctx, sc, tt, job, noCaption) {
    var st = stateAt(sc, tt), cine = App.cinematic(job), z = 1 + 0.04 * clamp(tt / sc.dur, 0, 1);
    var sf = Art.fxScreen(st.fx);
    ctx.save();
    if (!cine) { ctx.translate(W / 2, H * 0.58); ctx.scale(z, z); ctx.translate(-W / 2, -H * 0.58); }
    if (sf.shake) ctx.translate(Math.sin(tt * 91) * sf.shake, Math.cos(tt * 77) * sf.shake * 0.8);
    Art.drawStage(ctx, sc, job.chars, { t: tt + sc.start * 0.37, enterT: sc.kind === 'tamat' ? 99 : tt, emotions: st.emo, speaker: st.speaker, open: st.open, bt: st.bt, charScale: sc.kind === 'title' ? 0.8 : 1, props: st.props, fx: st.fx, extras: sc.extras, cam: cine ? root.Cine.camAt(sc, tt) : null });
    ctx.restore();
    if (sf.flash) { ctx.fillStyle = 'rgba(255,255,255,' + sf.flash + ')'; ctx.fillRect(0, 0, W, H); }
    if (cine) root.Cine.applyLook(ctx, sc, Math.round((sc.start + tt) * 30));
    drawShade(ctx);
    if (sc.kind === 'title') { if (cine) root.Cine.drawTitle(ctx, job.title, job.author, tt, S.font, S.accent); else drawTitleHero(ctx, job.title, job.author, tt); }
    else if (sc.kind === 'tamat') { if (cine) root.Cine.drawTamat(ctx, tt, S.font); else drawTamat(ctx, tt); }
    else if (!noCaption && st.bi >= 0) {
      var b = sc.beats[st.bi];
      if (tt <= b.offset + b.dur + 0.25) { if (b.who !== 'narator' && job.chars[b.who]) drawSpeaker(ctx, job.chars[b.who]); drawCaption(ctx, b, tt - b.offset); }
    }
  }
  App.renderAt = function (ctx, job, t) {
    var plan = job.plan, tl = job.timeline, cine = App.cinematic(job);
    if (t >= tl.creditsAt) {
      drawCredits(ctx, t - tl.creditsAt, job.credit);
      if (cine) { var ct = t - tl.creditsAt, ca = Math.max(1 - clamp(ct / 0.5, 0, 1), clamp((ct - (tl.total - tl.creditsAt - 0.6)) / 0.6, 0, 1)); if (ca > 0) { ctx.fillStyle = 'rgba(0,0,0,' + ca + ')'; ctx.fillRect(0, 0, W, H); } }
      else drawProgress(ctx, t / tl.total);
      return;
    }
    var idx = 0; for (var i = 0; i < plan.length; i++) { if (t >= plan[i].start) idx = i; else break; }
    var sc = plan[idx], tt = t - sc.start;
    if (cine) { // potong dengan gelap sesaat (dip to black), tanpa pil judul dan bilah kemajuan
      drawSeg(ctx, sc, tt, job);
      var dk = root.Cine.dipAt(sc, tt, idx === plan.length - 1); if (dk > 0.001) { ctx.fillStyle = 'rgba(0,0,0,' + dk + ')'; ctx.fillRect(0, 0, W, H); }
      return;
    }
    if (idx > 0 && tt < S.xfade) {
      var prev = plan[idx - 1]; drawSeg(ctx, prev, prev.dur, job, true);
      ctx.save(); ctx.globalAlpha = tt / S.xfade; drawSeg(ctx, sc, tt, job); ctx.restore();
    } else drawSeg(ctx, sc, tt, job);
    drawTopPill(ctx, job.title); drawProgress(ctx, t / tl.total);
  };
})(typeof window !== 'undefined' ? window : globalThis);
