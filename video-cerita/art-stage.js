/* Video Cerita v2.0.0 - art-stage.js: menata latar + tokoh dalam satu adegan */
(function (root) {
  'use strict';
  var Art = root.Art, W = Art.W, H = Art.H;
  var SLOT = { 1: [0.5], 2: [0.29, 0.71], 3: [0.18, 0.5, 0.82], 4: [0.13, 0.375, 0.625, 0.87] };
  var SIZE = { 1: 1.3, 2: 1.12, 3: 0.92, 4: 0.76 };
  Art.FEET_Y = H * 0.70;

  Art.stageLayout = function (scene, chars) {
    var ids = (scene.chars || []).filter(function (id) { return chars[id]; }).slice(0, 4), n = ids.length;
    return { ids: ids, n: n, slots: SLOT[n] || [], size: SIZE[n] || 1 };
  };
  // titik acuan tokoh di panggung (untuk efek): x, kaki, atas kepala, skala
  Art.anchor = function (scene, chars, id, charScale) {
    var L = Art.stageLayout(scene, chars), i = L.ids.indexOf(id); if (i < 0) return null;
    var P = Art.PROP[chars[id].kind] || Art.PROP.anak_l, size = L.size * (charScale || 1);
    return { x: L.slots[i] * W, feet: Art.FEET_Y, head: Art.FEET_Y - (P.legs + P.torso + P.neck + P.R * 2) * size, size: size };
  };
  // scene: {setting,time,rain,chars:[id]}; chars: {id: tokoh}
  // o: {t, enterT, emotions:{id:emosi}, speaker:id|null, open:0..1, bt, thumb, charScale,
  //     props:[{id,owner,age}], fx:[{id,who,age}], extras:[id]}
  Art.drawStage = function (g, scene, chars, o) {
    o = o || {};
    var t = o.t || 0, L = Art.stageLayout(scene, chars), ids = L.ids, n = L.n, cs = o.charScale || 1, cam = o.cam, cy = H * 0.58;
    if (cam) { // gaya sinematik: latar bergerak setengah dari kamera (parallax) dan sedikit diperbesar agar tepinya tidak terlihat
      var bz = 1.07 * (1 + (cam.z - 1) * 0.5); g.save(); g.translate(W / 2, cy); g.scale(bz, bz); g.translate(-W / 2 + cam.x * 0.5, -cy + cam.y * 0.5);
    }
    g.drawImage(Art.bgCanvas(scene.setting, scene.time, scene.rain), 0, 0);
    Art.drawBgFx(g, scene.setting, scene.time, scene.rain, t);
    if (o.extras && o.extras.length && Art.drawExtras) Art.drawExtras(g, o.extras, t, { setting: scene.setting, time: scene.time });
    if (cam) { g.restore(); g.save(); g.translate(W / 2, cy); g.scale(cam.z, cam.z); g.translate(-W / 2 + cam.x, -cy + cam.y); }
    var held = {}, gk = 0;
    (o.props || []).forEach(function (p) {
      var d = Art.PROPDEF && Art.PROPDEF[p.id]; if (!d) return;
      if (d.cls === 'held') { var ow = ids.indexOf(p.owner) >= 0 ? p.owner : ids[0]; if (!ow) return; (held[ow] = held[ow] || []); if (held[ow].length < 2) held[ow].push({ id: p.id, side: held[ow].length ? -1 : 1, age: p.age }); }
      else if (d.cls === 'sky') {
        g.save(); if (p.id === 'pesawat') g.translate(-120 + ((t * 85) % (W + 300)), H * 0.2); else g.translate(W * 0.5, H * 0.45);
        Art.drawProp(g, p.id, { age: p.age, t: t, u: 1 }); g.restore();
      } else { var sp = Art.propSpot('ground', gk++, n); g.save(); g.translate(sp.x, sp.y); Art.drawProp(g, p.id, { age: p.age, t: t, u: sp.u }); g.restore(); }
    });
    if (n) {
      var slots = L.slots, size = L.size * cs, enterT = o.enterT == null ? 99 : o.enterT;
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
          walk: e < 1, wt: enterT, lookx: isSp ? 0 : lookx, seed: Art.hash(ch.name || id) % 50, holds: e >= 1 ? (held[id] || []) : (held[id] || [])
        });
      });
    }
    if (o.fx && o.fx.length && Art.drawFx) {
      var list = [];
      o.fx.forEach(function (f) {
        var d = Art.FXDEF[f.id]; if (!d) return;
        if (d.scene) { list.push({ id: f.id, age: f.age, seed: f.seed || 0 }); return; }
        var a = Art.anchor(scene, chars, f.who && ids.indexOf(f.who) >= 0 ? f.who : ids[0], cs); if (!a) return;
        list.push({ id: f.id, age: f.age, x: a.x, y: a.head, feet: a.feet, size: a.size, seed: f.seed || 0 });
      });
      Art.drawFx(g, list);
    }
    if (cam) g.restore();
  };

  // gambar mini adegan untuk storyboard
  Art.drawThumb = function (canvas, scene, chars, emotions) {
    var g = canvas.getContext('2d'); g.save(); g.scale(canvas.width / W, canvas.height / H);
    var pr = (scene.props || []).map(function (p) { return { id: p.id, owner: p.owner, age: 9 }; });
    Art.drawStage(g, scene, chars, { t: 0.4, emotions: emotions || {}, thumb: true, props: pr, extras: scene.extras || [] }); g.restore();
  };
})(typeof window !== 'undefined' ? window : this);
