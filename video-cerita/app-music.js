/* Video Cerita v2.0.0 - app-music.js: musik latar buatan sendiri yang berganti suasana (tenang, ceria, sedih, tegang) mengikuti adegan */
(function (root) {
  'use strict';
  var App = root.App, S = App.STYLE;
  var MOODS = {
    tenang: { chords: [[220, 261.63, 329.63, 110], [174.61, 220, 261.63, 87.31], [196, 261.63, 329.63, 98], [196, 246.94, 293.66, 98]], dur: 4, lp: 1100, trem: [0.18, 0.12], gain: 1, type: 'triangle' },
    ceria: { chords: [[261.63, 329.63, 392, 130.81], [349.23, 440, 523.25, 174.61], [392, 493.88, 587.33, 196], [261.63, 329.63, 392, 130.81]], dur: 2.4, lp: 2000, trem: [0.5, 0.06], gain: 1.1, type: 'triangle' },
    sedih: { chords: [[220, 261.63, 329.63, 110], [174.61, 220, 261.63, 87.31], [146.83, 174.61, 220, 73.42], [164.81, 207.65, 246.94, 82.41]], dur: 5, lp: 760, trem: [0.12, 0.15], gain: 1.0, type: 'sine' },
    tegang: { chords: [[110, 116.54, 164.81, 55], [103.83, 110, 155.56, 51.91], [110, 123.47, 164.81, 55], [98, 103.83, 146.83, 49]], dur: 3, lp: 950, trem: [4.2, 0.3], gain: 1.15, type: 'sawtooth' },
    // seram ramah anak: dengung rendah minor yang pelan, sesekali nada kotak musik
    seram: { chords: [[110, 130.81, 164.81, 55], [103.83, 123.47, 155.56, 51.91], [110, 130.81, 164.81, 55], [116.54, 138.59, 174.61, 58.27]], dur: 6, lp: 560, trem: [0.22, 0.28], gain: 1.45, type: 'sine' }
  };
  var BOX = [880, 1046.5, 1318.5, 1244.5, 1046.5, 987.77, 880, 659.25];
  var PENTA = [523.25, 587.33, 659.25, 783.99, 880, 783.99, 659.25, 587.33];
  App.MOODS = Object.keys(MOODS);

  // segmen suasana: [{from, to, mood}] dalam detik sejak awal video
  function segments(plan, total, useMood) {
    var segs = [], storyMoods = plan.filter(function (s) { return s.kind === 'story'; });
    plan.forEach(function (sc, i) {
      var m = 'tenang';
      if (useMood) { if (sc.kind === 'story') m = sc.moodNow; else if (sc.kind === 'title') m = storyMoods.length ? storyMoods[0].moodNow : 'tenang'; else m = storyMoods.length ? storyMoods[storyMoods.length - 1].moodNow : 'tenang'; if (sc.kind === 'tamat' && (m === 'tegang' || m === 'seram')) m = 'tenang'; }
      var last = segs[segs.length - 1], to = sc.start + sc.dur;
      if (last && last.mood === m) last.to = to; else segs.push({ from: sc.start, to: to, mood: m });
    });
    segs.push({ from: plan.length ? plan[plan.length - 1].start + plan[plan.length - 1].dur : 0, to: total, mood: 'tenang' });
    if (segs.length > 1 && segs[segs.length - 2].mood === 'tenang') { segs[segs.length - 2].to = total; segs.pop(); }
    segs[0].from = 0; return segs;
  }

  App.addMusic = function (ac, out, t0, total, plan, opts) {
    var useMood = !opts || opts.musik !== false, segs = segments(plan || [], total, useMood);
    var cine = !opts || opts.gaya !== 'kartun', mg = cine ? S.musicGain * 1.35 : S.musicGain;
    var master = ac.createGain(), duck = ac.createGain();
    master.gain.setValueAtTime(0.0001, t0); master.gain.linearRampToValueAtTime(mg, t0 + 1.2);
    master.gain.setValueAtTime(mg, Math.max(t0 + 1.3, t0 + total - 3.4)); master.gain.linearRampToValueAtTime(0.0001, t0 + total - 0.2);
    master.connect(duck); duck.connect(out);
    // musik mengecil saat ada suara bicara, lalu naik lagi di jeda (ducking)
    duck.gain.setValueAtTime(1, t0);
    if (cine) (plan || []).forEach(function (sc) { sc.beats.forEach(function (b) {
      if (!b.buf || b.offset == null) return; var a = t0 + sc.start + b.offset;
      duck.gain.setTargetAtTime(0.5, Math.max(t0, a - 0.15), 0.06); duck.gain.setTargetAtTime(1, a + b.dur + 0.1, 0.25);
    }); });
    var used = {}; segs.forEach(function (s) { used[s.mood] = true; });
    Object.keys(used).forEach(function (name) {
      var M = MOODS[name], gate = ac.createGain(), lp = ac.createBiquadFilter(), trem = ac.createGain(), lfo = ac.createOscillator(), lg = ac.createGain();
      gate.gain.setValueAtTime(0.0001, t0);
      segs.forEach(function (s) { if (s.mood !== name) return; gate.gain.setTargetAtTime(M.gain, t0 + s.from, 0.45); gate.gain.setTargetAtTime(0.0001, t0 + s.to - 0.05, 0.45); });
      lp.type = 'lowpass'; lp.frequency.value = M.lp; lp.Q.value = 0.4; trem.gain.value = 1 - M.trem[1]; lfo.frequency.value = M.trem[0]; lg.gain.value = M.trem[1];
      lfo.connect(lg); lg.connect(trem.gain); lfo.start(t0); lfo.stop(t0 + total + 1); lp.connect(trem); trem.connect(gate); gate.connect(master);
      for (var v = 0; v < 4; v++) {
        var o = ac.createOscillator(); o.type = v === 3 ? 'sine' : M.type; o.frequency.setValueAtTime(M.chords[0][v], t0);
        for (var k = 1; k * M.dur < total + M.dur; k++) o.frequency.setTargetAtTime(M.chords[k % 4][v], t0 + k * M.dur, 0.4);
        var vg = ac.createGain(); vg.gain.value = (v === 3 ? 0.5 : 0.28) * (M.type === 'sawtooth' ? 0.55 : 1); o.connect(vg); vg.connect(lp); o.start(t0); o.stop(t0 + total + 1);
      }
      segs.forEach(function (s) {
        if (s.mood !== name) return;
        if (name === 'ceria') for (var t = s.from + 0.4, n = 0; t < s.to - 0.4; t += 0.3, n++) { // petikan nada riang
          var o2 = ac.createOscillator(), g2 = ac.createGain(); o2.type = 'triangle'; o2.frequency.value = PENTA[(n * 3 + (n >> 2)) % PENTA.length];
          g2.gain.setValueAtTime(0.0001, t0 + t); g2.gain.linearRampToValueAtTime(0.1, t0 + t + 0.02); g2.gain.exponentialRampToValueAtTime(0.0001, t0 + t + 0.28); o2.connect(g2); g2.connect(master); o2.start(t0 + t); o2.stop(t0 + t + 0.3);
        }
        if (name === 'seram') for (var q = s.from + 1.2, m = 0; q < s.to - 0.8; q += 1.6, m++) { // nada kotak musik yang pelan
          var o4 = ac.createOscillator(), g4 = ac.createGain(); o4.type = 'triangle'; o4.frequency.value = BOX[m % BOX.length];
          g4.gain.setValueAtTime(0.0001, t0 + q); g4.gain.linearRampToValueAtTime(0.07, t0 + q + 0.01); g4.gain.exponentialRampToValueAtTime(0.0001, t0 + q + 1.4); o4.connect(g4); g4.connect(master); o4.start(t0 + q); o4.stop(t0 + q + 1.5);
        }
        if (name === 'tegang') for (var u = s.from + 0.3; u < s.to - 0.3; u += 0.78) { // detak jantung
          [0, 0.17].forEach(function (d, j) { var o3 = ac.createOscillator(), g3 = ac.createGain(); o3.type = 'sine'; o3.frequency.setValueAtTime(70 - j * 10, t0 + u + d); o3.frequency.exponentialRampToValueAtTime(38, t0 + u + d + 0.12);
            g3.gain.setValueAtTime(0.0001, t0 + u + d); g3.gain.linearRampToValueAtTime(j ? 0.7 : 1, t0 + u + d + 0.01); g3.gain.exponentialRampToValueAtTime(0.0001, t0 + u + d + 0.16); o3.connect(g3); g3.connect(master); o3.start(t0 + u + d); o3.stop(t0 + u + d + 0.2); });
        }
      });
    });
  };
})(typeof window !== 'undefined' ? window : globalThis);
