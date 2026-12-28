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
