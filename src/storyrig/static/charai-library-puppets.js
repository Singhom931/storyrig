/* Full CharAI animal and creature puppet catalogue; pinned upstream c9d07f2164db328e68bba929c2d8cb22748a74f3. */
/* Per-file source headers retained. See third_party/charai/NOTICE and LICENSE-CHARACTERS. */

/* extras/puppets/axolotl.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/axolotl.js - a pink axolotl with six feathery gills, stubby legs, a long finned tail and a smile that never goes away.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).axolotl = Q.make({
    name: 'axolotl', seed: 19, voice: 'squeak', stretch: false,
    body: { settle: 1, length: 78, chest: 32, leg: 16, head: 36, neck: 12, tail: 92, tailCarry: -6, tailCurve: 5, tuck: 0.1, thick: 1.5, paw: 1, mass: 4, neckAngle: 16, headAngle: 2, neckThick: 1.3, gallop: false, trotAt: 5, ramp: 0.4 },
    look: 'v2',
    v2: {
      palette: { coat: '#ffa9bf', cream: '#ffe3e2', mark: '#ee6f96', inner: '#ff7d9c', paw: '#ff95b0' }, tint: { shade: '#d56a94', rim: '#fff0e2' },
      R: 0.62, paw: 0.105, toe: 1.25, ankle: 0.70, line: 0.80, neck1: 0.72, fat: 1.04, legs: 1.05, under: { w: 0.40 }, pattern: { type: 'spots', size: 0.05, rows: [[20, 5], [44, 4]] }, shaggy: 1,
      tail: { r: [0.40, 0.34, 0.26, 0.18, 0.11, 0.05], fin: 0.24, finC: '#ff86a6' },
      head: {
        yaw: 32, seat: [0.46, 0.18], skull: [[0, 0, 0, 0.90], [0.14, -0.20, -0.42, 0.70], [0.14, -0.20, 0.42, 0.70]],
        ears: { type: 'none' }, gills: { color: '#f0557f', stalk: '#ffb7c8', len: 0.92 },
        muzzle: { long: 1, len: 1.22, w0: 0.56, w1: 0.44, u0: -0.24, u1: -0.24, wide: 0.26, gape: 26, short: 0.5 }, nose: { type: 'none' }, smile: 2.4, mouth: { u: -0.46, w: 0.70, f: 1.20, up: 0.26, open: 0.34, line: 5.4 }, chin: '#ffe3e2',
        freckles: '#e0648c', eyes: { lon: 42, lat: 10, w: 16, h: 19, c: ['#1c1018', '#3a1a30', '#a04a78'], iris: 1.3, pupil: 0.66 },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/babydragon.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/babydragon.js - a round lilac dragon chick with huge eyes and wings far too small for it, still wearing a piece of its egg.
// The motion is src/quad.js and src/drake.js (wings); the look is `v2`, drawn by src-human/8-beast.js and 9-beings.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const K = g.CharDrake; if (!K || !g.CharQuad) return;
  (g.CharPuppets = g.CharPuppets || {}).babydragon = K.make({
    name: 'babydragon', seed: 22, voice: 'chirp', wings: { height: 60, beat: 5.5, flySpeed: 7, flutter: 1 },
    body: { settle: 1, length: 50, chest: 48, leg: 24, head: 40, neck: 12, neckAngle: 58, headAngle: -2, neckThick: 1.2, tail: 56, tailCarry: -4, tailCurve: 12, tuck: 0.0, thick: 1.55, paw: 1, mass: 8, gallop: false, trotAt: 4.6, ramp: 0.35 },
    look: 'v2',
    v2: {
      palette: { coat: '#a98be8', cream: '#ffe6c2', mark: '#7a5cc4', spike: '#ff9ab0', wing: '#ffb0b4', horn: '#ffe2b0', claw: '#fff4dc', inner: '#ffb0b4' }, tint: { shade: '#6f58bc', shade2: '#8f74d4', rim: '#f6e2ff' }, shadeOver: '#b3a0dc', shadeOver2: '#d8cbee',
      R: 0.46, paw: 0.125, toe: 0.86, claw: 0.7, line: 0.86, neck1: 0.66, fat: 1.16, width: 1.05, legs: 1.0, under: { w: 0.56 }, bib: { w: 0.66, round: 1 }, plates: { n: 5, neck: 2 },
      tail: { r: [0.30, 0.24, 0.18, 0.13, 0.09, 0.05], spade: 0.24, spadeC: '#ff9ab0' }, spikes: { color: '#ff9ab0', h: 0.17, body: 3, neck: 1, tail: 4 }, wings: { size: 0.50, at: 0.70, arm: 0.70 },
      head: {
        yaw: 32, seat: [0.24, 0.42], skull: [[0, 0, 0, 0.95], [0.10, -0.26, -0.40, 0.68], [0.10, -0.26, 0.40, 0.68]],
        ears: { type: 'fin', lon: 84, lat: 14, len: 0.60, w: 0.36, dir: [-0.40, 0.40, 0.80], face: [0.8, 0.1, 0.5], color: '#ff9ab0', inner: '#ffd0cc' },
        muzzle: { long: 1, len: 1.26, w0: 0.50, w1: 0.38, u0: -0.30, u1: -0.32, wide: 0.16, gape: 32, short: 0.5 }, chin: true, nose: { type: 'hoof' }, smile: 2, mouth: { u: -0.52, w: 0.46, f: 1.24, up: 0.17, open: 0.30, line: 5.2 },
        horns: { type: 'nub', lon: 52, lat: 44, size: 1.0 }, topping: { type: 'shell', size: 0.92 },
        eyes: { lon: 32, lat: 4, w: 26, h: 31, c: ['#173a6a', '#2f9ac0', '#b4ffe0'], iris: 1.22, pupil: 0.58 },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/bear.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/bear.js - a big chestnut bear with a cream crescent on the chest and long pale claws.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).bear = Q.make({
    name: 'bear', seed: 9, voice: 'roar',
    body: { length: 128, chest: 84, leg: 58, head: 60, neck: 26, tail: 14, ear: 'round', tuck: 0.0, thick: 1.75, paw: 1, mass: 260,
      tailWidth: [0.2, 0.15], tailCarry: -30, neckAngle: 16, headAngle: -4, neckThick: 0.98, gallop: 'rotary', trotAt: 4, gallopAt: 9 },
    look: 'v2',
    v2: {
      palette: { coat: '#8a5136', cream: '#f3dcb2', mark: '#4a2822', inner: '#c98d6a', claw: '#fbeccb' },
      tint: { shade: '#4f2a32', rim: '#f2b878' }, R: 0.245, paw: 0.098, claw: 1.25, toe: 0.92, ankle: 1.0, neck1: 0.86, fat: 1.04, width: 1.12, legs: 1.0,
      tail: { r: [0.12, 0.12, 0.12, 0.11, 0.10, 0.08] },
      crescent: '#f3dcb2',
      head: {
        yaw: 34, seat: [0.34, 0.10], skull: [[0, 0, 0, 0.98], [0.08, -0.30, -0.38, 0.66], [0.08, -0.30, 0.38, 0.66]],
        ears: { type: 'round', lon: 62, lat: 48, len: 0.42, w: 0.31, dir: [-0.10, 0.84, 0.50] },
        cheek: { n: 3, r: 1.05, spike: 0.16, from: 2, to: -66 },
        muzzle: { len: 1.42, w0: 0.50, w1: 0.34, u0: -0.26, u1: -0.30, wide: 0.09, color: '#d9a877', gape: 32, pads: 0 },
        nose: { w: 0.24, h: 0.20, color: '#33202a' }, teeth: 0.8,
        eyes: { lon: 27, lat: 9, w: 17, h: 20, c: ['#1c1014', '#4a2418', '#a8602c'], iris: 1.2, pupil: 0.62, brow: { up: 25, w: 11, color: '#6a3a2a' } },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/bird.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/bird.js - the songbird in the new look: bluebird back, coral breast, a crest. This file is complete: its motion (the same as bird.js) is included.
// The look is `v2`, drawn by src-human/9-wild.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const TAU = Math.PI * 2;
  const frac = x => x - Math.floor(x);
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

  // blink: a short close at irregular, fixed times
  function blink(t) {
    const k = Math.floor(t / 2.3), bt = k * 2.3 + 0.4 + hash(k) * 1.4;
    return Math.abs(t - bt) < 0.08 ? 1 : 0;
  }

  // the numbers a state produces; every state returns the same keys so they can be blended
  const STEP = 0.36, AIR = [0.22, 0.8];   // one hop: crouch, airborne between AIR[0] and AIR[1] of the step, land
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const bell = u => (u <= 0 || u >= 1) ? 0 : Math.sin(Math.PI * u);
  function pose(state, since, t, ctx) {
    const p = { lift: 0, tilt: 0, wing: 0, spread: 0, head: 0, headTilt: 0, tail: 0, tuck: 0, blink: blink(t), beak: 0, sq: 0 };
    if (state === 'perch') {
      p.head = -1.5 * Math.max(0, Math.sin(t * 1.7)) ;           // small look-around bob
      p.headTilt = 10 * Math.sin(t * 0.9) * (Math.sin(t * 0.37) > 0.2 ? 1 : 0.2);
      p.tail = 6 * Math.max(0, Math.sin(t * 3.1)) * (frac(t / 3) < 0.25 ? 1 : 0);   // occasional tail flick
      p.lift = -0.8 * Math.sin(t * 3.0);                         // breathing
    } else if (state === 'hop') {
      // crouch (squash), spring (stretch), fly with the wings half open for balance, land (squash), settle
      const f = frac(since / STEP), a = (f - AIR[0]) / (AIR[1] - AIR[0]), air = bell(a);
      const crouch = bell(f / AIR[0]), land = bell((f - AIR[1]) / (1 - AIR[1]));
      p.sq = 0.15 * crouch + 0.2 * land - 0.12 * bell(clamp(a * 2.2, 0, 1));
      p.lift = 16 * Math.pow(air, 0.8) - 2.5 * (crouch + land);
      p.tilt = -10 * crouch + (-4 + 10 * a) * (air > 0 ? 1 : 0) + 6 * land;
      p.tuck = 0.75 * air; p.wing = 30 * air + 10 * Math.sin(Math.PI * 2 * a) * air; p.spread = 0.55 * air;
      p.tail = 14 * air - 8 * land; p.head = 2 * crouch - 2 * air + 2.5 * land;
    } else if (state === 'flap') {
      const w = Math.sin(since * TAU * 5.5);
      p.lift = 5 + 3 * w; p.wing = 18 + 52 * w; p.spread = 1; p.tilt = -12; p.tail = 8 + 6 * w; p.tuck = 0.3; p.beak = 0.6 * Math.max(0, Math.sin(since * 9));
    } else if (state === 'fly') {
      const w = Math.sin(since * TAU * 4.5);
      p.wing = 15 + 58 * w; p.spread = 1; p.tilt = -6 + 4 * w; p.tuck = 1; p.lift = 2 * w; p.tail = 4;
      const m = ctx && (ctx.moves || []).filter(q => q.t0 <= t).pop();
      if (m) {   // legs push off, fold away, and come forward again as the body rears back to brake
        const up = 1 - smooth((t - m.t0) / 0.16), fl = smooth((t - m.t1 + 0.42) / 0.3);
        p.tuck = 1 - Math.max(up, fl); p.tilt += -26 * Math.max(0.7 * up, fl); p.tail += 16 * fl; p.wing = p.wing * (1 - 0.7 * fl) + 30 * fl;
      }
    } else if (state === 'peck') {
      // lean in, a fast dart down until the beak meets the ground, a short hold, back up, look
      const f = frac(since / 0.5), n = Math.floor(since / 0.5);
      const dart = f < 0.2 ? smooth(f / 0.2) : f < 0.32 ? 1 : 1 - smooth((f - 0.32) / 0.3);
      p.tilt = 8 + 42 * Math.pow(dart, 0.8); p.head = 6 * dart; p.tail = -14 * dart; p.beak = f > 0.18 && f < 0.3 ? 0.4 : 0;
      p.headTilt = (1 - dart) * 8 * Math.sin(n * 2.1); p.sq = 0.06 * dart; p.wing = 4 * dart;
    } else if (state === 'sing') {
      p.beak = 0.5 + 0.5 * Math.sin(since * 14); p.head = -2; p.headTilt = -12; p.tail = 4 * Math.sin(since * 7);
    } else if (state === 'flutter') {
      // a short flutter straight up and back down onto the same spot, landing with a squash
      const T = 1.2, u = since / T, w = Math.sin(since * TAU * 9);
      const up = smooth(u / 0.38) * (1 - smooth((u - 0.6) / 0.28));
      const flying = u > 0.06 && u < 0.88 ? 1 : 0, land = bell((u - 0.86) / 0.14), crouch = bell(u / 0.08);
      p.lift = 46 * up - 3 * (land + crouch); p.sq = 0.28 * land + 0.2 * crouch - 0.08 * flying;
      p.wing = flying * (22 + 55 * w); p.spread = flying; p.tilt = -18 * flying + 6 * land;
      p.tail = flying * (12 + 5 * w) - 6 * land; p.tuck = 0.45 * flying; p.head = -1.5 * flying;
    }
    return p;
  }

  const spec = { name: 'bird', look: 'v2',
    v2: { palette: { coat: '#4f86d9', wing: '#5f9be8', flight: '#2f4f9a', bar: '#ffe7c4', breast: '#ff8a4c', belly: '#fff0d9', head: '#4f86d9', beak: '#ffbe3d', leg: '#e08a3c' },
      head: { R: 13, yaw: 34, beak: { len: 0.46, w: 0.24, h: 0.20, u: -0.16, gape: 44 }, crest: { n: 3, len: 0.42, a0: 76, a1: 132 }, blush: 'rgba(255,120,110,.6)',
        patches: [{ color: 'breast', pts: [[-70, -22], [-40, -8], [0, -14], [40, -8], [70, -22], [70, -80], [-70, -80]] }], eyes: { lon: 36, lat: 8, w: 21, h: 25, c: ['#241a2e', '#5a3524', '#d98a3a'] } } } };
  const bird = {
    name: 'bird', look: 'v2', height: 47, initial: 'perch', blend: 0.22, turnView: true, turnTime: 0.3,
    states: {
      perch: { loop: true, doc: 'sit still, look around' },
      hop: { travel: 'ground', step: STEP, stepLength: 34, blend: 0.1, then: 'perch', doc: 'hop along the ground to=' },
      flap: { dur: 1.2, then: 'perch', doc: 'flap the wings in place' },
      fly: { travel: 'air', speed: 260, then: 'perch', args: { up: 0, arc: 0 }, doc: 'fly in an arc to= a place or anchor; arc= px higher in the middle; up= px lands it that high (a branch, an animal\'s back)' },
      peck: { dur: 1.5, then: 'perch', doc: 'peck at the ground three times' },
      sing: { dur: 1.5, then: 'perch', doc: 'open the beak and sing' },
      flutter: { dur: 1.2, then: 'perch', blend: 0.12, doc: 'flutter straight up and land on the same spot' },
    },
    pose, render: (p, t, env) => g.CharBody && g.CharBody.wild ? g.CharBody.wild.song(spec, p, Object.assign({ t }, env)) : '',
    // hops move the bird only while it is in the air, so its feet never slide; other moves ease in and out
    ease(u, m) {
      u = clamp(u, 0, 1);
      if (!m.step) return 0.45 * smooth(u) + 0.55 * (1 - (1 - u) * (1 - u));   // off the ground at once, then braking all the way in
      const n = m.n, k = Math.min(n - 1, Math.floor(u * n)), f = u * n - k;
      return (k + smooth((f - AIR[0]) / (AIR[1] - AIR[0]))) / n;
    },
    draw: (t, state, since) => bird.render(pose(state, since, t), t),
  };
  (g.CharPuppets = g.CharPuppets || {}).bird = bird;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/bison.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/bison.js - a heavy American bison: a high hump, a shaggy dark front half with a beard, short curved horns and light hindquarters.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).bison = Q.make({
    name: 'bison', seed: 14, voice: 'roar', wag: false,
    body: { length: 150, chest: 84, leg: 74, head: 58, neck: 30, tail: 60, ear: 'none', tuck: 0.30, settle: true, thick: 1.10, paw: 1, foot: 'hoof', mass: 800,
      tailWidth: [0.08, 0.10], tailCarry: -48, tailCurve: 4, neckAngle: 4, headAngle: -18, trotAt: 3.4, gallopAt: 8.5, neckThick: 1.1, hump: { n: 1, size: 0.42, at: 0.80 } },
    look: 'v2',
    v2: {
      palette: { coat: '#b0713f', cream: '#e9c79a', mark: '#4b2a26', robe: '#4b2a26', cape: '#7b472d', inner: '#d59a80', hoof: '#3f2c34', horn: '#e6d2ae', brush: '#4b2a26' },
      tint: { shade: '#7c4236', rim: '#ffcf8e' }, R: 0.215, hoof: 0.052, cloven: 1, hoofHigh: 0.95, hoofWide: 1.1, neck1: 0.90, legs: 0.98,
      tail: { r: [0.075, 0.055, 0.045, 0.04, 0.04, 0.036], brush: 0.34 }, robe: { hump: 0.62 },
      head: {
        yaw: 40, seat: [-0.10, 0.10], down: 22, coat: '#5c342b', skull: [[0, 0, 0, 0.94], [0.28, -0.24, -0.20, 0.70], [0.28, -0.24, 0.20, 0.70]],
        horns: { type: 'curve', lon: 78, lat: 40, size: 1.0 }, mop: { size: 1 }, beard: { size: 1 },
        ears: { type: 'leaf', lon: 92, lat: 16, len: 0.44, w: 0.20, dir: [-0.42, -0.10, 0.80], face: [0.9, 0.1, 0.2] },
        cheek: { n: 4, r: 1.06, spike: 0.26, from: 4, to: -74, color: '#4b2a26' },
        muzzle: { long: 1, len: 1.62, w0: 0.60, w1: 0.50, u0: -0.30, u1: -0.50, wide: 0.13, gape: 20, short: 0.4 }, chin: '#4b2a26',
        nose: { type: 'hoof' }, lip: { w: 5 }, end: { color: '#33222a', size: 0.94, back: 0.02, drop: 0.2 },
        eyes: { lon: 42, lat: 4, w: 19, h: 20, c: ['#1c0f12', '#5a2a18', '#c47a34'], iris: 1.25, pupil: 0.58, brow: { up: 20, tilt: 0.5, w: 9, color: '#2f1a1c' } },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/camel.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/camel.js - a proud sandy camel with a shaggy crown, sleepy lashes and a woven blanket with tassels.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).camel = Q.make({
    name: 'camel', seed: 10,
    body: { length: 146, chest: 76, leg: 128, head: 54, neck: 104, tail: 44, ear: 'none', tuck: 0.35, thick: 1.12, paw: 1, foot: 'hoof', mass: 500,
      tailWidth: [0.1, 0.14], tailCarry: 20, neckAngle: 40, neckBend: 30, headAngle: -12, trot: 'pace', trotAt: 3, gallopAt: 9, neckThick: 0.86, hump: { n: 1, size: 0.85, at: 0.5 } },
    look: 'v2',
    v2: {
      palette: { coat: '#dfae6c', cream: '#f8e3bd', mark: '#8a5534', inner: '#e8b796', hoof: '#6a4a42', brush: '#8a5534' },
      tint: { shade: '#a0644e', rim: '#ffeab8' }, R: 0.122, hoof: 0.046, cloven: 1, hoofHigh: 0.95, hoofWide: 1.1, neck1: 0.86, legs: 0.96,
      tail: { r: [0.08, 0.065, 0.055, 0.05, 0.05, 0.045], brush: 0.34 }, blanket: { color: '#c8403f', trim: '#f2c14e', dot: '#2f9a94', tassel: '#2f9a94', from: 0.24, to: 0.76, deg: 92 },
      head: {
        yaw: 46, seat: [0.34, 0.24], down: 26, skull: [[0, 0, 0, 0.94], [0.30, -0.24, -0.18, 0.70], [0.30, -0.24, 0.18, 0.70]],
        ears: { type: 'leaf', lon: 82, lat: 48, len: 0.46, w: 0.22, dir: [-0.40, 0.74, 0.50], face: [0.9, 0.2, 0.2] },
        tuft: { n: 5, len: 0.40, w: 1.05, color: '#a96d42' }, cheek: { n: 3, r: 1.0, spike: 0.22, from: -14, to: -76, color: '#a96d42' },
        muzzle: { long: 1, len: 1.98, w0: 0.56, w1: 0.44, u0: -0.24, u1: -0.44, wide: 0.12, gape: 20, short: 0.35 }, chin: 1,
        nose: { type: 'hoof' }, lip: { w: 5 }, lid: 0.30,
        eyes: { lon: 40, lat: 12, w: 23, h: 25, c: ['#170c12', '#4a2016', '#b56a30'], iris: 1.3, pupil: 0.62, brow: { up: 25, w: 12, color: '#a96d42' } },
        end: { color: 'cream' },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/capybara.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/capybara.js - a calm capybara with half-closed eyes and an orange balanced on its head.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).capybara = Q.make({
    name: 'capybara', seed: 15, voice: 'purr', stretch: false,
    body: { settle: 1, length: 112, chest: 74, leg: 38, head: 54, neck: 22, tail: 8, tailCarry: -40, neckAngle: 34, headAngle: -3, neckThick: 1.15, tuck: 0.0, thick: 1.5, mass: 55, gallop: 'transverse', trotAt: 4.4, gallopAt: 10 },
    look: 'v2',
    v2: {
      palette: { coat: '#b0744a', cream: '#e3b684', mark: '#6a4034', inner: '#8a5444', muzzle: '#8a5644', paw: '#6e4a42' }, tint: { shade: '#7a4644', rim: '#f6cf95' },
      R: 0.27, paw: 0.080, toe: 0.96, ankle: 0.9, neck1: 0.92, fat: 1.06, width: 1.05,
      tail: { r: [0.05, 0.05, 0.05, 0.045, 0.04, 0.03] }, shaggy: 1,
      head: {
        yaw: 44, seat: [0.42, 0.18], skull: [[0, 0, 0, 0.92], [0.24, -0.26, -0.22, 0.72], [0.24, -0.26, 0.22, 0.72]],
        ears: { type: 'round', lon: 104, lat: 52, len: 0.32, w: 0.23, dir: [-0.20, 0.84, 0.50] },
        muzzle: { long: 1, len: 1.86, w0: 0.68, w1: 0.60, u0: -0.24, u1: -0.30, wide: 0.12, gape: 16, short: 0.5 }, end: { color: 'muzzle', size: 0.80, back: 0.02, drop: -0.24 }, chin: '#c58c5e',
        nose: { type: 'hoof' }, lip: { w: 4.6 }, lid: 0.46, smile: 1, tuft: { n: 3, len: 0.16, w: 0.5 },
        eyes: { lon: 46, lat: 20, w: 19, h: 22, c: ['#1c1014', '#3c1e1a', '#8a5230'], iris: 1.25, pupil: 0.62, brow: { up: 22, w: 8, color: '#7a4a38' } },
        topping: { type: 'orange' },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/cat.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/cat.js - a sleek midnight cat with a white bib and socks, mint eyes and a bell on a yellow collar.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).cat = Q.make({
    name: 'cat', seed: 8, voice: 'meow',
    body: { length: 66, chest: 30, leg: 36, head: 32, neck: 17, tail: 72, ear: 'prick', tuck: 0.35, thick: 1.12, paw: 1,
      tailWidth: [0.34, 0.24], tailCarry: 44, tailCurve: 6, neckAngle: 46, headAngle: -2, gallop: false, trotAt: 5.2, ramp: 0.4, hunter: true },
    look: 'v2',
    v2: {
      palette: { coat: '#474564', cream: '#fff3e6', mark: '#2c2a42', inner: '#f0a3a6', claw: '#ffffff' },
      tint: { shade: '#262341', shade2: '#3a3558', rim: '#c9b3e0' }, lineC: 'rgba(20,14,40,.8)', shadeOver: '#8f7fb8', shadeOver2: '#c3b0d8', R: 0.345, paw: 0.080, line: 0.78, neck1: 0.55,
      socks: { front: 0.24, hind: 0.20 }, bib: { w: 0.66 }, under: { w: 0.16 },
      tail: { r: [0.13, 0.125, 0.12, 0.12, 0.125, 0.11], tip: '#fff3e6' }, collar: { color: '#f2b632', at: 0.60, bell: 0.20, w: 0.12 },
      head: {
        yaw: 32, seat: [0.20, 0.20], skull: [[0, 0, 0, 0.96], [0.12, -0.30, -0.36, 0.62], [0.12, -0.30, 0.36, 0.62]],
        ears: { type: 'prick', lon: 58, lat: 56, len: 0.82, w: 0.42, dir: [-0.10, 0.92, 0.36], out: 0.80, fur: '#fff3e6' },
        cheek: { n: 2, r: 1.0, spike: 0.24, from: -6, to: -52 },
        muzzle: { len: 1.08, w0: 0.36, w1: 0.24, u0: -0.34, u1: -0.36, wide: 0.11, color: '#fff3e6', gape: 44 },
        nose: { w: 0.12, h: 0.12, color: '#ef8f94', rim: '#ffd9d4' }, whiskers: 1, teeth: 0, lip: { w: 3.2 },
        eyes: { lon: 31, lat: 0, w: 25, h: 29, c: ['#0f5a52', '#35b48e', '#c9f59a'], iris: 1.22, pupil: 0.60, slit: 0.72 },
        patches: [{ color: 'cream', pts: [[0, 40], [-10, 8], [-26, -24], [-60, -40], [-80, -84], [80, -84], [60, -40], [26, -24], [10, 8]] }],
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-bear.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-bear.js - a very large, dark brown bear with gentle eyes. Format: see puppets/bird.js.
// Faces right with the feet at (0, 0). Built on a tiny skeleton: hip, shoulder and head points
// plus four paw targets; the legs are solved with two-bone IK, so every state is a set of points.
// About 300 px tall sitting, 300 on all fours to the top of the head, 390 standing, at scale 1.
// States:
//   stand    (holds) on all fours, breathing
//   lurk     (default, holds) sitting hunched in the dark: only two glowing eyes show
//   whimper  (holds) sitting, a thorn in the raised front paw, sobbing; fades up out of the dark
//            over 1.6 s (use it when a light reaches the bear)
//   relief   (1.6 s, then sit) the thorn is gone: shakes the paw, looks at it, brightens
//   sit      (holds) sitting, content
//   rise     (holds) rears up from sitting to full height on the hind legs, paws up (1.3 s)
//   bow      (holds) comes down from full height onto all fours, head low, eyes shut (1.2 s)
//   nuzzle   (2.4 s, then stand) rubs its lowered head against whoever is in front
//   walk(to) (ground, 130 px/s) lumbering walk on all fours
// The thorn's grip point in whimper is at (170, -96) in puppet px (see sets/forest.js anchor thorn).
(function (g) {
  'use strict';
  const TAU = Math.PI * 2;
  const r1 = v => Math.round(v * 10) / 10;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const lerp = (a, b, u) => a + (b - a) * u;
  const frac = x => x - Math.floor(x);
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const C = { fur: '#5e3c27', furFar: '#472c1c', furLight: '#80573a', belly: '#74503a', muzzle: '#b8916a', muzzleDark: '#8e6a4c',
    line: '#23150d', nose: '#1a100b', earIn: '#a3755a', eye: '#1b120c', claw: '#e8dcc4', pad: '#3b2519', mouth: '#5c2320',
    thorn: '#c9995c', thornLight: '#f0d2a0', glow: '#ffd25a', glowCore: '#fff3b8', tear: '#bfe4ff', night: '#08070d' };

  function blink(t) {
    const k = Math.floor(t / 3.1), bt = k * 3.1 + 0.6 + hash(k + 3) * 1.8;
    return Math.abs(t - bt) < 0.09 ? 1 : 0;
  }
  // ---- key poses (puppet px, y up is negative) ----
  const KEYS = ['hipX', 'hipY', 'shX', 'shY', 'hdX', 'hdY', 'headA', 'nfX', 'nfY', 'ffX', 'ffY', 'npX', 'npY', 'fpX', 'fpY',
    'mouth', 'eye', 'sad', 'glow', 'dark', 'thorn', 'tear', 'happy'];
  const BASE = { mouth: 0, eye: 1, sad: 0, glow: 0, dark: 0, thorn: 0, tear: 0, happy: 0, nfY: 0, ffY: 0 };
  const P = (o) => Object.assign({}, BASE, o);
  const SIT = P({ hipX: -40, hipY: -64, shX: 14, shY: -200, hdX: 30, hdY: -52, headA: 10, nfX: 62, ffX: 80, npX: 66, npY: -92, fpX: 72, fpY: -86 });
  const LURK = P({ hipX: -40, hipY: -64, shX: 22, shY: -188, hdX: 34, hdY: -40, headA: 4, nfX: 62, ffX: 80, npX: 80, npY: -100, fpX: 72, fpY: -86, glow: 1, dark: 1, thorn: 1 });
  const WHIMPER = P({ hipX: -40, hipY: -64, shX: 40, shY: -190, hdX: 34, hdY: -46, headA: 20, nfX: 62, ffX: 80, npX: 138, npY: -88, fpX: 80, fpY: -84, sad: 1, thorn: 1, eye: 0.6, tear: 1 });
  const UP = P({ hipX: -18, hipY: -128, shX: -4, shY: -276, hdX: 36, hdY: -30, headA: -14, nfX: -8, ffX: 18, npX: 80, npY: -385, fpX: 48, fpY: -400, mouth: 0.55 });
  const FOURS = P({ hipX: -78, hipY: -122, shX: 70, shY: -128, hdX: 66, hdY: -8, headA: 6, nfX: -84, ffX: -62, npX: 78, npY: 0, fpX: 100, fpY: 0 });
  const BOW = P({ hipX: -74, hipY: -126, shX: 74, shY: -112, hdX: 100, hdY: 6, headA: 30, nfX: -84, ffX: -62, npX: 86, npY: 0, fpX: 104, fpY: 0, eye: 0, happy: 1 });
  const mix = (A, B, u) => { const o = {}; for (const k of KEYS) o[k] = lerp(A[k], B[k], u); return o; };

  function pose(state, since, t) {
    let p;
    const br = Math.sin(t * 1.7);   // breathing
    if (state === 'lurk') {
      p = Object.assign({}, LURK);
      p.shY += 2 * br; p.headA += 4 * Math.sin(t * 0.6);
      p.glow = 0.85 + 0.15 * Math.sin(t * 2.1);
      p.eye = blink(t) ? 0 : 1;
    } else if (state === 'whimper') {
      p = Object.assign({}, WHIMPER);
      const sob = Math.pow(Math.max(0, Math.sin(t * TAU * 0.75)), 2);
      p.shY += -5 * sob + 2 * br; p.hdY += 4 * sob; p.headA += 4 * sob;
      p.mouth = 0.2 + 0.5 * sob;
      p.npX += 2.2 * Math.sin(t * 31); p.npY += 2 * Math.sin(t * 27 + 1);   // the hurt paw trembles
      p.dark = 1 - smooth(since / 1.6);
      p.glow = 1 - smooth(since / 0.9);
      p.tear = frac(t / 1.6) + 0.001;
      p.eye = blink(t) ? 0 : 0.6;
      if (since < 0.6) p.mouth *= since / 0.6;
    } else if (state === 'relief') {
      const u = clamp(since / 1.6, 0, 1), env = Math.sin(Math.PI * Math.min(1, since / 0.9));
      p = mix(WHIMPER, SIT, smooth((since - 0.7) / 0.9));
      p.thorn = 0; p.tear = 0; p.sad = 1 - smooth(since / 0.6); p.eye = blink(t) ? 0 : lerp(0.7, 1, smooth(since / 0.5));
      p.npY += 12 * env * Math.sin(since * 22); p.npX += 4 * env * Math.sin(since * 22 + 1);   // shakes the paw
      p.headA = lerp(28, 6, smooth((since - 0.6) / 0.8)); p.hdX += 4 * env;
      p.mouth = 0.35 * env; p.happy = smooth((since - 0.5) / 0.8) * (1 - u * 0);
    } else if (state === 'sit') {
      p = Object.assign({}, SIT);
      p.shY += 2 * br; p.headA += 3 * Math.sin(t * 0.7); p.eye = blink(t) ? 0 : 1; p.happy = 0.6;
    } else if (state === 'rise') {
      const u = smooth(since / 1.3), o = Math.sin(Math.PI * clamp((since - 1.0) / 0.6, 0, 1));
      p = mix(SIT, UP, u);
      p.shY -= 6 * o; p.hdY -= 4 * o;   // a little overshoot at the top
      p.mouth = UP.mouth * smooth((since - 0.7) / 0.4) * (0.75 + 0.25 * Math.sin(t * 5));
      p.npX += 3 * Math.sin(t * 2.2) * u; p.fpX += 3 * Math.sin(t * 2.4 + 1) * u;
      p.eye = blink(t) ? 0 : 1;
    } else if (state === 'bow') {
      const u = smooth(since / 1.2);
      p = mix(UP, BOW, u);
      p.eye = lerp(1, 0, smooth((since - 0.7) / 0.4));
      p.hdY += 2 * Math.sin(t * 1.4) * u; p.headA += 2 * Math.sin(t * 1.1) * u;
      p.happy = u;
    } else if (state === 'nuzzle') {
      p = Object.assign({}, BOW);
      const w = Math.min(1, since / 0.3), env = Math.sin(Math.PI * Math.min(1, since / 2.4));
      p.hdX += 8 * w * env * Math.sin(since * 6.5) + 6 * w; p.hdY += 4 * env * Math.sin(since * 6.5 + 1.2);
      p.headA += 7 * env * Math.sin(since * 6.5 + 0.4);
      p.eye = 0; p.happy = 1; p.mouth = 0.12 * env;
    } else if (state === 'walk') {
      p = Object.assign({}, FOURS);
      const f = 0.85, ph = since * TAU * f, A = 30;
      const foot = (base, phase) => [base + A * Math.sin(ph + phase), 13 * Math.max(0, Math.cos(ph + phase))];
      let q;
      q = foot(FOURS.nfX, 0); p.nfX = q[0]; p.nfY = q[1];
      q = foot(FOURS.npX, Math.PI / 2); p.npX = q[0]; p.npY = -q[1];
      q = foot(FOURS.ffX, Math.PI); p.ffX = q[0]; p.ffY = q[1];
      q = foot(FOURS.fpX, 1.5 * Math.PI); p.fpX = q[0]; p.fpY = -q[1];
      p.hipY += 3 * Math.sin(2 * ph); p.shY += 3 * Math.sin(2 * ph + 1.2);
      p.hdY += 3 * Math.sin(2 * ph + 1.6); p.headA += 3 * Math.sin(2 * ph);
      p.eye = blink(t) ? 0 : 1; p.happy = 0.8;
    } else {   // stand
      p = Object.assign({}, FOURS);
      p.shY += 2 * br; p.hipY += 1 * br; p.headA += 4 * Math.sin(t * 0.6); p.hdY += 2 * Math.sin(t * 0.9);
      p.eye = blink(t) ? 0 : 1; p.happy = 0.5;
    }
    return p;
  }

  // two-bone IK: from root R toward target T with segment lengths a, b; s = +1 / -1 picks the bend side
  function ik(R, T, a, b, s) {
    const dx = T[0] - R[0], dy = T[1] - R[1], d0 = Math.hypot(dx, dy) || 1;
    const d = clamp(d0, Math.abs(a - b) + 1, a + b - 0.5), th = Math.atan2(dy, dx);
    const A = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
    const J = [R[0] + a * Math.cos(th + s * A), R[1] + a * Math.sin(th + s * A)];
    return [J, [R[0] + d * Math.cos(th), R[1] + d * Math.sin(th)]];
  }
  function hexMix(c1, c2, u) {
    const a = parseInt(c1.slice(1), 16), b = parseInt(c2.slice(1), 16);
    const ch = (v, s) => (v >> s) & 255;
    const m = s => Math.round(lerp(ch(a, s), ch(b, s), u));
    return '#' + ((1 << 24) + (m(16) << 16) + (m(8) << 8) + m(0)).toString(16).slice(1);
  }
  const seg = (A, B, w, col) => `<path d="M${r1(A[0])} ${r1(A[1])}L${r1(B[0])} ${r1(B[1] + (Math.abs(A[0] - B[0]) + Math.abs(A[1] - B[1]) < 0.2 ? 0.2 : 0))}" stroke="${col}" stroke-width="${w}" stroke-linecap="round" fill="none"/>`;

  function render(p) {
    const dk = clamp(p.dark, 0, 1);
    const K = c => dk > 0.001 ? hexMix(c, C.night, 0.93 * dk) : c;
    const LN = K(C.line), OW = 6;
    const hip = [p.hipX, p.hipY], sh = [p.shX, p.shY];
    const head = [p.shX + p.hdX, p.shY + p.hdY];
    // limbs: hind legs bend the knee forward, front legs bend the elbow back
    const hindN = ik(hip, [p.nfX, -p.nfY], 74, 62, -1), hindF = ik([hip[0] + 10, hip[1] - 4], [p.ffX, -p.ffY], 74, 62, -1);
    const frontN = ik(sh, [p.npX, p.npY], 72, 62, 1), frontF = ik([sh[0] + 8, sh[1] - 6], [p.fpX, p.fpY], 72, 62, 1);
    const limb = (R, kj, col, w1, w2, foot) => {
      const [J, E] = kj;
      const outl = seg(R, J, w1 + OW, LN) + seg(J, E, w2 + OW, LN) + foot(E, LN, OW);
      const fill = seg(R, J, w1, col) + seg(J, E, w2, col) + foot(E, col, 0);
      return outl + fill;
    };
    const hindFoot = (E, col, o) => `<ellipse cx="${r1(E[0] + 10)}" cy="${r1(E[1] - 9)}" rx="${r1(26 + o / 2)}" ry="${r1(12 + o / 2)}" fill="${col}"/>`;
    const paw = (E, col, o) => `<circle cx="${r1(E[0])}" cy="${r1(E[1])}" r="${r1(21 + o / 2)}" fill="${col}"/>`;
    const claws = (E, dir) => {
      let o = '';
      for (let k = -1; k <= 1; k++) o += `<path d="M${r1(E[0] + 14 * dir)} ${r1(E[1] + k * 8 + 4)}l${r1(7 * dir)} ${r1(2 + k)}" stroke="${K(C.claw)}" stroke-width="2.6" stroke-linecap="round"/>`;
      return o;
    };
    let o = '';
    // far limbs
    const farHip = [hip[0] + 10, hip[1] - 4], farSh = [sh[0] + 8, sh[1] - 6];
    o += limb(farHip, hindF, K(C.furFar), 58, 44, hindFoot);
    o += limb(farSh, frontF, K(C.furFar), 50, 42, paw);
    // body: a fat capsule from hip to shoulder, a hump, a lighter belly
    const dx = sh[0] - hip[0], dy = sh[1] - hip[1], dl = Math.hypot(dx, dy) || 1;
    const n = [-dy / dl, dx / dl];   // points to the belly side
    const hump = [sh[0] - n[0] * 26 - dx / dl * 10, sh[1] - n[1] * 26 - dy / dl * 10];
    o += seg(hip, sh, 136 + OW, LN) + `<circle cx="${r1(hump[0])}" cy="${r1(hump[1])}" r="${58 + OW / 2}" fill="${LN}"/>`;
    o += seg(hip, sh, 136, K(C.fur)) + `<circle cx="${r1(hump[0])}" cy="${r1(hump[1])}" r="58" fill="${K(C.fur)}"/>`;
    const b0 = [hip[0] + dx * 0.2 + n[0] * 34, hip[1] + dy * 0.2 + n[1] * 34], b1 = [hip[0] + dx * 0.8 + n[0] * 34, hip[1] + dy * 0.8 + n[1] * 34];
    o += seg(b0, b1, 58, K(C.belly));
    const t0 = [hip[0] + dx * 0.15 - n[0] * 44, hip[1] + dy * 0.15 - n[1] * 44], t1 = [hump[0] - n[0] * 22, hump[1] - n[1] * 22];
    o += `<g opacity="0.45">${seg(t0, t1, 18, K(C.furLight))}</g>`;
    // near hind leg; a raised front leg goes behind the head (rearing up), otherwise in front
    o += limb(hip, hindN, K(C.fur), 66, 48, hindFoot);
    const frontLeg = () => {
      let f = limb(sh, frontN, K(C.fur), 54, 46, paw);
      const E = frontN[1];
      f += `<ellipse cx="${r1(E[0] + 6)}" cy="${r1(E[1] + 4)}" rx="9" ry="7" fill="${K(C.pad)}" opacity="0.7"/>` + claws(E, 1);
      if (p.thorn > 0.5) {
        const bx = E[0] + 15, by = E[1] - 4;
        f += `<path d="M${r1(bx)} ${r1(by - 6)}L${r1(bx + 34)} ${r1(by - 11)}L${r1(bx)} ${r1(by + 5)}Z" fill="${K(C.thorn)}" stroke="${LN}" stroke-width="1.6" stroke-linejoin="round"/>`;
        f += `<path d="M${r1(bx + 2)} ${r1(by - 3)}L${r1(bx + 26)} ${r1(by - 9)}" stroke="${K(C.thornLight)}" stroke-width="1.6" stroke-linecap="round"/>`;
      }
      return f;
    };
    const raised = p.npY < p.shY - 50;
    if (raised) o += frontLeg();
    // neck and head
    o += seg(sh, head, 90 + OW, LN) + seg(sh, head, 90, K(C.fur));
    o += `<g transform="translate(${r1(head[0])} ${r1(head[1])}) rotate(${r1(p.headA)})">`;
    const ear = (x, y, col) => `<circle cx="${x}" cy="${y}" r="${15 + OW / 2}" fill="${LN}"/><circle cx="${x}" cy="${y}" r="15" fill="${col}"/><circle cx="${x + 1}" cy="${y + 1}" r="7.5" fill="${K(C.earIn)}"/>`;
    o += ear(14, -42, K(C.furFar));
    o += `<circle cx="0" cy="0" r="${46 + OW / 2}" fill="${LN}"/>` + ear(-22, -36, K(C.fur)) + `<circle cx="0" cy="0" r="46" fill="${K(C.fur)}"/>`;
    o += `<path d="M-30 -24Q-10 -40 16 -36" fill="none" stroke="${K(C.furLight)}" stroke-width="7" stroke-linecap="round" opacity="0.5"/>`;
    // muzzle, nose, mouth
    o += `<ellipse cx="36" cy="14" rx="${30 + OW / 2}" ry="${21 + OW / 2}" fill="${LN}"/><ellipse cx="36" cy="14" rx="30" ry="21" fill="${K(C.muzzle)}"/>`;
    o += `<path d="M18 30Q34 36 52 31" fill="none" stroke="${K(C.muzzleDark)}" stroke-width="3" opacity="0.6"/>`;
    o += `<ellipse cx="60" cy="4" rx="11.5" ry="8.5" fill="${K(C.nose)}"/><ellipse cx="57" cy="1" rx="4" ry="2.4" fill="${K('#6a5248')}"/>`;
    o += `<path d="M58 12L56 22" stroke="${K(C.nose)}" stroke-width="2.4" stroke-linecap="round"/>`;
    if (p.mouth > 0.06) o += `<ellipse cx="50" cy="${r1(25 + 3 * p.mouth)}" rx="${r1(7 + 3 * p.mouth)}" ry="${r1(1.5 + 8 * p.mouth)}" fill="${K(C.mouth)}" stroke="${LN}" stroke-width="2.4"/>`;
    else o += `<path d="M42 ${r1(25 - 3 * p.happy)}Q49 ${r1(29 + 2 * p.happy)} 56 22" fill="none" stroke="${LN}" stroke-width="2.6" stroke-linecap="round"/>`;
    // eyes: near (bigger) and far (3/4 view); open, half-open or shut happy curves; sad brows
    const eyeAt = (x, y, r) => {
      if (p.eye < 0.12) return `<path d="M${x - r - 1} ${y + 1}Q${x} ${r1(y - r * (0.9 * p.happy) + r * 0.6 * (1 - p.happy))} ${x + r + 1} ${y + 1}" fill="none" stroke="${LN}" stroke-width="2.8" stroke-linecap="round"/>`;
      const ry = r1(r * clamp(p.eye, 0.2, 1));
      return `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${ry}" fill="${K(C.eye)}"/><circle cx="${r1(x + r * 0.35)}" cy="${r1(y - r * 0.35 * p.eye)}" r="${r1(r * 0.38)}" fill="#fff" opacity="${r1(1 - dk * 0.9)}"/>` +
        (p.eye < 0.9 ? `<path d="M${x - r - 2} ${r1(y - ry)}L${x + r + 2} ${r1(y - ry)}" stroke="${K(C.fur)}" stroke-width="3"/>` : '');
    };
    o += eyeAt(12, -10, 6.8) + eyeAt(37, -13, 5);
    const sd = p.sad;
    o += `<path d="M1 ${r1(-22 + 5 * sd)}Q11 ${r1(-27 - sd)} 22 ${r1(-25 - 5 * sd)}" fill="none" stroke="${K(C.furFar)}" stroke-width="4" stroke-linecap="round"/>`;
    o += `<path d="M31 ${r1(-27 + 1 * sd)}L43 ${r1(-27 - 4 * sd)}" fill="none" stroke="${K(C.furFar)}" stroke-width="3.4" stroke-linecap="round"/>`;
    if (p.tear > 0.01 && p.sad > 0.5 && dk < 0.6) {
      const ty = -2 + 30 * p.tear, op = r1((1 - p.tear) * (1 - dk));
      o += `<path d="M10 ${r1(ty - 6)}Q14 ${r1(ty)} 10 ${r1(ty + 3)}Q6 ${r1(ty)} 10 ${r1(ty - 6)}Z" fill="${C.tear}" opacity="${op}"/>`;
    }
    // glowing eyes, drawn over everything else on the head (they shine in the dark)
    if (p.glow > 0.02 && p.eye > 0.3) {
      for (const [x, y, r] of [[12, -10, 7], [37, -13, 5.5]]) {
        o += `<circle cx="${x}" cy="${y}" r="${r * 3.4}" fill="${C.glow}" opacity="${r1(0.12 * p.glow * 100) / 100}"/><circle cx="${x}" cy="${y}" r="${r * 1.7}" fill="${C.glow}" opacity="${r1(0.3 * p.glow * 100) / 100}"/>`;
        o += `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r1(r * p.eye)}" fill="${C.glowCore}" opacity="${r1(p.glow * 100) / 100}"/>`;
      }
    }
    o += '</g>';
    // near front leg, paw, claws and the thorn
    if (!raised) o += frontLeg();
    return o;
  }

  const bear = {
    name: 'classic-bear', height: 300, initial: 'lurk', blend: 0.3,
    states: {
      stand: { loop: true, doc: 'stand on all fours, breathing (holds)' },
      lurk: { loop: true, doc: 'sit hunched in the dark: only two glowing eyes show (holds)' },
      whimper: { loop: true, doc: 'sit holding up a paw with a thorn in it, sobbing; fades up out of the dark over 1.6 s (holds)' },
      relief: { dur: 1.6, then: 'sit', doc: 'the thorn is gone: shake the paw, look at it, brighten' },
      sit: { loop: true, doc: 'sit, content (holds)' },
      rise: { loop: true, doc: 'rear up to full height on the hind legs, paws up (1.3 s, then holds)' },
      bow: { loop: true, doc: 'come down onto all fours and lower the head, eyes shut (1.2 s, then holds)' },
      nuzzle: { dur: 2.4, then: 'stand', doc: 'rub the lowered head against whoever is in front' },
      walk: { travel: 'ground', speed: 130, then: 'stand', doc: 'lumber along the ground on all fours to=' },
    },
    pose, render,
    draw: (t, state, since) => render(pose(state, since, t)),
  };
  (g.CharPuppets = g.CharPuppets || {})['classic-bear'] = bear;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-bird.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-bird.js - a small songbird with states perch, hop, flap, fly, peck, sing, flutter. Copy this file
// to make a small creature; four-legged animals use src/quad.js instead (extras/puppets/dog.js).
//
// A puppet registers CharPuppets.<name> with:
//   height        px from the feet to the top of the head (speech bubbles sit above it)
//   initial       the state it starts in
//   states        { name: { loop?, dur?, then?, travel?, speed?, step?, stepLength?, doc } }
//                   loop: true     holds until the script says otherwise (perch)
//                   dur + then     plays for dur seconds, then switches to `then` (flap -> perch)
//                   travel         'ground' or 'air': the state moves the puppet; the script must give to=
//                   speed          px per second while travelling
//                   step, stepLength   ground travel in hops: one hop every `step` s, `stepLength` px each,
//                                  so the feet never slide (the stage moves x only while airborne)
//   pose(state, since, t) -> params   numbers only; `since` = seconds since the state began
//   render(params, t)     -> SVG       drawn facing +x, origin at the feet, y down, in px
//   draw(t, state, since) -> SVG       the contract form; the stage prefers pose + render because it
//                                      blends the numbers of the old and new state for `blend` seconds,
//                                      so state changes never pop.
//   optional: states.<s>.blend (s, overrides blend), states.<s>.args ({ name: default }, read in pose as
//   ctx.args), states.<s>.dur may be a function of the args, ease(u, move, moves) -> 0..1 shapes travel,
//   and pose's 4th argument ctx = { x, y, facing, args, path(t), moves, place(name) }.
(function (g) {
  'use strict';
  const TAU = Math.PI * 2;
  const r1 = v => Math.round(v * 100) / 100;
  const frac = x => x - Math.floor(x);
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const C = { back: '#5b7fa6', backDark: '#3a587a', wing: '#6d93bd', breast: '#f08a3c', belly: '#f7e7cf', beak: '#f2b33d', leg: '#c0783a', eye: '#1d1a19', line: '#2c3440' };

  // blink: a short close at irregular, fixed times
  function blink(t) {
    const k = Math.floor(t / 2.3), bt = k * 2.3 + 0.4 + hash(k) * 1.4;
    return Math.abs(t - bt) < 0.08 ? 1 : 0;
  }

  // the numbers a state produces; every state returns the same keys so they can be blended
  const STEP = 0.36, AIR = [0.22, 0.8];   // one hop: crouch, airborne between AIR[0] and AIR[1] of the step, land
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const bell = u => (u <= 0 || u >= 1) ? 0 : Math.sin(Math.PI * u);
  function pose(state, since, t) {
    const p = { lift: 0, tilt: 0, wing: 0, spread: 0, head: 0, headTilt: 0, tail: 0, tuck: 0, blink: blink(t), beak: 0, sq: 0 };
    if (state === 'perch') {
      p.head = -1.5 * Math.max(0, Math.sin(t * 1.7)) ;           // small look-around bob
      p.headTilt = 10 * Math.sin(t * 0.9) * (Math.sin(t * 0.37) > 0.2 ? 1 : 0.2);
      p.tail = 6 * Math.max(0, Math.sin(t * 3.1)) * (frac(t / 3) < 0.25 ? 1 : 0);   // occasional tail flick
      p.lift = -0.8 * Math.sin(t * 3.0);                         // breathing
    } else if (state === 'hop') {
      // crouch (squash), spring (stretch), fly with the wings half open for balance, land (squash), settle
      const f = frac(since / STEP), a = (f - AIR[0]) / (AIR[1] - AIR[0]), air = bell(a);
      const crouch = bell(f / AIR[0]), land = bell((f - AIR[1]) / (1 - AIR[1]));
      p.sq = 0.15 * crouch + 0.2 * land - 0.12 * bell(clamp(a * 2.2, 0, 1));
      p.lift = 16 * Math.pow(air, 0.8) - 2.5 * (crouch + land);
      p.tilt = -10 * crouch + (-4 + 10 * a) * (air > 0 ? 1 : 0) + 6 * land;
      p.tuck = 0.75 * air; p.wing = 30 * air + 10 * Math.sin(Math.PI * 2 * a) * air; p.spread = 0.55 * air;
      p.tail = 14 * air - 8 * land; p.head = 2 * crouch - 2 * air + 2.5 * land;
    } else if (state === 'flap') {
      const w = Math.sin(since * TAU * 5.5);
      p.lift = 5 + 3 * w; p.wing = 18 + 52 * w; p.spread = 1; p.tilt = -12; p.tail = 8 + 6 * w; p.tuck = 0.3; p.beak = 0.6 * Math.max(0, Math.sin(since * 9));
    } else if (state === 'fly') {
      const w = Math.sin(since * TAU * 4.5);
      p.wing = 15 + 58 * w; p.spread = 1; p.tilt = -6 + 4 * w; p.tuck = 1; p.lift = 2 * w; p.tail = 4;
    } else if (state === 'peck') {
      // lean in, a fast dart down until the beak meets the ground, a short hold, back up, look
      const f = frac(since / 0.5), n = Math.floor(since / 0.5);
      const dart = f < 0.2 ? smooth(f / 0.2) : f < 0.32 ? 1 : 1 - smooth((f - 0.32) / 0.3);
      p.tilt = 8 + 42 * Math.pow(dart, 0.8); p.head = 6 * dart; p.tail = -14 * dart; p.beak = f > 0.18 && f < 0.3 ? 0.4 : 0;
      p.headTilt = (1 - dart) * 8 * Math.sin(n * 2.1); p.sq = 0.06 * dart; p.wing = 4 * dart;
    } else if (state === 'sing') {
      p.beak = 0.5 + 0.5 * Math.sin(since * 14); p.head = -2; p.headTilt = -12; p.tail = 4 * Math.sin(since * 7);
    } else if (state === 'flutter') {
      // a short flutter straight up and back down onto the same spot, landing with a squash
      const T = 1.2, u = since / T, w = Math.sin(since * TAU * 9);
      const up = smooth(u / 0.38) * (1 - smooth((u - 0.6) / 0.28));
      const flying = u > 0.06 && u < 0.88 ? 1 : 0, land = bell((u - 0.86) / 0.14), crouch = bell(u / 0.08);
      p.lift = 46 * up - 3 * (land + crouch); p.sq = 0.28 * land + 0.2 * crouch - 0.08 * flying;
      p.wing = flying * (22 + 55 * w); p.spread = flying; p.tilt = -18 * flying + 6 * land;
      p.tail = flying * (12 + 5 * w) - 6 * land; p.tuck = 0.45 * flying; p.head = -1.5 * flying;
    }
    return p;
  }

  function render(p) {
    // wing: a feather fan hinged at the shoulder; folded (spread 0) it lies along the back
    function wing(col, edge, k) {
      const len = 24 + 14 * p.spread;
      // the wing points backward (-x); a positive SVG rotation swings a backward-pointing wing up
      const d = `M0 0C-6 -9 ${r1(-len * 0.6)} -10 ${r1(-len)} -3L${r1(-len + 6)} 2L${r1(-len + 10)} 3L${r1(-len + 15)} 6C${r1(-len * 0.4)} 10 -6 8 0 0Z`;
      const feathers = `M${r1(-len + 8)} 0L${r1(-len * 0.45)} 1M${r1(-len + 12)} 3L${r1(-len * 0.4)} 4`;
      return `<g transform="translate(4 -24) rotate(${r1(p.wing * k - 4)}) scale(1 ${r1(0.8 + 0.45 * p.spread)})"><path d="${d}" fill="${col}" stroke="${edge}" stroke-width="1.2"/><path d="${feathers}" stroke="${edge}" stroke-width="1.4" stroke-linecap="round" fill="none"/></g>`;
    }
    const legs = (() => {
      const L = 10 * (1 - 0.6 * p.tuck), back = 4 * p.tuck;
      let o = '';
      for (const dx of [-3, 3]) {
        o += `<path d="M${dx} -11L${r1(dx - back)} ${r1(-11 + L)}" stroke="${C.leg}" stroke-width="2" stroke-linecap="round"/>`;
        if (p.tuck < 0.5) o += `<path d="M${r1(dx - back - 3)} ${r1(-11 + L)}L${r1(dx - back + 4)} ${r1(-11 + L)}" stroke="${C.leg}" stroke-width="2" stroke-linecap="round"/>`;
      }
      return o;
    })();
    const eyeR = 2.4;
    const eye = p.blink > 0.5
      ? `<path d="M14.5 -33.5L18.5 -33.5" stroke="${C.eye}" stroke-width="1.6" stroke-linecap="round"/>`
      : `<circle cx="16.5" cy="-33.5" r="${eyeR}" fill="${C.eye}"/><circle cx="17.3" cy="-34.4" r="0.8" fill="#fff"/>`;
    const bo = p.beak * 3;
    const head = `<g transform="translate(0 ${r1(p.head)}) rotate(${r1(p.headTilt)} 12 -28)">` +
      `<path d="M20 -33L29 ${r1(-31 - bo * 0.3)}L20 -30Z" fill="${C.beak}"/><path d="M20 -30L27 ${r1(-29 + bo)}L20 -28Z" fill="${C.beak}"/>` +
      `<circle cx="13" cy="-31" r="9.5" fill="${C.back}"/><path d="M13 -26C17 -26 21 -27 21.5 -30C20 -24 15 -22 10 -23Z" fill="${C.breast}"/>${eye}</g>`;
    const body = `<g transform="rotate(${r1(p.tail)} -14 -19)"><path d="M-12 -22L-31 -29L-33 -22L-30 -16L-12 -15Z" fill="${C.backDark}"/></g>` +
      wing(C.backDark, C.backDark, 0.85) +
      `<ellipse cx="0" cy="-20" rx="18" ry="12.5" fill="${C.back}"/>` +
      `<path d="M4 -29C14 -27 17 -18 12 -11C7 -7 -2 -8 -6 -11C2 -14 6 -20 4 -29Z" fill="${C.breast}"/>` +
      `<path d="M-6 -11C0 -9 6 -9 10 -11C4 -8 -2 -8 -6 -11Z" fill="${C.belly}"/>` +
      head + wing(C.wing, C.backDark, 1);
    const sq = p.sq || 0;   // squash (+) and stretch (-) about the feet, the volume kept
    return `<g transform="translate(0 ${r1(-p.lift)}) scale(${r1(1 + 0.6 * sq)} ${r1(1 - sq)})">${legs}<g transform="rotate(${r1(p.tilt)} 0 -18)">${body}</g></g>`;
  }

  const bird = {
    name: 'classic-bird', height: 44, initial: 'perch', blend: 0.22,
    states: {
      perch: { loop: true, doc: 'sit still, look around' },
      hop: { travel: 'ground', step: STEP, stepLength: 34, blend: 0.1, then: 'perch', doc: 'hop along the ground to=' },
      flap: { dur: 1.2, then: 'perch', doc: 'flap the wings in place' },
      fly: { travel: 'air', speed: 260, then: 'perch', doc: 'fly in an arc to= a place or anchor' },
      peck: { dur: 1.5, then: 'perch', doc: 'peck at the ground three times' },
      sing: { dur: 1.5, then: 'perch', doc: 'open the beak and sing' },
      flutter: { dur: 1.2, then: 'perch', blend: 0.12, doc: 'flutter straight up and land on the same spot' },
    },
    pose, render,
    // hops move the bird only while it is in the air, so its feet never slide; other moves ease in and out
    ease(u, m) {
      u = clamp(u, 0, 1);
      if (!m.step) return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
      const n = m.n, k = Math.min(n - 1, Math.floor(u * n)), f = u * n - k;
      return (k + smooth((f - AIR[0]) / (AIR[1] - AIR[0]))) / n;
    },
    draw: (t, state, since) => render(pose(state, since, t)),
  };
  (g.CharPuppets = g.CharPuppets || {})['classic-bird'] = bird;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-camel.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-camel.js - a one-humped dromedary: sand coat, tall hump, long arched neck, small head with a split lip, shaggy throat.
// Built on src/quad.js (CharQuad): body numbers + a drawn head; the hump is drawn as a path on the trunk.
//   puppet Cam = camel at 300
//   1.0 Cam: walk(to=800, speed=140)     +0 Cam: look(at=down)
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#cfa469', coatDark: '#a67f45', pale: '#e6cb9a', hair: '#8a6232', hairDark: '#6c4a22',
    nose: '#5a3a2a', eye: '#2a1a10', inner: '#a8724a', mouth: '#7a3a3a', tongue: '#d9707a', paw: '#7a5630', pawDark: '#5c3f20', hoof: '#6a4a28', hoofDark: '#4e351a',
    tailTip: '#8a6232' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    let o = '';
    // shaggy throat hair under the jaw
    o += k.blob([[0.0, 0.06 * s], [0.3 * s, 0.3 * s], [0.18 * s, 0.5 * s], [-0.1 * s, 0.36 * s], [-0.3 * s, 0.3 * s], [-0.25 * s, 0.0]].map(q => q.length ? q : q), C.hair);
    // far ear
    o += k.ear('fold', [0.04 * s, -0.24 * s], 0.2 * s, -34 - p.earFar * 0.8, C.coatDark);
    const ja = 26 * p.jaw, hinge = [0.36 * s, 0.1 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.4 * s)} ${r(0.0)}L${r(0.94 * s)} ${r(0.0)}L${r(0.9 * s)} ${r(0.14 * s)}L${r(0.44 * s)} ${r(0.16 * s)}Z" fill="${C.mouth}"/>` : '') +
      `<path d="M${r(0.3 * s)} ${r(0.02 * s)}C${r(0.5 * s)} ${r(0.07 * s)} ${r(0.8 * s)} ${r(0.06 * s)} ${r(0.96 * s)} ${r(0.07 * s)}C${r(0.98 * s)} ${r(0.17 * s)} ${r(0.7 * s)} ${r(0.22 * s)} ${r(0.38 * s)} ${r(0.2 * s)}Z" fill="${C.pale}"/></g>`;
    // skull: long, narrow, humped forehead, blunt drooping muzzle
    o += k.blob([[-0.12 * s, 0.0], [0.0, -0.22 * s], [0.26 * s, -0.28 * s], [0.5 * s, -0.2 * s], [0.78 * s, -0.17 * s],
      [0.98 * s, -0.1 * s], [1.02 * s, 0.04 * s], [0.9 * s, 0.1 * s], [0.4 * s, 0.1 * s], [0.14 * s, 0.2 * s]], C.coat);
    // muzzle shade and split lip
    o += k.blob([[0.62 * s, -0.12 * s], [0.96 * s, -0.1 * s], [1.02 * s, 0.04 * s], [0.9 * s, 0.1 * s], [0.6 * s, 0.1 * s]], C.pale);
    o += `<path d="M${r(0.98 * s)} ${r(-0.02 * s)}L${r(0.92 * s)} ${r(0.1 * s)}" stroke="${C.nose}" stroke-width="${r(0.025 * s)}" stroke-linecap="round"/>`;
    o += k.ell([0.94 * s, -0.09 * s], 0.045 * s, 0.03 * s, -15, C.nose);
    // eye with heavy lashed lid
    const ex = 0.4 * s, ey = -0.12 * s, shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.4) o += `<path d="M${r(ex - 0.06 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.06 * s)} ${r(ey)}" stroke="${C.eye}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<circle cx="${r(ex)}" cy="${r(ey + (p.eye || 0) * -0.02 * s)}" r="${r(0.05 * s)}" fill="${C.eye}"/><circle cx="${r(ex + 0.015 * s)}" cy="${r(ey - 0.02 * s)}" r="${r(0.014 * s)}" fill="#fff"/>` +
      `<path d="M${r(ex - 0.08 * s)} ${r(ey - 0.04 * s)}Q${r(ex)} ${r(ey - 0.1 * s)} ${r(ex + 0.08 * s)} ${r(ey - 0.04 * s)}" stroke="${C.coatDark}" stroke-width="${r(0.035 * s)}" fill="none" stroke-linecap="round"/>`;
    // near ear: short and rounded
    o += k.ear('fold', [0.1 * s, -0.24 * s], 0.22 * s, -14 - p.ear * 0.8, C.coat, C.inner);
    return o;
  }
  const camel = Q.make({
    name: 'classic-camel', seed: 23, voice: 'bark',
    body: { length: 160, chest: 76, leg: 136, head: 54, neck: 110, tail: 40, ear: 'none', tuck: 0.35, thick: 1.2, paw: 1, foot: 'hoof', mass: 500,
      tailWidth: [0.1, 0.14], tailCarry: 20, neckAngle: 22, neckBend: 25, headAngle: -35, trot: 'pace', trotAt: 3, gallopAt: 9,
      hump: { n: 1, size: 0.8, at: 0.5 } },
    palette: C, head,
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-camel'] = camel;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-cat.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-cat.js - a grey tabby with white socks and bib, green eyes and a long ringed tail.
// Built on src/quad.js (CharQuad): body numbers + a drawn head. Format and states: docs/ANIMALS.md.
//   puppet Mog = cat at 300
//   1.0 Mog: walk(to=700)     +0 Mog: stretch()     +0 Mog: sit()     Mog: meow(times=1)
// States: stand walk trot sit lie getup sniff look meow shake stretch (and turn). sit curls the tail round the paws.
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#8d929c', coatDark: '#686d78', stripe: '#5d626d', white: '#f2eee6', whiteDark: '#cdc8bd',
    nose: '#d98a93', eye: '#a6c84f', pupil: '#1c1d1a', inner: '#d9a3a6', mouth: '#7a3036', whisker: '#f7f4ee',
    paw: '#f2eee6', pawDark: '#cdc8bd', tailTip: '#5d626d' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    let o = '';
    // far ear first (behind the skull), then the skull
    o += k.ear('prick', [0.08 * s, -0.36 * s], 0.5 * s, -14 - p.earFar * 0.8, C.coatDark);
    const ja = 26 * p.jaw, hinge = [0.32 * s, 0.14 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.36 * s)} ${r(0.1 * s)}L${r(0.82 * s)} ${r(0.1 * s)}L${r(0.74 * s)} ${r(0.2 * s)}L${r(0.4 * s)} ${r(0.22 * s)}Z" fill="${C.mouth}"/>` : '') +
      `<path d="M${r(0.3 * s)} ${r(0.12 * s)}C${r(0.5 * s)} ${r(0.18 * s)} ${r(0.66 * s)} ${r(0.16 * s)} ${r(0.76 * s)} ${r(0.16 * s)}C${r(0.72 * s)} ${r(0.26 * s)} ${r(0.5 * s)} ${r(0.3 * s)} ${r(0.34 * s)} ${r(0.26 * s)}Z" fill="${C.white}"/></g>`;
    o += k.blob([[-0.08 * s, 0.02 * s], [0.02 * s, -0.3 * s], [0.34 * s, -0.42 * s], [0.62 * s, -0.3 * s], [0.8 * s, -0.08 * s],
      [0.84 * s, 0.06 * s], [0.66 * s, 0.17 * s], [0.3 * s, 0.24 * s], [0.04 * s, 0.2 * s]], C.coat);
    // tabby stripes on the forehead, white muzzle and cheek
    o += `<path d="M${r(0.3 * s)} ${r(-0.4 * s)}L${r(0.34 * s)} ${r(-0.27 * s)}M${r(0.42 * s)} ${r(-0.39 * s)}L${r(0.44 * s)} ${r(-0.27 * s)}M${r(0.2 * s)} ${r(-0.36 * s)}L${r(0.25 * s)} ${r(-0.25 * s)}M${r(0.06 * s)} ${r(-0.05 * s)}L${r(0.2 * s)} ${r(-0.02 * s)}M${r(0.08 * s)} ${r(0.06 * s)}L${r(0.2 * s)} ${r(0.05 * s)}" stroke="${C.stripe}" stroke-width="${r(0.045 * s)}" stroke-linecap="round" fill="none"/>`;
    o += k.blob([[0.6 * s, -0.12 * s], [0.84 * s, -0.04 * s], [0.84 * s, 0.07 * s], [0.68 * s, 0.17 * s], [0.48 * s, 0.14 * s], [0.5 * s, 0.0]], C.white);
    o += `<path d="M${r(0.8 * s)} ${r(-0.07 * s)}L${r(0.87 * s)} ${r(-0.05 * s)}L${r(0.82 * s)} ${r(0.02 * s)}Z" fill="${C.nose}"/>`;
    // eye: almond, green, slit pupil; shut = a curve
    const ex = 0.55 * s, ey = -0.17 * s, shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.08 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.08 * s)} ${r(ey - 0.01 * s)}" stroke="${C.pupil}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<path d="M${r(ex - 0.09 * s)} ${r(ey)}Q${r(ex)} ${r(ey - 0.1 * s)} ${r(ex + 0.09 * s)} ${r(ey - 0.02 * s)}Q${r(ex)} ${r(ey + 0.08 * s)} ${r(ex - 0.09 * s)} ${r(ey)}Z" fill="${C.eye}"/>` +
      `<ellipse cx="${r(ex + 0.01 * s)}" cy="${r(ey - 0.01 * s + (p.eye || 0) * -0.02 * s)}" rx="${r(0.018 * s)}" ry="${r(0.05 * s)}" fill="${C.pupil}"/>`;
    // whiskers
    o += `<path d="M${r(0.72 * s)} ${r(0.06 * s)}L${r(1.12 * s)} ${r(-0.02 * s)}M${r(0.72 * s)} ${r(0.08 * s)}L${r(1.1 * s)} ${r(0.12 * s)}M${r(0.7 * s)} ${r(0.1 * s)}L${r(1.02 * s)} ${r(0.22 * s)}" stroke="${C.whisker}" stroke-width="${r(0.018 * s)}" stroke-linecap="round" opacity="0.9"/>`;
    // near ear
    o += k.ear('prick', [0.26 * s, -0.38 * s], 0.52 * s, -6 - p.ear * 0.8, C.coat, C.inner);
    return o;
  }
  function marks(p, B, C, k) {   // white bib and tabby stripes over the back
    let o = k.blob([k.at(1, 0.42, 0.05), k.at(1, 0.36, -0.3), k.at(1, 0.05, -0.48), k.at(0.88, 0, -0.42), k.at(0.94, 0.08, -0.05)], C.white);
    for (const s of [0.12, 0.3, 0.48, 0.66]) {
      const a = k.at(s, 0, 0.47), b = k.at(s - 0.04, 0, 0.12), m = k.at(s + 0.03, 0, 0.3);
      o += `<path d="M${k.P2(a)}Q${k.P2(m)} ${k.P2(b)}" stroke="${C.stripe}" stroke-width="${k.r1(0.1 * B.chest)}" stroke-linecap="round" fill="none"/>`;
    }
    return o;
  }

  const cat = Q.make({
    name: 'classic-cat', seed: 7, voice: 'meow', curl: true, wag: false, tailRun: 4,
    body: { length: 72, chest: 31, leg: 33, head: 32, neck: 16, tail: 68, ear: 'prick', tuck: 0.35, thick: 1.15, paw: 1,
      tailWidth: [0.34, 0.24], tailCarry: 40, neckAngle: 38, headAngle: -6, gallop: false, trotAt: 5.2, ramp: 0.4, hunter: true },
    palette: C, head, marks,
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-cat'] = cat;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-deer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-deer.js - a white-tailed buck: warm brown coat, white throat, belly and eye ring, big leaf ears,
// four-point antlers, a short tail that flags up white when it bolts.
// Built on src/quad.js (CharQuad) on hoofed legs. Format and states: docs/ANIMALS.md.
//   puppet Doe = deer at 300
//   0.0 Doe: graze()   2.0 Doe: startle()   +0 Doe: flee(from=Tig)   Doe: bound(to=900)   Doe: stot(to=500)
// States: stand walk trot gallop bound stot graze startle flee chase lie getup sniff look shake (and turn).
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#a46c40', coatDark: '#7a4d2a', white: '#f5efe4', whiteDark: '#d6cbb8', nose: '#231a15', eye: '#1e1511',
    inner: '#e6c9b4', belly: '#f5efe4', hoof: '#2e2520', hoofDark: '#211a16', antler: '#ddd0b2', antlerDark: '#b3a383',
    tailTip: '#7a4d2a', flag: '#f8f5ee', mouth: '#5e2a26' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    let o = '';
    // lower jaw for chewing
    const ja = 14 * p.jaw;
    o += `<g transform="rotate(${r(ja)} ${r(0.4 * s)} ${r(0.1 * s)})"><path d="M${r(0.36 * s)} ${r(0.08 * s)}C${r(0.6 * s)} ${r(0.12 * s)} ${r(0.86 * s)} ${r(0.08 * s)} ${r(0.96 * s)} ${r(0.08 * s)}C${r(0.92 * s)} ${r(0.15 * s)} ${r(0.66 * s)} ${r(0.2 * s)} ${r(0.4 * s)} ${r(0.18 * s)}Z" fill="${C.white}"/></g>`;
    // long narrow head
    o += k.blob([[-0.08 * s, -0.04 * s], [0.08 * s, -0.28 * s], [0.38 * s, -0.31 * s], [0.66 * s, -0.2 * s], [0.92 * s, -0.1 * s],
      [1.03 * s, -0.02 * s], [1.0 * s, 0.07 * s], [0.78 * s, 0.1 * s], [0.4 * s, 0.13 * s], [0.06 * s, 0.17 * s]], C.coat);
    // white band behind the black nose, chin, eye ring
    o += k.blob([[0.8 * s, -0.12 * s], [0.9 * s, -0.11 * s], [0.92 * s, 0.08 * s], [0.8 * s, 0.1 * s], [0.76 * s, -0.01 * s]], C.white);
    o += k.blob([[0.9 * s, -0.11 * s], [1.03 * s, -0.04 * s], [1.02 * s, 0.06 * s], [0.92 * s, 0.07 * s]], C.nose);
    const ex = 0.4 * s, ey = -0.15 * s, shut = Math.max(p.blink, p.squint || 0);
    o += k.ell([ex, ey], 0.085 * s, 0.07 * s, -8, C.white);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.06 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.04 * s)} ${r(ex + 0.06 * s)} ${r(ey)}" stroke="${C.eye}" stroke-width="${r(0.025 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += k.ell([ex + 0.005 * s, ey + (p.eye || 0) * -0.015 * s], 0.058 * s, 0.052 * s, 0, C.eye) + `<circle cx="${r(ex + 0.025 * s)}" cy="${r(ey - 0.02 * s)}" r="${r(0.016 * s)}" fill="#fff"/>`;
    // dark line down the nose bridge
    o += `<path d="M${r(0.5 * s)} ${r(-0.25 * s)}Q${r(0.7 * s)} ${r(-0.18 * s)} ${r(0.86 * s)} ${r(-0.12 * s)}" stroke="${C.coatDark}" stroke-width="${r(0.05 * s)}" fill="none" stroke-linecap="round"/>`;
    // near ear: big leaf, pale inside; swings back when it runs and up when alarmed
    o += k.ear('leaf', [0.1 * s, -0.27 * s], 0.58 * s, -38 - p.ear * 0.9, C.coat, C.inner);
    return o;
  }
  const headFar = (p, B, C, k) => k.ear('leaf', [0.04 * B.head, -0.27 * B.head], 0.55 * B.head, -55 - p.earFar * 0.9, C.coatDark);
  function marks(p, B, C, k) {   // white throat patch and the white rump under the tail
    return k.blob([k.at(1, 0.3, -0.05), k.at(1, 0.38, -0.25), k.at(1, 0.2, -0.38), k.at(0.95, 0.1, -0.2)], C.white) +
      k.blob([k.at(0, -0.38, 0.12), k.at(0, -0.3, 0.32), k.at(0.06, 0, 0.3), k.at(0.08, 0, -0.05), k.at(0, -0.1, -0.2)], p.flag > 0.5 ? C.white : C.coat);
  }

  const deer = Q.make({
    name: 'classic-deer', seed: 5, voice: 'bark', wag: false, stretch: false, flag: true, tailRun: 10,
    body: { length: 112, chest: 50, leg: 88, head: 44, neck: 66, tail: 16, ear: 'leaf', tuck: 0.4, thick: 0.9, paw: 1,
      tailWidth: [0.34, 0.2], tailCarry: -40, neckAngle: 62, headAngle: -18, neckThick: 1.05,
      foot: 'hoof', mass: 70, trotAt: 4, canterAt: 8, gallopAt: 12, gallop: 'transverse', bound: true, flee: 'bound',
      antlers: { points: 4, size: 1.15 } },
    palette: C, head, headFar, marks,
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-deer'] = deer;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-dog.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-dog.js - Biscuit-type medium dog: tan coat, white blaze and socks, dark folded ears, teal collar.
// Built on src/quad.js (CharQuad): body numbers + a drawn head. Format and states: docs/ANIMALS.md.
//   puppet Rex = dog at 300
//   2.0 Rex: trot(to=900)     +0 Rex: sit(wag=1)     Rex: look(at=Kai)     Rex: bark(times=2)
// States: stand walk trot gallop sit lie getup sniff look bark shake wag stretch (and turn).
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#c8894a', coatDark: '#9c6532', white: '#f4ead9', whiteDark: '#d3c3aa', ear: '#6e4327', earDark: '#4e2d18',
    nose: '#2a1d17', eye: '#211712', mouth: '#7a2b2b', tongue: '#e37b84', collar: '#2f8a92', tag: '#e8b84a',
    paw: '#f4ead9', pawDark: '#d3c3aa', tailTip: '#f4ead9' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    const ja = 30 * p.jaw;                        // lower jaw drop, degrees
    let o = '';
    // lower jaw hinged under the eye
    const hinge = [0.42 * s, 0.12 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.42 * s)} ${r(0.05 * s)}L${r(0.98 * s)} ${r(0.05 * s)}L${r(0.92 * s)} ${r(0.16 * s)}L${r(0.45 * s)} ${r(0.2 * s)}Z" fill="${C.mouth}"/>` : '') +
      (p.tongue > 0.05 ? `<path d="M${r(0.6 * s)} ${r(0.13 * s)}C${r(0.8 * s)} ${r(0.12 * s)} ${r(0.92 * s)} ${r((0.2 + 0.25 * p.tongue) * s)} ${r(0.82 * s)} ${r((0.26 + 0.25 * p.tongue) * s)}C${r(0.72 * s)} ${r((0.3 + 0.2 * p.tongue) * s)} ${r(0.62 * s)} ${r(0.22 * s)} ${r(0.6 * s)} ${r(0.13 * s)}Z" fill="${C.tongue}"/>` : '') +
      `<path d="M${r(0.36 * s)} ${r(0.08 * s)}C${r(0.6 * s)} ${r(0.14 * s)} ${r(0.82 * s)} ${r(0.12 * s)} ${r(0.92 * s)} ${r(0.12 * s)}C${r(0.92 * s)} ${r(0.2 * s)} ${r(0.7 * s)} ${r(0.26 * s)} ${r(0.42 * s)} ${r(0.24 * s)}Z" fill="${C.white}"/></g>`;
    // skull and muzzle
    o += k.blob([[-0.12 * s, -0.05 * s], [0.08 * s, -0.36 * s], [0.42 * s, -0.4 * s], [0.62 * s, -0.24 * s], [0.98 * s, -0.16 * s],
      [1.04 * s, 0.0], [0.9 * s, 0.1 * s], [0.45 * s, 0.14 * s], [0.08 * s, 0.22 * s]], C.coat);
    // white blaze down the face and the muzzle
    o += k.blob([[0.5 * s, -0.36 * s], [0.62 * s, -0.22 * s], [0.98 * s, -0.15 * s], [1.03 * s, 0.0], [0.9 * s, 0.1 * s], [0.6 * s, 0.1 * s], [0.52 * s, -0.12 * s]], C.white);
    // nose
    o += k.ell([0.99 * s, -0.1 * s], 0.085 * s, 0.07 * s, -10, C.nose);
    // eye: a soft dark eye with a light; closes as a line
    const ex = 0.46 * s, ey = -0.2 * s;
    const shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.06 * s)} ${r(ey + 0.01 * s)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.06 * s)} ${r(ey + 0.01 * s)}" stroke="${C.eye}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<circle cx="${r(ex)}" cy="${r(ey + (p.eye || 0) * -0.02 * s)}" r="${r(0.055 * s)}" fill="${C.eye}"/><circle cx="${r(ex + 0.02 * s)}" cy="${r(ey - 0.025 * s)}" r="${r(0.018 * s)}" fill="#fff"/>` +
      `<path d="M${r(ex - 0.08 * s)} ${r(ey - 0.09 * s)}Q${r(ex)} ${r(ey - 0.13 * s)} ${r(ex + 0.07 * s)} ${r(ey - 0.08 * s)}" stroke="${C.coatDark}" stroke-width="${r(0.03 * s)}" fill="none" stroke-linecap="round"/>`;
    // near ear: a folded flap that swings on its spring
    o += k.ear('drop', [0.1 * s, -0.3 * s], 0.5 * s, -18 - p.ear * 0.9, C.ear);
    return o;
  }
  // far ear, drawn behind the head in the darker tone
  const headFar = (p, B, C, k) => k.ear('drop', [0.16 * B.head, -0.34 * B.head], 0.46 * B.head, -40 - p.earFar * 0.9, C.earDark);
  function marks(p, B, C, k) {   // white chest blaze
    return k.blob([k.at(1, 0.4, 0.12), k.at(1, 0.36, -0.28), k.at(1, 0.05, -0.48), k.at(0.86, 0, -0.44), k.at(0.92, 0.05, -0.05)], C.white);
  }
  function collar(p, B, C, k, N0, N1) {
    const q = [k.lerp(N0[0], N1[0], 0.55), k.lerp(N0[1], N1[1], 0.55)], d = [N1[0] - N0[0], N1[1] - N0[1]], l = Math.hypot(d[0], d[1]) || 1;
    const nx = -d[1] / l, ny = d[0] / l, w = 0.3 * B.chest;
    const a = [q[0] + nx * w, q[1] + ny * w], b = [q[0] - nx * w, q[1] - ny * w];
    return k.limb(a, b, 0.11 * B.chest, 0.11 * B.chest, C.collar) + `<circle cx="${k.r1(a[0] + 2)}" cy="${k.r1(a[1] + 0.09 * B.chest)}" r="${k.r1(0.07 * B.chest)}" fill="${C.tag}"/>`;
  }

  const dog = Q.make({
    name: 'classic-dog', seed: 3, voice: 'bark', pant: true,
    body: { length: 112, chest: 46, leg: 64, head: 42, neck: 44, tail: 56, ear: 'drop', tuck: 0.6, thick: 1, paw: 1,
      tailWidth: [0.26, 0.1], tailCarry: 18, neckAngle: 50, headAngle: -10, gallop: true, trotAt: 4.6, gallopAt: 11 },
    palette: C, head, headFar, marks, collar,
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-dog'] = dog;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-eagle.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-eagle.js - Kestrel-brown sea eagle: dark brown body and wings, cream head, neck ruff and tail, yellow beak and feet.
// Built on src/wing.js (CharWing): body numbers, a palette and a drawn head.
//   puppet Aru = eagle at 200
//   0.5 Aru: takeoff()   +0 Aru: fly(to=700, height=200)   +0 Aru: glide(to=1000)   +0 Aru: land(to=1150)
// States: perch takeoff fly glide land flap (and turn). docs/ANIMALS-MORE.md
(function (g) {
  'use strict';
  const W = g.CharWing;
  if (!W) return;   // needs src/wing.js loaded first
  const C = { body: '#6b4a2f', bodyDark: '#4f3521', head: '#efe3c6', headDark: '#cdbd99', flight: '#3f2d21', flightDark: '#2b1f17',
    tail: '#efe3c6', tailDark: '#cdbd99', beak: '#f0b63a', beakDark: '#c58f22', eye: '#f3c94c', pupil: '#1a1310', claw: '#2a2320' };
  // head space: origin at the neck, beak +x, y down
  function head(p, B, C, k) {
    const s = B.head, r = k.r1, X = q => [q[0] * s, q[1] * s];
    let o = k.blob([[-0.2, 0.1], [-0.1, -0.35], [0.3, -0.5], [0.7, -0.35], [0.85, 0.0], [0.6, 0.25], [0.1, 0.3]].map(X), C.head);
    // hooked beak: cere and upper mandible, the lower opens with p.beak
    o += `<g transform="rotate(${r(14 * (p.beak || 0))} ${r(0.7 * s)} ${r(0.05 * s)})"><path d="M${r(0.66 * s)} ${r(0.06 * s)}L${r(1.05 * s)} ${r(0.08 * s)}L${r(0.7 * s)} ${r(0.18 * s)}Z" fill="${C.beakDark}"/></g>`;
    o += `<path d="M${r(0.62 * s)} ${r(-0.22 * s)}Q${r(1.0 * s)} ${r(-0.26 * s)} ${r(1.16 * s)} ${r(0.0)}Q${r(1.2 * s)} ${r(0.18 * s)} ${r(1.08 * s)} ${r(0.22 * s)}Q${r(1.08 * s)} ${r(0.08 * s)} ${r(0.92 * s)} ${r(0.06 * s)}L${r(0.64 * s)} ${r(0.08 * s)}Z" fill="${C.beak}"/>`;
    // eye under a flat brow: the fierce raptor look
    const ex = 0.5 * s, ey = -0.16 * s;
    o += (p.blink || 0) > 0.5 ? `<path d="M${r(ex - 0.08 * s)} ${r(ey)}L${r(ex + 0.08 * s)} ${r(ey)}" stroke="${C.pupil}" stroke-width="${r(0.04 * s)}"/>`
      : `<circle cx="${r(ex)}" cy="${r(ey)}" r="${r(0.09 * s)}" fill="${C.eye}"/><circle cx="${r(ex + 0.02 * s)}" cy="${r(ey)}" r="${r(0.05 * s)}" fill="${C.pupil}"/>`;
    o += `<path d="M${r(0.3 * s)} ${r(-0.3 * s)}L${r(0.68 * s)} ${r(-0.27 * s)}" stroke="${C.headDark}" stroke-width="${r(0.07 * s)}" stroke-linecap="round"/>`;
    return o;
  }
  const eagle = W.make({ name: 'classic-eagle', seed: 2, palette: C, head,
    body: { body: 66, depth: 30, head: 24, tail: 42, leg: 34, wing: [26, 34, 26], primary: 54, secondary: 34, cruise: 170 } });
  (g.CharPuppets = g.CharPuppets || {})['classic-eagle'] = eagle;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-elephant.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-elephant.js - Tembo-type savanna elephant: warm grey hide, big rose-lined ears, ivory tusks.
// Built on src/trunk.js (CharTrunk, which calls src/quad.js): body numbers, a palette and face marks.
//   puppet Tembo = elephant at 300
//   1.0 Tembo: walk(to=800)   +0 Tembo: flap(times=2)   +0 Tembo: trumpet()   Tembo: reach(at=400)
// States: stand walk charge look reach curl lift trumpet flap swing threat (and turn). docs/ANIMALS-MORE.md
(function (g) {
  'use strict';
  const T = g.CharTrunk;
  if (!T || !g.CharQuad) return;   // needs src/quad.js and src/trunk.js loaded first
  const C = { coat: '#948f97', coatDark: '#75707b', inner: '#c99ba1', innerDark: '#a97e85', tusk: '#f0e6cd', tuskDark: '#cfc2a2',
    nail: '#ddd5c6', eye: '#261c1b', mouth: '#a0565f', tuft: '#3b3436' };
  // a darker brow ridge and two cheek creases
  function face(p, B, C, k) {
    const s = k.s;
    return k.line([k.hp([0.2 * s, -0.3 * s]), k.hp([0.42 * s, -0.4 * s]), k.hp([0.66 * s, -0.3 * s])], 0.025 * s, C.coatDark) +
      k.line([k.hp([0.3 * s, 0.22 * s]), k.hp([0.42 * s, 0.3 * s])], 0.02 * s, C.coatDark);
  }
  const elephant = T.make({
    name: 'classic-elephant', seed: 5, palette: C, face,
    body: { length: 190, chest: 125, leg: 135, head: 118, neck: 20, tail: 80, trunk: 1.6, tusk: 0.55, ear: 1.15, walk: 105, charge: 240 },
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-elephant'] = elephant;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-frog.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-frog.js - Fern, a leaf-green pond frog with olive blotches, a dark eye mask, a cream throat and gold eyes.
// Built on src/hopper.js (CharHopper): body numbers + a palette + spots. See docs/ANIMALS-OTHER.md.
//   puppet Fern = frog at 400
//   0.2 Fern: croak(times=2)    +0 Fern: hop(to=500)    +0 Fern: leap(to=800)    Fern: tongue(at=Fly)
// States: sit hop leap crawl croak tongue look (and turn).
(function (g) {
  'use strict';
  const H = g.CharHopper;
  if (!H) return;   // needs src/hopper.js loaded first
  (g.CharPuppets = g.CharPuppets || {})['classic-frog'] = H.make({
    name: 'classic-frog',
    body: { length: 50, thigh: 0.52, shin: 0.5, foot: 0.64, arm: 0.2, fore: 0.21, hand: 0.13, eye: 0.1, sitPitch: 24 },
    palette: { skin: '#79b34a', skinDark: '#548a31', spot: '#3c6527', belly: '#f1ead0', bellyDark: '#d2c79f',
      eye: '#e8b53a', pupil: '#1a1613', mask: '#3f5a26', tongue: '#ea7482', mouth: '#7a2e36' },
    // blotches on the back: [x, y, r] in body lengths (hip joint at 0, snout near x 0.88, back near y 0.24)
    spots: [[0.06, 0.15, 0.05], [0.24, 0.19, 0.05], [0.16, 0.06, 0.035], [0.4, 0.17, 0.032], [-0.06, 0.06, 0.03]],
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-lamb.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-lamb.js - a small white lamb with a black face and legs and a tiny bell on a red
// collar. Format: see puppets/bird.js. About 58 px tall at scale 1 (Kai is about 200 px).
// States: stand (default, holds), bleat (1.3 s), tremble (holds: frightened shiver), walk(to)
// (ground, 55 px/s), pronk (1.1 s: happy bounces in place), nuzzle (2.4 s: rubs its head
// against whoever is in front, eyes shut), lie (holds: lying down, legs folded).
(function (g) {
  'use strict';
  const TAU = Math.PI * 2;
  const r1 = v => Math.round(v * 100) / 100;
  const frac = x => x - Math.floor(x);
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const C = { wool: '#fbf7ef', woolShade: '#e2d8cb', face: '#2a2327', faceLight: '#40363b', leg: '#2a2327', legFar: '#1b1619', hoof: '#5a4a44',
    ear: '#2a2327', earIn: '#c98a8a', eye: '#ffffff', pupil: '#141012', mouth: '#7a2b3a', collar: '#d4372d', bell: '#f0c040', bellDark: '#b78a22', line: '#2a1c22' };

  function blink(t) {
    const k = Math.floor(t / 2.7), bt = k * 2.7 + 0.5 + hash(k + 7) * 1.6;
    return Math.abs(t - bt) < 0.08 ? 1 : 0;
  }
  const KEYS = ['lift', 'tilt', 'headA', 'headX', 'headY', 'ear', 'mouth', 'fN', 'fF', 'bN', 'bF', 'shiver', 'tail', 'blink', 'bell', 'fold'];
  function pose(state, since, t) {
    const p = {};
    for (const k of KEYS) p[k] = 0;
    p.blink = blink(t);
    p.bell = 6 * Math.sin(t * 2.3);
    p.ear = 6 * Math.sin(t * 0.8) + (frac(t / 3.7) < 0.08 ? 14 : 0);      // occasional ear flick
    p.tail = frac(t / 2.9) < 0.18 ? 22 * Math.sin(t * 30) : 0;          // occasional tail wag
    p.lift = 0.6 * Math.sin(t * 2.6);                                      // breathing
    if (state === 'stand') {
      p.headA = 4 * Math.sin(t * 0.7); p.headY = 0.6 * Math.sin(t * 1.3);
    } else if (state === 'bleat') {
      const env = Math.sin(Math.PI * Math.min(1, since / 1.3));
      const pulse = Math.max(0, Math.sin(since * TAU * 1.6));
      p.headA = -28 * env; p.headX = 1.5 * env; p.headY = -3 * env;
      p.mouth = env * (0.4 + 0.6 * pulse); p.ear = -18 * env; p.tilt = -4 * env; p.lift += 1.5 * env * pulse;
      p.bell = 18 * env * Math.sin(since * 14); p.tail = 10 * env * Math.sin(since * 20);
    } else if (state === 'tremble') {
      const s = Math.min(1, since / 0.3);
      p.shiver = s * 1.3 * Math.sin(t * 42); p.headA = 16 * s; p.headY = 2 * s; p.ear = 34 * s; p.tail = -10 * s; p.lift = -1 * s + 0.4 * Math.sin(t * 37);
      p.bell = s * 10 * Math.sin(t * 40); p.fN = -4 * s; p.bN = 4 * s; p.fF = -2 * s; p.bF = 2 * s;
    } else if (state === 'walk') {
      const ph = since * TAU * 2.1, s = Math.sin(ph);
      p.fN = 24 * s; p.bF = 24 * s; p.fF = -24 * s; p.bN = -24 * s;
      p.lift = 1.6 * Math.abs(Math.cos(ph)); p.headA = 3 * Math.sin(ph * 2); p.headY = 1.2 * Math.cos(ph * 2); p.bell = 14 * Math.sin(ph);
    } else if (state === 'pronk') {
      const f = frac(since / 0.55), air = Math.sin(Math.PI * f);
      p.lift = 16 * air; p.tilt = -6 * Math.cos(Math.PI * f); p.fN = -10 * air; p.fF = -6 * air; p.bN = 10 * air; p.bF = 6 * air;
      p.headA = -10 * air; p.ear = -20 * air; p.tail = 20 * Math.sin(since * 26); p.bell = 20 * Math.sin(since * 12);
      p.mouth = 0.3 * air;
    } else if (state === 'nuzzle') {
      const env = Math.sin(Math.PI * Math.min(1, since / 2.4)), w = Math.min(1, since / 0.3);
      p.headA = 22 * w + 8 * env * Math.sin(since * 7); p.headX = 5 * w; p.headY = 2 * w + 2.5 * env * Math.sin(since * 7 + 1);
      p.tilt = 4 * w; p.blink = since > 0.3 && since < 2.2 ? 1 : p.blink; p.ear = 26 * w;
      p.tail = 24 * env * Math.sin(since * 28); p.bell = 10 * Math.sin(since * 7);
    } else if (state === 'lie') {
      const s = Math.min(1, since / 0.5);
      p.fold = s; p.lift -= 14 * s; p.headA = 6 * s;
    }
    return p;
  }

  function render(p) {
    const wool = [[-20, -30, 10], [-13, -40, 11], [0, -43, 12], [12, -40, 11], [19, -32, 10], [14, -22, 9], [0, -20, 10], [-14, -22, 9], [0, -31, 15]];
    const circles = (list, fill, dy, extra) => list.map(([x, y, r]) => `<circle cx="${x}" cy="${y + (dy || 0)}" r="${r + (extra || 0)}" fill="${fill}"/>`).join('');
    // legs hang from the hips; fold bends them under the body when lying down
    const leg = (x, ang, col) => {
      const L = 20 * (1 - 0.55 * p.fold);
      return `<g transform="translate(${x} -21) rotate(${r1(ang + 70 * p.fold * (x > 0 ? -1 : 1))})"><rect x="-2.7" y="-2" width="5.4" height="${r1(L + 2)}" rx="2.7" fill="${col}"/><rect x="-3.1" y="${r1(L - 3)}" width="6.2" height="4" rx="1.2" fill="${C.hoof}"/></g>`;
    };
    const legsFar = leg(16, p.fF, C.legFar) + leg(-12, p.bF, C.legFar);
    const legsNear = leg(11, p.fN, C.leg) + leg(-17, p.bN, C.leg);
    const tail = `<g transform="rotate(${r1(p.tail)} -24 -36)"><circle cx="-29" cy="-37" r="5.5" fill="${C.line}"/><circle cx="-29" cy="-37" r="4.2" fill="${C.wool}"/></g>`;
    const body = circles(wool, C.line, 0, 1.6) + circles(wool, C.woolShade, 0) + circles(wool, C.wool, -3, -1.5) +
      `<path d="M-16 -42Q-10 -47 -4 -44M2 -48Q8 -50 13 -45" fill="none" stroke="${C.woolShade}" stroke-width="1.6" stroke-linecap="round"/>`;
    // head, pivoting at the neck
    const eye = p.blink > 0.5
      ? `<path d="M9.6 -4.6Q12 -2.6 14.4 -4.6" fill="none" stroke="${C.eye}" stroke-width="1.5" stroke-linecap="round"/>`
      : `<circle cx="12" cy="-4.4" r="2.7" fill="${C.eye}"/><circle cx="12.7" cy="-4.2" r="1.6" fill="${C.pupil}"/><circle cx="13.2" cy="-4.9" r="0.6" fill="#fff"/>`;
    const mouth = p.mouth > 0.05 ? `<ellipse cx="17.6" cy="${r1(4.4 + p.mouth)}" rx="2.2" ry="${r1(0.4 + 2.4 * p.mouth)}" fill="${C.mouth}"/>` : `<path d="M15.6 4.6Q17.2 5.6 18.8 4.4" fill="none" stroke="${C.faceLight}" stroke-width="1"/>`;
    const ear = (x, y, ang, col, inner) => `<g transform="translate(${x} ${y}) rotate(${r1(ang)})"><path d="M0 0Q-7 -5 -15 -1Q-8 4 0 2Z" fill="${col}" stroke="${C.line}" stroke-width="1"/>${inner ? `<path d="M-2 0.4Q-7 -2 -11 -0.6Q-7 1.6 -2 1.4Z" fill="${C.earIn}"/>` : ''}</g>`;
    const head = `<g transform="translate(${r1(17 + p.headX)} ${r1(-39 + p.headY)}) rotate(${r1(p.headA)})">` +
      ear(5, -6, -20 + p.ear * 0.8, C.legFar, false) +
      `<path d="M-2 -7C4 -12 14 -11 19 -5C23 0 22 6 17 7.5C12 9 4 6 0 2C-3 -1 -4 -4 -2 -7Z" fill="${C.face}" stroke="${C.line}" stroke-width="1.6"/>` +
      `<path d="M14 -9C17 -7 19 -4 20 -1" fill="none" stroke="${C.faceLight}" stroke-width="1.4" stroke-linecap="round"/>` +
      eye + mouth + `<circle cx="19.6" cy="0.6" r="0.9" fill="${C.faceLight}"/>` +
      `<circle cx="4" cy="-9" r="5.5" fill="${C.wool}" stroke="${C.line}" stroke-width="1.2"/><circle cx="8.6" cy="-10.4" r="4.4" fill="${C.wool}"/>` +
      ear(4, -4, 10 + p.ear, C.ear, true) + '</g>';
    // collar and bell (the bell swings from the collar)
    const collar = `<path d="M13 -46Q20 -40 22 -32" fill="none" stroke="${C.collar}" stroke-width="3.2" stroke-linecap="round"/>` +
      `<g transform="translate(21.5 -33) rotate(${r1(p.bell)})"><path d="M-3 1.5Q-3 -3.2 0 -3.2Q3 -3.2 3 1.5L3.8 3.2L-3.8 3.2Z" fill="${C.bell}" stroke="${C.bellDark}" stroke-width="0.8"/><circle cx="0" cy="4" r="1.1" fill="${C.bellDark}"/></g>`;
    return `<g transform="translate(${r1(p.shiver)} ${r1(-p.lift)})">${legsFar}${legsNear}<g transform="rotate(${r1(p.tilt)} 0 -30)">${tail}${body}${collar}${head}</g></g>`;
  }

  const lamb = {
    name: 'classic-lamb', height: 58, initial: 'stand', blend: 0.25,
    states: {
      stand: { loop: true, doc: 'stand, breathing, ears and tail flick now and then' },
      bleat: { dur: 1.3, then: 'stand', doc: 'lift the head and bleat' },
      tremble: { loop: true, doc: 'shiver with fear, head and ears down (holds)' },
      walk: { travel: 'ground', speed: 55, then: 'stand', doc: 'trot along the ground to=' },
      pronk: { dur: 1.1, then: 'stand', doc: 'bounce in place for joy, two hops' },
      nuzzle: { dur: 2.4, then: 'stand', doc: 'rub its head against whoever is in front, eyes shut' },
      lie: { loop: true, doc: 'lie down with the legs folded (holds)' },
    },
    pose, render,
    draw: (t, state, since) => render(pose(state, since, t)),
  };
  (g.CharPuppets = g.CharPuppets || {})['classic-lamb'] = lamb;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-lion.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-lion.js - a male lion: tawny coat, big dark-brown mane, pale muzzle, dark tail tuft.
// Built on src/quad.js (CharQuad): body numbers + a drawn head. Format and states: docs/ANIMALS.md.
//   puppet Leo = lion at 300
//   1.0 Leo: walk(to=700)     +0 Leo: stand()     Leo: look(at=front)
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#d9a455', coatDark: '#b27d3a', pale: '#ecd2a0', paleDark: '#c9a874', mane: '#7a4a24', maneDark: '#5a3318',
    nose: '#6b3a3a', eye: '#2a1a0e', iris: '#d8a020', mouth: '#7a2b2b', tongue: '#d9707a', inner: '#8a5a38',
    paw: '#d9a455', pawDark: '#b27d3a', tailTip: '#5a3318' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    let o = '';
    // lower jaw
    const ja = 34 * p.jaw, hinge = [0.42 * s, 0.14 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.4 * s)} ${r(0.06 * s)}L${r(0.94 * s)} ${r(0.06 * s)}L${r(0.9 * s)} ${r(0.2 * s)}L${r(0.44 * s)} ${r(0.24 * s)}Z" fill="${C.mouth}"/>` +
        `<path d="M${r(0.78 * s)} ${r(0.08 * s)}L${r(0.82 * s)} ${r(0.17 * s)}L${r(0.86 * s)} ${r(0.08 * s)}Z" fill="#f6f0e0"/>` : '') +
      (p.tongue > 0.05 ? `<path d="M${r(0.55 * s)} ${r(0.16 * s)}L${r(0.85 * s)} ${r(0.16 * s)}Q${r(0.8 * s)} ${r(0.3 * s)} ${r(0.62 * s)} ${r(0.26 * s)}Z" fill="${C.tongue}"/>` : '') +
      `<path d="M${r(0.36 * s)} ${r(0.1 * s)}C${r(0.6 * s)} ${r(0.15 * s)} ${r(0.8 * s)} ${r(0.13 * s)} ${r(0.92 * s)} ${r(0.13 * s)}C${r(0.9 * s)} ${r(0.24 * s)} ${r(0.7 * s)} ${r(0.3 * s)} ${r(0.42 * s)} ${r(0.28 * s)}Z" fill="${C.pale}"/></g>`;
    // skull: broad, flat-faced
    o += k.blob([[-0.1 * s, -0.12 * s], [0.06 * s, -0.4 * s], [0.4 * s, -0.44 * s], [0.62 * s, -0.3 * s], [0.9 * s, -0.22 * s],
      [1.0 * s, -0.08 * s], [0.96 * s, 0.08 * s], [0.45 * s, 0.14 * s], [0.08 * s, 0.26 * s], [-0.12 * s, 0.12 * s]], C.coat);
    // pale muzzle
    o += k.blob([[0.62 * s, -0.12 * s], [0.9 * s, -0.2 * s], [1.0 * s, -0.08 * s], [0.96 * s, 0.1 * s], [0.5 * s, 0.14 * s], [0.52 * s, -0.02 * s]], C.pale);
    // nose
    o += k.blob([[0.88 * s, -0.22 * s], [1.01 * s, -0.17 * s], [1.01 * s, -0.08 * s], [0.9 * s, -0.1 * s]], C.nose);
    // whisker dots
    o += `<circle cx="${r(0.8 * s)}" cy="${r(-0.03 * s)}" r="${r(0.012 * s)}" fill="${C.coatDark}"/><circle cx="${r(0.72 * s)}" cy="${r(0.0)}" r="${r(0.012 * s)}" fill="${C.coatDark}"/>`;
    // eye
    const ex = 0.52 * s, ey = -0.2 * s, shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.07 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.07 * s)} ${r(ey)}" stroke="${C.eye}" stroke-width="${r(0.035 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<path d="M${r(ex - 0.08 * s)} ${r(ey + 0.01 * s)}Q${r(ex)} ${r(ey - 0.08 * s)} ${r(ex + 0.08 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.06 * s)} ${r(ex - 0.08 * s)} ${r(ey + 0.01 * s)}Z" fill="${C.iris}"/>` +
      `<circle cx="${r(ex + 0.01 * s)}" cy="${r(ey + (p.eye || 0) * -0.02 * s)}" r="${r(0.03 * s)}" fill="${C.eye}"/>` +
      `<path d="M${r(ex - 0.1 * s)} ${r(ey - 0.06 * s)}L${r(ex + 0.1 * s)} ${r(ey - 0.04 * s)}" stroke="${C.coatDark}" stroke-width="${r(0.035 * s)}" stroke-linecap="round"/>`;
    // near ear: small and round, sits in the mane
    o += k.ear('fold', [0.12 * s, -0.4 * s], 0.28 * s, -10 - p.ear * 0.8, C.coat, C.inner);
    return o;
  }
  const headFar = (p, B, C, k) => k.ear('fold', [0.16 * B.head, -0.42 * B.head], 0.26 * B.head, -30 - p.earFar * 0.8, C.coatDark);
  function marks(p, B, C, k) {   // pale belly and chest tuft
    return k.blob([k.at(0.12, 0.3, -0.52), k.at(0.9, 0.3, -0.52), k.at(0.95, 0.1, -0.2), k.at(0.5, 0, -0.22), k.at(0.15, 0.1, -0.24)], C.pale);
  }

  const lion = Q.make({
    name: 'classic-lion', seed: 11, voice: 'roar',
    body: { length: 140, chest: 62, leg: 62, head: 50, neck: 30, tail: 92, ear: 'none', tuck: 0.3, thick: 1.2, paw: 1.25, mass: 190,
      tailWidth: [0.18, 0.12], tailCarry: -10, neckAngle: 24, headAngle: -8, gallop: 'rotary', trotAt: 4.2, gallopAt: 9.5, hunter: true,
      mane: { style: 'ruff', size: 1.15 } },
    palette: C, head, headFar, marks,
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-lion'] = lion;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-monkey.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-monkey.js - Miko-type monkey: chestnut fur, dark cap, cream face mask, dark hands and feet.
// Built on src/primate.js (CharPrimate): body numbers, a palette and a drawn head.
//   puppet Miko = monkey at 300
//   0.5 Miko: walk(to=600)   +0 Miko: sit()   +1 Miko: scratch()   +0 Miko: pickup()   +0 Miko: stand()
// States: rest walk run sit stand scratch pickup hoot leap swing (and turn). docs/ANIMALS-MORE.md
(function (g) {
  'use strict';
  const P = g.CharPrimate;
  if (!P) return;   // needs src/primate.js loaded first
  const C = { fur: '#7b5234', furDark: '#5d3c25', cap: '#3d2b20', face: '#ecc9a2', faceDark: '#cfa77d', skin: '#5b4537', skinDark: '#45342a',
    eye: '#1d1410', mouth: '#4a221d', fruit: '#e0a32e', fruitDark: '#b97f1c', leaf: '#5f8f3a', vine: '#6b5a2e' };
  // head space: origin at the top of the neck, muzzle +x, y down
  function head(p, B, C, k) {
    const s = B.head, r = k.r1, X = q => [q[0] * s, q[1] * s];
    let o = '';
    o += k.blob([[-0.1, -0.2], [0.05, -0.62], [0.45, -0.8], [0.8, -0.6], [0.9, -0.3], [0.8, 0.05], [0.4, 0.15], [0.05, 0.1]].map(X), C.fur);   // skull with cheek fur
    o += k.blob([[0.1, -0.6], [0.45, -0.82], [0.78, -0.62], [0.62, -0.55], [0.3, -0.52]].map(X), C.cap);                                   // dark cap
    o += k.ell(X([0.3, -0.36]), 0.13 * s, 0.15 * s, 0, C.faceDark);                                                                        // ear
    o += k.blob([[0.5, -0.55], [0.82, -0.52], [0.95, -0.3], [1.0, -0.1], [0.85, 0.08], [0.6, 0.05], [0.5, -0.2]].map(X), C.face);         // face mask
    const pr = p.purse || 0, jaw = p.jaw || 0;
    // muzzle: pushes forward into an O when hooting
    o += k.blob([[0.78, -0.2], [1.02 + 0.12 * pr, -0.18], [1.1 + 0.14 * pr, -0.04], [1.0 + 0.1 * pr, 0.1 + 0.08 * jaw], [0.8, 0.1 + 0.06 * jaw]].map(X), C.face);
    if (pr > 0.1) o += k.ell(X([1.1 + 0.15 * pr, -0.02 + 0.03 * jaw]), (0.03 + 0.04 * pr) * s, (0.04 + 0.05 * pr + 0.04 * jaw) * s, 0, C.mouth);
    else o += `<path d="M${r(0.82 * s)} ${r(0.04 * s)}Q${r(0.95 * s)} ${r(0.08 * s)} ${r(1.03 * s)} ${r(0.03 * s)}" stroke="${C.mouth}" stroke-width="${r(0.035 * s)}" fill="none" stroke-linecap="round"/>`;
    o += k.ell(X([1.02 + 0.12 * pr, -0.15]), 0.025 * s, 0.018 * s, 0, C.faceDark);                                                         // nostril
    // eye under a heavy brow
    const ex = 0.76 * s, ey = -0.34 * s, shut = Math.max(p.blink || 0, p.squint || 0);
    o += `<path d="M${r(0.6 * s)} ${r(-0.46 * s)}Q${r(0.76 * s)} ${r(-0.52 * s)} ${r(0.92 * s)} ${r(-0.42 * s)}" stroke="${C.faceDark}" stroke-width="${r(0.06 * s)}" fill="none" stroke-linecap="round"/>`;
    o += shut > 0.5 ? `<path d="M${r(ex - 0.06 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.04 * s)} ${r(ex + 0.06 * s)} ${r(ey)}" stroke="${C.eye}" stroke-width="${r(0.03 * s)}" fill="none"/>`
      : `<circle cx="${r(ex)}" cy="${r(ey)}" r="${r(0.07 * s)}" fill="${C.eye}"/><circle cx="${r(ex + 0.02 * s)}" cy="${r(ey - 0.025 * s)}" r="${r(0.022 * s)}" fill="#fff"/>`;
    return o;
  }
  const monkey = P.make({ name: 'classic-monkey', seed: 9, palette: C, head,
    body: { torso: 54, chest: 30, arm: [31, 31, 13], leg: [24, 24, 17], head: 30, neck: 6, tail: 115 } });
  (g.CharPuppets = g.CharPuppets || {})['classic-monkey'] = monkey;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-snake.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-snake.js - Sable, a sand-coloured ground snake with chocolate saddles, a dark cap and a cream belly.
// Built on src/serpent.js (CharSerpent): body numbers + a palette + a band pattern. See docs/ANIMALS-OTHER.md.
//   puppet Sable = snake at 200
//   0.0 Sable: slither(to=700)    +0 Sable: coil()    +0 Sable: rear()    +0 Sable: flick()    Sable: strike(at=Frog)
// States: rest slither coil rear flick strike look.
(function (g) {
  'use strict';
  const S = g.CharSerpent;
  if (!S) return;   // needs src/serpent.js loaded first
  (g.CharPuppets = g.CharPuppets || {})['classic-snake'] = S.make({
    name: 'classic-snake',
    body: { length: 260, thick: 16, head: 23, headWidth: 13, neck: 0.6, taper: 0.42, wave: 0.42, sway: 0.055, rear: 0.42 },
    palette: { body: '#c7a565', bodyDark: '#93773f', band: '#5b3b25', belly: '#f1e4c0', bellyDark: '#cdb98d',
      eye: '#e0a92a', pupil: '#17110c', tongue: '#cf2f3d', mouth: '#ecaaa6', mouthDark: '#7a4a2c' },
    pattern: { every: 0.08, width: 0.45, from: 0.14, depth: 0.6, head: true },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-tiger.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-tiger.js - a heavy striped big cat: burnt-orange coat, white cheek ruff and belly, amber eyes,
// round dark-backed ears, a long ringed tail with a black tip.
// Built on src/quad.js (CharQuad): body numbers + a drawn head. Format and states: docs/ANIMALS.md.
//   puppet Tig = tiger at 300
//   1.0 Tig: stalk(to=700)   +0 Tig: crouch(for=1.5)   +0 Tig: pounce(to=900)   Tig: chase(Doe)   Tig: roar()
// States: stand walk trot gallop stalk crouch pounce chase flee startle sit lie getup sniff look roar shake stretch (and turn).
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#e07b2c', coatDark: '#b05a1c', white: '#f5ede0', whiteDark: '#d2c5b0', stripe: '#2b1d17', stripeDark: '#1d130f',
    nose: '#c86f6a', eye: '#f2b632', pupil: '#1b1412', mouth: '#6e2226', teeth: '#fbf6ec', earBack: '#2b1d17', inner: '#f5ede0',
    belly: '#f5ede0', paw: '#e07b2c', pawDark: '#b05a1c', tailTip: '#2b1d17' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    let o = '';
    // lower jaw, hinged below the eye; opens wide for a roar, showing the fangs
    const ja = 46 * p.jaw, hinge = [0.36 * s, 0.12 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.36 * s)} ${r(0.06 * s)}L${r(0.9 * s)} ${r(0.06 * s)}L${r(0.86 * s)} ${r(0.18 * s)}L${r(0.4 * s)} ${r(0.22 * s)}Z" fill="${C.mouth}"/>` +
        `<path d="M${r(0.8 * s)} ${r(0.08 * s)}L${r(0.84 * s)} ${r(-0.04 * s)}L${r(0.87 * s)} ${r(0.08 * s)}Z" fill="${C.teeth}"/>` : '') +
      `<path d="M${r(0.32 * s)} ${r(0.1 * s)}C${r(0.55 * s)} ${r(0.15 * s)} ${r(0.78 * s)} ${r(0.13 * s)} ${r(0.88 * s)} ${r(0.12 * s)}C${r(0.86 * s)} ${r(0.22 * s)} ${r(0.62 * s)} ${r(0.3 * s)} ${r(0.38 * s)} ${r(0.27 * s)}Z" fill="${C.white}"/></g>`;
    // far ear peeks over the skull
    o += k.ear('round', [0.12 * s, -0.36 * s], 0.34 * s, -24 - p.earFar * 0.7, C.stripeDark);
    // skull: broad, flat-topped, a short deep muzzle
    o += k.blob([[-0.14 * s, 0.04 * s], [-0.06 * s, -0.32 * s], [0.26 * s, -0.48 * s], [0.6 * s, -0.4 * s], [0.84 * s, -0.22 * s],
      [0.97 * s, -0.08 * s], [0.95 * s, 0.06 * s], [0.7 * s, 0.14 * s], [0.34 * s, 0.22 * s], [0.0, 0.26 * s]], C.coat);
    // forehead and cheek stripes
    const st = (pts, w) => `<path d="${pts}" stroke="${C.stripe}" stroke-width="${r(w * s)}" stroke-linecap="round" fill="none"/>`;
    o += st(`M${r(0.34 * s)} ${r(-0.42 * s)}Q${r(0.4 * s)} ${r(-0.34 * s)} ${r(0.36 * s)} ${r(-0.27 * s)}M${r(0.48 * s)} ${r(-0.39 * s)}L${r(0.5 * s)} ${r(-0.31 * s)}M${r(0.2 * s)} ${r(-0.4 * s)}Q${r(0.25 * s)} ${r(-0.3 * s)} ${r(0.2 * s)} ${r(-0.22 * s)}`, 0.045);
    // white cheek ruff with a jagged back edge, white muzzle pad and brow spot
    o += k.blob([[0.62 * s, -0.08 * s], [0.9 * s, -0.04 * s], [0.95 * s, 0.06 * s], [0.7 * s, 0.13 * s], [0.4 * s, 0.17 * s], [0.18 * s, 0.24 * s],
      [0.05 * s, 0.14 * s], [0.12 * s, 0.08 * s], [0.02 * s, 0.0], [0.18 * s, -0.02 * s], [0.3 * s, -0.08 * s], [0.48 * s, -0.04 * s]], C.white);
    o += st(`M${r(0.06 * s)} ${r(0.1 * s)}L${r(0.24 * s)} ${r(0.06 * s)}M${r(0.1 * s)} ${r(0.18 * s)}L${r(0.28 * s)} ${r(0.13 * s)}`, 0.035);
    o += k.ell([0.62 * s, -0.27 * s], 0.06 * s, 0.035 * s, -10, C.white);
    // nose
    o += `<path d="M${r(0.88 * s)} ${r(-0.12 * s)}L${r(0.99 * s)} ${r(-0.1 * s)}L${r(0.97 * s)} ${r(-0.02 * s)}Z" fill="${C.nose}"/>`;
    // eye: amber, round pupil, a dark rim line; shut = a curve
    const ex = 0.56 * s, ey = -0.2 * s, shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += st(`M${r(ex - 0.08 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.05 * s)} ${r(ex + 0.08 * s)} ${r(ey - 0.01 * s)}`, 0.03);
    else o += `<path d="M${r(ex - 0.08 * s)} ${r(ey + 0.01 * s)}Q${r(ex)} ${r(ey - 0.08 * s)} ${r(ex + 0.09 * s)} ${r(ey - 0.01 * s)}Q${r(ex)} ${r(ey + 0.07 * s)} ${r(ex - 0.08 * s)} ${r(ey + 0.01 * s)}Z" fill="${C.eye}"/>` +
      `<circle cx="${r(ex + 0.015 * s + (p.eye || 0) * 0.01 * s)}" cy="${r(ey - (p.eye || 0) * 0.015 * s)}" r="${r(0.028 * s)}" fill="${C.pupil}"/>` +
      st(`M${r(ex - 0.1 * s)} ${r(ey + 0.01 * s)}L${r(ex - 0.18 * s)} ${r(ey + 0.05 * s)}`, 0.025);
    // whiskers
    o += `<path d="M${r(0.8 * s)} ${r(0.04 * s)}L${r(1.18 * s)} ${r(-0.02 * s)}M${r(0.8 * s)} ${r(0.06 * s)}L${r(1.16 * s)} ${r(0.1 * s)}" stroke="${C.white}" stroke-width="${r(0.014 * s)}" opacity="0.85"/>`;
    // near ear: round, dark back with the white spot
    o += k.ear('round', [0.26 * s, -0.38 * s], 0.36 * s, -12 - p.ear * 0.7, C.earBack, C.inner);
    return o;
  }

  const tiger = Q.make({
    name: 'classic-tiger', seed: 11, voice: 'roar', curl: false, wag: false, tailRun: 8,
    body: { length: 150, chest: 62, leg: 66, head: 64, neck: 30, tail: 100, ear: 'round', tuck: 0.25, thick: 1.45, paw: 1.2,
      tailWidth: [0.2, 0.15], tailCarry: -52, tailCurve: 9, neckAngle: 24, headAngle: -8, neckThick: 1.3,
      mass: 200, gallop: 'rotary', trotAt: 3.6, gallopAt: 7, hunter: true,
      pattern: { type: 'stripes', n: 12, width: 0.1, legs: true, neck: true, tail: true } },
    palette: C, head,
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-tiger'] = tiger;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/classic-zebra.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/classic-zebra.js - a plains zebra: cream coat, black stripes, upright striped mane, black muzzle, tufted tail.
// Built on src/quad.js (CharQuad): body numbers + a drawn head + stripes drawn as paths on the trunk.
//   puppet Zed = zebra at 300
//   1.0 Zed: walk(to=500)     +0 Zed: trot(to=900)     +0 Zed: stand()     Zed: look(at=down)
(function (g) {
  'use strict';
  const Q = g.CharQuad;
  if (!Q) return;   // needs src/quad.js loaded first
  const C = { coat: '#f1ece0', coatDark: '#c9c2b2', stripe: '#26262c', stripeDark: '#18181c', muzzle: '#3a3236', nose: '#1c1618',
    eye: '#1a1414', inner: '#d9b8b0', mouth: '#6a3a3a', tongue: '#d9707a', paw: '#26262c', pawDark: '#18181c', hoof: '#26262c', hoofDark: '#18181c', mane: '#26262c', maneDark: '#18181c', tailTip: '#26262c' };

  function head(p, B, C, k) {
    const s = B.head, r = k.r1;
    let o = '';
    // far ear behind
    o += k.ear('prick', [0.0, -0.22 * s], 0.34 * s, -30 - p.earFar * 0.8, C.stripeDark);
    const ja = 26 * p.jaw, hinge = [0.4 * s, 0.1 * s];
    o += `<g transform="rotate(${r(ja)} ${r(hinge[0])} ${r(hinge[1])})">` +
      (p.jaw > 0.05 ? `<path d="M${r(0.4 * s)} ${r(0.0)}L${r(1.0 * s)} ${r(0.0)}L${r(0.96 * s)} ${r(0.14 * s)}L${r(0.44 * s)} ${r(0.16 * s)}Z" fill="${C.mouth}"/>` : '') +
      `<path d="M${r(0.36 * s)} ${r(0.0)}C${r(0.6 * s)} ${r(0.05 * s)} ${r(0.86 * s)} ${r(0.04 * s)} ${r(1.04 * s)} ${r(0.04 * s)}C${r(1.06 * s)} ${r(0.14 * s)} ${r(0.7 * s)} ${r(0.2 * s)} ${r(0.42 * s)} ${r(0.17 * s)}Z" fill="${C.muzzle}"/></g>`;
    // long skull, deepening at the cheek, narrow at the nose
    o += k.blob([[-0.14 * s, -0.04 * s], [0.0, -0.22 * s], [0.3 * s, -0.24 * s], [0.7 * s, -0.17 * s], [1.0 * s, -0.12 * s],
      [1.08 * s, 0.0], [1.02 * s, 0.1 * s], [0.5 * s, 0.1 * s], [0.3 * s, 0.22 * s], [0.04 * s, 0.2 * s]], C.coat);
    // black muzzle
    o += k.blob([[0.76 * s, -0.16 * s], [1.0 * s, -0.12 * s], [1.09 * s, 0.0], [1.03 * s, 0.1 * s], [0.74 * s, 0.1 * s]], C.muzzle);
    o += k.ell([1.0 * s, -0.04 * s], 0.035 * s, 0.025 * s, -20, C.nose);
    // face stripes: slanted bars across the skull
    o += `<path d="M${r(0.12 * s)} ${r(-0.22 * s)}L${r(0.2 * s)} ${r(0.18 * s)}M${r(0.34 * s)} ${r(-0.23 * s)}L${r(0.4 * s)} ${r(0.1 * s)}M${r(0.56 * s)} ${r(-0.2 * s)}L${r(0.6 * s)} ${r(0.09 * s)}" stroke="${C.stripe}" stroke-width="${r(0.07 * s)}" stroke-linecap="round" fill="none"/>`;
    // eye
    const ex = 0.46 * s, ey = -0.1 * s, shut = Math.max(p.blink, p.squint || 0);
    if (shut > 0.5) o += `<path d="M${r(ex - 0.05 * s)} ${r(ey)}Q${r(ex)} ${r(ey + 0.04 * s)} ${r(ex + 0.05 * s)} ${r(ey)}" stroke="#fff" stroke-width="${r(0.025 * s)}" fill="none" stroke-linecap="round"/>`;
    else o += `<circle cx="${r(ex)}" cy="${r(ey)}" r="${r(0.045 * s)}" fill="#f6f1e6"/><circle cx="${r(ex + 0.005 * s)}" cy="${r(ey + (p.eye || 0) * -0.02 * s)}" r="${r(0.032 * s)}" fill="${C.eye}"/>`;
    // near ear: long, striped feel, cream with black rim
    o += k.ear('prick', [0.1 * s, -0.22 * s], 0.36 * s, -12 - p.ear * 0.8, C.coat, C.stripe);
    return o;
  }
  const zebra = Q.make({
    name: 'classic-zebra', seed: 19, voice: 'bark',
    body: { length: 136, chest: 68, leg: 76, head: 62, neck: 58, tail: 56, ear: 'none', tuck: 0.15, thick: 1.15, paw: 1, foot: 'hoof', mass: 330,
      tailWidth: [0.1, 0.16], tailCarry: 12, neckAngle: 46, headAngle: -30, neckThick: 1.45, gallop: 'transverse', canterAt: 6.5, trotAt: 3.6, gallopAt: 10,
      mane: { style: 'crest', size: 1 }, pattern: { type: 'stripes', n: 15, width: 0.075, neckN: 7, neckWidth: 0.11, full: true, legs: true, neck: true, tail: true } },
    palette: C, head,
  });
  (g.CharPuppets = g.CharPuppets || {})['classic-zebra'] = zebra;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/deer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/deer.js - a slender russet stag with pale spots, a white throat and branching antlers.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).deer = Q.make({
    name: 'deer', seed: 4,
    body: { length: 108, chest: 46, leg: 88, head: 44, neck: 62, tail: 18, ear: 'leaf', tuck: 0.45, thick: 1.0, paw: 1,
      tailWidth: [0.34, 0.2], tailCarry: -34, neckAngle: 60, headAngle: -10, neckThick: 0.92,
      foot: 'hoof', mass: 70, trotAt: 4, canterAt: 8, gallopAt: 12, gallop: 'transverse', bound: true, flee: 'bound' },
    look: 'v2',
    v2: {
      palette: { coat: '#c4713f', cream: '#fdeed8', mark: '#f7d8ab', inner: '#f2bfa4', horn: '#ecd4a8', hoof: '#45304a' },
      tint: { shade: '#8a4048', rim: '#ffdf9e' }, R: 0.150, hoof: 0.036, cloven: 1, neck1: 0.70, legs: 1.06,
      under: { w: 0.30 }, bib: { w: 0.34 }, pattern: { type: 'spots', size: 0.062, rows: [[20, 7], [46, 7], [70, 5]] },
      tail: { r: [0.14, 0.15, 0.15, 0.14, 0.12, 0.08], under: '#fdeed8' },
      head: {
        yaw: 40, seat: [0.30, 0.30], skull: [[0, 0, 0, 0.94], [0.28, -0.26, -0.18, 0.66], [0.28, -0.26, 0.18, 0.66]],
        ears: { type: 'leaf', lon: 84, lat: 30, len: 1.05, w: 0.34, dir: [-0.22, 0.42, 0.88], face: [0.85, 0.30, -0.2], fur: '#fdeed8' },
        horns: { size: 1.05, points: 3 }, tuft: { n: 3, len: 0.18, w: 0.5 },
        muzzle: { long: 1, len: 1.72, w0: 0.50, w1: 0.32, u0: -0.30, u1: -0.46, wide: 0.05, gape: 18, short: 0.5 }, chin: 1,
        nose: { w: 0.20, h: 0.18, color: '#33202e' },
        eyes: { lon: 40, lat: 12, w: 22, h: 26, c: ['#170c12', '#4a2016', '#b56a30'], iris: 1.3, pupil: 0.62, mark: '#fdeed8' },
        patches: [{ color: 'cream', pts: [[-20, -46, 1.6], [-52, -30, 1.1], [-86, -50], [-60, -88], [60, -88], [86, -50], [52, -30, 1.1], [20, -46, 1.6]] }],
        end: { color: 'cream' },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/dog.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/dog.js - a scruffy little terrier in the new look: one flop ear, one folded ear, a red spotted neckerchief.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
//   puppet Rex = dog at 300      0.0 Rex: trot(to=900)     +0 Rex: sit(wag=1)     Rex: bark(times=2)
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  const dog = Q.make({
    name: 'dog', seed: 3, voice: 'bark', pant: true,
    body: { length: 88, chest: 46, leg: 56, head: 42, neck: 40, tail: 50, ear: 'drop', tuck: 0.5, thick: 1.12, paw: 1,
      tailWidth: [0.26, 0.1], tailCarry: 34, tailCurve: 10, neckAngle: 56, headAngle: -4, gallop: true, trotAt: 4.6, gallopAt: 11, sitChord: 0.93 },
    look: 'v2',
    v2: {
      palette: { coat: '#d99a5b', cream: '#f8e8cf', dark: '#7a4639', mark: '#7a4639', inner: '#c98a7a' },
      tint: { shade: '#96594e' }, R: 0.27, paw: 0.074,
      socks: { front: 0.30, hind: 0.26 }, under: { w: 0.30 }, bib: { w: 0.62 },
      tail: { r: [0.13, 0.13, 0.13, 0.12, 0.10, 0.05], fluff: 0.20, tip: '#f8e8cf' },
      scarf: { color: '#d8433f', at: 0.52 },
      head: {
        yaw: 34, seat: [0.16, 0.30], skull: [[0, 0, 0, 0.96], [0.12, -0.34, -0.34, 0.60], [0.12, -0.34, 0.34, 0.60]],
        ears: { near: { type: 'flop', lon: 80, lat: 50, len: 0.98, w: 0.36, dir: [-0.12, -0.92, 0.34], face: [0.55, 0.15, 0.85], color: '#7a4639' },
          far: { type: 'prick', lon: 52, lat: 52, len: 0.74, w: 0.36, dir: [-0.05, 0.86, 0.40], color: '#7a4639', fold: 0.58, shut: 1 } },
        muzzle: { len: 1.42, w0: 0.50, w1: 0.33, u0: -0.30, u1: -0.30, wide: 0.12, color: '#fff4e2', gape: 44 },
        nose: { w: 0.22, h: 0.20 }, freckles: '#a87868',
        eyes: { lon: 28, lat: 6, w: 21, h: 25, c: ['#1c1118', '#4a2418', '#a8602c'], iris: 1.25, pupil: 0.62, brow: { fur: '#f3cf97', up: 25 } },
        patches: [{ color: 'cream', pts: [[-9, 88], [9, 88], [12, 34], [24, 6], [60, -16], [80, -80], [-80, -80], [-62, -16], [-24, 6], [-11, 34]] }, { color: 'dark', pts: [[-12, 32], [-34, 40], [-60, 20], [-58, -14], [-30, -20], [-12, 0]] }],
        cheek: { n: 3, r: 1.0, spike: 0.2, from: 6, to: -66, color: 'cream' }, tuft: { n: 3, len: 0.24 },
      },
    },
  });
  (g.CharPuppets = g.CharPuppets || {}).dog = dog;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/dragon.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/dragon.js - a big teal dragon: amber wings, golden horns, a ridge of plates down its back and a spade on its tail.
// The motion is src/quad.js and src/drake.js (wings); the look is `v2`, drawn by src-human/8-beast.js and 9-beings.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const K = g.CharDrake; if (!K || !g.CharQuad) return;
  (g.CharPuppets = g.CharPuppets || {}).dragon = K.make({
    name: 'dragon', seed: 21, voice: 'roar', wag: false, wings: { height: 190, beat: 1.7, flySpeed: 7 },
    body: { settle: 1, length: 158, chest: 84, leg: 74, head: 70, neck: 88, neckBend: 24, neckAngle: 56, headAngle: -8, neckThick: 1.15, tail: 190, tailCarry: -34, tailCurve: 14, tailLie: [2, 2, 2, 4, 8], tuck: 0.12, thick: 1.45, paw: 1, mass: 420, gallop: 'rotary', trotAt: 3.8, gallopAt: 8 },
    look: 'v2',
    v2: {
      palette: { coat: '#2f9c98', cream: '#ffe2a0', mark: '#1f6a78', spike: '#f5953c', wing: '#f7a63f', horn: '#ffe0a0', claw: '#fff0cc', inner: '#f7a63f' }, tint: { shade: '#235a80', shade2: '#2a7a90', rim: '#b8f2c4' }, tintFar: { shade: '#1d4a70' }, shadeOver: '#9aa6d6', shadeOver2: '#c6d0e8',
      R: 0.225, paw: 0.088, claw: 1.3, toe: 1.02, ankle: 0.96, neck0: 1.1, neck1: 0.74, legs: 1.0, width: 1.08, under: { w: 0.54, up: 0.08 }, bib: { w: 0.62, round: 1 }, plates: { n: 7, neck: 5 },
      tail: { r: [0.36, 0.27, 0.20, 0.145, 0.10, 0.055], spade: 0.30, spadeC: '#f5953c' }, spikes: { color: '#f5953c', h: 0.24, body: 5, neck: 4, tail: 6 }, wings: { size: 1.12, bone: '#2f9c98' },
      head: {
        yaw: 42, seat: [0.36, 0.20], skull: [[0, 0, 0, 0.94], [0.22, -0.26, -0.28, 0.70], [0.22, -0.26, 0.28, 0.70]],
        ears: { type: 'fin', lon: 82, lat: 20, len: 0.86, w: 0.46, dir: [-0.62, 0.36, 0.62], face: [0.7, 0.1, 0.7], color: '#f5953c', inner: '#ffc873' },
        horns: { type: 'sweep', lon: 40, lat: 58, size: 0.96 },
        muzzle: { long: 1, len: 1.98, w0: 0.62, w1: 0.45, u0: -0.28, u1: -0.40, wide: 0.13, gape: 26, short: 0.5 }, chin: true, grin: { n: 6, size: 0.8 },
        nose: { type: 'hoof' }, lip: { w: 5 }, smile: 1.6,
        eyes: { lon: 40, lat: 12, w: 22, h: 25, c: ['#b0541a', '#f5b62c', '#fff39a'], iris: 1.08, pupil: 0.50, slit: 0.62, brow: { up: 21, tilt: 0.7, w: 11, color: '#1f6a78' } },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/duck.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/duck.js - a cheerful drake: bottle-green head, white collar, chestnut breast, a blue wing bar and two curled tail feathers.
// The motion is src/biped.js (body numbers); the look is `v2`, drawn by src-human/9-beings.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const K = g.CharBiped; if (!K) return;
  (g.CharPuppets = g.CharPuppets || {}).duck = K.make({
    name: 'duck', seed: 33, voice: 'quack',
    body: { feet: 'web', arms: 'wing', hip: 32, stance: [0.14, -0.08], gap: 7.5, cad: [0.80, 0.40], duty: [0.62, 0.50], run: 4, lift: [0.26, 0.42], waddle: 9, sway: 3.2, bob: 1.6, lean: [0, 5], neck: 24, neckAngle: 76, headAngle: 0, head: 30, tailCarry: 24, walk: 2.0, runSpeed: 4.6, ramp: 0.35, height: 96, belly: 21, sit: 0.90, dip: [26, 98, 0.12], quiet: 0 },
    v2: {
      palette: { coat: '#e8dcd2', head: '#2f8f62', breast: '#9a4f3a', belly: '#fff6ea', wing: '#b8968a', flight: '#6a5570', beak: '#ffb72e', collar: '#fffaf0' }, tint: { shade: '#a98a9c', rim: '#fffaf0' }, line: 0.66, sh: 0.20,
      trunk: [[-30, 14, 8.5], [-17, 7, 17], [3, 4, 21], [19, 11, 17]], neck: { at: [20, 14], r: [14, 10.5, 10.5], bend: 0.14, thrust: 3 }, legs: { at: [2, -8], r: [4.4, 3.2], foot: '#ff9436', toe: 9.5, web: 0.60 },
      patches: [{ color: 'belly', wrap: 30, pts: [[-40, -6], [-20, -7], [4, -11], [18, -8], [20, -30], [-40, -30]] }, { color: 'breast', wrap: 24, pts: [[15, 34], [9, 20], [9, 6], [16, -6], [30, -14], [50, 0], [46, 32], [34, 34]] }, { color: 'collar', wrap: 40, pts: [[4, 27, 0], [22, 23, 0], [42, 27, 0], [42, 33, 0], [23, 29.5, 0], [4, 33, 0]] }, { color: 'head', wrap: 40, pts: [[4, 33], [23, 29.5], [42, 33], [46, 70], [4, 70]] }],
      fan: { at: [-30, 15], len: 17, w: 4.6, color: '#fff6ea', curl: 8, curlC: '#3a3a52', spread: 0.26 },
      arms: { at: [6, 12], z: 15, len: 37, w: 8.8, rest: -4, color: '#cdb6aa', bar: '#3f8af0' },
      head: { bird: 1, R: 0.52, yaw: 40, seat: [0.16, 0.42], bill: { len: 0.80, w: 0.34, u: -0.18 },
        eyes: { lon: 36, lat: 19, w: 20, h: 24, c: ['#1c1420', '#4a2a22', '#c07a3a'], iris: 1.25, pupil: 0.62 } },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/eagle.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/eagle.js - the eagle in the new look: chocolate wings with golden bars, cream hood, hooked beak. The motion is src/wing.js.
// The look is `v2`, drawn by src-human/9-wild.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const W = g.CharWing; if (!W) return;
  (g.CharPuppets = g.CharPuppets || {}).eagle = W.make({
    name: 'eagle', seed: 2,
    body: { body: 66, depth: 34, head: 27, tail: 42, leg: 34, wing: [26, 34, 26], primary: 54, secondary: 34, cruise: 170 },
    look: 'v2',
    v2: { palette: { coat: '#8a4f30', flight: '#3f2a44', second: '#653a3a', band: '#e8a94a', head: '#fdf0dc', tail: '#fdf0dc', beak: '#f9b52e', browC: '#f1d9ba' },
      head: { R: 0.60, yaw: 42, beak: { len: 0.78, w: 0.34, h: 0.40, u: -0.14, hook: 1 }, crest: { n: 3, len: 0.26, a0: 104, a1: 168 },
        eyes: { lon: 36, lat: 8, w: 23, h: 24, min: 0.45, iris: 1.05, pupil: 0.5, brow: 12, c: ['#a8641c', '#f0b32c', '#fff08a'] } } },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/elephant.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/elephant.js - the elephant in the new look: dusk-blue hide, rose ears, ivory tusks. The motion is src/trunk.js.
// The look is `v2`, drawn by src-human/9-wild.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const T = g.CharTrunk; if (!T || !g.CharQuad) return;
  (g.CharPuppets = g.CharPuppets || {}).elephant = T.make({
    name: 'elephant', seed: 5,
    body: { length: 172, chest: 128, leg: 128, head: 128, neck: 18, tail: 80, trunk: 1.42, tusk: 0.55, ear: 1.15, walk: 105, charge: 240 },
    look: 'v2',
    v2: { palette: { coat: '#8f9cc0', inner: '#f0a9ac', tusk: '#fff3d8', nail: '#f3e2cf', tuft: '#3a3558', mouth: '#a8405c', eye: ['#3a2418', '#8a4d22', '#e9a24a'] },
      tint: { rim: '#ffe6c0' }, freckle: '#f0a9ac', ear: 1.75, tusk: 1 },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/fox.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/fox.js - a small red fox: black socks, a great white-tipped brush and green-gold eyes.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).fox = Q.make({
    name: 'fox', seed: 13, voice: 'bark',
    body: { settle: 1, length: 86, chest: 36, leg: 48, head: 36, neck: 26, tail: 84, tailCarry: 4, tailCurve: 7, neckAngle: 50, headAngle: -4, mass: 7, gallop: 'rotary', hunter: true, tuck: 0.45 },
    look: 'v2',
    v2: {
      palette: { coat: '#ea6f2d', cream: '#fff2e0', mark: '#43233a', inner: '#f6c4ae' }, tint: { shade: '#a83c44', rim: '#ffd48a' },
      R: 0.31, paw: 0.072, neck1: 0.66,
      socks: { front: 0.42, hind: 0.34, color: '#43233a' }, lineC: 'rgba(150,100,130,.8)', bib: { w: 0.78 }, under: { w: 0.28 },
      tail: { r: [0.15, 0.25, 0.34, 0.36, 0.30, 0.10], tip: '#fff2e0' },
      head: {
        yaw: 34, seat: [0.20, 0.24], skull: [[0, 0, 0, 0.95], [0.10, -0.32, -0.36, 0.58], [0.10, -0.32, 0.36, 0.58]],
        ears: { type: 'prick', lon: 56, lat: 54, len: 1.02, w: 0.43, dir: [-0.08, 0.92, 0.38], out: 0.82, fur: '#fff2e0', tip: 0.36, tipC: '#43233a' },
        cheek: { n: 3, r: 1.04, spike: 0.34, from: 0, to: -44, color: 'cream' },
        muzzle: { len: 1.50, w0: 0.31, w1: 0.20, u0: -0.36, u1: -0.38, wide: 0.08, color: '#fff2e0', bridge: '#ea6f2d', gape: 36 },
        nose: { w: 0.15, h: 0.13 }, smile: 0.9, tuft: { n: 3, len: 0.18, w: 0.5 },
        patches: [{ color: 'cream', pts: [[-16, -6], [-40, -18], [-62, -10], [-100, -26], [-100, -84], [100, -84], [100, -26], [62, -10], [40, -18], [16, -6], [0, -24]] }, { color: '#fff2e0', pts: [[-20, 27], [-28, 34], [-39, 30], [-29, 23]] }, { color: '#fff2e0', pts: [[20, 27], [28, 34], [39, 30], [29, 23]] }],
        eyes: { lon: 30, lat: 6, w: 20, h: 23, c: ['#4a5a14', '#a8b02a', '#fff08a'], iris: 1.12, pupil: 0.52, slit: 0.72, liner: 'mark' },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/frog.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/frog.js - the frog in the new look: leaf green, gold eyes, round toe pads. The motion is src/hopper.js.
// The look is `v2`, drawn by src-human/9-wild.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const H = g.CharHopper; if (!H) return;
  (g.CharPuppets = g.CharPuppets || {}).frog = H.make({
    name: 'frog',
    body: { length: 50, thigh: 0.52, shin: 0.5, foot: 0.64, arm: 0.2, fore: 0.21, hand: 0.13, eye: 0.1, sitPitch: 24 },
    look: 'v2',
    v2: { palette: { coat: '#7cc243', mark: '#3f8f3c', belly: '#fff2cf', web: '#f79a4a', stripe: '#d8ee6a', tongue: '#f27a88', eye: ['#a8641c', '#f7b52c', '#fff08a'] } },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/lamb.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/lamb.js - a woolly lamb with a dark face, soft side ears and a bell on a red collar.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).lamb = Q.make({
    name: 'lamb', seed: 11,
    body: { length: 46, chest: 32, leg: 34, head: 26, neck: 14, tail: 14, ear: 'leaf', tuck: 0, thick: 1.0, paw: 1, foot: 'hoof', mass: 18,
      tailWidth: [0.2, 0.15], tailCarry: -50, neckAngle: 52, headAngle: -6, neckThick: 0.9, gallop: false, trotAt: 4.4, bound: true, flee: 'bound', graze: true },
    look: 'v2',
    v2: {
      palette: { coat: '#fbf1e4', cream: '#fbf1e4', mark: '#4b3a4e', inner: '#e79aa0', hoof: '#33263a', face: '#5a465c', legs: '#5a465c' },
      tint: { shade: '#c9a8c0', shade2: '#ead2d8', rim: '#ffffff' }, tintFar: { shade: '#a88aa8', rim: '#fff3e0' }, shadeOver: '#c9a8c6', shadeOver2: '#ead6e0', R: 0.300, hoof: 0.062, cloven: 1, line: 0.78, legs: 0.98, neck1: 0.62,
      wool: { n: 15, r: 0.205, neck: [0.30, 0.48] }, shaggy: 1, legColor: '#5a465c', tail: { r: [0.20, 0.21, 0.21, 0.20, 0.18, 0.15] }, collar: { color: '#d8433f', at: 0.66, bell: 0.22, w: 0.13, fit: 1.12 },
      head: {
        yaw: 32, seat: [0.24, 0.24], coat: '#5a465c', skull: [[0, 0, 0, 0.90], [0.20, -0.26, -0.18, 0.62], [0.20, -0.26, 0.18, 0.62]],
        ears: { type: 'leaf', lon: 86, lat: 22, len: 0.76, w: 0.27, dir: [-0.20, -0.18, 0.95], face: [0.80, 0.55, -0.1], color: '#5a465c' },
        crownWool: '#fbf1e4',
        muzzle: { long: 1, len: 1.34, w0: 0.50, w1: 0.34, u0: -0.28, u1: -0.40, wide: 0.08, gape: 44, short: 0.6 }, chin: '#5a465c',
        nose: { w: 0.13, h: 0.11, color: '#ef9aa0', rim: '#ffd9d4' }, lip: { w: 3.6, color: '#2a1c30' },
        eyes: { lon: 36, lat: 4, w: 23, h: 27, c: ['#20120c', '#7a4a1c', '#f0c060'], iris: 1.2, pupil: 0.60, brow: null },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/lion.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/lion.js - a lion with a great two-tone mane, amber eyes and a tufted tail.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).lion = Q.make({
    name: 'lion', seed: 6, voice: 'roar',
    body: { length: 142, chest: 62, leg: 66, head: 50, neck: 34, tail: 100, ear: 'none', tuck: 0.3, thick: 1.32, paw: 1, mass: 190,
      tailWidth: [0.18, 0.12], tailCarry: -14, tailCurve: 5, neckAngle: 34, headAngle: -4, gallop: 'rotary', trotAt: 4.2, gallopAt: 9.5, hunter: true },
    look: 'v2',
    v2: {
      palette: { coat: '#e3a852', cream: '#fbe8c6', mark: '#5b2a22', mane: '#a8512a', inner: '#f3c6a0', claw: '#fff4dc', brush: '#7c3520' },
      tint: { shade: '#a8603f', rim: '#ffe6a8' }, R: 0.225, paw: 0.090, claw: 1, neck1: 0.72, under: { w: 0.34 },
      tail: { r: [0.10, 0.082, 0.072, 0.068, 0.066, 0.06], brush: 0.40 },
      maneRings: [{ u: 0.40, r: 1.52, n: 13, long: 0.30, spike: 0.30, color: '#7c3520' }, { u: 0.62, r: 1.46, n: 13, long: 0.24, spike: 0.28, seed: 2, color: '#a8512a' }],
      head: {
        yaw: 34, seat: [0.26, 0.10], skull: [[0, 0, 0, 0.98], [0.12, -0.32, -0.32, 0.62], [0.12, -0.32, 0.32, 0.62]],
        ears: { type: 'round', lon: 66, lat: 44, len: 0.46, w: 0.30, dir: [-0.12, 0.80, 0.56], fur: '#fff2de' },
        ruff: [{ f: -0.30, r: 1.40, u: 0.0, n: 13, spike: 0.24, long: 0.10, seed: 1, color: '#a8512a' }, { f: 0.0, r: 1.16, u: 0.0, n: 12, spike: 0.26, long: 0.16, seed: 3, color: '#c9702f' }],
        tuft: { n: 4, len: 0.30, w: 0.95, color: '#c9702f' },
        muzzle: { len: 1.30, w0: 0.50, w1: 0.37, u0: -0.30, u1: -0.36, wide: 0.13, color: '#fff3dc', gape: 38, bridge: '#e3a852', chin: 1 },
        nose: { w: 0.24, h: 0.21, color: '#8a4438', rim: '#e8a48c' }, freckles: '#8a5a48', whiskers: 1, teeth: 1,
        eyes: { lon: 30, lat: 6, w: 20, h: 21, c: ['#7a3a14', '#d98a28', '#ffe07a'], iris: 1.05, pupil: 0.46, mark: '#fbe8c6', liner: 'mark', brow: { up: 20, tilt: 0.6, w: 9, color: '#7c3520' } },
        patches: [{ color: 'cream', pts: [[-40, -24], [-64, -16], [-100, -30], [-100, -80], [100, -80], [100, -30], [64, -16], [40, -24], [18, -40], [-18, -40]] }],
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/monkey.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/monkey.js - the monkey in the new look: chestnut fur, a heart-shaped face, grasping hands and feet. The motion is src/primate.js.
// The look is `v2`, drawn by src-human/9-wild.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const P = g.CharPrimate; if (!P) return;
  const F = '#f8cfa4';
  (g.CharPuppets = g.CharPuppets || {}).monkey = P.make({
    name: 'monkey', seed: 9,
    body: { torso: 54, chest: 30, arm: [31, 31, 13], leg: [24, 24, 17], head: 30, neck: 6, tail: 115 },
    look: 'v2',
    v2: { palette: { coat: '#a4582f', belly: '#f3cf9f', skin: '#e2a274', face: F, cream: F, inner: '#f2a78e', mark: '#5a2a24', tip: '#5a2a24', vine: '#6f8f3a', fruit: '#f6a52c' },
      head: { R: 0.70, yaw: 34, seat: [0.30, 0.56], skull: [[0, 0, 0, 1], [0.16, -0.30, -0.30, 0.62], [0.16, -0.30, 0.30, 0.62]],
        ears: { type: 'round', lon: 82, lat: 4, len: 0.56, w: 0.40, dir: [-0.10, 0.22, 0.95], face: [0.95, 0.1, 0.3], out: 0.86, inner: F },
        tuft: { n: 3, len: 0.30, w: 0.95, f: 0.10 },
        muzzle: { len: 1.20, w0: 0.40, w1: 0.36, u0: -0.44, u1: -0.44, wide: 0.12, color: F, gape: 34, pads: 0 },
        nose: { w: 0.15, h: 0.11, color: '#b8644c', up: 0.66 }, blush: 1,
        eyes: { lon: 25, lat: 6, w: 20, h: 25, c: ['#3a1c14', '#8a4a20', '#f0a848'], brow: { up: 27, tilt: 0.0, w: 8, color: '#6e3420' } },
        patches: [{ color: 'face', pts: [[0, 26], [-16, 38], [-38, 36], [-54, 14], [-54, -16], [-60, -50], [0, -88], [60, -50], [54, -16], [54, 14], [38, 36], [16, 38]] }] } },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/orangecat.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/orangecat.js - a very fat orange cat with bold stripes, a white tummy and a smug smile.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).orangecat = Q.make({
    name: 'orangecat', seed: 17, voice: 'meow', curl: true,
    body: { settle: 1, length: 72, chest: 52, leg: 30, head: 38, neck: 14, tail: 70, tailCarry: 52, tailCurve: 4, tuck: 0.0, thick: 1.35, mass: 9, neckAngle: 40, headAngle: -2, neckThick: 1.05, gallop: false, trotAt: 5.2, ramp: 0.45 },
    look: 'v2',
    v2: {
      palette: { coat: '#f59a3a', cream: '#fff3df', mark: '#d0602a', inner: '#f6aca0', claw: '#ffffff' }, tint: { shade: '#bd5440', rim: '#ffe49a' },
      R: 0.345, paw: 0.092, line: 0.84, neck1: 0.70, fat: 1.24, width: 1.12, socks: { front: 0.30, hind: 0.24 }, bib: { w: 0.62 }, under: { w: 0.52, up: 0.05 },
      pattern: { type: 'stripes', n: 7, w: 0.10, legs: 1, neck: 2, neckFrom: 0.3, tail: 1 }, tail: { r: [0.11, 0.115, 0.12, 0.125, 0.13, 0.115], tip: '#fff3df' },
      head: {
        yaw: 30, seat: [0.26, 0.18], skull: [[0, 0, 0, 0.95], [0.10, -0.30, -0.44, 0.68], [0.10, -0.30, 0.44, 0.68]],
        ears: { type: 'prick', lon: 58, lat: 54, len: 0.62, w: 0.40, dir: [-0.08, 0.90, 0.42], out: 0.82, fur: '#fff3df' },
        cheek: { n: 2, r: 1.06, spike: 0.20, from: -8, to: -52 },
        muzzle: { len: 1.10, w0: 0.38, w1: 0.27, u0: -0.33, u1: -0.35, wide: 0.13, color: '#fff3df', gape: 44 }, nose: { w: 0.13, h: 0.12, color: '#ef7f7c', rim: '#ffd9d4' }, whiskers: 1, smile: 1.4, lid: 0.22, lip: { w: 3.6 },
        eyes: { lon: 31, lat: 2, w: 22, h: 25, c: ['#3f6a1c', '#8fbf3a', '#f2f7a0'], iris: 1.18, pupil: 0.54, slit: 0.7 },
        lines: [[16, 76, 19, 62, 15, 48], [38, 64, 42, 54, 38, 44], [84, 18, 72, 10, 62, 8], [86, -8, 73, -12, 62, -17]].map(a => ({ w: 0.11, pts: [[a[0], a[1], 1.04], [a[2], a[3], 1.04], [a[4], a[5], 1.04]] })).concat({ one: 1, w: 0.11, pts: [[0, 82, 1.04], [1, 64, 1.04], [0, 42, 1.03]] }),
        patches: [{ color: 'cream', pts: [[-12, -10], [-34, -24], [-64, -34], [-90, -84], [90, -84], [64, -34], [34, -24], [12, -10]] }],
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/panda.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/panda.js - a round black and white panda with drooping eye patches, chewing a sprig of bamboo.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).panda = Q.make({
    name: 'panda', seed: 12, voice: 'bleat',
    body: { settle: 1, length: 112, chest: 84, leg: 48, head: 60, neck: 22, tail: 12, tuck: 0.0, thick: 1.8, paw: 1, mass: 110,
      tailCarry: -20, neckAngle: 22, headAngle: -4, neckThick: 1.0, gallop: 'rotary', trotAt: 4, gallopAt: 9 },
    look: 'v2',
    v2: {
      palette: { coat: '#fdf4e6', cream: '#fffaf0', mark: '#37304a', ear: '#37304a', paw: '#37304a', inner: '#5a4c66', claw: '#e9dcd6' },
      tint: { shade: '#c9a8b8', shade2: '#e8d2d2', rim: '#ffffff' }, tintFar: { shade: '#2a2438', rim: '#6f6286' }, legOver: 1, legColor: '#37304a', lineC: 'rgba(120,104,146,.85)', shadeOver: '#cbaac4', shadeOver2: '#e8d2da',
      R: 0.29, paw: 0.105, toe: 0.86, ankle: 1.0, neck1: 0.84, fat: 1.08, width: 1.14, legs: 1.0,
      tail: { r: [0.13, 0.14, 0.14, 0.13, 0.12, 0.10] }, saddle: { from: 0.60, to: 0.86, deg: 178, color: '#37304a' }, shaggy: 1,
      head: {
        yaw: 30, seat: [0.36, 0.14], skull: [[0, 0, 0, 0.97], [0.06, -0.28, -0.42, 0.68], [0.06, -0.28, 0.42, 0.68]],
        ears: { type: 'round', lon: 64, lat: 46, len: 0.44, w: 0.33, dir: [-0.10, 0.84, 0.50] },
        cheek: { n: 3, r: 1.06, spike: 0.12, from: 0, to: -62 },
        muzzle: { len: 1.24, w0: 0.32, w1: 0.27, u0: -0.34, u1: -0.34, wide: 0.10, color: '#fffaf0', gape: 32, pads: 0 },
        nose: { w: 0.19, h: 0.15, color: '#2c2438' }, sprig: 1, smile: 0.9,
        patches: [{ color: 'mark', pts: [[-19, 17], [-31, 27], [-46, 15], [-55, -11], [-42, -19], [-24, -5]] }, { color: 'mark', pts: [[19, 17], [31, 27], [46, 15], [55, -11], [42, -19], [24, -5]] }],
        eyes: { lon: 32, lat: 6, w: 17, h: 20, c: ['#2a1a1c', '#6a3a22', '#d08a44'], iris: 1.15, pupil: 0.56 },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/penguin.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/penguin.js - a little penguin in a striped winter scarf that waddles, and slides on its tummy when it is in a hurry.
// The motion is src/biped.js (body numbers); the look is `v2`, drawn by src-human/9-beings.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const K = g.CharBiped; if (!K) return;
  (g.CharPuppets = g.CharPuppets || {}).penguin = K.make({
    name: 'penguin', seed: 32, voice: 'honk',
    body: { feet: 'web', arms: 'flipper', hip: 26, stance: [0.10, -0.10], gap: 9.5, cad: [0.80, 0.42], duty: [0.62, 0.52], run: 4, lift: [0.30, 0.46], waddle: 9, sway: 3.5, bob: 1.6, lean: [0, 8], neck: 10, neckAngle: 84, headAngle: 0, head: 40, walk: 2.2, runSpeed: 4.8, ramp: 0.35, height: 122, belly: 25, slide: 10, dip: [40, 40, 0.1], quiet: 0 },
    v2: {
      palette: { coat: '#3a4a7c', head: '#3a4a7c', belly: '#fff6e8', cheek: '#ffc94a', beak: '#ff9a3c' }, tint: { shade: '#26305c', shade2: '#303e70', rim: '#a9c4f2' }, shadeOver: '#a3a2d2', shadeOver2: '#cfcfe8', line: 0.80, sh: 0.26,
      trunk: [[-2, 4, 19], [-1, 18, 25.5], [1, 38, 24], [2, 54, 19]], neck: { at: [2, 54], r: [19, 18, 17] }, legs: { at: [1, -2], r: [6, 5], foot: '#ff9a3c', toe: 11, web: 0.62 },
      patches: [{ color: 'belly', wrap: 17, pts: [[10, 64], [2, 50], [0, 32], [2, 12], [9, -4], [20, -14], [44, -10], [44, 60], [24, 70]] }], fan: { at: [-18, 6], len: 15, w: 4.6, color: '#2c3866', n: 1 },
      arms: { at: [-3, 50], z: 17, len: 38, w: 8.4 }, scarf: { at: [2, 59], h: 5.5, r: 18.2, w: 9, l: 25, color: '#e2474f', stripe: '#fff1dc' },
      head: { bird: 1, R: 0.54, yaw: 36, turn: 1, seat: [0.04, 0.42], beak: { len: 0.44, w: 0.26, h: 0.20, u: -0.16, gape: 40 }, blush: 'rgba(255,120,120,.55)',
        patches: [{ color: 'belly', pts: [[0, 22], [-14, 34], [-36, 36], [-56, 16], [-54, -14], [-34, -40], [0, -52], [34, -40], [54, -14], [56, 16], [36, 36], [14, 34]] }, { color: 'cheek', pts: [[-52, 26], [-66, 14], [-72, -8], [-62, -26], [-54, -10], [-52, 8]] }, { color: 'cheek', pts: [[52, 26], [66, 14], [72, -8], [62, -26], [54, -10], [52, 8]] }],
        eyes: { lon: 33, lat: 8, w: 18, h: 22, c: ['#1c1426', '#3a2a4a', '#8a6ab0'], iris: 1.25, pupil: 0.64 } },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/phoenix.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/phoenix.js - a phoenix: crimson and gold wings, a crest of flames and five long tail plumes with a teal eye at the end.
// The motion is src/wing.js, as the eagle's; the look is `v2`, drawn by src-human/9-wild.js and 9-beings.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const W = g.CharWing; if (!W) return;
  (g.CharPuppets = g.CharPuppets || {}).phoenix = W.make({
    name: 'phoenix', seed: 5,
    body: { body: 60, depth: 30, head: 27, tail: 40, leg: 42, wing: [27, 36, 28], primary: 62, secondary: 38, cruise: 190 },
    look: 'v2',
    v2: { palette: { coat: '#d8362f', flight: '#b8263f', second: '#f7852c', band: '#ffd24a', head: '#ffab35', tail: '#f4632a', beak: '#ffe08a', browC: '#ffd98a' }, headShade: '#d8552f', primTip: '#ffab35', tint: { shade: '#8a1f4c', rim: '#ffc46a' },
      plumes: { len: 165, w: 8.2, set: [[0.30, 0.78, '#a8244c'], [-0.30, 0.82, '#a8244c'], [0.15, 0.92, '#e23f2c'], [-0.14, 0.95, '#e23f2c'], [0, 1.08, '#f58a2c']] },
      head: { R: 0.60, yaw: 42, beak: { len: 0.66, w: 0.30, h: 0.34, u: -0.14, hook: 1 }, flames: { colors: ['#ffc23a', '#f4502c', '#ff8a2c'], size: 1.0 },
        patches: [{ color: '#fff0b8', pts: [[-10, 6], [-34, 22], [-58, 10], [-54, -16], [-30, -24], [-10, -14]] }, { color: '#fff0b8', pts: [[10, 6], [34, 22], [58, 10], [54, -16], [30, -24], [10, -14]] }],
        eyes: { lon: 36, lat: 8, w: 22, h: 25, min: 0.42, iris: 1.12, pupil: 0.52, brow: 10, c: ['#0f5a66', '#2fb6a8', '#c8ffe2'] } } },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/shiba.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/shiba.js - a proud little shiba with cream cheeks, a tail curled over the back and a green bandana.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).shiba = Q.make({
    name: 'shiba', seed: 16, voice: 'bark', pant: true,
    body: { settle: 1, length: 76, chest: 44, leg: 48, head: 42, neck: 28, tail: 66, tailCarry: 112, tailCurve: 58, tailSit: [100, 48, 50, 52, 54], tailLie: [92, 48, 50, 52, 54], tuck: 0.4, thick: 1.16, mass: 10, neckAngle: 60, headAngle: -2, neckThick: 1.15, gallop: true, trotAt: 4.6, gallopAt: 11, sitChord: 0.92 }, tailRun: -10,
    look: 'v2',
    v2: {
      palette: { coat: '#eb9a4a', cream: '#fff4e2', mark: '#8a4a34', inner: '#f8cdb4' }, tint: { shade: '#b0584a', rim: '#ffe3a4' },
      R: 0.305, paw: 0.078, neck1: 0.76, socks: { front: 0.30, hind: 0.24 }, under: { w: 0.36 }, bib: { w: 0.80 },
      tail: { r: [0.15, 0.20, 0.23, 0.23, 0.19, 0.10], under: '#fff4e2' }, scarf: { color: '#2f9a78', at: 0.50, dots: '#d9f3d8' },
      head: {
        yaw: 30, seat: [0.18, 0.22], skull: [[0, 0, 0, 0.95], [0.10, -0.30, -0.40, 0.64], [0.10, -0.30, 0.40, 0.64]],
        ears: { type: 'prick', lon: 54, lat: 56, len: 0.62, w: 0.36, dir: [0.02, 0.92, 0.34], out: 0.86, fur: '#fff4e2' },
        cheek: { n: 3, r: 1.06, spike: 0.16, from: -2, to: -64, color: 'cream' },
        muzzle: { len: 1.26, w0: 0.42, w1: 0.26, u0: -0.32, u1: -0.33, wide: 0.12, color: '#fff9ee', gape: 42 }, nose: { w: 0.18, h: 0.15 }, smile: 1,
        patches: [{ color: 'cream', pts: [[-14, -2], [-32, -13], [-52, -9], [-76, 6], [-100, -6], [-100, -84], [100, -84], [100, -6], [76, 6], [52, -9], [32, -13], [14, -2], [0, -20]] }, { color: '#fff4e2', pts: [[-17, 29], [-25, 38], [-37, 34], [-28, 26]] }, { color: '#fff4e2', pts: [[17, 29], [25, 38], [37, 34], [28, 26]] }],
        eyes: { lon: 30, lat: 5, w: 18, h: 21, c: ['#1c1014', '#3f1e18', '#a05a30'], iris: 1.25, pupil: 0.62 },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/snake.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/snake.js - the snake in the new look: honey scales, plum saddles, a forked tongue. The motion is src/serpent.js.
// The look is `v2`, drawn by src-human/9-wild.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const S = g.CharSerpent; if (!S) return;
  (g.CharPuppets = g.CharPuppets || {}).snake = S.make({
    name: 'snake',
    body: { length: 260, thick: 16, head: 23, headWidth: 13, neck: 0.6, taper: 0.42, wave: 0.42, sway: 0.055, rear: 0.42, strike: 0.32 },
    look: 'v2',
    v2: { palette: { coat: '#f2b544', mark: '#7a2f5a', edge: '#fbe3a4', belly: '#fff2cf', tongue: '#ef4a5c', inner: '#f6a9a0' }, headLen: 1.6, pattern: { every: 0.105, width: 0.72, from: 0.17 },
      head: { yaw: 48, pitch: 0, ears: { type: 'none' }, skull: [[0, 0, 0, 0.78], [0.16, -0.10, -0.36, 0.60], [0.16, -0.10, 0.36, 0.60]],
        muzzle: { long: 1, len: 1.86, w0: 0.66, w1: 0.46, u0: -0.10, u1: -0.20, wide: 0.14, gape: 46 }, nose: { type: 'hoof' }, teeth: 1.3, chin: '#fff2cf', smile: 0.9,
        patches: [{ color: 'mark', pts: [[-20, 40], [0, 24, 1], [20, 40], [34, 70], [60, 100], [-60, 100], [-34, 70]] }], lines: [{ w: 0.13, color: 'mark', pts: [[52, 4, 1.03], [74, -4, 1.03], [96, -14, 1.03]] }],
        eyes: { lon: 38, lat: 24, w: 24, h: 25, r: 0.92, min: 0.4, slit: 0.42, pupil: 0.78, iris: 1.15, c: ['#2f7a3a', '#5fbf4a', '#e2f08a'], brow: { up: 20, tilt: 0.5, w: 7 } } } },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/tiger.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/tiger.js - the tiger in the new look: gold eyes, cream cheek ruffs, heavy paws with claws.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  const CR = '#fbe9cf';
  const tiger = Q.make({
    name: 'tiger', seed: 5, voice: 'roar',
    body: { length: 150, chest: 62, leg: 68, head: 64, neck: 34, tail: 104, ear: 'round', tuck: 0.25, thick: 1.4, paw: 1.0,
      tailWidth: [0.2, 0.15], tailCarry: -46, tailCurve: 11, neckAngle: 30, headAngle: -6, neckThick: 1.25,
      mass: 200, gallop: 'rotary', trotAt: 3.6, gallopAt: 7, hunter: true },
    look: 'v2',
    v2: {
      palette: { coat: '#f08a35', cream: CR, mark: '#2a1a30', inner: '#f6c9b4', claw: '#fff4dc' },
      tint: { shade: '#b04a45', rim: '#ffe0a0' }, R: 0.232, paw: 0.088, claw: 1, neck1: 0.72,
      under: { w: 0.36 }, bib: { w: 0.70 },
      pattern: { type: 'stripes', n: 10, w: 0.10, fork: 1, legs: 1, neck: 3, neckFrom: 0.20, tail: 1 },
      tail: { r: [0.13, 0.115, 0.105, 0.10, 0.10, 0.09], tip: '#2a1a30' },
      head: {
        yaw: 36, seat: [0.24, 0.10], skull: [[0, 0, 0, 0.98], [0.10, -0.30, -0.36, 0.64], [0.10, -0.30, 0.36, 0.64]],
        ears: { type: 'round', lon: 60, lat: 50, len: 0.52, w: 0.34, dir: [-0.12, 0.86, 0.46], tip: 0.42, fur: '#fff2de' },
        cheek: { n: 4, r: 1.05, spike: 0.24, from: 14, to: -72, color: 'cream' },
        muzzle: { len: 1.22, w0: 0.48, w1: 0.36, u0: -0.30, u1: -0.34, wide: 0.13, color: '#fff6e6', gape: 34, bridge: '#f08a35' },
        nose: { w: 0.23, h: 0.20, color: '#e0706c', rim: '#ffc4b4' }, freckles: '#7a4a56', whiskers: 1, teeth: 1,
        eyes: { lon: 30, lat: 5, w: 21, h: 22, c: ['#a8641c', '#f0b32c', '#fff08a'], iris: 1.05, pupil: 0.46, mark: '#fdeed6', liner: 'mark', brow: { up: 19, tilt: 0.7, w: 8 } },
        patches: [{ color: 'cream', pts: [[-44, -20], [-70, -8], [-100, -20], [-100, -80], [100, -80], [100, -20], [70, -8], [44, -20], [18, -40], [-18, -40]] }, { color: '#fdeed6', pts: [[-16, 24], [-28, 32], [-42, 26], [-30, 18]] }, { color: '#fdeed6', pts: [[16, 24], [28, 32], [42, 26], [30, 18]] }],
        lines: [[16, 74, 22, 60, 17, 47], [36, 66, 42, 54, 38, 43], [8, 60, 12, 50, 9, 40], [66, 40, 60, 31, 51, 28], [82, 20, 70, 13, 60, 12], [80, -12, 67, -13, 55, -19], [84, -30, 70, -31, 58, -37]].map(a => ({ w: 0.10, pts: [[a[0], a[1], 1.04], [a[2], a[3], 1.04], [a[4], a[5], 1.04]] })).concat({ one: 1, w: 0.09, pts: [[0, 82, 1.04], [1, 64, 1.04], [0, 46, 1.03]] }),
      },
    },
  });
  (g.CharPuppets = g.CharPuppets || {}).tiger = tiger;
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/trex.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/trex.js - a big friendly T. rex: moss green with plum stripes, a toothy grin, tiny arms that wave and a tuft of orange down.
// The motion is src/biped.js (body numbers); the look is `v2`, drawn by src-human/9-beings.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const K = g.CharBiped; if (!K) return;
  (g.CharPuppets = g.CharPuppets || {}).trex = K.make({
    name: 'trex', seed: 31, voice: 'roar', call: 'roar',
    body: { feet: 'claw', arms: 'claw', hip: 118, leg: [58, 58, 42], stance: [0.10, -0.06], gap: 23, cad: [0.56, 0.30], duty: [0.64, 0.42], run: 3, lift: [0.17, 0.28], waddle: 4, sway: 6, bob: 5, lean: [1, 7],
      neck: 46, neckAngle: 58, headAngle: -2, head: 100, tail: 190, tailCarry: -6, tailCurve: 4, walk: 1.5, runSpeed: 4.2, ramp: 0.7, height: 238, dip: [30, 78, 0.16], turnTime: 0.5 },
    v2: {
      palette: { coat: '#7fb24a', cream: '#fdeeb8', mark: '#5a4a7c', claw: '#fff0cc', inner: '#fdeeb8' }, tint: { shade: '#3f7a58', shade2: '#5f9a50', rim: '#f0f6a8' }, tintFar: { shade: '#376650' }, shadeOver: '#a3b0c8', shadeOver2: '#ccd6d4',
      trunk: [[-4, 2, 40], [34, 6, 43], [70, 18, 36], [88, 34, 27]], neck: { at: [84, 34], r: [27, 25, 25], bend: 0.10, thrust: 3 }, legs: { at: [2, -4], r: [42, 35, 20, 12.5, 11], toe: 8.8 },
      tail: { at: [-6, 4], r: [39, 32, 25, 18.5, 13, 7.5, 2] }, under: { k: 0.66, at: 0.92, lines: 6 }, stripes: { n: 11, w: 10, from: 0.10, to: 0.95, deg: 66 },
      arms: { at: [78, 14], z: 24, len: 40, r: 7.4 },
      head: {
        R: 0.42, yaw: 36, seat: [0.30, 0.36], skull: [[0, 0, 0, 0.94], [0.30, -0.24, -0.30, 0.72], [0.30, -0.24, 0.30, 0.72]], ears: { type: 'none' }, tuft: { n: 3, len: 0.40, w: 0.72, color: '#f58a3c', f: -0.08 },
        muzzle: { long: 1, len: 2.02, w0: 0.72, w1: 0.56, u0: -0.30, u1: -0.34, wide: 0.16, gape: 30, short: 0.45 }, chin: true, grin: { n: 7, size: 0.86 }, nose: { type: 'hoof' }, smile: 1.8, lip: { w: 5 },
        eyes: { lon: 35, lat: 16, min: 0.30, w: 21, h: 25, c: ['#3a2216', '#8a4a1e', '#f0a844'], iris: 1.2, pupil: 0.58, brow: { up: 22, tilt: -0.2, w: 11, color: '#5a4a7c' } },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/turkey.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/turkey.js - a proud turkey: a great fanned tail, a round bronze body, a blue-grey head and a red wattle.
// The motion is src/biped.js (body numbers); the look is `v2`, drawn by src-human/9-beings.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const K = g.CharBiped; if (!K) return;
  (g.CharPuppets = g.CharPuppets || {}).turkey = K.make({
    name: 'turkey', seed: 27, voice: 'gobble',
    body: { feet: 'web', arms: 'wing', hip: 46, stance: [0.14, -0.08], gap: 9, cad: [0.92, 0.46], duty: [0.62, 0.50], run: 4, lift: [0.30, 0.46], waddle: 4, sway: 2.4, bob: 1.8, lean: [0, 8], neck: 50, neckAngle: 78, headAngle: 0, head: 34, tailCarry: 30, walk: 1.9, runSpeed: 5.2, ramp: 0.35, height: 158, belly: 36, sit: 0.92, dip: [40, 110, 0.12], quiet: 0 },
    v2: {
      palette: { coat: '#7a412f', head: '#8fb0c4', neck: '#7f9fb8', red: '#d9422f', belly: '#54303a', wing: '#8a4d33', flight: '#e9d3ae', beak: '#f2c45a', scale: '#2f1a26' }, tint: { shade: '#46263a', rim: '#ffb070' }, line: 0.78, sh: 0.20,
      trunk: [[-32, 14, 13], [-14, 10, 25], [8, 9, 31], [25, 17, 25]], neck: { at: [26, 26], r: [19, 9.5, 9], bend: -0.16, thrust: 5 }, legs: { at: [2, -12], r: [7, 3.4], foot: '#e08a6a', toe: 15, bird: 1 },
      tailFan: { at: [-20, 12], len: 92, n: 13, wide: 108 }, scallop: {},
      patches: [{ color: 'red', wrap: 30, pts: [[14, 56], [24, 50], [34, 52, 0], [46, 48], [60, 70], [50, 100], [10, 100]] }, { color: 'neck', wrap: 30, pts: [[8, 66], [26, 63], [50, 66], [60, 80], [50, 110], [8, 110]] }],
      arms: { at: [6, 20], z: 27, len: 56, w: 16, rest: 4, color: '#8d4b31', second: '#6a3630', shingle: ['#f0cf94', '#3b2130'] },
      head: { bird: 1, R: 0.48, yaw: 44, seat: [0.10, 0.44], beak: { len: 0.62, w: 0.30, h: 0.30, u: -0.10, hook: 1 }, wattle: { color: '#e0402f' },
        eyes: { lon: 38, lat: 16, w: 20, h: 23, c: ['#2a1420', '#6a3420', '#d99a4a'], iris: 1.2, pupil: 0.6 } },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/unicorn.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/unicorn.js - a slim white unicorn with a spiral horn and a long mane and tail in pink, lilac and sky blue.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).unicorn = Q.make({
    name: 'unicorn', voice: 'neigh', wag: false, seed: 18,
    body: { settle: 1, length: 116, chest: 54, leg: 86, head: 54, neck: 60, tail: 82, tailCarry: 24, tailCurve: -4, tuck: 0.28, thick: 0.98, foot: 'hoof', mass: 300, neckAngle: 58, headAngle: -20, neckThick: 1.15, gallop: 'transverse', canterAt: 6.5, trotAt: 3.6, gallopAt: 10 },
    look: 'v2',
    v2: {
      palette: { coat: '#fdf3f4', cream: '#ffffff', mark: '#b98ac8', muzzle: '#f3c3d2', inner: '#f7b7cc', hoof: '#e0a83e', horn: '#ffd76a' },
      tint: { shade: '#c7a3cf', shade2: '#e8cfe2', rim: '#ffffff' }, tintFar: { shade: '#ad8dbb', rim: '#fff0f6' }, lineC: 'rgba(130,90,150,.7)', shadeOver: '#cbabd6', shadeOver2: '#e8d2e6',
      R: 0.158, hoof: 0.046, neck1: 0.76, legs: 0.94, flow: { n: 8, len: 1.9, w: 0.30, colors: ['#ff9fc6', '#b79cf0', '#8fd3f2'] }, tail: { r: [0.07, 0.07, 0.07, 0.06, 0.06, 0.05], flow: { colors: ['#b79cf0', '#8fd3f2', '#ff9fc6'], w: 0.19 } },
      head: {
        yaw: 44, seat: [0.34, 0.26], skull: [[0, 0, 0, 0.94], [0.28, -0.24, -0.20, 0.70], [0.28, -0.24, 0.20, 0.70]],
        ears: { type: 'leaf', lon: 58, lat: 56, len: 0.66, w: 0.24, dir: [-0.05, 0.92, 0.30], face: [0.9, 0.1, 0.3] },
        horns: { type: 'spiral', lat: 56, size: 1.0 }, forelock: { colors: ['#b79cf0', '#8fd3f2', '#ff9fc6'] },
        muzzle: { long: 1, len: 2.08, w0: 0.56, w1: 0.39, u0: -0.32, u1: -0.54, wide: 0.10, gape: 18, short: 0.5 }, end: { color: 'muzzle', size: 1.0, back: 0.04, drop: 0.2 }, chin: '#f3c3d2',
        nose: { type: 'hoof' }, lip: { w: 4 }, smile: 1,
        eyes: { lon: 42, lat: 12, w: 24, h: 28, c: ['#4a2a7a', '#9a5ad0', '#ffb8e6'], iris: 1.25, pupil: 0.56, brow: { up: 27, w: 7 } },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/wolf.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/wolf.js - a silver wolf with a heavy ruff, a dark back and ice-blue eyes, who howls.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).wolf = Q.make({
    name: 'wolf', seed: 14, voice: 'bark', howl: true, pant: true,
    body: { settle: 1, length: 118, chest: 56, leg: 72, head: 50, neck: 40, tail: 70, tailCarry: -28, tailCurve: 6, neckAngle: 38, headAngle: -4, neckThick: 1.2, thick: 1.2, mass: 45, tuck: 0.4, gallop: 'rotary', trotAt: 4.4, gallopAt: 10, hunter: true },
    look: 'v2',
    v2: {
      palette: { coat: '#8d97b4', cream: '#f6f1ea', mark: '#454a68', inner: '#d8b4bc', claw: '#fff4dc' }, tint: { shade: '#565a86', shade2: '#7d83a8', rim: '#eef2ff' }, shadeOver: '#a79ccb', shadeOver2: '#cfc8e0',
      R: 0.255, paw: 0.080, claw: 1, neck1: 0.80, under: { w: 0.34, legs: true }, bib: { w: 0.70 }, socks: { front: 0.34, hind: 0.28, color: '#f6f1ea' },
      saddle: { from: 0.04, to: 0.96, deg: 34, color: '#5d6486' },
      tail: { r: [0.14, 0.20, 0.25, 0.26, 0.21, 0.07], tip: '#454a68' },
      maneRings: [{ u: 0.30, r: 1.12, n: 15, long: 0.10, spike: 0.20, wide: 0.92, color: '#6f789c' }, { u: 0.58, r: 1.10, n: 15, long: 0.12, spike: 0.20, wide: 0.92, seed: 2, color: '#b4bcd2' }],
      head: {
        yaw: 36, seat: [0.24, 0.16], skull: [[0, 0, 0, 0.96], [0.10, -0.32, -0.36, 0.60], [0.10, -0.32, 0.36, 0.60]],
        ears: { type: 'prick', lon: 54, lat: 56, len: 0.74, w: 0.35, dir: [-0.06, 0.93, 0.32], out: 0.84, fur: '#f6f1ea', tip: 0.30, tipC: '#454a68' },
        cheek: { n: 4, r: 1.04, spike: 0.36, from: 8, to: -48, color: 'cream' },
        muzzle: { len: 1.60, w0: 0.37, w1: 0.28, u0: -0.33, u1: -0.35, wide: 0.10, color: '#f6f1ea', bridge: '#7f89a8', gape: 36 },
        nose: { w: 0.20, h: 0.17 }, teeth: 0.9,
        patches: [{ color: 'mark', pts: [[-11, 88], [11, 88], [15, 52], [7, 24], [0, 8], [-7, 24], [-15, 52]] }, { color: 'cream', pts: [[-20, -4], [-44, -14], [-66, -6], [-100, -26], [-100, -84], [100, -84], [100, -26], [66, -6], [44, -14], [20, -4], [0, -24]] }, { color: '#f6f1ea', pts: [[-17, 25], [-27, 34], [-42, 29], [-29, 21]] }, { color: '#f6f1ea', pts: [[17, 25], [27, 34], [42, 29], [29, 21]] }],
        eyes: { lon: 29, lat: 6, w: 19, h: 20, c: ['#2a5a8a', '#4fb0dc', '#d8fbff'], iris: 1.05, pupil: 0.46, liner: 'mark', brow: { up: 18, tilt: 0.8, w: 9 } },
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* extras/puppets/zebra.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// puppets/zebra.js - a sturdy zebra with bold wrapped stripes, a brush mane and a dark muzzle.
// The motion is src/quad.js (body numbers); the look is `v2`, drawn by src-human/8-beast.js. Format: docs/ANIMALS-V2.md.
(function (g) {
  'use strict';
  const Q = g.CharQuad; if (!Q) return;
  (g.CharPuppets = g.CharPuppets || {}).zebra = Q.make({
    name: 'zebra', seed: 7,
    body: { length: 128, chest: 66, leg: 78, head: 62, neck: 54, tail: 58, ear: 'none', tuck: 0.12, thick: 1.12, paw: 1, foot: 'hoof', mass: 330,
      tailWidth: [0.1, 0.16], tailCarry: 12, neckAngle: 48, headAngle: -20, neckThick: 1.28, gallop: 'transverse', canterAt: 6.5, trotAt: 3.6, gallopAt: 10 },
    look: 'v2',
    v2: {
      palette: { coat: '#fdf3e6', cream: '#fffaf2', mark: '#2c2338', muzzle: '#4a3a4c', inner: '#e9b8b0', hoof: '#3a2c40', brush: '#2c2338' },
      tint: { shade: '#c3a0ba', shade2: '#e3c8d0', rim: '#ffffff' }, tintFar: { shade: '#a88aa8', rim: '#fff3e0' }, lineC: 'rgba(90,60,90,.7)', shadeOver: '#c5a5c4', shadeOver2: '#e6d0dc',
      R: 0.150, hoof: 0.050, neck1: 0.80,
      pattern: { type: 'stripes', full: 1, n: 8, to: 0.79, w: 0.115, lean: 0.03, legs: 1, neck: 4, wn: 0.105, neckFrom: 0.42, tail: 1 },
      crest: { h: 0.30, n: 8, from: 0.24, color: '#fdf3e6', bars: 7 }, tail: { r: [0.09, 0.075, 0.065, 0.06, 0.055, 0.05], brush: 0.46 },
      head: {
        yaw: 46, seat: [0.36, 0.26], skull: [[0, 0, 0, 0.94], [0.30, -0.26, -0.22, 0.74], [0.30, -0.26, 0.22, 0.74]],
        ears: { type: 'leaf', lon: 54, lat: 58, len: 0.78, w: 0.27, dir: [-0.05, 0.92, 0.30], face: [0.9, 0.1, 0.3], tip: 0.26 },
        tuft: { n: 3, len: 0.44, w: 0.42, color: '#2c2338', f: 0.2 },
        muzzle: { long: 1, len: 2.30, w0: 0.62, w1: 0.44, u0: -0.34, u1: -0.62, wide: 0.10, gape: 18, short: 0.5 }, end: { color: 'muzzle', size: 1.12, back: 0.16, drop: 0.1 }, chin: '#4a3a4c',
        nose: { type: 'hoof' }, lip: { w: 4 },
        eyes: { lon: 44, lat: 14, w: 22, h: 25, c: ['#170c12', '#3c1c1a', '#9a5a30'], iris: 1.3, pupil: 0.62, brow: { up: 24, w: 9 } },
        lines: [{ w: 0.13, pts: [[14, 82, 1.0], [16, 50, 1.02], [10, 20, 1.25], [6, 2, 1.6]] }, { w: 0.13, pts: [[34, 72], [36, 50], [26, 26, 1.15], [16, 0, 1.6]] }, { w: 0.12, pts: [[90, 34], [72, 8], [58, -10, 1.1], [44, -20, 1.35]] }, { w: 0.13, pts: [[100, 8], [82, -14], [64, -28, 1.1], [48, -34, 1.4]] }, { w: 0.13, pts: [[104, -20], [84, -40], [64, -50, 1.1]] }],
      },
    },
  });
})(typeof globalThis !== 'undefined' ? globalThis : this);
