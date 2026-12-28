/* Full CharAI action module catalogue; pinned upstream c9d07f2164db328e68bba929c2d8cb22748a74f3. */
/* Action code is covered by the upstream Apache 2.0 license; see third_party/charai/NOTICE. */

/* actions/armscrossed.js */
// actions/armscrossed.js - fold the arms across the chest: far forearm in front, near hand tucked under it.
(function (g) { (g.CharActions = g.CharActions || {}).armscrossed = {
  channel: 'arms', depth: { cross: 1 }, doc: 'cross the arms and hold', contact: true, hold: 2, release: 0.5,
  keys: [
    { t: 0.3, armNear: [30, 90, 0], armFar: [30, 90, 0], lean: -3 },
    { t: 0.7, handNear: ['chest', 0.28, -0.12], handFar: ['chest', 0.0, -0.02], hands: 'fist', lean: -3, head: -3, bob: -0.01 },
    { t: 0.9, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/backaway.js */
// actions/backaway.js - slow frightened steps backwards, palms out in front, eyes on the threat.
(function (g) { (g.CharActions = g.CharActions || {}).backaway = {
  channel: 'body', doc: 'slow frightened steps backwards, facing forward', face: 'scared', planted: 'none', travel: -1.2, anticipation: 0.5,
  keys: [
    { t: 0.3, x: -0.1, lean: -8, head: -4, crouch: 0.06, footNear: [-0.35, 0.18, 0], armNear: [35, 45, 0], armFar: [30, 50, 0], hands: 'open' },
    { t: 0.6, x: -0.3, lean: -10, crouch: 0.1, footNear: [-0.45, 0, 0] },
    { t: 0.9, x: -0.55, lean: -8, crouch: 0.06, footFar: [-0.65, 0.18, 0] },
    { t: 1.2, x: -0.8, lean: -10, crouch: 0.1, footFar: [-0.7, 0, 0] },
    { t: 1.5, x: -1.05, lean: -8, crouch: 0.06, footNear: [-0.95, 0.18, 0] },
    { t: 1.8, x: -1.2, lean: -8, crouch: 0.08, footNear: [-1.0, 0, 0], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/beckon.js */
// actions/beckon.js - come here: the arm goes out, palm up and open, then the fingers curl in hard
// toward the palm as the wrist flexes back (the hand draws the person in) and fall open again; the
// head tilts toward the beckoned one. times = curls.
(function (g) { (g.CharActions = g.CharActions || {}).beckon = {
  channel: 'arms', doc: 'come here: palm up, repeated curl of the fingers (times = curls)', args: { times: 3, for: 0 }, loop: [0.5, 0.86], hold: 0.15, release: 0.45, face: 'happy',
  keys: [
    { t: 0.3, armNear: [72, 38, 5], hands: 'cup', head: -4, lean: -1, turn: 0.15 },
    { t: 0.5, armNear: [76, 30, 12], hands: 'cup', lean: -2, head: -5 },
    { t: 0.68, armNear: [70, 52, -28], hands: 'curl', lean: 1, head: 0 },
    { t: 0.86, armNear: [76, 30, 12], hands: 'cup', lean: -2, head: -5 },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/bless.js */
// actions/bless.js - the hand of blessing: the near hand raised beside the shoulder, palm to the viewer, fingers up. for = seconds it stays.
(function (g) { (g.CharActions = g.CharActions || {}).bless = {
  channel: 'arms', depth: { bless: 1 }, doc: 'bless: the near hand raised, palm to the viewer, held (for = seconds)', args: { for: 1.6 }, release: 0.5, loop: [0.75, 1.75],
  keys: [
    { t: 0.5, armNear: [62, 104, 0], hands: { near: 'open' }, head: 2 },
    { t: 0.75, armNear: [60, 106, 0], head: 4 },
    { t: 1.25, armNear: [60, 105, 0], head: 6 },
    { t: 1.75, armNear: [60, 106, 0], head: 4 },
  ] }; })(typeof self !== 'undefined' ? self : this);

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

/* actions/checkwatch.js */
(function (g) { (g.CharActions = g.CharActions || {}).checkwatch = {
  channel: 'arms', doc: 'raise the wrist and look down at it', hold: 1, release: 0.4,
  keys: [
    { t: 0.3, armNear: [30, 90, 0], lean: -1 },
    { t: 0.7, handNear: ['chest', 0.35, 0.2], hands: 'relaxed', head: 20, lean: 4 },
    { t: 0.9, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/clap.js */
// actions/clap.js - real clapping: the elbows stay at the sides, the hands open wide and the palms meet. times = number of claps, or for = seconds.
// beat = seconds from one clap to the next. In a crowd give each person another beat and start, or they clap like one machine.
(function (g) { (g.CharActions = g.CharActions || {}).clap = {
  channel: 'arms', contact: true, doc: 'clap: the hands open and meet in front of the chest (times = claps, or for = seconds; beat = seconds per clap)', args: { times: 4, for: 0, beat: 0.34 }, loop: a => [0.3, 0.3 + Math.max(0.2, Math.min(1.5, +a.beat || 0.34))], release: 0.35, face: 'happy',
  depth: (t, a, len) => { const b = Math.max(0.2, Math.min(1.5, +a.beat || 0.34)), span = Math.max(b, len - 0.65), n = Math.max(1, Math.round(span / b)), q = Math.max(0, Math.min(n, (t - 0.3) / span * n)); return { clap: 1, apart: Math.pow(0.5 - 0.5 * Math.cos(2 * Math.PI * (t < 0.3 ? 0.5 : q + 0.5)), 0.85) * (a.deep || 1) }; },
  // the keys move the hands of the classic characters; the others follow `depth` above. The palms meet half way through each beat
  keys: [0, 0.5, 1].map(q => ({ t: a => 0.3 + q * Math.max(0.2, Math.min(1.5, +a.beat || 0.34)), handNear: ['chest', q === 0.5 ? 0.32 : 0.35, q === 0.5 ? 0.02 : 0.12], handFar: ['chest', q === 0.5 ? 0.32 : 0.3, q === 0.5 ? 0 : -0.08], hands: 'open' })) }; })(typeof self !== 'undefined' ? self : this);

/* actions/count.js */
// actions/count.js - count on the fingers: the fist comes up in front of the shoulder, then per count
// the hand cocks back a touch (anticipation) and pops forward and up as one more finger flicks out,
// with a small nod; the far index comes in and taps the new finger. n = how many (1..5).
// Keys past n repeat the held pose (the far hand drops back), so a small n just holds longer.
(function (g) {
  const N = a => Math.min(5, Math.max(1, Math.round(+a.n || 1)));
  const B = 0.46, T0 = 0.55;                     // seconds per count, first count
  const UP = [42, 108, 10], DN = [36, 116, -8];          // near arm (raw angles, so a short-armed body bends the elbow too): pop / cocked
  const TAP = [50, 98, 30], OFF = [30, 112, 5];          // far arm: index on the new finger / back
  const keys = [{ t: 0.32, armNear: DN, armFar: OFF, hands: { near: 'fist', far: 'relaxed' }, head: 2 }];
  for (let i = 1; i <= 5; i++) {
    const t = T0 + (i - 1) * B, on = a => i <= N(a), after = a => i > N(a);
    keys.push({ t, armNear: UP, armFar: a => (on(a) ? TAP : OFF),
      hands: a => ({ near: 'count' + Math.min(i, N(a)), far: on(a) ? 'point' : 'relaxed' }),
      head: a => (on(a) ? 9 : 5), lean: a => (on(a) ? 1.5 : 0.5), hold: a => i >= N(a) });
    if (i < 5) keys.push({ t: t + 0.24, armNear: a => (i < N(a) ? DN : UP),
      armFar: OFF, hands: a => ({ near: 'count' + Math.min(i, N(a)), far: i < N(a) ? 'point' : 'relaxed' }),
      head: a => (i < N(a) ? 3 : 5), lean: a => (i < N(a) ? 0 : 0.5), hold: a => i >= N(a) });
  }
  (g.CharActions = g.CharActions || {}).count = {
    channel: 'arms', doc: 'count on the fingers, one finger per beat (n = 1..5)', args: { n: 3 }, hold: 0.3, release: 0.5,
    keys };
})(typeof self !== 'undefined' ? self : this);

/* actions/cower.js */
// actions/cower.js - flinch away, shrink down, both forearms crossed in front of the face, elbows tucked low.
(function (g) { (g.CharActions = g.CharActions || {}).cower = {
  channel: 'body', doc: 'shrink down, arms over the head', face: 'scared', end: 'hold', settle: 0.4, anticipation: 0.3,
  keys: [
    { t: 0.15, lean: -10, crouch: 0.05, head: -6, rise: 0.2, armNear: [70, 70, 0], armFar: [65, 70, 0], hands: 'open' },
    { t: 0.5, lean: 26, bend: 20, head: 20, crouch: 0.55, turn: -0.4, armNear: [85, 135, 0], armFar: [80, 135, 0], hands: 'fist', rise: 0, hold: true },
    { t: 0.9, lean: 28, crouch: 0.6, squash: [1.02, 0.97], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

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

/* actions/dismiss.js */
// actions/dismiss.js - waving it off: the hand gathers loose at the chest (fingers curled, wrist cocked), then
// flicks out and down past the listener with the fingers flung open while the chin lifts and the face turns
// away; the hand drops slack and swings back to the side.
(function (g) { (g.CharActions = g.CharActions || {}).dismiss = {
  channel: 'arms', doc: 'a dismissive backhand flick: wave the idea away', args: {}, hold: 0.05, release: 0.4, settle: 1.2,
  keys: [
    { t: 0.2, armNear: [38, 122, 55], hands: 'curl', head: 4, turn: 0.15, lean: 1 },
    { t: 0.34, armNear: [78, 34, -55], hands: 'open', head: -6, turn: -0.45, lean: -3 },
    { t: 0.62, armNear: [30, 22, -20], hands: 'relaxed', head: -4, turn: -0.3, lean: -2, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/dribble.js */
// actions/dribble.js - bounce the basketball in `wear.hold` beside the body with the near hand; works standing, walking and running. for = seconds.
(function (g) {
  const P = 0.62, sm = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
  (g.CharActions = g.CharActions || {}).dribble = {
    channel: 'arms', contact: true, doc: 'dribble the basketball in wear.hold with the near hand (for = seconds; also while walking or running)', args: { for: 3 }, release: 0.4, loop: [0.4, 1.64], face: 'determined',
    depth: (t, a, len) => { const u = t / P, n = Math.max(1, Math.round((len - 0.3) / P)); return { drib: { p: u < n ? u % 1 : 0, n: Math.floor(u), w: sm(t / 0.25) * (1 - sm((t - len + 0.3) / 0.3)) } }; },
    keys: [{ t: 0.4, lean: 7, head: -4, armNear: [30, 60, 0] }, { t: 0.71, lean: 8.5, head: -3 }, { t: 1.02, lean: 7, head: -4 }, { t: 1.33, lean: 8.5, head: -3 }, { t: 1.64, lean: 7, head: -4, armNear: [30, 60, 0] }] };
})(typeof self !== 'undefined' ? self : this);

/* actions/examine.js */
// actions/examine.js - look closely at a small thing pinched in one hand: it comes up toward the eyes,
// the wrist turns it one way and the other while the head tips in and the other hand cups under it.
// for = seconds (it repeats). Use it after hold(prop=..., quick=1) (how=front): the held prop follows the
// near hand; the far hand cups under it.
(function (g) { (g.CharActions = g.CharActions || {}).examine = {
  channel: 'arms', doc: 'bring the pinched thing to the eyes and turn it over (for = seconds; after hold(prop, quick=1))', args: { times: 1, for: 0 }, loop: [0.7, 1.4], hold: 0.25, release: 0.5, face: 'surprised',
  keys: [
    { t: 0.3, handNear: ['chest', 0.6, 0.45], wristNear: 25, handFar: ['chest', 0.42, 0.02], hands: { near: 'pinch', far: 'cup' }, head: 8, neck: 4 },
    { t: 0.7, handNear: ['eye', 0.56, -0.3], wristNear: -20, handFar: ['chest', 0.4, 0.06], head: 14, neck: 8, lean: 3 },
    { t: 1.05, handNear: ['eye', 0.6, -0.26], wristNear: 40, handFar: ['chest', 0.42, 0.04], head: 6, neck: 6, lean: 2, turn: 0.15 },
    { t: 1.4, handNear: ['eye', 0.56, -0.3], wristNear: -20, handFar: ['chest', 0.4, 0.06], head: 14, neck: 8, lean: 3 },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/explain.js */
// actions/explain.js - explaining with both hands: palms up to offer the idea, then the hands show its
// size (one flat above, one cupped below: "this big", which reads in profile), flat hands set it down
// with a little press, then the near hand turns over palm up. for = seconds (it repeats).
// Reach is scaled to the body (H = heads tall), so a toddler's short arms do not lock straight.
(function (g) {
  const R = b => Math.max(0.45, Math.min(1, (((b && b.heads) || 7) - 2) / 5));
  const C = (dx, dy) => (a, b) => ['chest', dx * R(b), dy * R(b)];
  (g.CharActions = g.CharActions || {}).explain = {
  channel: 'arms', depth: { out: 0.6 }, doc: 'explain an idea with both hands (offer, size, set down, turn over; for = seconds)', args: { times: 1, for: 0 }, loop: [0.4, 2.3], hold: 0.2, release: 0.55,
  keys: [
    { t: 0.4, handNear: C(0.72, -0.12), handFar: C(0.6, -0.1), hands: 'cup', head: 3, lean: 1 },
    { t: 0.9, handNear: C(0.68, 0.28), handFar: C(0.64, -0.32), hands: { near: 'flat', far: 'cup' }, wristNear: 6, head: -4, lean: -1 },
    { t: 1.2, handNear: C(0.7, 0.32), handFar: C(0.66, -0.36), head: -3, hold: true },
    { t: 1.55, handNear: C(0.72, -0.24), handFar: C(0.58, -0.22), hands: 'flat', head: 9, lean: 3 },
    { t: 1.95, handNear: C(0.76, 0.0), handFar: C(0.52, -0.16), wristNear: 25, hands: { near: 'cup', far: 'relaxed' }, head: 2, turn: 0.15 },
    { t: 2.3, handNear: C(0.72, -0.12), handFar: C(0.6, -0.1), hands: 'cup', head: 3, lean: 1 },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/facepalm.js */
// actions/facepalm.js - hand slaps onto the face, head drops into it, a long sigh.
(function (g) { (g.CharActions = g.CharActions || {}).facepalm = {
  channel: 'arms', depth: { in: 1 }, doc: 'hand slaps onto the face, head drops', contact: true, hold: 1.2, release: 0.5, face: 'sad',
  keys: [
    { t: 0.3, armNear: [40, 100, 0], head: -3, lean: -3 },
    { t: 0.5, handNear: ['eye', 0.02, 0.0], hands: 'open', head: 10, lean: 4 },
    { t: 0.62, handNear: ['eye', -0.02, -0.02], head: 20, lean: 8 },
    { t: 0.9, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/fistpump.js */
// actions/fistpump.js - crouch, spring up with the fist driven overhead and a shout, then yank it down to the hip twice.
(function (g) { (g.CharActions = g.CharActions || {}).fistpump = {
  channel: 'body', depth: { off: 1 }, doc: 'yes! a fist pump', face: 'happy', anticipation: 0.8,
  keys: [
    { t: 0.22, lean: 10, crouch: 0.2, armNear: [-15, 70, 0], armFar: [-10, 50, 0], hands: 'fist' },
    { t: 0.4, lean: -8, crouch: 0, rise: 0.5, armNear: [165, 15, 0], armFar: [15, 50, 0], head: -10, mouth: 'open' },
    { t: 0.52, hold: true },
    { t: 0.68, lean: 8, crouch: 0.12, rise: 0, armNear: [60, 120, 0], head: 4, mouth: null },
    { t: 0.85, lean: -6, rise: 0.3, armNear: [155, 25, 0], head: -8, mouth: 'open' },
    { t: 1.0, hold: true },
    { t: 1.25, lean: 4, rise: 0, crouch: 0.08, armNear: [45, 100, 0], mouth: null },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/gasp.js */
// actions/gasp.js - sharp startle: body snaps back and up on the toes, both hands fly to the open mouth, held, then slow release.
(function (g) { (g.CharActions = g.CharActions || {}).gasp = {
  channel: 'body', depth: { face: 1 }, doc: 'a sharp startle: hands up, body back', face: 'scared', contact: true, anticipation: 0.3, settle: 1.3,
  keys: [
    { t: 0.12, lean: -14, bend: -8, head: -10, rise: 0.35, chest: 1.05, handNear: ['mouth', 0.12, -0.05], handFar: ['mouth', 0.1, -0.12], hands: 'open', mouth: 'o' },
    { t: 0.22, lean: -18, head: -12, rise: 0.35, squash: [0.98, 1.03], handNear: ['mouth', 0.12, -0.05], handFar: ['mouth', 0.1, -0.12], hold: true },
    { t: 0.9, handNear: ['mouth', 0.12, -0.05], handFar: ['mouth', 0.1, -0.12], hold: true },
    { t: 1.3, lean: -8, rise: 0.1, squash: [1, 1], mouth: null },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/getup.js */
// actions/getup.js - get up from lying on the back: sit up, tuck the feet into a squat, stand.
(function (g) { (g.CharActions = g.CharActions || {}).getup = {
  channel: 'body', doc: 'get up from lying on the ground (after liedown)', planted: 'none', anticipation: 0,
  keys: [
    { t: 0.3, pose: 'lie', hold: true },
    { t: 0.8, pose: 'sit', lean: 10, handNear: ['ground', -0.6, 0] },
    { t: 1.4, pose: 'squat', handNear: 'ground' },
    { t: 2.0, stand: true },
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

/* actions/handsonhips.js */
// actions/handsonhips.js - fists on the hips, chest out, chin up, a little twist to show the elbows.
(function (g) { (g.CharActions = g.CharActions || {}).handsonhips = {
  channel: 'arms', depth: { hips: 1 }, doc: 'plant both hands on the hips and hold', contact: true, hold: 2, release: 0.5, face: 'proud',
  keys: [
    { t: 0.25, armNear: [15, 50, 0], armFar: [15, 50, 0], lean: -3, bob: 0.02 },
    { t: 0.6, handNear: 'hip', handFar: 'hip', hands: 'fist', lean: -5, head: -4, twist: 12, bob: 0.015 },
    { t: 0.8, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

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

/* actions/jumpjoy.js */
// actions/jumpjoy.js - jump for joy on the spot: crouch, spring up with both fists high, land with a squash.
(function (g) { (g.CharActions = g.CharActions || {}).jumpjoy = {
  channel: 'body', depth: { out: 1 }, doc: 'jump for joy, fists in the air', face: 'excited', air: [0.38, 0.8], height: 0.45,
  keys: [
    { t: 0.28, crouch: 0.35, lean: 16, armNear: [-40, 30, 0], armFar: [-45, 30, 0], hold: true },
    { t: 0.38, crouch: 0, lean: -4, armNear: [165, 10, 0], armFar: [155, 15, 0], hands: 'fist', squash: [0.95, 1.05], footNear: [0.12, 0, -30], footFar: [-0.08, 0, -30] },
    { t: 0.6, footNear: [0.12, 0.12, -15], footFar: [-0.08, 0.12, -15], squash: [1, 1] },
    { t: 0.8, footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0] },
    { t: 0.9, crouch: 0.3, lean: 16, squash: [1.06, 0.94], armNear: [60, 40, 0], armFar: [50, 45, 0] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/knock.js */
// actions/knock.js - knock on a door ahead: fist raised, three raps on the wall, hand pulled back between them.
(function (g) { (g.CharActions = g.CharActions || {}).knock = {
  channel: 'body', doc: 'knock on a door in front, three raps', wall: 0.95, planted: 'both',
  keys: [
    { t: 0.3, lean: 2, head: -3, handNear: ['wall', -0.2, 0.05], hands: 'fist', handFar: ['hip', 0, 0] },
    { t: 0.45, lean: 7, head: 2, handNear: 'wall' },
    { t: 0.58, lean: 4, handNear: ['wall', -0.2, 0.1] },
    { t: 0.7, lean: 7, handNear: 'wall' },
    { t: 0.82, lean: 4, handNear: ['wall', -0.2, 0.1] },
    { t: 0.94, lean: 7, handNear: 'wall' },
    { t: 1.2, lean: 4, head: 4, handNear: ['wall', -0.2, 0.0] },
    { t: 1.7, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/lean.js */
// actions/lean.js - lean on a wall ahead with one hand, weight on it, and stay.
(function (g) { (g.CharActions = g.CharActions || {}).lean = {
  channel: 'body', doc: 'lean one hand on a wall in front and rest there', wall: 0.9, end: 'hold',
  keys: [
    { t: 0.45, lean: 14, x: 0.06, handNear: 'wall', hands: 'open', head: -4 },
    { t: 0.9, lean: 18, x: 0.08, bend: 6, handNear: ['wall', 0, -0.1], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/liedown.js */
// actions/liedown.js - lower to the ground (squat, sit with a hand down), then roll back and lie flat; stays down.
(function (g) { (g.CharActions = g.CharActions || {}).liedown = {
  channel: 'body', doc: 'go from standing down to lying on the back', planted: 'none', end: 'lie', anticipation: 0.5,
  keys: [
    { t: 0.5, pose: 'squat', lean: 20, handNear: 'ground', hands: 'open', hold: true },
    { t: 1.0, pose: 'sit', lean: 8, handNear: 'ground', hold: true },
    { t: 1.8, pose: 'lie', head: -8, hold: true },
    { t: 2.3, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/lookaround.js */
// actions/lookaround.js - look up and about, chest turning a little with the head.
(function (g) { (g.CharActions = g.CharActions || {}).lookaround = {
  channel: 'body', doc: 'look around, up and about', anticipation: 0.5,
  keys: [
    { t: 0.4, twist: 14, neck: -10, head: -14, lean: -3, hold: true },
    { t: 1.0, twist: -12, neck: 4, head: 8, lean: 3, hold: true },
    { t: 1.5, twist: 6, neck: -6, head: -10 },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/meditate.js */
// actions/meditate.js - sit down cross-legged in the lotus seat, hands on the knees, and stay there until the next body line.
(function (g) { (g.CharActions = g.CharActions || {}).meditate = {
  channel: 'body', depth: { lotus: 1 }, doc: 'sit down cross-legged, hands on the knees, until the next body line', planted: 'none', end: 'hold', settle: 0,
  keys: [
    { t: 0.45, pose: 'squat', lean: 22, head: 8 },
    { t: 1.05, pose: 'sit', lean: 4, head: 4, armNear: [24, 40, 0], armFar: [24, 40, 0], hands: 'relaxed' },
    { t: 1.45, pose: 'sit', lean: 0, bend: 0, head: 3, neck: 2, armNear: [22, 36, 0], armFar: [22, 36, 0], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/namaste.js */
// actions/namaste.js - palms together in front of the chest, a small bow of the head, hold = seconds the hands stay together.
(function (g) { (g.CharActions = g.CharActions || {}).namaste = {
  channel: 'arms', depth: { in: 1, palms: 1 }, doc: 'palms together at the chest with a small bow (deep = 0.5 a nod .. 2 a real bow)', args: { deep: 1 }, face: 'happy', release: 0.45,
  keys: [
    { t: 0.45, handNear: ['chest', 0.34, -0.02], handFar: ['chest', 0.34, -0.02], hands: 'flat' },
    { t: 0.85, handNear: ['chest', 0.34, 0.0], handFar: ['chest', 0.34, 0.0], lean: a => 9 * a.deep, head: a => 11 * a.deep },
    { t: 1.35, lean: a => 9 * a.deep, head: a => 11 * a.deep, hold: true },
    { t: 1.75, handNear: ['chest', 0.34, 0.0], handFar: ['chest', 0.34, 0.0], lean: 0, head: 0 },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/offerhand.js */
(function (g) { (g.CharActions = g.CharActions || {}).offerhand = {
  channel: 'arms', doc: 'hold a hand out for a handshake and keep it there', face: 'happy', hold: 1.5, release: 0.4,
  keys: [
    { t: 0.25, armNear: [30, 70, 0], lean: -2 },
    { t: 0.6, handNear: ['front', 0, -0.25], hands: 'open', lean: 4, head: -3 },
    { t: 0.8, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/pat.js */
// actions/pat.js - a paired action (docs/PAIRS.md): A: pat(with=B). Pat the partner on the shoulder three
// times; the partner nods. For a child the hand goes on the head.
(function (g) { (g.CharActions = g.CharActions || {}).pat = {
  pair: true, doc: 'pat the partner on the shoulder (a child: on the head) three times', gap: 0.45,
  a: {
    low: { lean: 18, head: 8 },
    keys: [
      { t: 0.35, lean: 4, handNear: ['partner.shoulder', 0, -0.45], hands: 'open', low: { handNear: ['partner.top', 0, 0.14] }, high: { handNear: 'partner.front' } },
      { t: 0.5, handNear: ['partner.shoulder', 0, -0.6], low: { handNear: 'partner.top' }, high: { handNear: 'partner.front' } },
      { t: 0.66, handNear: ['partner.shoulder', 0, -0.48], low: { handNear: ['partner.top', 0, 0.1] }, high: { handNear: 'partner.front' } },
      { t: 0.8, handNear: ['partner.shoulder', 0, -0.6], low: { handNear: 'partner.top' }, high: { handNear: 'partner.front' } },
      { t: 0.96, handNear: ['partner.shoulder', 0, -0.48], low: { handNear: ['partner.top', 0, 0.1] }, high: { handNear: 'partner.front' } },
      { t: 1.1, handNear: ['partner.shoulder', 0, -0.6], low: { handNear: 'partner.top' }, high: { handNear: 'partner.front' } },
      { t: 1.6, pose: 'stand', hands: 'relaxed' },
    ] },
  b: {
    keys: [
      { t: 0.5, head: 8, lean: 1 },
      { t: 0.8, head: 2 },
      { t: 1.1, head: 9 },
      { t: 1.6, pose: 'stand' },
    ] },
  // two v2 people: the hand lies on top of the shoulder, or on the crown of a child's head
  v2: {
    face: 0.2, hats: 0.2, arms: 0.78, kneel: 0.4, kneelAt: 0.3,
    a: {
      upright: 22,
      split: [0.72, 1.25],
      low: { lean: a => 5 + 20 * Math.max(0, a.drop - 0.25), crouch: a => 0.45 * Math.max(0, a.drop - 0.45) },
      face: [{ from: 0.2, to: 1.9, smile: 1, browH: 0.3, mouth: 'smile' }],
      keys: [
        { t: 0.4, lean: 5, handNear: ['partner.pat', 0, 0.34], hands: { near: 'open', far: 'relaxed' }, low: { handNear: ['partner.crown', 0, 0.3] } },
        { t: 0.56, handNear: 'partner.pat', low: { handNear: 'partner.crown' } },
        { t: 0.74, handNear: ['partner.pat', 0, 0.2], low: { handNear: ['partner.crown', 0, 0.17] } },
        { t: 0.9, handNear: 'partner.pat', low: { handNear: 'partner.crown' } },
        { t: 1.08, handNear: ['partner.pat', 0, 0.18], low: { handNear: ['partner.crown', 0, 0.15] } },
        { t: 1.24, handNear: 'partner.pat', low: { handNear: 'partner.crown' } },
        { t: 1.42, handNear: 'partner.pat', low: { handNear: 'partner.crown' } },
        { t: 1.6, lean: 3, handNear: ['partner.pat', -0.5, 0.3], low: { handNear: ['partner.crown', -0.9, 0.25] } },   // up and back, not down over the face
        { t: 1.82, lean: 0, armNear: [-10, 62, 0] },
        { t: 2.1, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      upright: 22,
      low: { pose: a => a.drop > 0.3 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.1 - a.drop)) : undefined, crouch: a => a.drop > 0.3 ? undefined : 0.02, lean: a => a.drop > 0.3 ? 16 : 12, head: a => a.drop > 0.3 ? -4 : 0, armNear: a => a.drop > 0.3 ? [16, 62, 0] : undefined, armFar: a => a.drop > 0.3 ? [20, 60, 0] : undefined },   // a grown-up gets down to be patted by a child
      face: [{ from: 0.45, to: 1.9, smile: 1, browH: 0.4, mouth: 'smile' }, { from: 0.6, to: 1.45, blink: 1, eye: 'happy', still: true }],
      keys: [
        { t: 0.3, head: 0, lean: 0 },
        { t: 0.58, head: 5, lean: 1, crouch: 0.03 },
        { t: 0.74, head: 1, crouch: 0 },
        { t: 0.92, head: 5, crouch: 0.03 },
        { t: 1.08, head: 1, crouch: 0 },
        { t: 1.26, head: 5, crouch: 0.03 },
        { t: 1.7, head: 0, crouch: 0 },
        { t: 2.1, pose: 'stand' },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);

/* actions/pickup.js */
// actions/pickup.js - squat, pick something up from the ground in front, stand holding it at the chest.
(function (g) { (g.CharActions = g.CharActions || {}).pickup = {
  channel: 'body', doc: 'pick something up from the ground in front and hold it at the chest', end: 'hold',
  keys: [
    { t: 0.45, crouch: (a, B) => B.human ? 0.85 : 0.75, lean: (a, B) => B.human ? 24 : 34, bend: (a, B) => B.human ? 8 : 14, head: 14, handNear: 'ground', handFar: ['ground', -0.05, 0], hands: 'open' },
    { t: 0.75, hold: true, hands: 'grip' },
    { t: 1.3, crouch: 0, lean: 2, bend: 0, head: 4, handNear: ['chest', 0.3, -0.05], handFar: ['chest', 0.28, -0.08] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/playflute.js */
// actions/playflute.js - both hands bring a flute to the lips and play. for = seconds of playing. A flute in `wear.hold` is used, else one appears.
(function (g) { (g.CharActions = g.CharActions || {}).playflute = {
  channel: 'arms', depth: { flute: 1 }, contact: true, doc: 'play a flute held sideways at the lips (for = seconds)', args: { for: 3 }, release: 0.5, loop: [0.8, 2.8],
  keys: [
    { t: 0.55, armNear: [72, 112, 0], armFar: [78, 92, 0], head: 2, mouth: 'o' },
    { t: 0.8, armNear: [72, 112, 0], armFar: [78, 92, 0], head: 4, lean: 0 },
    { t: 1.4, head: 7, lean: 1.5, turn: 0.10 },
    { t: 2.1, head: 1, lean: -1, turn: -0.08 },
    { t: 2.8, head: 4, lean: 0, turn: 0, armNear: [72, 112, 0], armFar: [78, 92, 0] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/playtrumpet.js */
// actions/playtrumpet.js - both hands bring a trumpet to the lips and play, fingers on the valves. for = seconds of playing. A trumpet in `wear.hold` is used, else one appears.
(function (g) { (g.CharActions = g.CharActions || {}).playtrumpet = {
  channel: 'arms', depth: { flute: 1, horn: 1 }, contact: true, doc: 'play a trumpet at the lips (for = seconds)', args: { for: 3 }, release: 0.5, loop: [0.8, 2.8],
  keys: [
    { t: 0.55, armNear: [72, 112, 0], armFar: [78, 92, 0], head: 1, mouth: 'o' },
    { t: 0.8, armNear: [72, 112, 0], armFar: [78, 92, 0], head: -3, lean: -2 },
    { t: 1.4, head: -8, lean: -5, turn: 0.06 },
    { t: 2.1, head: 0, lean: 2, turn: -0.05 },
    { t: 2.8, head: -3, lean: -2, turn: 0, armNear: [72, 112, 0], armFar: [78, 92, 0] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/pluck.js */
// actions/pluck.js - pick a small thing off a table with thumb and index: lean in, the open hand
// slows into the last few centimetres, the fingers close to a pinch, and the hand lifts it up.
// ahead, up = where the thing is, head heights from the hip (forward, up); lean scales the bow (a short
// body at a high table needs less). Then hold(prop=..., quick=1) at the grab (0.65 s after the start, times the body's
// tempo) and an arms gesture (examine) about 0.3 s later, once the hold has settled.
(function (g) { (g.CharActions = g.CharActions || {}).pluck = {
  channel: 'body', doc: 'pinch a small thing off a table in front (ahead, up = head heights from the hip; lean = how far to bow, 1 = 22 deg)', args: { ahead: 1.1, up: 0.1, lean: 1 },
  keys: [
    { t: 0.38, lean: a => 20 * a.lean, bend: a => 8 * a.lean, head: 16, neck: 6, handNear: a => ['hip', a.ahead, a.up + 0.12], wristNear: 30, hands: 'open' },
    { t: 0.65, lean: a => 22 * a.lean, bend: a => 9 * a.lean, head: 18, neck: 7, handNear: a => ['hip', a.ahead, a.up], wristNear: 22, hands: 'pinch', grab: true, hold: true },
    { t: 1.0, lean: a => 8 * a.lean, bend: a => 2 * a.lean, head: 10, neck: 3, handNear: a => ['hip', a.ahead * 0.9, a.up + 0.7], wristNear: -10, hands: 'pinch' },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/pointbeckon.js */
// actions/pointbeckon.js - "you, come here": a fist cocks back, the index shoots out at the one in front
// and holds, then without dropping the arm the hand rolls palm up and the fingers curl in (the
// beckon), times = curls. One action so the arm never sags between the point and the beckon.
(function (g) { (g.CharActions = g.CharActions || {}).pointbeckon = {
  channel: 'arms', doc: 'point straight ahead, then beckon with the same hand (times = curls)', args: { times: 2, for: 0 }, loop: [1.12, 1.46], hold: 0.15, release: 0.45,
  keys: [
    { t: 0.16, armNear: [62, 75, 10], hands: 'fist', twist: -4, head: 2 },
    { t: 0.36, armNear: [88, 6, -4], hands: 'point', twist: 8, head: -3, lean: 2 },
    { t: 0.78, armNear: [86, 8, -2], hands: 'point', twist: 6, head: -2, lean: 1, hold: true },
    { t: 0.96, armNear: [74, 34, 8], hands: 'cup', twist: 0, head: -5, lean: -2, turn: 0.15 },
    { t: 1.12, armNear: [76, 30, 12], hands: 'cup', lean: -2, head: -5 },
    { t: 1.29, armNear: [70, 52, -28], hands: 'curl', lean: 1, head: 0 },
    { t: 1.46, armNear: [76, 30, 12], hands: 'cup', lean: -2, head: -5 },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/pull.js */
// actions/pull.js - grip a rope or handle ahead, sit back on the heels, haul the hands in to the chest.
(function (g) { (g.CharActions = g.CharActions || {}).pull = {
  channel: 'body', doc: 'grip something in front and haul back with the body weight', planted: 'none', travel: -0.2, face: 'angry',
  keys: [
    { t: 0.4, lean: 18, crouch: 0.2, armNear: [80, 10, 0], armFar: [80, 10, 0], hands: 'grip', footNear: [0.3, 0, 0], footFar: [-0.2, 0, 0] },
    { t: 1.2, x: -0.12, lean: -20, crouch: 0.3, bend: -4, head: 4, mouth: 'grit', armNear: [55, 95, 0], armFar: [55, 95, 0], hold: true },
    { t: 1.9, x: -0.2, lean: -24, crouch: 0.3, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/punchblock.js */
// actions/punchblock.js - a paired action (docs/PAIRS.md): A: punchblock(with=B). A play punch at the
// face; B's forearm meets the fist and B rocks back (more when lighter).
(function (g) {
  const s = a => Math.max(0.35, Math.min(2.2, +a.push || 1));
  const dp = a => Math.max(0.24, Math.min(0.42, 1.3 - a.drop)), shin = a => Math.sqrt(0.25 - dp(a) * dp(a)) - 0.5;   // v2: how low the pelvis is on the knees, and where the feet lie then
  (g.CharActions = g.CharActions || {}).punchblock = {
  pair: true, doc: 'a play punch at the face, blocked by the partner\'s forearm', gap: 0.7,
  a: {
    low: { pose: 'heels', lean: 40, head: 6, footNear: null },   // a child: get down to its height
    keys: [
      { t: 0.25, lean: -6, twist: -8, armNear: [25, 125, 0], armFar: [30, 110, 0], hands: 'fist' },
      { t: 0.42, lean: 12, twist: 6, handNear: ['partner.face', -0.3, 0], footNear: [0.3, 0, 0], high: { handNear: ['partner.front', -0.15, 0] } },
      { t: 0.55, lean: 9, handNear: ['partner.face', -0.35, -0.02], high: { handNear: ['partner.front', -0.15, 0] } },
      { t: 0.8, lean: 2, twist: 0, armNear: [25, 110, 0] },
      { t: 1.2, pose: 'stand', footNear: [0.12, 0, 0], hands: 'relaxed' },
    ] },
  b: {
    planted: 'none',
    keys: [
      { t: 0.28, lean: -3, handNear: ['face', 0.3, -0.1], hands: 'fist' },
      { t: 0.42, lean: -5, head: -6, x: 0, handNear: 'partner.hand' },
      { t: 0.55, lean: a => -5 - 5 * s(a), head: -8, x: a => -0.08 * s(a), handNear: 'partner.hand' },
      { t: 0.8, lean: -2, x: a => -0.1 * s(a), handNear: ['face', 0.35, -0.15] },
      { t: 1.2, pose: 'stand', x: a => -0.1 * s(a), hands: 'relaxed' },
    ] },
  // two v2 people: a big wind-up, the forearm catches the fist
  v2: {
    face: 0.6, arms: 0.94, kneel: 0.4,
    a: {
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.5 * a.drop, lean: a => a.drop > 0.75 ? 8 : 6 + 12 * a.drop },
      face: [{ from: 0, to: 0.62, browA: -0.9, browH: -0.4, mouth: 'grit' }, { from: 0.7, to: 1.6, smile: 0.8, mouth: 'smile', browH: 0.6 }],
      keys: [
        { t: 0.3, lean: -9, twist: -14, crouch: 0.1, armNear: [-32, 112, 0], armFar: [44, 104, 0], hands: 'fist' },
        { t: 0.46, lean: 11, twist: 10, handNear: 'partner.guard', armFar: [16, 118, 0] },
        { t: 0.62, lean: 9, twist: 8, handNear: 'partner.guard' },
        { t: 0.86, lean: 0, twist: 0, armNear: [30, 96, 0], armFar: [30, 96, 0] },
        { t: 1.25, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      low: { pose: a => a.drop > 0.6 ? 'heels:' + dp(a) : undefined, crouch: a => a.drop > 0.6 ? undefined : 0.45 * a.drop, lean: a => a.drop > 0.6 ? 6 : 4 + 10 * a.drop },   // a grown-up gets down to spar with a child
      face: [{ from: 0.2, to: 0.75, browA: -0.6, browH: -0.2, lid: 0.8, mouth: 'grit' }, { from: 0.8, to: 1.7, smile: 1, browH: 0.5, mouth: 'smile' }],
      keys: [
        { t: 0.16, low: { pose: undefined, crouch: a => a.drop > 0.6 ? 0.45 : 0.2 * a.drop, footNear: a => a.drop > 0.6 ? [-0.1, 0.03, 40] : undefined, footFar: a => a.drop > 0.6 ? [-0.18, 0.03, 40] : undefined } },   // the feet come off the ground on the way to the knees
        { t: 0.3, lean: -3, armNear: [24, 112, 0], armFar: [40, 96, 0], hands: 'fist' },
        { t: 0.44, lean: -4, head: -2, armNear: [22, 116, 0], armFar: [50, 96, 0], crouch: 0.04 },
        { t: 0.58, lean: -9, head: -4, armNear: [22, 116, 0], armFar: [46, 104, 0], crouch: 0.08 },
        { t: 0.86, lean: -2, armNear: [24, 104, 0], armFar: [50, 90, 0], crouch: 0 },
        { t: 1.05, low: { pose: undefined, crouch: a => a.drop > 0.6 ? 0.45 : 0, footNear: a => a.drop > 0.6 ? [shin(a) + 0.03, 0.03, 30] : undefined, footFar: a => a.drop > 0.6 ? [shin(a), 0.03, 30] : undefined } },
        { t: 1.25, pose: 'stand', hands: 'relaxed' },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);

/* actions/punchfall.js */
// actions/punchfall.js - a paired action (docs/PAIRS.md): A: punchfall(with=B). A cartoon punch to the
// chest; B is knocked back off the feet and lands on the back, staying down. Lighter partners fly further.
(function (g) {
  const s = a => Math.max(0.35, Math.min(2.2, +a.push || 1));
  const back = a => -Math.max(0.72 * s(a), 1.75 - (+a.legs || 1));   // v2: far enough that the feet land clear of the puncher
  (g.CharActions = g.CharActions || {}).punchfall = {
  pair: true, doc: 'a cartoon punch to the chest; the partner falls on the back and stays down', gap: 0.65,
  a: {
    low: { pose: 'heels', lean: 40, head: 6, footNear: null },   // a child: kneel, a bop on the nose
    keys: [
      { t: 0.25, lean: -6, twist: -8, armNear: [25, 125, 0], hands: 'fist' },
      { t: 0.42, lean: 14, twist: 6, handNear: ['partner.chest', 0.05, 0], footNear: [0.3, 0, 0], low: { handNear: 'partner.face' }, high: { handNear: ['partner.front', -0.15, 0] } },
      { t: 0.5, lean: 15, handNear: ['partner.chest', 0.05, 0], low: { handNear: 'partner.face' }, high: { handNear: ['partner.front', -0.15, 0] } },
      { t: 0.8, lean: 4, twist: 0, armNear: [20, 100, 0] },
      { t: 1.3, pose: 'stand', footNear: [0.12, 0, 0], hands: 'relaxed' },
    ] },
  b: {
    planted: 'none', end: 'hold', anticipation: 0, face: 'surprised',
    keys: [
      { t: 0.48, lean: 0, x: 0 },
      { t: 0.6, lean: a => -18 - 6 * s(a), head: -14, x: a => -0.2 * s(a), armNear: [70, 20, 0], armFar: [80, 20, 0], hands: 'open', mouth: 'o', footNear: a => [0.12 - 0.1 * s(a), 0.1, -10] },
      { t: 0.8, lean: -50, x: a => -0.45 * s(a), crouch: 0.35, footNear: a => [0.3, 0.3, -30], footFar: a => [-0.2 * s(a), 0, 0] },
      { t: 1.0, pose: 'lie', x: a => -0.6 * s(a), squash: [1.06, 0.94] },
      { t: 1.2, pose: 'lie', x: a => -0.6 * s(a), squash: [1, 1], mouth: null, hold: true },
    ] },
  // two v2 people: a cartoon wallop on the chest, the partner sails back and lands flat
  v2: {
    face: 0.5, arms: 0.92, hit: 1, kneel: 0.3, kneelB: 0,
    a: {
      upright: 22,
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.5 * a.drop, lean: a => a.drop > 0.75 ? 8 : 6 + 12 * a.drop },
      face: [{ from: 0, to: 0.62, browA: -0.9, browH: -0.4, mouth: 'grit' }, { from: 0.85, to: 2.2, mouth: 'o', eye: 'wide', browH: 1, lid: 1.2 }],
      keys: [
        { t: 0.34, lean: -10, twist: -16, crouch: 0.12, armNear: [-38, 112, 0], armFar: [48, 100, 0], hands: 'fist' },
        { t: 0.5, lean: 15, twist: 14, handNear: 'partner.ribs', armFar: [10, 118, 0], high: { lean: 24, head: -14 } },
        { t: 0.57, lean: 16, twist: 14, handNear: 'partner.ribs', high: { lean: 25, head: -14 } },
        { t: 0.86, lean: 6, twist: 0, armNear: [58, 40, 0], armFar: [22, 96, 0], high: { armNear: [24, 44, 0] } },
        { t: 1.35, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      planted: 'none', end: 'hold', anticipation: 0,
      face: [{ from: 0.48, to: 1.15, mouth: 'o', eye: 'wide', browH: 1, lid: 1.3 }, { from: 1.15, to: 9, browA: 0.4, browH: 0.4, lid: 0.7, mouth: 'worried', look: [0, 1] }],
      keys: [
        { t: 0.5, lean: 0, x: 0, footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0] },
        { t: 0.6, lean: a => -14 - 4 * s(a), head: 10, x: a => -0.16 * s(a), armNear: [-22, 40, 0], armFar: [-40, 30, 0], hands: 'open', footNear: [0.12, 0.06, -10], footFar: [-0.08, 0.02, 0] },
        { t: 0.8, lean: -48, head: 12, x: a => 0.66 * back(a), crouch: 0.35, armNear: [60, 14, 0], armFar: [84, 10, 0], footNear: a => [0.62 + 0.66 * back(a), 0.24, -36], footFar: a => [0.30 + 0.66 * back(a), 0.04, -8] },
        { t: 0.92, pose: 'lie', x: back, footNear: a => [0.96 + back(a), 0.1, 55], footFar: a => [0.88 + back(a), 0.08, 55], armNear: [96, 14, 0], armFar: [110, 14, 0] },
        { t: 1.04, pose: 'lie', x: back, squash: [1, 0.95], armNear: [100, 14, 0], armFar: [112, 14, 0] },
        { t: 1.2, pose: 'lie', x: back, squash: [1, 1], hands: 'relaxed', hold: true },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);

/* actions/push.js */
// actions/push.js - set both palms on a heavy thing ahead, dig the back foot in, lean on it and shove.
(function (g) { (g.CharActions = g.CharActions || {}).push = {
  channel: 'body', doc: 'lean into a heavy object in front and shove', wall: 0.95, planted: 'none', face: 'angry',
  keys: [
    { t: 0.22, lean: 6, crouch: 0.06, hands: 'open', footFar: [-0.3, 0.08, -12] },
    { t: 0.4, lean: 12, crouch: 0.12, handNear: 'wall', handFar: 'wall', hands: 'open', footFar: [-0.46, 0, 0] },
    { t: 1.2, x: 0.06, lean: 34, crouch: 0.25, head: -6, mouth: 'grit', hold: true },
    { t: 1.9, x: 0.12, lean: 38, crouch: 0.3, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/putdown.js */
(function (g) { (g.CharActions = g.CharActions || {}).putdown = {
  channel: 'body', doc: 'bend and set something on the ground', keys: [
    { t: 0.45, lean: -4, handNear: ['belly', 0.35, 0], handFar: ['belly', 0.35, 0], hands: 'grip' },
    { t: 1.0, lean: (a, B) => B.human ? 24 : 34, crouch: (a, B) => B.human ? 0.82 : 0.7, bend: (a, B) => B.human ? 8 : 14, head: 14, handNear: 'ground', handFar: ['ground', -0.05, 0] },
    { t: 1.4, hold: true, hands: 'open' },
    { t: 1.9, lean: 4, crouch: 0, bend: 0, handNear: ['chest', 0, -0.4], handFar: ['chest', 0, -0.4] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/ready.js */
// actions/ready.js - hold a long thing in front of the body with both hands, on guard. for = seconds.
(function (g) { (g.CharActions = g.CharActions || {}).ready = {
  channel: 'arms', contact: true, doc: 'hold the staff, sword, axe or broom ready with both hands (for = seconds; hands = 1 for one hand)', args: { for: 2, hands: 2 }, release: 0.5, loop: [0.6, 2.2], face: 'determined',
  depth: (t, a) => ({ two: 1, rod: { x: 0.30, y: -0.20 + 0.008 * Math.sin(t * 3.9), a: 24 + 1.6 * Math.sin(t * 3.9 - 0.8), hands: +a.hands } }),
  keys: [{ t: 0.4, lean: 5, head: -3 }, { t: 0.6, lean: 5, head: -3 }, { t: 1.4, lean: 6.5, head: -4 }, { t: 2.2, lean: 5, head: -3 }] }; })(typeof self !== 'undefined' ? self : this);

/* actions/salute.js */
// actions/salute.js - salute: elbow lifts, hand snaps to the brow, held, snapped down.
(function (g) { (g.CharActions = g.CharActions || {}).salute = {
  channel: 'arms', doc: 'salute: hand to brow, held, snapped down', contact: true, hold: 0.8, release: 0.2,
  keys: [
    { t: 0.22, armNear: [50, 100, 0], lean: -2, head: -2, bob: 0.01 },
    { t: 0.4, handNear: ['forehead', 0.0, -0.02], hands: 'open', lean: -4, head: -4, bob: 0.02 },
    { t: 0.55, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/scratchhead.js */
// actions/scratchhead.js - puzzled: scratch the top of the head, head tipped, a frown.
(function (g) { (g.CharActions = g.CharActions || {}).scratchhead = {
  channel: 'arms', depth: { top: 1 }, doc: 'scratch the top of the head, puzzled', contact: true, face: 'scared', release: 0.4,
  keys: [
    { t: 0.35, handNear: ['top', -0.15, -0.08], hands: { near: 'open' }, head: 10, lean: 3 },
    { t: 0.5, handNear: ['top', -0.02, -0.06] },
    { t: 0.65, handNear: ['top', -0.15, -0.08] },
    { t: 0.8, handNear: ['top', -0.02, -0.06] },
    { t: 1.0, handNear: ['top', -0.1, -0.08], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/shakehead.js */
// actions/shakehead.js - no: a quick small turn toward, then the face swings away and back with shrinking
// swings, chin a little down, shoulders countering the head; it eases out on a small last turn.
(function (g) { (g.CharActions = g.CharActions || {}).shakehead = {
  channel: 'arms', doc: 'no: head swings side to side (times = extra swings)', loop: [0.2, 0.37], args: { times: 1, for: 0 }, hold: 0.05, release: 0.3,
  keys: [
    { t: 0.08, head: 4, lean: -1, turn: 0.2 },
    { t: 0.2, turn: -0.85, head: 7, twist: 9 },
    { t: 0.37, turn: 0.8, head: 7, twist: -9 },
    { t: 0.53, turn: -0.55, head: 6, twist: 6 },
    { t: 0.68, turn: 0.2, head: 3, twist: -2 },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/shiver.js */
(function (g) { (g.CharActions = g.CharActions || {}).shiver = {
  channel: 'body', doc: 'hug the arms, trembling', face: 'scared', end: 'hold', loop: [0.5, 0.62], args: { times: 6, for: 0 },
  keys: [
    { t: 0.4, lean: 8, bend: 14, head: 10, crouch: 0.1, handNear: ['chest', 0.1, 0.1], handFar: ['chest', 0.1, -0.1], hands: 'grip' },
    { t: 0.5, lean: 10, bend: 16, head: 10, crouch: 0.12, squash: [1.01, 0.98], hold: true },
    { t: 0.56, lean: 6, bend: 12, crouch: 0.08, squash: [0.99, 1.01] },
    { t: 0.62, lean: 10, bend: 16, crouch: 0.12, squash: [1.01, 0.98] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/shove.js */
// actions/shove.js - a paired action (docs/PAIRS.md): A: shove(with=B). A playful two-handed shove to the
// chest; B staggers back. How far B goes grows with push (A's weight over B's): a child flies, a giant sways.
(function (g) {
  const s = a => Math.max(0.35, Math.min(2.2, +a.push || 1));   // the reaction scale
  const r = a => Math.min(1.1, s(a));   // v2: a few real steps, never a split
  (g.CharActions = g.CharActions || {}).shove = {
  pair: true, doc: 'shove the partner in the chest; they stagger back (further when lighter)', gap: 0.3,
  a: {
    low: { pose: 'heels', lean: 40, head: 6, footNear: null },   // a child: kneel, push the shoulders
    keys: [
      { t: 0.22, lean: -6, handNear: ['chest', 0.12, -0.05], handFar: ['chest', 0.1, 0.02], hands: 'open' },
      { t: 0.4, lean: 16, handNear: 'partner.chest', handFar: ['partner.chest', 0, 0.08], footNear: [0.35, 0, 0], low: { handNear: 'partner.shoulder', handFar: ['partner.shoulder', 0, 0.1] }, high: { handNear: 'partner.front', handFar: ['partner.front', 0, 0.1] } },
      { t: 0.55, lean: 20, handNear: 'partner.chest', handFar: ['partner.chest', 0, 0.08], low: { handNear: 'partner.shoulder', handFar: ['partner.shoulder', 0, 0.1] }, high: { handNear: 'partner.front', handFar: ['partner.front', 0, 0.1] } },
      { t: 0.75, lean: 8, armNear: [40, 30, 0], armFar: [45, 30, 0] },
      { t: 1.2, pose: 'stand', footNear: [0.12, 0, 0], hands: 'relaxed' },
    ] },
  b: {
    planted: 'none',
    keys: [
      { t: 0.4, lean: 0, x: 0 },
      { t: 0.55, lean: a => -10 - 6 * s(a), head: -10, x: a => -0.12 * s(a), armNear: [45, 30, 0], armFar: [55, 25, 0], hands: 'open', mouth: 'o' },
      { t: 0.72, lean: a => -8 - 5 * s(a), x: a => -0.3 * s(a), footFar: a => [-0.08 - 0.35 * s(a), 0.12, 0] },
      { t: 0.88, x: a => -0.42 * s(a), footFar: a => [-0.08 - 0.42 * s(a), 0, 0] },
      { t: 1.02, lean: a => -4 - 3 * s(a), x: a => -0.5 * s(a), footNear: a => [0.12 - 0.5 * s(a), 0.1, 0] },
      { t: 1.18, footNear: a => [0.12 - 0.55 * s(a), 0, 0], lean: 2, head: 0 },
      { t: 1.6, x: a => -0.55 * s(a), lean: 0, armNear: [0, 10, 0], armFar: [0, 10, 0], hands: 'relaxed', mouth: null },
    ] },
  // two v2 people: both palms flat on the chest, the partner staggers back in real steps
  v2: {
    face: 0.4, arms: 0.88, hit: 1, kneel: 0.3, kneelB: 0,
    a: {
      upright: 22,
      low: { pose: a => a.drop > 0.75 ? 'heels:' + Math.max(0.24, Math.min(0.5, 1.3 - a.drop)) : undefined, crouch: a => a.drop > 0.75 ? undefined : 0.5 * a.drop, lean: a => a.drop > 0.75 ? 14 : 8 + 14 * a.drop },
      face: [{ from: 0, to: 0.7, browA: -0.7, browH: -0.4, smile: 0.1 }, { from: 0.75, to: 1.9, smile: 0.9, browA: -0.4, mouth: 'smile' }],
      keys: [
        { t: 0.26, lean: -7, head: -2, crouch: 0.08, armNear: [18, 128, 0], armFar: [24, 122, 0], hands: 'open', low: { pose: undefined } },
        { t: 0.44, lean: 14, head: -6, handNear: 'partner.push', handFar: 'partner.push' },
        { t: 0.52, lean: 17, head: -8, handNear: 'partner.push', handFar: 'partner.push' },
        { t: 0.82, lean: 9, armNear: [70, 22, 0], armFar: [76, 18, 0], low: { armNear: [40, 22, 0], armFar: [44, 18, 0] } },
        { t: 1.3, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      planted: 'none',
      face: [{ from: 0.44, to: 1.35, mouth: 'o', eye: 'wide', browH: 1, lid: 1.25 }, { from: 1.45, to: 2.4, browA: -0.6, browH: -0.3, smile: -0.5, mouth: 'worried' }],
      keys: [
        { t: 0.44, lean: 0, x: 0, footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0] },
        { t: 0.52, lean: a => -9 - 4 * r(a), head: 8, x: a => -0.12 * r(a), armNear: [-18, 40, 0], armFar: [-34, 30, 0], hands: 'open', footNear: [0.12, 0, 0], footFar: a => [-0.08 - 0.07 * r(a), 0.06, 8] },
        { t: 0.68, lean: a => -10 - 4 * r(a), head: 6, x: a => -0.43 * r(a), armNear: [-46, 30, 0], armFar: [-62, 20, 0], footNear: [0.12, 0, 0], footFar: a => [-0.08 - 0.61 * r(a), 0.05, 0] },
        { t: 0.76, x: a => -0.55 * r(a), footNear: [0.12, 0, 0], footFar: a => [-0.08 - 0.64 * r(a), 0, 0] },
        { t: 0.8, x: a => -0.61 * r(a), crouch: 0.08, footNear: [0.12, 0, 0], footFar: a => [-0.08 - 0.64 * r(a), 0, 0] },
        { t: 0.88, lean: a => -5 - 3 * r(a), x: a => -0.70 * r(a), footNear: a => [0.12 - 0.07 * r(a), 0.07, 6], footFar: a => [-0.08 - 0.64 * r(a), 0, 0] },
        { t: 1.04, lean: 2, head: 0, x: a => -0.81 * r(a), armNear: [28, 46, 0], armFar: [40, 40, 0], footNear: a => [0.12 - 0.77 * r(a), 0.05, 0], footFar: a => [-0.08 - 0.64 * r(a), 0, 0] },
        { t: 1.12, x: a => -0.81 * r(a), crouch: 0.1, footNear: a => [0.12 - 0.80 * r(a), 0, 0], footFar: a => [-0.08 - 0.64 * r(a), 0, 0] },
        { t: 1.35, x: a => -0.72 * r(a), lean: 6, crouch: 0.04, armNear: [20, 40, 0], armFar: [24, 40, 0], hands: 'relaxed', footNear: a => [0.12 - 0.80 * r(a), 0, 0], footFar: a => [-0.08 - 0.64 * r(a), 0, 0] },
        { t: 1.7, x: a => -0.72 * r(a), lean: 0, crouch: 0, armNear: [0, 14, 0], armFar: [4, 14, 0], footNear: a => [0.12 - 0.80 * r(a), 0, 0], footFar: a => [-0.08 - 0.64 * r(a), 0, 0] },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);

/* actions/shrug.js */
// actions/shrug.js - "I don't know": elbows in, palms up and out, head tilts, a little lift.
(function (g) { (g.CharActions = g.CharActions || {}).shrug = {
  channel: 'arms', depth: { out: 0.9 }, doc: 'shrug, palms up', release: 0.4,
  keys: [
    { t: 0.25, armNear: [8, 95, -55], armFar: [4, 90, -55], hands: 'open', head: 10, lean: -3, bob: 0.04 },
    { t: 0.75, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/sigh.js */
(function (g) { (g.CharActions = g.CharActions || {}).sigh = {
  channel: 'body', doc: 'shoulders rise, then drop, head sinks', face: 'sad', settle: 0.6,
  keys: [
    { t: 0.6, lean: -4, bend: -6, head: -4, rise: 0.15, chest: 1.04, armNear: [6, 10, 0], armFar: [6, 10, 0] },
    { t: 0.9, hold: true },
    { t: 1.5, lean: 12, bend: 16, head: 22, neck: 8, rise: 0, crouch: 0.06, chest: 0.97, armNear: [-4, 5, 0], armFar: [-4, 5, 0], hold: true },
    { t: 2.0, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/skip.js */
// actions/skip.js - skip forward: step-hop on one foot, then the other, arms swinging.
(function (g) { (g.CharActions = g.CharActions || {}).skip = {
  channel: 'body', doc: 'skip forward happily (about 1.5 leg lengths)', travel: 1.5, face: 'happy', anticipation: 0,
  keys: [
    { t: 0.2, x: 0.2, y: 0.13, footNear: [0.5, 0.38, 15], footFar: [-0.05, 0.04, -25], armNear: [-35, 50, 0], armFar: [55, 55, 0] },
    { t: 0.38, x: 0.4, y: 0, footNear: [0.5, 0, 0], footFar: [0.15, 0.08, -10] },
    { t: 0.58, x: 0.75, y: 0.13, footFar: [1.0, 0.38, 15], footNear: [0.5, 0.04, -25], armNear: [55, 55, 0], armFar: [-35, 50, 0] },
    { t: 0.76, x: 0.95, y: 0, footFar: [1.0, 0, 0], footNear: [0.7, 0.08, -10] },
    { t: 0.96, x: 1.3, y: 0.13, footNear: [1.55, 0.38, 15], footFar: [1.0, 0.04, -25], armNear: [-35, 50, 0], armFar: [55, 55, 0] },
    { t: 1.08, x: 1.46, y: 0.02, footNear: [1.55, 0.02, 0], footFar: [1.39, 0.05, -8] },
    { t: 1.14, x: 1.5, y: 0, footNear: [1.55, 0, 0], footFar: [1.4, 0, 0], armNear: [7, 16, 10], armFar: [-9, 24, 4] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/slump.js */
// actions/slump.js - the shoulders give way: lean, round the back, head down, arms hang. Holds.
(function (g) { (g.CharActions = g.CharActions || {}).slump = {
  channel: 'body', doc: 'slump sadly and stay slumped', face: 'sad', end: 'hold', settle: 0.5,
  keys: [
    { t: 0.8, lean: 18, bend: 26, head: 26, neck: 16, crouch: 0.12, armNear: [-3, 4, 0], armFar: [-5, 4, 0], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/standup.js */
// actions/standup.js - stand up from sitting on the ground: lean forward, push off, rise.
(function (g) { (g.CharActions = g.CharActions || {}).standup = {
  channel: 'body', doc: 'stand up from sitting on the ground (after sit)', planted: 'none', anticipation: 0,
  keys: [
    { t: 0.25, pose: 'sit', hold: true },
    { t: 0.7, pose: 'squat', lean: 34, handNear: 'ground', hands: 'open' },
    { t: 1.3, stand: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/stepback.js */
// actions/stepback.js - a quick small step or two backwards (dist = leg lengths, default 0.5; negative =
// forward), still facing the same way. The stage uses it to close or open a short gap before and after
// a paired action instead of a whole walk (docs/PAIRS.md).
(function (g) { (g.CharActions = g.CharActions || {}).stepback = {
  channel: 'body', doc: 'a quick step or two backwards (negative dist: forwards), facing the same way', args: { dist: 0.5, v2: 0 }, planted: 'none', anticipation: 0, settle: 0, end: 'hold',
  keys: [
    { t: 0.14, x: a => -0.35 * a.dist, footFar: a => [-0.08 - 0.6 * a.dist, 0.08, 0] },
    { t: 0.28, x: a => -0.6 * a.dist, footFar: a => [-0.08 - a.dist, 0, 0] },
    { t: 0.42, x: a => -0.85 * a.dist, footNear: a => [0.12 - 0.6 * a.dist, 0.08, 0] },
    { t: 0.56, x: a => -a.dist, footNear: a => [0.12 - a.dist, 0, 0] },
  ],
  // v2 people: the planted foot is held while the other one travels, the knees give a little
  v2: { keys: [
    { t: 0.05, x: a => -0.02 * a.dist, footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0] },
    { t: 0.12, x: a => -0.12 * a.dist, crouch: 0.04, footNear: [0.12, 0, 0], footFar: a => [-0.08 - 0.08 * a.dist, 0.05, 6] },
    { t: 0.24, x: a => -0.4 * a.dist, crouch: 0.05, footNear: [0.12, 0, 0], footFar: a => [-0.08 - 0.97 * a.dist, 0.05, 0] },
    { t: 0.32, x: a => -0.55 * a.dist, footNear: [0.12, 0, 0], footFar: a => [-0.08 - a.dist, 0, 0] },
    { t: 0.38, x: a => -0.66 * a.dist, footNear: [0.12, 0, 0], footFar: a => [-0.08 - a.dist, 0, 0] },
    { t: 0.45, x: a => -0.78 * a.dist, crouch: 0.04, footNear: a => [0.12 - 0.08 * a.dist, 0.05, 6], footFar: a => [-0.08 - a.dist, 0, 0] },
    { t: 0.57, x: a => -0.94 * a.dist, crouch: 0.03, footNear: a => [0.12 - 0.97 * a.dist, 0.05, 0], footFar: a => [-0.08 - a.dist, 0, 0] },
    { t: 0.65, x: a => -a.dist, crouch: 0, footNear: a => [0.12 - a.dist, 0, 0], footFar: a => [-0.08 - a.dist, 0, 0] },
    { t: 0.72, x: a => -a.dist, footNear: a => [0.12 - a.dist, 0, 0], footFar: a => [-0.08 - a.dist, 0, 0] },
  ] } }; })(typeof self !== 'undefined' ? self : this);

/* actions/stepup.js */
// actions/stepup.js - step up onto a step in front (height in leg lengths) and stay on it.
(function (g) { (g.CharActions = g.CharActions || {}).stepup = {
  channel: 'body', doc: 'step up onto a step ahead (height = step height in leg lengths); stays up', args: { height: 0.25 },
  step: { ahead: 0.35, height: 0.25 }, end: 'hold',
  keys: [
    { t: 0.3, lean: 10, footNear: ['step', 0] },
    { t: 0.6, x: 0.45, y: 0.25, lean: 14, footFar: [-0.08, 0, -30], armNear: [-25, 30, 0], armFar: [30, 35, 0] },
    { t: 0.9, x: 0.55, y: 0.25, lean: 4, footFar: ['step', -0.2] },
    { t: 1.2, x: 0.55, y: 0.25, lean: -2, armNear: [7, 16, 10], armFar: [-9, 24, 4], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/stomp.js */
// actions/stomp.js - an angry stomp: lift the near foot, stamp it down, fists clenched.
(function (g) { (g.CharActions = g.CharActions || {}).stomp = {
  channel: 'body', doc: 'stamp a foot in anger', face: 'angry', planted: 'far',
  keys: [
    { t: 0.22, footNear: [0.2, 0.5, 15], crouch: 0.05, lean: -4, armNear: [20, 70, 0], armFar: [12, 75, 0], hands: 'fist' },
    { t: 0.34, footNear: [0.18, 0, 0], crouch: 0.22, lean: 10, bend: 8, head: 6, squash: [1.05, 0.95], hold: true },
    { t: 0.7, crouch: 0.05, lean: 4, squash: [1, 1] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/stumble.js */
// actions/stumble.js - catch a toe, pitch forward, two quick recovering steps, a wobble. One foot is always down:
// every key places the pelvis and both feet, and a foot that two keys leave in the same place is planted between them.
(function (g) { (g.CharActions = g.CharActions || {}).stumble = {
  channel: 'body', doc: 'catch a toe and recover in two quick steps (moves about 0.8 leg lengths)', planted: 'none', travel: 0.8, anticipation: 0,
  keys: [
    { t: 0.1, x: 0.07, lean: 8, hands: 'open', footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0] },
    { t: 0.22, x: 0.2, lean: 26, head: -8, crouch: 0.06, armNear: [70, 30, 0], armFar: [-40, 50, 0], mouth: 'o', footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0] },   // the toe catches
    { t: 0.26, x: 0.24, footNear: [0.12, 0, 0], footFar: [-0.05, 0.09, -20] },
    { t: 0.33, x: 0.33, lean: 34, crouch: 0.12, footNear: [0.12, 0, 0], footFar: [0.27, 0.16, -14] },
    { t: 0.4, x: 0.4, footNear: [0.12, 0, 0], footFar: [0.63, 0.15, -4] },
    { t: 0.45, x: 0.45, lean: 28, crouch: 0.22, squash: [1.03, 0.97], armNear: [30, 60, 0], armFar: [70, 30, 0], footNear: [0.12, 0, 0], footFar: [0.64, 0, 0] },   // first step
    { t: 0.5, x: 0.5, footNear: [0.13, 0.14, -12], footFar: [0.64, 0, 0] },
    { t: 0.57, x: 0.59, lean: 24, crouch: 0.14, footNear: [0.55, 0.17, -6], footFar: [0.64, 0, 0] },
    { t: 0.63, x: 0.66, footNear: [0.94, 0.15, 2], footFar: [0.64, 0, 0] },
    { t: 0.69, x: 0.74, lean: 12, crouch: 0.2, footNear: [0.98, 0, 0], footFar: [0.64, 0, 0] },   // second step
    { t: 0.9, x: 0.86, lean: -9, head: 2, crouch: 0.03, armNear: [55, 25, 0], armFar: [-35, 30, 0], squash: [1, 1], mouth: null, footNear: [0.98, 0, 0], footFar: [0.64, 0, 0] },
    { t: 1.12, x: 0.76, lean: 8, crouch: 0.07, armNear: [-10, 35, 0], armFar: [30, 30, 0], footNear: [0.98, 0, 0], footFar: [0.64, 0, 0] },
    { t: 1.24, x: 0.8, footNear: [0.98, 0, 0], footFar: [0.69, 0.08, 0] },
    { t: 1.36, x: 0.84, lean: -2, crouch: 0, armNear: [8, 18, 0], armFar: [-6, 24, 0], footNear: [0.98, 0, 0], footFar: [0.72, 0, 0] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/sweep.js */
// actions/sweep.js - sweep the floor with a broom (or any long stick) in both hands. for = seconds.
(function (g) { const P = 0.95;
  (g.CharActions = g.CharActions || {}).sweep = {
    channel: 'arms', contact: true, doc: 'sweep the floor with the broom, both hands on the stick (for = seconds)', args: { for: 2.85 }, release: 0.5, loop: [0.5, 0.5 + P],
    depth: t => { const q = ((t / P) % 1 + 1) % 1, push = q < 0.55, u = push ? q / 0.55 : (q - 0.55) / 0.45, e = 0.5 - 0.5 * Math.cos(Math.PI * u), s = push ? e : 1 - e; return { two: 1, rod: { x: 0.32, y: -0.24, a: 112 + 22 * s, floor: 0.42 + 0.30 * s, side: -0.34 + 0.40 * s, lift: push ? 0 : 0.045 * Math.sin(Math.PI * u), gap: 0.38 } }; },
    keys: [{ t: 0.3, lean: 9, head: 9 }, { t: 0.5, lean: 9, head: 9 }, { t: 0.5 + P / 2, lean: 12, head: 8 }, { t: 0.5 + P, lean: 9, head: 9 }] };
})(typeof self !== 'undefined' ? self : this);

/* actions/swing.js */
// actions/swing.js - a big swing with both hands: lift, strike down in front, hold, and back. The blow lands 0.72 s after the start of each swing, times the body's own pace (up to 1.2 s for the heavy and old).
(function (g) {
  const sm = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); }, mix = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
  const REST = [0.30, -0.18, 22], UP = [0.33, 0.10, -30], DOWN = [0.42, -0.24, 102], A = 0.2, L = 1.5;   // [forward, up, lean of the thing in degrees]
  const at = t => t < 0.52 ? mix(REST, UP, sm(t / 0.48)) : t < 0.72 ? mix(UP, DOWN, Math.pow((t - 0.52) / 0.2, 1.7)) : t < 1.02 ? mix(DOWN, [DOWN[0], DOWN[1], DOWN[2] - 5], Math.sin(Math.min(1, (t - 0.72) / 0.16) * Math.PI)) : mix(DOWN, REST, sm((t - 1.02) / 0.6));
  (g.CharActions = g.CharActions || {}).swing = {
    channel: 'arms', contact: true, doc: 'swing the sword, axe, hammer, scythe or stick with both hands (times = swings; hands = 1 for one hand; the blow lands after 0.7 to 1.2 s)', args: { times: 1, hands: 2 }, release: 0.45, loop: [A, A + L], face: 'determined',
    depth: (t, a, len) => { const n = Math.max(1, Math.round(+a.times || 1)), k = (len - 0.45) / (A + n * L), u = t / k, c = u < A + L ? u : A + ((u - A) % L), [x, y, r] = at(u > A + n * L ? 9 : c); return { two: 1, rod: { x, y, a: r, hands: +a.hands } }; },
    keys: [{ t: 0.2, lean: -2, head: -1 }, { t: 0.5, lean: -8, head: -5 }, { t: 0.72, lean: 17, head: 5 }, { t: 1.02, lean: 16, head: 4 }, { t: 1.5, lean: 0, head: 0 }, { t: 1.7, lean: -2, head: -1 }] };
})(typeof self !== 'undefined' ? self : this);

/* actions/tantrum.js */
// actions/tantrum.js - stamp hard, feet thrown high, fists hammering down, body slamming, face red.
(function (g) { (g.CharActions = g.CharActions || {}).tantrum = {
  channel: 'body', doc: 'stamp both feet in turn, fists shaking', face: 'angry', planted: 'none', loop: [0.25, 0.7], args: { times: 3, for: 0 },
  keys: [
    { t: 0.25, lean: -4, tilt: 6, crouch: 0.05, head: -8, footNear: [0.2, 0.9, 25], footFar: [-0.08, 0, 0], armNear: [150, 90, 0], armFar: [140, 90, 0], hands: 'fist', mouth: 'grit' },
    { t: 0.35, lean: 14, tilt: 0, crouch: 0.3, head: 6, footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0], armNear: [20, 40, 0], armFar: [15, 40, 0], squash: [1.04, 0.95] },
    { t: 0.6, lean: -4, tilt: -6, crouch: 0.05, head: -8, footNear: [0.12, 0, 0], footFar: [-0.02, 0.9, 25], armNear: [140, 90, 0], armFar: [150, 90, 0], squash: [1, 1] },
    { t: 0.7, lean: 14, tilt: 0, crouch: 0.3, head: 6, footNear: [0.12, 0, 0], footFar: [-0.08, 0, 0], armNear: [15, 40, 0], armFar: [20, 40, 0], squash: [1.04, 0.95] },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/think.js */
(function (g) { (g.CharActions = g.CharActions || {}).think = {
  channel: 'body', depth: { in: 0.8 }, doc: 'hand to chin, weight on one leg, head tilted', end: 'hold', planted: 'both',
  keys: [
    { t: 0.4, lean: -3, head: -4, tilt: 4, handNear: ['front', 0, -0.2] },
    { t: 0.9, tilt: 6, lean: 3, head: 8, handNear: ['chin', 0.02, -0.08], hands: 'relaxed', handFar: ['belly', 0.05, 0.1], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/throw.js */
// actions/throw.js - wind up back with the weight on the rear foot, step into it, whip the arm through and open the hand, follow through.
(function (g) { (g.CharActions = g.CharActions || {}).throw = {
  channel: 'body', doc: 'wind up and throw overarm', planted: 'none', anticipation: 0.6, settle: 1.2,
  keys: [
    { t: 0.5, lean: -16, twist: -30, crouch: 0.1, head: -4, footNear: [0.1, 0, 0], armNear: [170, 90, 0], armFar: [85, 15, 0], hands: 'grip' },
    { t: 0.68, lean: 8, twist: 5, crouch: 0.15, footNear: [0.4, 0.1, 0], armNear: [140, 40, 0], armFar: [60, 30, 0] },
    { t: 0.78, lean: 26, twist: 28, crouch: 0.18, head: 8, footNear: [0.45, 0, 0], armNear: [95, 0, 0], armFar: [-15, 40, 0], hands: 'open' },
    { t: 1.0, lean: 30, twist: 22, armNear: [20, 5, 0], armFar: [-10, 45, 0], hold: true },
    { t: 1.5, hold: true, lean: 16, twist: 0, armNear: [30, 10, 0] },
    { t: 1.75, lean: 6, crouch: 0.05, footNear: [0.25, 0.08, 0], armNear: [14, 14, 4], armFar: [-4, 22, 4] },
    { t: 1.95, lean: 0, crouch: 0, head: 0, footNear: [0.05, 0, 0], armNear: [7, 16, 10], armFar: [-9, 24, 4], hands: 'relaxed' },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/throwball.js */
// actions/throwball.js - one overarm throw of the football, baseball or basketball in `wear.hold`: the ball goes to the hand, leaves it at the front of the swing and flies off.
(function (g) {
  const END = 1.95, OUT = 0.83, LEN = 2.72;   // LEN: how long the whole throw lasts for an ordinary adult, with the settling
  (g.CharActions = g.CharActions || {}).throwball = {
    channel: 'body', doc: 'throw the ball in wear.hold overarm; it leaves the hand and flies off (without a ball the arm only mimes it)', planted: 'none', anticipation: 0.6, settle: 1.2, contact: true, face: 'determined',
    depth: (t, a, len) => { const k = Math.max(0.5, Math.min(2, len / LEN)); return { toss: { t, k, out: OUT * k, end: len - t } }; },
    keys: [
      { t: 0.5, lean: -14, twist: -30, crouch: 0.1, head: -4, footNear: [0.1, 0, 0], armNear: [168, 88, 0], armFar: [82, 12, 0], hands: 'grip' },
      { t: 0.68, lean: 6, twist: 5, crouch: 0.15, footNear: [0.4, 0.1, 0], armNear: [146, 46, 0], armFar: [60, 30, 0] },
      { t: 0.80, lean: 22, twist: 28, crouch: 0.18, head: 6, footNear: [0.45, 0, 0], armNear: [102, 2, 0], armFar: [-15, 40, 0], hands: 'open' },
      { t: 1.0, lean: 28, twist: 22, armNear: [24, 5, 0], armFar: [-10, 45, 0], hold: true },
      { t: 1.45, hold: true, lean: 14, twist: 0, armNear: [30, 10, 0] },
      { t: 1.72, lean: 6, crouch: 0.05, footNear: [0.25, 0.08, 0], armNear: [14, 14, 4], armFar: [-4, 22, 4] },
      { t: END, lean: 0, crouch: 0, head: 0, footNear: [0.05, 0, 0], armNear: [7, 16, 10], armFar: [-9, 24, 4], hands: 'relaxed' },
    ] };
})(typeof self !== 'undefined' ? self : this);

/* actions/throwto.js */
// actions/throwto.js - a paired action with a prop (docs/PAIRS.md, docs/PROPS.md):
// A: throwto(with=B, prop=ball). A throws underarm at the key marked release; the prop flies on an arc;
// B reaches with both hands and catches it at the key marked catch.
(function (g) { (g.CharActions = g.CharActions || {}).throwto = {
  pair: true, doc: 'throw a held prop to the partner, who catches it', gap: 4, args: { prop: '' },
  a: {
    keys: [
      { t: 0.35, lean: -8, crouch: 0.15, armNear: [-40, 20, 0], hands: 'grip' },
      { t: 0.6, lean: 10, crouch: 0.05, armNear: [100, 10, 0], hands: 'open', release: true },
      { t: 0.8, lean: 6, armNear: [120, 15, 0] },
      { t: 1.4, pose: 'stand', hands: 'relaxed' },
    ] },
  b: {
    keys: [
      { t: 0.5, lean: -2, handNear: ['front', -0.1, 0.25], handFar: ['front', -0.1, 0.3], hands: 'open' },
      { t: 1.15, lean: -4, handNear: ['front', -0.15, 0.2], handFar: ['front', -0.15, 0.25], hands: 'grip', catch: true },
      { t: 1.3, lean: -8, crouch: 0.1, handNear: ['chest', 0.3, -0.05], handFar: ['chest', 0.28, -0.02] },
      { t: 1.8, pose: 'stand' },
    ] },
  // two v2 people: an underarm swing with follow-through; the catcher watches it in, takes it with both hands and gives with the weight
  v2: {
    face: 0.6, apart: 4.4,
    a: {
      face: [{ from: 0, to: 0.7, browH: 0.3, smile: 0.4 }, { from: 0.75, to: 2.2, smile: 1, browH: 0.5, mouth: 'smile' }],
      keys: [
        { t: 0.38, lean: 9, crouch: 0.16, armNear: [-46, 12, 0], hands: { near: 'grip', far: 'relaxed' } },
        { t: 0.6, lean: -2, crouch: 0.02, armNear: [84, 14, 0], hands: 'open', release: true },
        { t: 0.76, lean: -5, head: -3, armNear: [126, 16, 0] },
        { t: 1.05, lean: -2, armNear: [104, 34, 0] },
        { t: 1.6, pose: 'stand', hands: 'relaxed' },
      ] },
    b: {
      face: [{ from: 0.2, to: 1.1, browH: 0.7, lid: 1.15, mouth: 'o' }, { from: 1.2, to: 2.6, smile: 1, browH: 0.6, mouth: 'open', eye: 'happy' }],
      keys: [
        { t: 0.5, lean: 3, crouch: 0.08, armNear: [40, 58, 0], armFar: [46, 54, 0], hands: 'open' },
        { t: 1.0, lean: 2, crouch: 0.04, handNear: ['front', -0.12, 0.2], handFar: ['front', -0.12, 0.2], hands: 'open' },
        { t: 1.15, lean: 0, handNear: ['front', -0.12, 0.2], handFar: ['front', -0.12, 0.2], hands: 'grip', catch: true },
        { t: 1.32, lean: -4, crouch: 0.12, handNear: ['front', -0.02, 0.04], handFar: ['front', -0.02, 0.04] },
        { t: 1.9, pose: 'stand', armNear: [25, 75, -6] },
      ] },
  },
}; })(typeof self !== 'undefined' ? self : this);

/* actions/thumbsup.js */
// actions/thumbsup.js - fist thrust forward with the thumb up, a nod and a grin, held.
(function (g) { (g.CharActions = g.CharActions || {}).thumbsup = {
  channel: 'arms', doc: 'thumbs up with a nod', face: 'happy', hold: 0.9, release: 0.4,
  keys: [
    { t: 0.25, armNear: [35, 100, 0], head: -3, lean: -2 },
    { t: 0.5, handNear: ['chest', 0.55, 0.3], hands: { near: 'thumb' }, head: 8, lean: 3 },
    { t: 0.62, handNear: ['chest', 0.6, 0.32], head: -3, lean: 1 },
    { t: 0.8, head: -2, hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/tripfall.js */
(function (g) { (g.CharActions = g.CharActions || {}).tripfall = {
  channel: 'body', doc: 'trip forward and fall flat, staying down', face: 'scared', planted: 'none', end: 'hold', travel: 1.0, anticipation: 0,
  keys: [
    { t: 0.15, x: 0.1, lean: 18, footNear: [0.25, 0.12, -25], armNear: [50, 30, 0], armFar: [45, 30, 0], hands: 'open', mouth: 'o' },
    { t: 0.4, x: 0.4, lean: 50, crouch: 0.3, footNear: [0.3, 0.1, 0], armNear: [110, 10, 0], armFar: [105, 10, 0] },
    { t: 0.7, x: 0.8, lean: 85, crouch: 0.75, footNear: [-0.6, 0.22, 50], footFar: [-0.75, 0.15, 50], handNear: 'ground', handFar: 'ground' },
    { t: 0.95, x: 1.0, y: -0.36, lean: 87, crouch: 1, head: -24, footNear: [-0.93, 0.02, 62], footFar: [-0.97, 0.02, 62], handNear: ['ground', 0.2, 0], handFar: ['ground', 0.32, 0], mouth: null },
    { t: 1.05, x: 1.02, y: -0.33, lean: 85, crouch: 1, head: -20, footNear: [-0.93, 0.02, 62], footFar: [-0.97, 0.02, 62], handNear: ['ground', 0.2, 0], handFar: ['ground', 0.32, 0] },
    { t: 1.2, x: 1.02, y: -0.37, lean: 88, crouch: 1, head: -26, footNear: [-0.93, 0.02, 62], footFar: [-0.97, 0.02, 62], handNear: ['ground', 0.2, 0], handFar: ['ground', 0.32, 0], hold: true },
  ] }; })(typeof self !== 'undefined' ? self : this);

/* actions/yawn.js */
(function (g) { (g.CharActions = g.CharActions || {}).yawn = {
  channel: 'body', depth: { in: 0.6 }, doc: 'big yawn with a two-arm stretch', keys: [
    { t: 0.35, lean: -4, head: 4, armNear: [30, 40, 0], armFar: [30, 40, 0] },
    { t: 0.9, lean: -10, bend: -10, head: -22, chest: 1.06, rise: 0.3, mouth: 'o', handNear: ['up', 0, 0], handFar: ['up', 0, 0], hold: true },
    { t: 1.8, hold: true },
    { t: 2.4, lean: 3, bend: 6, head: 8, chest: 0.97, rise: 0, mouth: null, armNear: [10, 20, 0], armFar: [10, 20, 0] },
  ] }; })(typeof self !== 'undefined' ? self : this);
