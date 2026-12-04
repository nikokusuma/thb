/* Video Cerita v1.0.0 - art-stage.js: menata latar + tokoh dalam satu adegan */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H;
  var SLOT = { 1: [0.5], 2: [0.29, 0.71], 3: [0.18, 0.5, 0.82], 4: [0.13, 0.375, 0.625, 0.87] };
  var SIZE = { 1: 1.3, 2: 1.12, 3: 0.92, 4: 0.76 };
  Art.FEET_Y = H * 0.70;

  // scene: {setting,time,rain,chars:[id]}; chars: {id: tokoh}
  // o: {t, enterT, emotions:{id:emosi}, speaker:id|null, open:0..1, bt, thumb, charScale}
  Art.drawStage = function (g, scene, chars, o) {
    o = o || {};
    var t = o.t || 0, ids = (scene.chars || []).filter(function (id) { return chars[id]; }).slice(0, 4), n = ids.length;
    g.drawImage(Art.bgCanvas(scene.setting, scene.time, scene.rain), 0, 0);
    Art.drawBgFx(g, scene.setting, scene.time, scene.rain, t);
    if (!n) return;
    var slots = SLOT[n], size = SIZE[n] * (o.charScale || 1), enterT = o.enterT == null ? 99 : o.enterT;
    var order = ids.map(function (id, i) { return i; });
    order.sort(function (a, b) { return (ids[a] === o.speaker ? 1 : 0) - (ids[b] === o.speaker ? 1 : 0); });
    var speakerX = null;
    ids.forEach(function (id, i) { if (id === o.speaker) speakerX = slots[i] * W; });
    order.forEach(function (i) {
      var id = ids[i], ch = chars[id], e = Art.ease(enterT / 0.9), dir = slots[i] < 0.45 ? -1 : (slots[i] > 0.55 ? 1 : (i % 2 ? 1 : -1));
      var x = slots[i] * W + dir * W * 0.62 * (1 - e), isSp = id === o.speaker;
      var lookx = speakerX == null ? 0 : Art.clamp((speakerX - x) / 200, -1, 1);
      Art.drawPuppet(g, ch, {
        x: x, y: Art.FEET_Y, s: size * (isSp ? 1.035 : 1), emotion: (o.emotions && o.emotions[id]) || 'netral',
        open: isSp ? (o.open || 0) : 0, env: isSp ? (o.open || 0) : 0, t: t, bt: o.bt == null ? 9 : o.bt,
        walk: e < 1, wt: enterT, lookx: isSp ? 0 : lookx, seed: Art.hash(ch.name || id) % 50
      });
    });
  };

  // gambar mini adegan untuk storyboard
  Art.drawThumb = function (canvas, scene, chars, emotions) {
    var g = canvas.getContext('2d'); g.save(); g.scale(canvas.width / W, canvas.height / H);
    Art.drawStage(g, scene, chars, { t: 0.4, emotions: emotions || {}, thumb: true }); g.restore();
  };
})(typeof window !== 'undefined' ? window : this);
