/* Video Cerita v2.0.0 - app-export.js: membuat MP4 langsung, frame demi frame (WebCodecs + mp4-muxer).
   Setiap frame digambar dengan App.renderAt pada waktu yang tepat, jadi hasilnya selalu 30 fps penuh dan tab boleh disembunyikan.
   Bila browser tidak mendukung, aplikasi kembali ke perekam real-time (app-record.js). */
(function (root) {
  'use strict';
  var App = root.App, Art = root.Art, W = Art.W, H = Art.H, FPS = 30, SR = 48000;

  function tick() { return new Promise(function (r) { var ch = new MessageChannel(); ch.port1.onmessage = function () { r(); }; ch.port2.postMessage(0); }); }

  // kemampuan browser: {vcodec, acodec} atau null
  App.fastCaps = async function () {
    if (!window.VideoEncoder || !window.AudioEncoder || !window.VideoFrame || !window.AudioData || !window.OfflineAudioContext || !window.Mp4Muxer) return null;
    var vc = null, ac = null, i, c;
    var vlist = ['avc1.640028', 'avc1.4d0028', 'avc1.42002a', 'avc1.42001f'];
    for (i = 0; i < vlist.length && !vc; i++) { try { c = await VideoEncoder.isConfigSupported({ codec: vlist[i], width: W, height: H, bitrate: 6e6, framerate: FPS }); if (c.supported) vc = vlist[i]; } catch (e) { } }
    var alist = [['aac', 'mp4a.40.2'], ['opus', 'opus']];
    for (i = 0; i < alist.length && !ac; i++) { try { c = await AudioEncoder.isConfigSupported({ codec: alist[i][1], sampleRate: SR, numberOfChannels: 2, bitrate: 160000 }); if (c.supported) ac = alist[i]; } catch (e) { } }
    return vc && ac ? { vcodec: vc, acodec: ac[0], acodecStr: ac[1] } : null;
  };

  // audio lengkap (suara, musik, efek) dirender sekaligus tanpa diputar
  App.renderAudioOffline = async function (job) {
    var total = job.timeline.total, oac = new OfflineAudioContext(2, Math.ceil(total * SR) + SR, SR);
    var lim = oac.createDynamicsCompressor(); lim.threshold.value = -3; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.003; lim.release.value = 0.1; var post = oac.createGain(); post.gain.value = 0.88; lim.connect(post); post.connect(oac.destination);
    job.plan.forEach(function (sc) { sc.beats.forEach(function (b) { if (!b.buf) return; var s = oac.createBufferSource(); s.buffer = b.buf; s.connect(lim); s.start(sc.start + b.offset); }); });
    App.addMusic(oac, lim, 0, total, job.plan, job.opts); App.scheduleSfx(oac, lim, 0, job.plan, job.opts);
    return await oac.startRendering();
  };

  App.renderVideoFast = async function (job, caps) {
    var tl = job.timeline, canvas = job.canvas, ctx = canvas.getContext('2d'), err = null, n = Math.ceil(tl.total * FPS), t0 = performance.now();
    job.onStage && job.onStage('Menyiapkan suara dan musik…');
    var audio = await App.renderAudioOffline(job);
    var muxer = new Mp4Muxer.Muxer({
      target: new Mp4Muxer.ArrayBufferTarget(), fastStart: 'in-memory', firstTimestampBehavior: 'offset',
      video: { codec: 'avc', width: W, height: H, frameRate: FPS },
      audio: { codec: caps.acodec, numberOfChannels: 2, sampleRate: SR }
    });
    var venc = new VideoEncoder({ output: function (chunk, meta) { muxer.addVideoChunk(chunk, meta); }, error: function (e) { err = e; } });
    venc.configure({ codec: caps.vcodec, width: W, height: H, bitrate: 5000000, framerate: FPS, latencyMode: 'quality', avc: { format: 'avc' } });
    for (var i = 0; i < n; i++) {
      if (err) throw err;
      var t = Math.min(i / FPS, tl.total - 0.001);
      App.renderAt(ctx, job, t);
      var vf = new VideoFrame(canvas, { timestamp: Math.round(i * 1e6 / FPS), duration: Math.round(1e6 / FPS) });
      venc.encode(vf, { keyFrame: i % (FPS * 2) === 0 }); vf.close();
      while (venc.encodeQueueSize > 6) { if (err) throw err; await tick(); }
      if (i % 6 === 0) { job.onProgress && job.onProgress(t, tl.total); await tick(); }
    }
    await venc.flush(); if (err) throw err;
    job.onStage && job.onStage('Menyatukan suara…');
    var aenc = new AudioEncoder({ output: function (chunk, meta) { muxer.addAudioChunk(chunk, meta); }, error: function (e) { err = e; } });
    aenc.configure({ codec: caps.acodecStr, sampleRate: SR, numberOfChannels: 2, bitrate: 160000 });
    var L = audio.getChannelData(0), R = audio.getChannelData(1), len = Math.min(audio.length, Math.ceil(tl.total * SR)), step = 4800;
    for (var p = 0; p < len; p += step) {
      var m = Math.min(step, len - p), data = new Float32Array(m * 2); data.set(L.subarray(p, p + m), 0); data.set(R.subarray(p, p + m), m);
      var ad = new AudioData({ format: 'f32-planar', sampleRate: SR, numberOfFrames: m, numberOfChannels: 2, timestamp: Math.round(p / SR * 1e6), data: data });
      aenc.encode(ad); ad.close();
      while (aenc.encodeQueueSize > 12) { if (err) throw err; await tick(); }
    }
    await aenc.flush(); if (err) throw err;
    muxer.finalize();
    job.frames = n; job.recSeconds = tl.total; job.renderSeconds = (performance.now() - t0) / 1000;
    return new Blob([muxer.target.buffer], { type: 'video/mp4' });
  };
})(typeof window !== 'undefined' ? window : globalThis);
