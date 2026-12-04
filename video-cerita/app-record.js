/* Video Cerita v1.1.0 - app-record.js: perekam video (real-time, jam audio sebagai patokan) */
(function (root) {
  'use strict';
  var App = root.App, Art = root.Art, S = App.STYLE, W = Art.W, H = Art.H;

  App.pickMime = function () {
    var c = ['video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/mp4;codecs=avc1.4d002a,mp4a.40.2', 'video/mp4;codecs=avc1,mp4a.40.2', 'video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'];
    if (!window.MediaRecorder) return null;
    for (var i = 0; i < c.length; i++) { try { if (MediaRecorder.isTypeSupported(c[i])) return c[i]; } catch (e) { } }
    return '';
  };
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  // job: {plan, chars, timeline, title, author, credit, canvas, opts, onProgress(t,total), onWarn(msg)}
  App.renderVideo = async function (job) {
    var plan = job.plan, tl = job.timeline, canvas = job.canvas, ctx = canvas.getContext('2d');
    var AC = window.AudioContext || window.webkitAudioContext, ac = new AC(); if (ac.state !== 'running') await ac.resume();
    var dest = ac.createMediaStreamDestination();
    var limiter = ac.createDynamicsCompressor(); limiter.threshold.value = -3; limiter.knee.value = 0; limiter.ratio.value = 20; limiter.attack.value = 0.003; limiter.release.value = 0.1; limiter.connect(dest);
    var t0 = ac.currentTime + 0.2;
    plan.forEach(function (sc) { sc.beats.forEach(function (b) { if (!b.buf) return; var src = ac.createBufferSource(); src.buffer = b.buf; src.connect(limiter); src.start(t0 + sc.start + b.offset); }); });
    App.addMusic(ac, limiter, t0, tl.total, plan, job.opts); App.scheduleSfx(ac, limiter, t0, plan, job.opts);
    var stream = canvas.captureStream(30);
    dest.stream.getAudioTracks().forEach(function (tr) { stream.addTrack(tr); });
    var mime = App.pickMime(), opts = { videoBitsPerSecond: 4000000, audioBitsPerSecond: 128000 }; if (mime) opts.mimeType = mime;
    console.log('[VideoCerita] format rekam:', mime || '(pilihan browser)');
    var rec = new MediaRecorder(stream, opts), chunks = [];
    rec.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
    var stopped = new Promise(function (res) { rec.onstop = res; });
    var wake = null; try { if (navigator.wakeLock) wake = await navigator.wakeLock.request('screen'); } catch (e) { }
    var hiddenWarn = false;
    function vis() { if (document.hidden && !hiddenWarn) { hiddenWarn = true; job.onWarn && job.onWarn('Tab sempat tersembunyi saat merekam. Bagian itu bisa tersendat. Ulangi dengan tab tetap terbuka bila perlu.'); } }
    document.addEventListener('visibilitychange', vis);
    var p0 = performance.now(), useAudio = true, frames = 0;
    function now() { return useAudio ? ac.currentTime - t0 : (performance.now() - p0) / 1000 - 0.2; }
    rec.start(1000);
    await new Promise(function (resolve) {
      function frame() {
        var elapsed = (performance.now() - p0) / 1000;
        if (useAudio && elapsed > 1.5 && (ac.currentTime - t0) < 0.3) { useAudio = false; job.audioClockFallback = true; }
        var t = Math.max(0, now());
        if (t >= tl.total) { resolve(); return; }
        App.renderAt(ctx, job, t); frames++;
        job.onProgress && job.onProgress(t, tl.total);
        requestAnimationFrame(frame);
      }
      frame();
    });
    App.renderAt(ctx, job, tl.total - 0.01); job.frames = frames; job.recSeconds = (performance.now() - p0) / 1000;
    await sleep(350); rec.stop(); await stopped;
    document.removeEventListener('visibilitychange', vis);
    try { if (wake) wake.release(); } catch (e) { }
    try { stream.getTracks().forEach(function (t) { t.stop(); }); ac.close(); } catch (e) { }
    var type = rec.mimeType || mime || 'video/webm';
    return new Blob(chunks, { type: type.split(';')[0] });
  };
})(typeof window !== 'undefined' ? window : globalThis);
