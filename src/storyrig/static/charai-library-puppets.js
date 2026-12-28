/* CharAI animal and creature puppets, pinned upstream c9d07f2164db328e68bba929c2d8cb22748a74f3. Original license headers retained. */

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
