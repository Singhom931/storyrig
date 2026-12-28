/* CharAI action library, pinned upstream c9d07f2164db328e68bba929c2d8cb22748a74f3. Original license headers retained. */

/* actions/bow.js */
// actions/bow.js - bow from the waist with the hands at the sides, hold, come back up.
(function (g) { (g.CharActions = g.CharActions || {}).bow = {
  channel: 'body', doc: 'bow from the waist (deep = 0.5 small nod of a bow .. 1.5 very deep)', args: { deep: 1 },
  keys: [
    { t: 0.4, lean: a => 38 * a.deep, bend: a => 14 * a.deep, head: 12, neck: 6, x: -0.04, armNear: [-4, 8, 0], armFar: [-6, 10, 0] },
    { t: 1.0, lean: a => 40 * a.deep, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);


/* actions/carry.js */
// actions/carry.js - scoop a heavy load up from the ground, then hold it against the belly, leaning back to balance it, strained.
(function (g) { (g.CharActions = g.CharActions || {}).carry = {
  channel: 'body', doc: 'hold a heavy load in both arms in front and keep holding', end: 'hold', face: 'scared',
  keys: [
    { t: 0.5, lean: 18, crouch: 0.25, bend: 8, handNear: ['ground', 0, 0], handFar: ['ground', 0, 0], hands: 'grip' },
    { t: 1.2, lean: -14, crouch: 0.15, bend: -6, head: -4, handNear: ['belly', 0.4, 0.05], handFar: ['belly', 0.4, 0.05], mouth: 'grit', hold: true },
    { t: 1.5, lean: -20, crouch: 0.12, bend: -8, head: 2, chest: 1.03 },
    { t: 1.9, lean: -17, crouch: 0.14, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);


/* actions/clap.js */
// actions/clap.js - real clapping: the elbows stay at the sides, the hands open wide and the palms meet. times = number of claps, or for = seconds.
// beat = seconds from one clap to the next. In a crowd give each person another beat and start, or they clap like one machine.
(function (g) { (g.CharActions = g.CharActions || {}).clap = {
  channel: 'arms', contact: true, doc: 'clap: the hands open and meet in front of the chest (times = claps, or for = seconds; beat = seconds per clap)', args: { times: 4, for: 0, beat: 0.34 }, loop: a => [0.3, 0.3 + Math.max(0.2, Math.min(1.5, +a.beat || 0.34))], release: 0.35, face: 'happy',
  depth: (t, a, len) => { const b = Math.max(0.2, Math.min(1.5, +a.beat || 0.34)), span = Math.max(b, len - 0.65), n = Math.max(1, Math.round(span / b)), q = Math.max(0, Math.min(n, (t - 0.3) / span * n)); return { clap: 1, apart: Math.pow(0.5 - 0.5 * Math.cos(2 * Math.PI * (t < 0.3 ? 0.5 : q + 0.5)), 0.85) * (a.deep || 1) }; },
  // the keys move the hands of the classic characters; the others follow `depth` above. The palms meet half way through each beat
  keys: [0, 0.5, 1].map(q => ({ t: a => 0.3 + q * Math.max(0.2, Math.min(1.5, +a.beat || 0.34)), handNear: ['chest', q === 0.5 ? 0.32 : 0.35, q === 0.5 ? 0.02 : 0.12], handFar: ['chest', q === 0.5 ? 0.32 : 0.3, q === 0.5 ? 0 : -0.08], hands: 'open' })) }; })(typeof self !== 'undefined' ? self : this);


/* actions/cry.js */
(function (g) { (g.CharActions = g.CharActions || {}).cry = {
  channel: 'body', depth: { in: 1 }, doc: 'cry into both hands, shoulders shaking', face: 'sad', end: 'hold', loop: [0.9, 1.2],
  keys: [
    { t: 0.5, lean: 10, bend: 14, head: 18, crouch: 0.06, handNear: ['eye', 0.1, 0], handFar: ['eye', 0.1, 0], hands: 'open' },
    { t: 0.9, lean: 16, bend: 22, head: 28, neck: 10, crouch: 0.1, handNear: 'eye', handFar: 'eye', hold: true },
    { t: 1.05, lean: 16, bend: 26, head: 30, crouch: 0.14, handNear: 'eye', handFar: 'eye' },
    { t: 1.2, lean: 16, bend: 22, head: 28, crouch: 0.1, handNear: 'eye', handFar: 'eye' },
  ] }; })(typeof self !== 'undefined' ? self : this);


/* actions/dance.js */
(function (g) { (g.CharActions = g.CharActions || {}).dance = {
  channel: 'body', doc: 'a simple two-step with swinging arms (for = seconds)', face: 'happy', planted: 'none', loop: [0.3, 1.1], args: { times: 4, for: 0 },
  keys: [
    { t: 0.3, tilt: 6, lean: 3, crouch: 0.1, footNear: [0.19, 0.12, 8], footFar: [-0.12, 0, 0], armNear: [50, 60, 0], armFar: [-25, 40, 0] },
    { t: 0.5, tilt: 0, crouch: 0.05, footNear: [0.16, 0, 0], footFar: [-0.12, 0, 0], armNear: [20, 50, 0], armFar: [20, 50, 0] },
    { t: 0.7, tilt: -6, lean: 3, crouch: 0.1, footNear: [0.16, 0, 0], footFar: [-0.09, 0.12, 8], armNear: [-25, 40, 0], armFar: [50, 60, 0] },
    { t: 0.9, tilt: 0, crouch: 0.05, footNear: [0.16, 0, 0], footFar: [-0.12, 0, 0], armNear: [20, 50, 0], armFar: [20, 50, 0] },
    { t: 1.1, tilt: 6, lean: 3, crouch: 0.1, footNear: [0.19, 0.12, 8], footFar: [-0.12, 0, 0], armNear: [50, 60, 0], armFar: [-25, 40, 0] },
  ] }; })(typeof self !== 'undefined' ? self : this);


/* actions/give.js */
// actions/give.js - a paired action with a prop (docs/PAIRS.md, docs/PROPS.md): A: give(with=B, prop=loaf).
// A holds the prop out, B's hand meets it, it changes hands at the keys marked give / take.
(function (g) { (g.CharActions = g.CharActions || {}).give = {
  pair: true, doc: 'hand a held prop to the partner', gap: 0.5, args: { prop: '' },
  a: {
    low: { pose: 'heels', lean: 22 },
    keys: [
      { t: 0.4, lean: 5, handNear: 'partner.hand', hands: 'grip' },
      { t: 0.7, lean: 6, handNear: 'partner.hand', give: true },
      { t: 0.85, lean: 4, handNear: 'partner.hand', hands: 'open' },
      { t: 1.3, pose: 'stand', hands: 'relaxed' },
    ] },
  b: {
    low: { pose: 'heels', lean: 22 },
    keys: [
      { t: 0.45, lean: 4, handNear: 'partner.hand', hands: 'open' },
      { t: 0.7, lean: 5, handNear: 'partner.hand', hands: 'grip', take: true },
      { t: 0.9, lean: 2, handNear: 'partner.hand' },
      { t: 1.3, pose: 'stand' },
    ] },
  // two v2 people: held out on an open palm, taken with the partner's hand, a small nod
  v2: {
    face: 0.45, arms: 0.84, release: 1.05, kneel: 0.3,
    a: {
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.5 * a.drop, lean: a => a.drop > 0.75 ? 8 : 6 + 12 * a.drop },
      face: [{ from: 0.2, to: 1.8, smile: 0.9, browH: 0.4, mouth: 'smile' }],
      keys: [
        { t: 0.5, lean: 5, head: 2, handNear: 'partner.pass', hands: { near: 'open', far: 'relaxed' } },
        { t: 0.8, lean: 6, head: 4, handNear: 'partner.pass', give: true },
        { t: 1.1, lean: 2, armNear: [34, 46, 0] },
        { t: 1.5, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.5 * a.drop, lean: a => a.drop > 0.75 ? 8 : 6 + 12 * a.drop },
      face: [{ from: 0.4, to: 2, smile: 1, browH: 0.7, mouth: 'open', eye: 'happy' }],
      keys: [
        { t: 0.42, lean: 2, armNear: [30, 58, 0], hands: 'open' },
        { t: 0.72, lean: 4, handNear: 'partner.pass', hands: 'open' },
        { t: 0.8, lean: 4, handNear: 'partner.pass', take: true },
        { t: 0.95, lean: 3, handNear: 'partner.pass' },
        { t: 1.2, lean: 0, head: 6, armNear: [25, 75, -6] },
        { t: 1.5, pose: 'stand', armNear: [25, 75, -6] },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);


/* actions/handshake.js */
// actions/handshake.js - a paired action (docs/PAIRS.md): A: handshake(with=B). Step up, hands meet
// halfway, three pumps, let go. A grown-up bends down to a child.
(function (g) { (g.CharActions = g.CharActions || {}).handshake = {
  pair: true, doc: 'step up and shake hands: three pumps, let go', gap: 0.55,
  a: {
    low: { pose: 'heels', lean: 22, head: 10 },   // the partner is a child: bend down to the hand
    keys: [
      { t: 0.35, lean: 4, handNear: 'partner.hand', hands: 'open' },
      { t: 0.6, lean: 5, head: 4, handNear: 'partner.hand', hands: 'grip' },
      { t: 0.78, handNear: ['partner.hand', 0, 0.06] },
      { t: 0.96, handNear: ['partner.hand', 0, -0.05] },
      { t: 1.14, handNear: ['partner.hand', 0, 0.05] },
      { t: 1.32, handNear: ['partner.hand', 0, -0.03] },
      { t: 1.5, handNear: 'partner.hand', hands: 'open' },
      { t: 1.95, pose: 'stand', hands: 'relaxed' },
    ] },
  b: {
    low: { pose: 'heels', lean: 22, head: 10 },
    keys: [
      { t: 0.4, lean: 3, handNear: 'partner.hand', hands: 'open' },
      { t: 0.6, lean: 4, head: 4, handNear: 'partner.hand', hands: 'grip' },
      { t: 0.78, handNear: ['partner.hand', 0, 0.06] },
      { t: 0.96, handNear: ['partner.hand', 0, -0.05] },
      { t: 1.14, handNear: ['partner.hand', 0, 0.05] },
      { t: 1.32, handNear: ['partner.hand', 0, -0.03] },
      { t: 1.5, handNear: 'partner.hand', hands: 'open' },
      { t: 1.95, pose: 'stand', hands: 'relaxed' },
    ] },
  // two v2 people: two right hands clasped in the middle, clear air between the faces
  v2: {
    face: 0.45, arms: 0.84, right: true, release: 1.6, kneel: 0.3,
    a: {
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.5 * a.drop, lean: a => a.drop > 0.75 ? 10 : 6 + 16 * a.drop, head: -4 },
      face: [{ from: 0.2, to: 2.1, smile: 0.9, browH: 0.4, mouth: 'smile' }],
      keys: [
        { t: 0.3, lean: 0, armNear: [18, 62, 0], hands: { near: 'open', far: 'relaxed' } },
        { t: 0.6, lean: 4, head: 2, handNear: 'partner.shake' },
        { t: 0.76, head: 5, handNear: ['partner.shake', 0, 0.09] },
        { t: 0.92, head: 1, handNear: ['partner.shake', 0, -0.07] },
        { t: 1.08, head: 4, handNear: ['partner.shake', 0, 0.07] },
        { t: 1.24, head: 1, handNear: ['partner.shake', 0, -0.05] },
        { t: 1.42, lean: 3, handNear: 'partner.shake' },
        { t: 1.68, lean: 0, armNear: [16, 58, 0], hands: { near: 'open', far: 'relaxed' } },
        { t: 2.0, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.5 * a.drop, lean: a => a.drop > 0.75 ? 10 : 6 + 16 * a.drop, head: -4 },
      face: [{ from: 0.3, to: 2.2, smile: 0.9, browH: 0.4, mouth: 'smile' }],
      keys: [
        { t: 0.35, lean: 0, armNear: [16, 58, 0], hands: { near: 'open', far: 'relaxed' } },
        { t: 0.6, lean: 3, head: 2, handNear: 'partner.shake' },
        { t: 0.76, head: 4, handNear: ['partner.shake', 0, 0.09] },
        { t: 0.92, head: 1, handNear: ['partner.shake', 0, -0.07] },
        { t: 1.08, head: 5, handNear: ['partner.shake', 0, 0.07] },
        { t: 1.24, head: 1, handNear: ['partner.shake', 0, -0.05] },
        { t: 1.42, lean: 2, handNear: 'partner.shake' },
        { t: 1.7, lean: 0, armNear: [14, 54, 0], hands: { near: 'open', far: 'relaxed' } },
        { t: 2.0, pose: 'stand', hands: 'relaxed' },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);


/* actions/hi.js */
// actions/hi.js - a quick "hi": hand up beside the head, palm out, a little wag, down.
(function (g) { (g.CharActions = g.CharActions || {}).hi = {
  channel: 'arms', doc: 'a quick hi with one raised hand', face: 'happy', release: 0.35, depth: { off: 1 },
  keys: [
    { t: 0.22, armNear: [135, 30, -15], hands: { near: 'open' }, head: -4, turn: 0.3 },
    { t: 0.4, armNear: [140, 15, -25] },
    { t: 0.58, armNear: [132, 40, -5] },
    { t: 0.76, armNear: [138, 20, -20], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);


/* actions/highfive.js */
// actions/highfive.js - a paired action (docs/PAIRS.md): A: highfive(with=B). Both raise a hand, slap
// it against the other's above the head, swing down. A grown-up keeps the hand low for a child.
(function (g) { (g.CharActions = g.CharActions || {}).highfive = {
  pair: true, doc: 'raise a hand and slap it against the partner\'s', gap: 0.6,
  a: {
    low: { pose: 'heels', lean: 30 },
    keys: [
      { t: 0.3, lean: -4, handNear: ['up', 0.1, 0], hands: 'open' },
      { t: 0.5, lean: 8, handNear: ['partner.hand', 0, 1.2], hands: 'open', squash: [1.03, 0.97] },
      { t: 0.62, lean: 6, handNear: ['partner.hand', 0, 1.2], squash: [1, 1] },
      { t: 0.95, lean: 2, armNear: [30, 30, 0] },
      { t: 1.3, pose: 'stand', hands: 'relaxed' },
    ] },
  b: {
    low: { pose: 'heels', lean: 30 },
    keys: [
      { t: 0.32, lean: -4, handNear: ['up', 0.1, 0], hands: 'open' },
      { t: 0.5, lean: 7, handNear: ['partner.hand', 0, 1.2], hands: 'open', squash: [1.03, 0.97] },
      { t: 0.62, lean: 5, handNear: ['partner.hand', 0, 1.2], squash: [1, 1] },
      { t: 0.95, lean: 2, armNear: [30, 30, 0] },
      { t: 1.3, pose: 'stand', hands: 'relaxed' },
    ] },
  // two v2 people: wind up, two flat right palms meet above the shorter one's head, both arms bounce back
  v2: {
    face: 0.4, arms: 0.68, right: true, release: 0.8, kneel: 0.3,
    a: {
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.45 * a.drop, lean: a => a.drop > 0.75 ? 6 : 4 + 10 * a.drop },
      face: [{ from: 0.1, to: 0.45, browH: 0.5, smile: 0.8, mouth: 'smile' }, { from: 0.45, to: 1.4, smile: 1, browH: 0.8, mouth: 'open', eye: 'happy' }],
      keys: [
        { t: 0.3, lean: -5, head: -4, armNear: [74, 122, 0], hands: { near: 'open', far: 'relaxed' }, low: { armNear: [14, 130, 0] } },
        { t: 0.5, lean: 6, rise: 0.3, handNear: 'partner.five', high: { rise: 0.4 }, low: { rise: undefined } },
        { t: 0.64, lean: 5, rise: 0.3, handNear: 'partner.five', high: { rise: 0.4 }, low: { rise: undefined } },
        { t: 0.84, lean: -2, crouch: 0, armNear: [66, 84, 0] },
        { t: 1.02, armNear: [34, 88, 0] },
        { t: 1.25, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.45 * a.drop, lean: a => a.drop > 0.75 ? 6 : 4 + 10 * a.drop },
      face: [{ from: 0.15, to: 0.5, browH: 0.5, smile: 0.8, mouth: 'smile' }, { from: 0.5, to: 1.45, smile: 1, browH: 0.8, mouth: 'open', eye: 'happy' }],
      keys: [
        { t: 0.32, lean: -4, head: -4, armNear: [70, 124, 0], hands: { near: 'open', far: 'relaxed' }, low: { armNear: [14, 130, 0] } },
        { t: 0.5, lean: 5, rise: 0.3, handNear: 'partner.five', high: { rise: 0.4 }, low: { rise: undefined } },
        { t: 0.64, lean: 4, rise: 0.3, handNear: 'partner.five', high: { rise: 0.4 }, low: { rise: undefined } },
        { t: 0.86, lean: -2, crouch: 0, armNear: [62, 86, 0] },
        { t: 1.04, armNear: [32, 88, 0] },
        { t: 1.25, pose: 'stand', hands: 'relaxed' },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);


/* actions/hug.js */
// actions/hug.js - a paired action (docs/PAIRS.md): A: hug(with=B). Walk up, open the arms, arms round
// each other's back, a squeeze, let go. The taller kneels when the other is a child.
(function (g) {
  const knee = a => Math.max(0.24, Math.min(0.5, 1.18 - a.drop)).toFixed(2);   // how low the pelvis goes, in leg lengths
  (g.CharActions = g.CharActions || {}).hug = {
  pair: true, doc: 'walk up to someone, arms round each other, a squeeze, let go', gap: 0,
  a: {
    low: { pose: 'heels', lean: 20 },   // partner under 0.6 of my height (a child): sit back on the heels
    keys: [
      { t: 0.45, lean: 4, handNear: ['front', -0.15, 0.05], handFar: ['front', -0.15, 0.12], hands: 'open' },
      { t: 0.9, lean: 9, head: 6, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1], hands: 'open' },
      { t: 1.25, lean: 14, head: 12, chest: 0.96, low: { lean: 18 }, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1] },   // squeeze
      { t: 1.6, lean: 10, head: 9, chest: 1, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1] },
      { t: 1.95, lean: 9, head: 6, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1] },
      { t: 2.45, pose: 'stand', hands: 'relaxed' },
    ] },
  b: {
    low: { pose: 'heels', lean: 12 },
    keys: [
      { t: 0.55, lean: 3, handNear: ['front', -0.15, 0.05], handFar: ['front', -0.15, 0.12], hands: 'open' },
      { t: 1.0, lean: 8, head: 6, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1], hands: 'open' },
      { t: 1.3, lean: 12, head: 10, chest: 0.96, low: { lean: 18 }, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1] },
      { t: 1.65, lean: 9, head: 8, chest: 1, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1] },
      { t: 1.95, lean: 8, head: 5, handNear: 'partner.around', handFar: ['partner.around', 0, 0.1] },
      { t: 2.4, pose: 'stand', hands: 'relaxed' },
    ] },
  // two v2 people: heads side by side, faces open to the viewer; a grown-up gets down to a child's height
  v2: {
    face: -0.2, body: -0.12, part: 0.5, release: 2.2, kneel: 0.2, kneelAt: 0.35,
    a: {
      upright: 20,
      low: { pose: a => a.drop > 0.35 ? 'heels:' + knee(a) : undefined, crouch: a => a.drop > 0.35 ? undefined : a.drop, lean: a => a.drop > 0.35 ? 14 : 10 },
      high: { rise: 0.35, lean: 4, head: -8 },
      face: [{ from: 0.3, to: 2.6, smile: 1, browH: 0.5, mouth: 'smile' }, { from: 0.95, to: 1.95, blink: 1, eye: 'happy' }],
      keys: [
        { t: 0.4, lean: -3, armNear: [34, 34, 0], armFar: [72, 24, 0], hands: 'open', turn: 0.2 },
        { t: 0.85, lean: 5, head: 6, turn: 0.7, handNear: ['partner.hug', 0, 0.1], handFar: 'partner.hug', hands: 'open', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 1.2, lean: 7, head: 10, turn: 0.85, chest: 0.97, handNear: ['partner.hug', 0, 0.1], handFar: 'partner.hug', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 1.6, lean: 5, head: 8, turn: 0.85, chest: 1, handNear: ['partner.hug', 0, 0.1], handFar: 'partner.hug', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 2.0, lean: 5, head: 6, turn: 0.6, handNear: ['partner.hug', 0, 0.1], handFar: 'partner.hug', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 2.35, lean: 0, head: 0, turn: 0.2, armNear: [24, 44, 0], armFar: [28, 40, 0], high: { armNear: [20, 34, 0], armFar: [26, 30, 0] }, low: { armNear: [-4, 26, 0], armFar: [-10, 24, 0] } },
        { t: 2.7, pose: 'stand', hands: 'relaxed', turn: 0 },
      ] },
    b: {
      upright: 20,
      low: { pose: a => a.drop > 0.35 ? 'heels:' + knee(a) : undefined, crouch: a => a.drop > 0.35 ? undefined : a.drop, lean: a => a.drop > 0.35 ? 14 : 10 },
      high: { rise: 0.35, lean: 4, head: -8 },
      face: [{ from: 0.4, to: 2.7, smile: 1, browH: 0.5, mouth: 'smile' }, { from: 1.05, to: 2.0, blink: 1, eye: 'happy' }],
      keys: [
        { t: 0.45, lean: -2, armNear: [30, 34, 0], armFar: [68, 24, 0], hands: 'open', turn: 0.2 },
        { t: 0.9, lean: 5, head: 6, turn: 0.7, handNear: ['partner.hug', 0, -0.35], handFar: 'partner.hug', hands: 'open', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 1.25, lean: 7, head: 9, turn: 0.85, chest: 0.97, handNear: ['partner.hug', 0, -0.35], handFar: 'partner.hug', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 1.65, lean: 5, head: 7, turn: 0.85, chest: 1, handNear: ['partner.hug', 0, -0.35], handFar: 'partner.hug', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 2.0, lean: 5, head: 5, turn: 0.6, handNear: ['partner.hug', 0, -0.35], handFar: 'partner.hug', high: { handNear: 'partner.neck', handFar: 'partner.neck' } },
        { t: 2.35, lean: 0, head: 0, turn: 0.2, armNear: [22, 44, 0], armFar: [26, 40, 0], high: { armNear: [20, 34, 0], armFar: [26, 30, 0] }, low: { armNear: [-4, 26, 0], armFar: [-10, 24, 0] } },
        { t: 2.7, pose: 'stand', hands: 'relaxed', turn: 0 },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);
