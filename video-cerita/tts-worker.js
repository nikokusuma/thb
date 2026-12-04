/* Video Cerita v1.1.0 - tts-worker.js
   Suara Indonesia gratis yang berjalan di browser (tanpa API key): Piper, suara id_ID-news_tts-medium.
   Dijalankan di Web Worker lewat WebAssembly (fonemisasi eSpeak + ONNX Runtime).
   Alurnya diadaptasi dari piper_worker.js milik proyek 7kfpun/webtts (lisensi MIT)
   dan Piper milik rhasspy (lisensi MIT). Model suara diunduh dari Hugging Face sekali saja,
   lalu disimpan di Cache Storage browser. */
'use strict';

var blobCache = new Map();      // url -> Blob (selama worker hidup)
var blobUrlCache = new Map();   // url -> blob: URL
var phonemizeReady = false, ortReady = false;
var phonemizeUrls = {};
var session = null, sessionKey = '', modelConfig = null;
var queue = Promise.resolve();

function post(m, transfer) { self.postMessage(m, transfer || []); }

/* Coba beberapa alamat (cadangan) sampai ada yang berhasil. */
async function fetchBlobAny(urls, label, persist) {
  var lastErr = null;
  for (var i = 0; i < urls.length; i++) {
    try { return await fetchBlob(urls[i], label, persist); }
    catch (e) { lastErr = e; post({ kind: 'log', message: label + ': ' + urls[i] + ' gagal (' + e.message + ')' }); }
  }
  throw lastErr || new Error('Gagal mengunduh ' + label);
}

async function fetchBlob(url, label, persist) {
  if (blobCache.has(url)) return blobCache.get(url);
  var cache = null;
  if (persist && self.caches) {
    try {
      cache = await caches.open('video-faceless-v1') /* sengaja sama dengan Video Faceless: model suara 60 MB cukup diunduh sekali untuk dua aplikasi */;
      var hit = await cache.match(url);
      if (hit) {
        var b0 = await hit.blob();
        blobCache.set(url, b0);
        post({ kind: 'progress', label: label, loaded: b0.size, total: b0.size, cached: true });
        return b0;
      }
    } catch (e) { cache = null; }
  }
  var res = await fetch(url);
  if (!res.ok) throw new Error('HTTP ' + res.status);
  var total = Number(res.headers.get('content-length')) || 0;
  var chunks = [], loaded = 0;
  if (res.body && res.body.getReader) {
    var reader = res.body.getReader();
    for (;;) {
      var r = await reader.read();
      if (r.done) break;
      chunks.push(r.value); loaded += r.value.length;
      post({ kind: 'progress', label: label, loaded: loaded, total: total });
    }
  } else {
    chunks.push(new Uint8Array(await res.arrayBuffer()));
  }
  var blob = new Blob(chunks);
  if (cache) { try { await cache.put(url, new Response(blob)); } catch (e) { /* kuota penuh: abaikan */ } }
  blobCache.set(url, blob);
  return blob;
}

function blobUrl(url, blob) {
  if (!blobUrlCache.has(url)) blobUrlCache.set(url, URL.createObjectURL(blob));
  return blobUrlCache.get(url);
}

async function prepPhonemizer(cfg) {
  if (phonemizeReady) return;
  var js = await fetchBlobAny(cfg.phonemizeBases.map(function (b) { return b + 'piper_phonemize.js'; }), 'pustaka fonem');
  var wasmUrls = cfg.phonemizeBases.map(function (b) { return b + 'piper_phonemize.wasm'; });
  var dataUrls = cfg.phonemizeBases.map(function (b) { return b + 'piper_phonemize.data'; });
  var wasm = await fetchBlobAny(wasmUrls, 'mesin fonem');
  var data = await fetchBlobAny(dataUrls, 'data bahasa', true);
  phonemizeUrls.wasm = URL.createObjectURL(wasm);
  phonemizeUrls.data = URL.createObjectURL(data);
  importScripts(URL.createObjectURL(js));
  phonemizeReady = true;
}

function phonemize(text, voice) {
  return new Promise(function (resolve, reject) {
    var done = false;
    createPiperPhonemize({
      print: function (line) {
        if (done) return;
        try { var ids = JSON.parse(line).phoneme_ids; done = true; resolve(ids); }
        catch (e) { done = true; reject(e); }
      },
      printErr: function (m) { post({ kind: 'log', message: String(m) }); },
      locateFile: function (u) {
        if (u.endsWith('.wasm')) return phonemizeUrls.wasm;
        if (u.endsWith('.data')) return phonemizeUrls.data;
        return u;
      }
    }).then(function (mod) {
      try {
        mod.callMain(['-l', voice, '--input', JSON.stringify([{ text: text }]), '--espeak_data', '/espeak-ng-data']);
      } catch (e) { /* ExitStatus setelah selesai itu normal */ }
      setTimeout(function () { if (!done) { done = true; reject(new Error('Fonemisasi tidak menghasilkan data')); } }, 50);
    }).catch(function (e) { if (!done) { done = true; reject(e); } });
  });
}

async function prepOrt(cfg) {
  if (ortReady) return;
  var base = null, blob = null, lastErr = null;
  for (var i = 0; i < cfg.ortBases.length; i++) {
    try { blob = await fetchBlob(cfg.ortBases[i] + 'ort.min.js', 'ONNX Runtime'); base = cfg.ortBases[i]; break; }
    catch (e) { lastErr = e; }
  }
  if (!blob) throw lastErr || new Error('Gagal mengunduh ONNX Runtime');
  importScripts(URL.createObjectURL(blob));
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.proxy = false;
  ort.env.wasm.wasmPaths = base;
  ortReady = true;
}

async function getSession(cfg) {
  if (session && sessionKey === cfg.modelUrl) return session;
  var cfgBlob = await fetchBlob(cfg.configUrl, 'konfigurasi suara');
  modelConfig = JSON.parse(await cfgBlob.text());
  var modelBlob = await fetchBlob(cfg.modelUrl, 'model suara', true);
  var bytes = new Uint8Array(await modelBlob.arrayBuffer());
  post({ kind: 'status', message: 'Menyiapkan mesin suara…' });
  session = await ort.InferenceSession.create(bytes, { executionProviders: ['wasm'] });
  sessionKey = cfg.modelUrl;
  return session;
}

async function synth(job, cfg) {
  await prepPhonemizer(cfg);
  await prepOrt(cfg);
  var s = await getSession(cfg);
  var ids = await phonemize(job.text, modelConfig.espeak.voice);
  var inf = modelConfig.inference || {};
  var feeds = {
    input: new ort.Tensor('int64', BigInt64Array.from(ids, function (x) { return BigInt(x); }), [1, ids.length]),
    input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
    scales: new ort.Tensor('float32', Float32Array.from([inf.noise_scale || 0.667, job.lengthScale || inf.length_scale || 1, inf.noise_w || 0.8]), [3])
  };
  var out = await s.run(feeds);
  var pcm = new Float32Array(out.output.data);
  post({ kind: 'audio', id: job.id, sampleRate: modelConfig.audio.sample_rate, pcm: pcm }, [pcm.buffer]);
}

self.addEventListener('message', function (e) {
  var d = e.data;
  if (d.kind !== 'say') return;
  queue = queue.then(function () { return synth(d, d.cfg); })
    .catch(function (err) { post({ kind: 'error', id: d.id, message: (err && err.message) ? err.message : String(err) }); });
});
