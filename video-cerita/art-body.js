/* Video Cerita v2.0.0 - art-body.js: tubuh boneka, pose emosi, gerak bicara dan jalan */
(function (root) {
  'use strict';
  var Art = root.Art, OUT = Art.OUT, ell = Art.ell, fillOut = Art.fillOut, RAD = Art.RAD, F = Art.face;

  var PROP = {
    anak_l: { legs: 100, torso: 112, R: 68, w: 90, arm: [50, 46], neck: 6, lw: 26, aw: 19 },
    anak_p: { legs: 98, torso: 108, R: 68, w: 84, arm: [48, 44], neck: 6, lw: 25, aw: 18, dress: true },
    dewasa_l: { legs: 172, torso: 140, R: 58, w: 118, arm: [66, 60], neck: 8, lw: 38, aw: 24 },
    dewasa_p: { legs: 165, torso: 134, R: 57, w: 100, arm: [62, 56], neck: 8, lw: 30, aw: 21, dress: true },
    kakek: { legs: 155, torso: 134, R: 57, w: 112, arm: [62, 56], neck: 8, lw: 36, aw: 23, cane: true },
    nenek: { legs: 148, torso: 128, R: 56, w: 106, arm: [58, 52], neck: 8, lw: 30, aw: 20, dress: true },
    kucing: { legs: 80, torso: 100, R: 64, w: 92, arm: [46, 42], neck: 4, lw: 26, aw: 19, tail: 'curl' },
    anjing: { legs: 110, torso: 120, R: 66, w: 100, arm: [54, 48], neck: 4, lw: 30, aw: 21, tail: 'wag' },
    kelinci: { legs: 90, torso: 104, R: 60, w: 90, arm: [48, 44], neck: 4, lw: 26, aw: 18, tail: 'puff' },
    kancil: { legs: 135, torso: 104, R: 56, w: 84, arm: [54, 50], neck: 4, lw: 20, aw: 16, tail: 'tuft' },
    harimau: { legs: 140, torso: 150, R: 68, w: 122, arm: [64, 58], neck: 4, lw: 36, aw: 26, tail: 'stripe' },
    buaya: { legs: 115, torso: 145, R: 66, w: 116, arm: [58, 52], neck: 4, lw: 34, aw: 24, tail: 'croc' }
  };
  Art.PROP = PROP;

  function limb(g, pts, w, col) {
    g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
    g.strokeStyle = OUT; g.lineWidth = w + 7; g.stroke(); g.strokeStyle = col; g.lineWidth = w; g.stroke();
  }
  function armPts(sx, sy, L1, L2, a1, a2, side) {
    var ex = sx + side * Math.sin(a1 * RAD) * L1, ey = sy + Math.cos(a1 * RAD) * L1;
    return [[sx, sy], [ex, ey], [ex + side * Math.sin(a2 * RAD) * L2, ey + Math.cos(a2 * RAD) * L2]];
  }

  // sudut lengan: dari arah bawah, positif = keluar. [atas, bawah]
  function poseOf(em, t, env, talking, seed, bt) {
    var s = seed * 1.7, p = { aL: [9, 6], aR: [9, 6], hr: 0, hy: 0, by: Math.sin(t * 2.2 + s) * 1.6, tx: 0, sc: 1 };
    var kick = Art.clamp(1 - bt / 0.4, 0, 1);
    if (em === 'senang') {
      var w = Math.sin(t * 5 + s);
      p.aL = [105 + 12 * w, 150 + 12 * w]; p.aR = [105 - 12 * w, 150 - 12 * w]; p.by -= Math.abs(Math.sin(t * 4 + s)) * 11; p.hr = Math.sin(t * 3 + s) * 4;
    } else if (em === 'sedih') {
      p.hr = -7; p.hy = 9; p.aL = [5, 3]; p.aR = [5, 3]; p.by += 3;
    } else if (em === 'marah') {
      var sh = Math.sin(t * 26 + s) * 2.5;
      p.aL = [32 + sh, 125]; p.aR = [32 - sh, 125]; p.tx = Math.sin(t * 30 + s) * 1.5; p.hy = -2; p.hr = Math.sin(t * 3) * 2;
    } else if (em === 'kaget') {
      p.aL = [80, 120]; p.aR = [80, 120]; p.by -= 26 * kick * Math.sin(Math.min(1, kick * 1.6) * Math.PI * 0.9); p.hy = -3;
    } else if (em === 'takut') {
      p.aL = [42, 150]; p.aR = [42, 150]; p.tx = Math.sin(t * 36 + s) * 2.2; p.sc = 0.96; p.hy = 3;
    } else if (talking) {
      var g1 = (Math.sin(t * 3.1 + s) * 0.5 + 0.5) * (0.3 + env * 0.9), g2 = (Math.sin(t * 2.3 + s * 2) * 0.5 + 0.5) * (0.2 + env * 0.5);
      p.aR = [22 + g1 * 40, 50 + g1 * 85]; p.aL = [12 + g2 * 25, 20 + g2 * 55];
    }
    if (talking) { p.hr += Math.sin(t * 8 + s) * env * 2.4; p.by -= env * 3.2; }
    return p;
  }

  function tail(g, kind, P, L, t, hipY) {
    var sw = Math.sin(t * (P.tail === 'wag' ? 9 : 2.2)) * (P.tail === 'wag' ? 14 : 6), bx = -P.w * 0.3, by = hipY - 20;
    g.lineCap = 'round';
    if (P.tail === 'curl' || P.tail === 'wag' || P.tail === 'stripe') {
      var pts = [[bx, by], [bx - 50, by - 20 + sw], [bx - 70, by - 80 + sw * 0.5]];
      limb(g, [pts[0], pts[1], pts[2]], P.tail === 'stripe' ? 22 : 15, L.skin);
      if (P.tail === 'stripe') { g.strokeStyle = L.hair; g.lineWidth = 6; g.beginPath(); g.moveTo(bx - 46, by - 28 + sw); g.lineTo(bx - 58, by - 12 + sw); g.stroke(); }
    } else if (P.tail === 'puff') { ell(g, bx - 18, by + 4, 20, 20); fillOut(g, '#fff', 3.5); }
    else if (P.tail === 'tuft') { ell(g, bx - 14, by - 4, 12, 18, -0.5); fillOut(g, L.hair, 3.5); }
    else if (P.tail === 'croc') { limb(g, [[bx, by], [bx - 60, by + 10 + sw], [bx - 110, by + 4 + sw * 1.5]], 26, L.skin); }
  }

  // ch: {kind, look:{skin,hair,shirt,pants}}; st: {x,y,s,emotion,open,env,t,bt,walk,wt,lookx,seed,holds:[{id,side,age}]}
  Art.drawPuppet = function (g, ch, st) {
    var kind = ch.kind, K = Art.KINDS[kind] || Art.KINDS.anak_l, P = PROP[kind] || PROP.anak_l, L = ch.look || Art.defaultLook(kind, 0);
    if (K.custom && Art.CREATURE && Art.CREATURE[kind]) { Art.CREATURE[kind](g, ch, st); return; }   // monster / hantu kecil (art-monster.js)
    var t = st.t || 0, em = st.emotion || 'netral', env = st.env || 0, seed = st.seed || 0;
    var talking = (st.open || 0) > 0.02 || env > 0.05;
    var po = poseOf(em, t, env, talking, seed, st.bt == null ? 9 : st.bt), sc = (st.s || 1) * po.sc;
    var holds = st.holds || [], holdBy = {}; holds.forEach(function (h) { holdBy[h.side] = h; });
    if ((holdBy[1] || holdBy[-1]) && (em === 'netral' || em === 'sedih')) { // memegang benda: lengan ditekuk ke depan
      var hb = Math.sin(t * 2.4 + seed) * 4; if (holdBy[1]) po.aR = [34 + hb, 82 + hb]; if (holdBy[-1]) po.aL = [34 - hb, 82 - hb];
    }
    var legsAnimal = !!K.animal, legCol = legsAnimal ? L.skin : L.pants, handCol = L.skin;
    g.save();
    g.fillStyle = 'rgba(0,0,0,0.22)'; ell(g, st.x, st.y + 6, P.w * 0.95 * sc, 15 * sc); g.fill();
    var walkAmt = st.walk ? 1 : 0, wsw = Math.sin((st.wt || 0) * 11 + seed) * 26 * walkAmt;
    g.translate(st.x + po.tx, st.y + po.by + (st.walk ? -Math.abs(Math.sin((st.wt || 0) * 11 + seed)) * 7 : 0)); g.scale(sc, sc);
    var hipY = -P.legs, shY = -(P.legs + P.torso) + 20, topY = -(P.legs + P.torso), headY = topY - P.neck - P.R * 0.9 + po.hy;
    if (P.tail) tail(g, kind, P, L, t, hipY);
    // kaki
    for (var s = -1; s <= 1; s += 2) {
      var ang = s * wsw * RAD, hx = s * P.w * 0.22, fx = hx + Math.sin(ang) * P.legs * 0.9, fy = -Math.max(0, (1 - Math.cos(ang))) * P.legs * 0.9;
      var legTop = P.dress && !legsAnimal ? -P.legs * 0.45 : hipY;
      limb(g, [[hx, legTop], [fx, fy - 6]], P.lw, P.dress && !legsAnimal ? L.skin : legCol);
      ell(g, fx + s * 4, fy - 4, P.lw * 0.78, P.lw * 0.38); fillOut(g, legsAnimal ? Art.shade(L.skin, -0.25) : '#3a2f3f', 3.5);
    }
    // badan
    var tw = P.w, shirt = L.shirt;
    if (P.dress) {
      g.beginPath(); g.moveTo(-tw * 0.42, topY + 6); g.quadraticCurveTo(-tw * 0.5, topY + P.torso * 0.5, -tw * 0.78, -P.legs * 0.42);
      g.lineTo(tw * 0.78, -P.legs * 0.42); g.quadraticCurveTo(tw * 0.5, topY + P.torso * 0.5, tw * 0.42, topY + 6);
      g.quadraticCurveTo(0, topY - 4, -tw * 0.42, topY + 6); g.closePath(); fillOut(g, shirt, 4.5);
      g.fillStyle = Art.shade(shirt, 0.35); g.fillRect(-tw * 0.77, -P.legs * 0.42 - 9, tw * 1.54, 9);
      if (kind === 'nenek' || kind === 'dewasa_p') { g.fillStyle = 'rgba(255,255,255,0.28)'; for (var d = 0; d < 7; d++) { ell(g, -tw * 0.5 + d * tw * 0.17, topY + P.torso * (0.35 + (d % 2) * 0.3), 4, 4); g.fill(); } }
    } else {
      Art.rrp(g, -tw / 2, topY, tw, P.torso + 14, 24); fillOut(g, shirt, 4.5);
      g.fillStyle = Art.shade(shirt, -0.2); g.fillRect(-tw / 2 + 3, -P.legs - 2, tw - 6, 12);
      if (kind === 'dewasa_l' || kind === 'kakek' || kind === 'anjing' || kind === 'harimau' || kind === 'buaya') {
        g.fillStyle = '#fff'; g.beginPath(); g.moveTo(-14, topY + 2); g.lineTo(0, topY + 24); g.lineTo(14, topY + 2); g.closePath(); g.fill(); g.lineWidth = 2.5; g.strokeStyle = OUT; g.stroke();
      }
      g.fillStyle = 'rgba(255,255,255,0.35)'; for (var b = 0; b < 3; b++) { ell(g, 0, topY + 34 + b * 26, 3.4, 3.4); g.fill(); }
    }
    // leher & kepala
    g.fillStyle = L.skin; g.fillRect(-P.R * 0.22, topY - P.neck - 6, P.R * 0.44, P.neck + 14);
    g.save(); g.translate(po.tx * 0.5 + (st.lookx || 0) * 3, headY); g.rotate(po.hr * RAD);
    Art.drawHead(g, kind, L, P.R, { emotion: em, open: st.open || 0, blink: F.blinkOf(t, seed + 3), lookx: st.lookx || 0, looky: 0, t: t });
    g.restore();
    // lengan
    var arms = [[-1, po.aL], [1, po.aR]];
    if (P.cane) { arms[1][1] = [16, 8]; }
    arms.forEach(function (a) {
      var side = a[0], an = a[1], sx = side * (tw / 2 - 8), pts = armPts(sx, shY, P.arm[0], P.arm[1], an[0], an[1], side);
      limb(g, pts, P.aw, handCol);
      limb(g, [pts[0], [pts[0][0] + (pts[1][0] - pts[0][0]) * 0.92, pts[0][1] + (pts[1][1] - pts[0][1]) * 0.92]], P.aw + 5, shirt);
      ell(g, pts[2][0], pts[2][1], P.aw * 0.72, P.aw * 0.72); fillOut(g, handCol, 3.5);
      var hd = holdBy[side]; if (hd) { g.save(); g.translate(pts[2][0], pts[2][1]); Art.drawProp(g, hd.id, { age: hd.age, t: t, u: P.R / 62 }); g.restore(); }
      if (P.cane && side === 1) { g.strokeStyle = '#6b4423'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(pts[2][0] + 2, pts[2][1] - 8); g.lineTo(pts[2][0] + 8, 0); g.stroke(); }
    });
    g.restore();
  };

  // gambar kecil satu tokoh (untuk daftar tokoh di storyboard)
  Art.drawAvatar = function (canvas, ch) {
    var g = canvas.getContext('2d'); g.clearRect(0, 0, canvas.width, canvas.height);
    var P = PROP[ch.kind] || PROP.anak_l, full = P.legs + P.torso + P.neck + P.R * 2 + 30, s = (canvas.height - 6) / full;
    g.save(); Art.drawPuppet(g, ch, { x: canvas.width / 2, y: canvas.height - 6, s: s, emotion: 'netral', t: 0.3, seed: 1 }); g.restore();
  };
})(typeof window !== 'undefined' ? window : this);
