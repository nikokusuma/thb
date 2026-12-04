/* Video Cerita v1.0.0 - app-voice.js: konfigurasi, suara Piper (satu suara Indonesia) dengan nada berbeda tiap tokoh, dan data gerak mulut */
(function (root) {
  'use strict';
  var App = root.App = root.App || {};
  App.VERSION = '1.0.0';
  App.CFG = {
    hfBase: 'https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/news_tts/medium/',
    voiceFile: 'id_ID-news_tts-medium',
    phonemizeBases: ['https://cdn.jsdelivr.net/npm/@diffusionstudio/piper-wasm@1.0.0/build/', 'https://unpkg.com/@diffusionstudio/piper-wasm@1.0.0/build/'],
    ortBases: ['https://cdn.jsdelivr.net/npm/onnxruntime-web@1.18.0/dist/', 'https://cdnjs.cloudflare.com/ajax/libs/onnxruntime-web/1.18.0/'],
    repo: 'github.com/nikokusuma/thb', appName: 'Video Cerita'
  };
  // r = pengali nada (nada naik dan bicara lebih cepat), tempo = pengali lama bicara (>1 lebih lambat)
  App.VOICES = {
    narator: { label: 'Narator (suara asli)', r: 1.0, tempo: 1.0 },
    anak: { label: 'Anak-anak', r: 1.22, tempo: 0.97 },
    ibu: { label: 'Ibu / wanita dewasa', r: 0.88, tempo: 1.0 },
    bapak: { label: 'Bapak / pria dewasa', r: 0.72, tempo: 1.02 },
    nenek: { label: 'Nenek', r: 0.84, tempo: 1.12 },
    kakek: { label: 'Kakek', r: 0.64, tempo: 1.15 },
    kecil: { label: 'Hewan kecil / lucu', r: 1.38, tempo: 0.95 },
    besar: { label: 'Hewan besar / berat', r: 0.56, tempo: 1.08 }
  };
  // emosi sedikit mengubah nada dan kecepatan
  var EMO = { netral: [1, 1], senang: [1.05, 0.95], sedih: [0.95, 1.15], marah: [1.03, 0.93], kaget: [1.08, 0.95], takut: [1.06, 0.93] };
  App.VOICE_OFFSETS = [1, 1.07, 0.93, 1.13, 0.88];
  App.RMS = 0.11;

  function TTS(onProgress, onStatus) {
    var self = this, C = App.CFG;
    this.w = new Worker('tts-worker.js?v=' + App.VERSION);
    this.pending = {}; this.id = 0; this.logs = [];
    this.cfg = { modelUrl: C.hfBase + C.voiceFile + '.onnx', configUrl: C.hfBase + C.voiceFile + '.onnx.json', phonemizeBases: C.phonemizeBases, ortBases: C.ortBases };
    this.w.onmessage = function (e) {
      var d = e.data;
      if (d.kind === 'audio' && self.pending[d.id]) { self.pending[d.id].res({ pcm: d.pcm, sr: d.sampleRate }); delete self.pending[d.id]; }
      else if (d.kind === 'error' && self.pending[d.id]) { self.pending[d.id].rej(new Error(d.message)); delete self.pending[d.id]; }
      else if (d.kind === 'progress') onProgress && onProgress(d);
      else if (d.kind === 'status') onStatus && onStatus(d.message);
      else if (d.kind === 'log') self.logs.push(d.message);
    };
    this.w.onerror = function (e) {
      var err = new Error('Pekerja suara gagal dimulai' + (e && e.message ? ': ' + e.message : ''));
      Object.keys(self.pending).forEach(function (k) { self.pending[k].rej(err); delete self.pending[k]; });
    };
  }
  TTS.prototype.say = function (text, lengthScale) {
    var self = this;
    return new Promise(function (res, rej) {
      var id = ++self.id; self.pending[id] = { res: res, rej: rej };
      self.w.postMessage({ kind: 'say', id: id, text: text, cfg: self.cfg, lengthScale: lengthScale });
    });
  };
  TTS.prototype.close = function () { try { this.w.terminate(); } catch (e) { } };
  App.TTS = TTS;

  // ubah nada dengan resampling: r>1 nada naik dan lebih pendek (durasi dikompensasi lewat lengthScale)
  function resample(pcm, r) {
    var n = Math.floor(pcm.length / r), out = new Float32Array(n);
    for (var i = 0; i < n; i++) { var p = i * r, i0 = Math.floor(p), f = p - i0, a = pcm[i0], b = i0 + 1 < pcm.length ? pcm[i0 + 1] : a; out[i] = a * (1 - f) + b * f; }
    return out;
  }
  function trimNormalize(pcm) {
    var a = 0, b = pcm.length - 1, th = 0.008;
    while (a < b && Math.abs(pcm[a]) < th) a++;
    while (b > a && Math.abs(pcm[b]) < th) b--;
    var seg = pcm.slice(Math.max(0, a - 1300), Math.min(pcm.length, b + 1300)), sum = 0, peak = 0, i;
    for (i = 0; i < seg.length; i++) { var v = seg[i]; sum += v * v; var x = Math.abs(v); if (x > peak) peak = x; }
    var rms = Math.sqrt(sum / (seg.length || 1)) || 1e-6, g = Math.min(App.RMS / rms, 0.92 / (peak || 1));
    for (i = 0; i < seg.length; i++) seg[i] *= g;
    return seg;
  }
  // kekuatan suara per 1/30 detik (0..1) untuk gerak mulut
  App.envelope = function (pcm, sr) {
    var win = Math.max(1, Math.round(sr / 30)), n = Math.ceil(pcm.length / win), env = new Float32Array(n), i, j;
    for (i = 0; i < n; i++) { var s = 0, c = 0; for (j = i * win; j < Math.min(pcm.length, (i + 1) * win); j++) { s += pcm[j] * pcm[j]; c++; } env[i] = Math.sqrt(s / (c || 1)); }
    var sorted = Array.prototype.slice.call(env).filter(function (v) { return v > 0.01; }).sort(function (a, b) { return a - b; });
    var ref = sorted.length ? sorted[Math.floor(sorted.length * 0.9)] : 0.1;
    for (i = 0; i < n; i++) env[i] = Math.min(1, Math.pow(env[i] / (ref || 0.1), 0.8));
    var sm = new Float32Array(n); for (i = 0; i < n; i++) sm[i] = 0.25 * (env[i - 1] || 0) + 0.5 * env[i] + 0.25 * (env[i + 1] || 0);
    return sm;
  };

  // suara satu baris: voice = {preset, pitch}; kembalikan {pcm, sr, dur, env}
  App.synth = async function (tts, text, voice, emotion) {
    var V = App.VOICES[voice.preset] || App.VOICES.narator, E = EMO[emotion] || EMO.netral;
    var r = Math.max(0.45, Math.min(1.8, (voice.pitch || V.r) * E[0])), tempo = V.tempo * E[1];
    var ls = Math.max(0.45, Math.min(2.4, r * tempo));
    var res = await tts.say(text, ls);
    var pcm = trimNormalize(Math.abs(r - 1) > 0.01 ? resample(res.pcm, r) : res.pcm);
    return { pcm: pcm, sr: res.sr, dur: pcm.length / res.sr, env: App.envelope(pcm, res.sr) };
  };
})(typeof window !== 'undefined' ? window : globalThis);
