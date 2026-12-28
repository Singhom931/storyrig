/* CharAI human renderer modules 1/4 from c9d07f2164db328e68bba929c2d8cb22748a74f3; keep order and source headers. */

/* src-human/1-svg.js */
// Writes SVG text through the few canvas calls the drawing code uses.
const F1 = v => { const r = Math.round(v * 10) / 10; return Object.is(r, -0) ? 0 : r; };
class SvgPath {
  constructor() { this.d = ''; this.bb = null; }
  moveTo(x, y) { this.d += 'M' + F1(x) + ' ' + F1(y); } lineTo(x, y) { this.d += 'L' + F1(x) + ' ' + F1(y); } closePath() { this.d += 'Z'; }
  bezierCurveTo(a, b, c, e, x, y) { this.d += 'C' + F1(a) + ' ' + F1(b) + ' ' + F1(c) + ' ' + F1(e) + ' ' + F1(x) + ' ' + F1(y); }
  rect(x, y, w, h) { this.d += `M${F1(x)} ${F1(y)}h${F1(w)}v${F1(h)}h${F1(-w)}Z`; }
  arc(x, y, r) { this.ellipse(x, y, r, r, 0); }
  ellipse(x, y, a, b, r) { const c = Math.cos(r) * a, s = Math.sin(r) * a, R = F1(r * 180 / Math.PI), e = `A${F1(a)} ${F1(b)} ${R} 1 1 `; this.d += `M${F1(x + c)} ${F1(y + s)}${e}${F1(x - c)} ${F1(y - s)}${e}${F1(x + c)} ${F1(y + s)}Z`; }
  addPath(p) { this.d += p.d; }
}
class SvgCtx {
  constructor(prefix = 'c') { this.pre = prefix; this.n = 0; this.reset(); }
  reset() { this.o = []; this.n = 0; this.st = []; this.s = { fillStyle: '#000', strokeStyle: '#000', lineWidth: 1, globalAlpha: 1, globalCompositeOperation: 'source-over', open: 0 }; }
  id() { return this.pre + (this.n++); }
  save() { this.st.push(this.s); this.s = { ...this.s, open: 0 }; }
  restore() { if (this.s.open) this.o.push('</g>'.repeat(this.s.open)); this.s = this.st.pop(); }
  grp(a) { this.o.push('<g ' + a + '>'); this.s.open++; }
  translate(x, y) { this.grp(`transform="translate(${F1(x)} ${F1(y)})"`); } scale(x, y) { this.grp(`transform="scale(${x.toFixed(4)} ${y.toFixed(4)})"`); } rotate(a) { this.grp(`transform="rotate(${(a * 180 / Math.PI).toFixed(2)})"`); }
  clip(p, rule) { const i = this.id(); this.o.push(`<clipPath id="${i}"><path d="${p.d}"${rule === 'evenodd' ? ' clip-rule="evenodd"' : ''}/></clipPath>`); this.grp(`clip-path="url(#${i})"`); }
  op() { return (this.s.globalAlpha < 1 ? ` opacity="${this.s.globalAlpha.toFixed(2)}"` : '') + (this.s.globalCompositeOperation === 'multiply' ? ' style="mix-blend-mode:multiply"' : ''); }
  paint(v) { if (typeof v === 'string') return v; const i = this.id(); this.o.push(v.kind === 'l' ? `<linearGradient id="${i}" gradientUnits="userSpaceOnUse" x1="${F1(v.a[0])}" y1="${F1(v.a[1])}" x2="${F1(v.a[2])}" y2="${F1(v.a[3])}">` : `<radialGradient id="${i}" gradientUnits="userSpaceOnUse" cx="${F1(v.a[3])}" cy="${F1(v.a[4])}" r="${F1(v.a[5])}">`, ...v.stops.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`), v.kind === 'l' ? '</linearGradient>' : '</radialGradient>'); return `url(#${i})`; }
  createLinearGradient(...a) { return { kind: 'l', a, stops: [], addColorStop(o, c) { this.stops.push([o, c]); } }; } createRadialGradient(...a) { return { kind: 'r', a, stops: [], addColorStop(o, c) { this.stops.push([o, c]); } }; }
  fill(p) { const f = this.paint(this.s.fillStyle); this.o.push(`<path d="${p.d}" fill="${f}"${this.op()}/>`); }
  fillRect(x, y, w, h) { const f = this.paint(this.s.fillStyle); this.o.push(`<rect x="${F1(x)}" y="${F1(y)}" width="${F1(w)}" height="${F1(h)}" fill="${f}"${this.op()}/>`); }
  stroke(p) { this.o.push(`<path d="${p.d}" fill="none" stroke="${this.s.strokeStyle}" stroke-width="${F1(this.s.lineWidth)}" stroke-linejoin="round" stroke-linecap="round"${this.op()}/>`); }
  toString() { return this.o.join(''); }
}
for (const k of ['fillStyle', 'strokeStyle', 'lineWidth', 'globalAlpha', 'globalCompositeOperation', 'lineJoin', 'lineCap', 'filter']) Object.defineProperty(SvgCtx.prototype, k, { get() { return this.s[k]; }, set(v) { this.s[k] = v; } });
const clear = c => /rgba\([^)]*,\s*0\)$/.test(c || '');
// same result as kit.js form(): merged ink, fill, then shade and rim as "the form minus itself moved"
function svgForm(paths, o) {
  const lw = o.lw === undefined ? 3.4 : o.lw, s = o.sh === undefined ? 16 : o.sh, d = paths.map(p => `<path d="${p.d}"/>`).join(''), id = g.id(), P = [], q = LX;
  if (o.shade && s) P.push([o.shade, s * q, -s * 0.55, s * 0.12, 1]); if (o.shade2 && s) P.push([o.shade2, s * 0.42 * q, -s * 0.3, s * 0.3, 0.75]); if (o.rim) P.push([o.rim, -(o.rw || 3.4) * q, (o.rw || 3.4) * 0.55, 0.5, 1]);
  const ghost = clear(o.fill); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const p of paths) if (p.bb) { x0 = Math.min(x0, p.bb[0]); y0 = Math.min(y0, p.bb[1]); x1 = Math.max(x1, p.bb[2]); y1 = Math.max(y1, p.bb[3]); }
  let f = ''; if (P.length) f = `<filter id="${id}f" filterUnits="userSpaceOnUse" x="${F1(x0 - 2)}" y="${F1(y0 - 2)}" width="${F1(x1 - x0 + 4)}" height="${F1(y1 - y0 + 4)}" color-interpolation-filters="sRGB">` + P.map(([c, dx, dy, b, a], i) => `<feOffset in="SourceAlpha" dx="${F1(dx)}" dy="${F1(dy)}" result="o${i}"/>` + (b >= 0.3 ? `<feGaussianBlur in="o${i}" stdDeviation="${F1(b)}" result="o${i}"/>` : '') + `<feComposite in="SourceAlpha" in2="o${i}" operator="out" result="m${i}"/><feFlood flood-color="${c}" flood-opacity="${a}"/><feComposite in2="m${i}" operator="in" result="p${i}"/>`).join('') + `<feMerge>${ghost ? '' : '<feMergeNode in="SourceGraphic"/>'}${P.map((_, i) => `<feMergeNode in="p${i}"/>`).join('')}</feMerge></filter>`;
  g.o.push(`<defs>${f}<g id="${id}">${d}</g></defs>`);
  if (lw) g.o.push(`<g fill="none" stroke="${o.ink || INK}" stroke-linejoin="round" stroke-linecap="round"${g.op()}><use href="#${id}" stroke-width="${F1(lw * 1.25)}"/><use href="#${id}" x="${F1(-lw * 0.42 * q)}" y="${F1(lw * 0.42)}" stroke-width="${F1(lw * 1.5)}"/></g>`);
  g.o.push(`<use href="#${id}" fill="${ghost ? '#000' : o.fill}"${P.length ? ` filter="url(#${id}f)"` : ''}${g.op()}/>`);
}
const Path2D = SvgPath, form = (P, o) => svgForm(AM_RAYS ? amFurred(P) : P, o);


/* src-human/2-kit.js */
// Curves, tapering lines, a head on a ball and the eye.
// ---------- maths
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, u) => a + (b - a) * u, D = Math.PI / 180;
const smooth = u => { u = clamp(u); return u * u * (3 - 2 * u); };
// ---------- drawing kit
// smooth closed (or open) curve through points; a third value of 1 makes a sharp corner
const box = (P, x, y, q = 0) => { const b = P.bb || (P.bb = [1e9, 1e9, -1e9, -1e9]); b[0] = Math.min(b[0], x - q); b[1] = Math.min(b[1], y - q); b[2] = Math.max(b[2], x + q); b[3] = Math.max(b[3], y + q); };
function curve(p, closed = true) {
  const P = new Path2D(), n = p.length, at = i => closed ? p[(i + n) % n] : p[clamp(i, 0, n - 1)];
  P.moveTo(p[0][0], p[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2), k = 1 / 6;
    const t1 = b[2] ? [0, 0] : [(c[0] - a[0]) * k, (c[1] - a[1]) * k], t2 = c[2] ? [0, 0] : [(d[0] - b[0]) * k, (d[1] - b[1]) * k];
    box(P, b[0], b[1]); box(P, c[0], c[1]); box(P, b[0] + t1[0], b[1] + t1[1]); box(P, c[0] - t2[0], c[1] - t2[1]);
    P.bezierCurveTo(b[0] + t1[0], b[1] + t1[1], c[0] - t2[0], c[1] - t2[1], c[0], c[1]);
  }
  if (closed) P.closePath();
  return P;
}
function sample(p, n) {   // points on an open Catmull-Rom curve; carries any number of values per point (x, y, radius)
  const r = [], m = p.length - 1;
  for (let i = 0; i <= n; i++) {
    const s = i / n * m, j = Math.min(m - 1, Math.floor(s)), u = s - j, a = p[Math.max(0, j - 1)], b = p[j], c = p[j + 1], d = p[Math.min(m, j + 2)];
    r.push(b.map((_, k) => 0.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3)));
  }
  return r;
}
function tube(p, n = 46) { const P = new Path2D(); for (const [x, y, r] of sample(p, n)) { box(P, x, y, Math.abs(r)); P.moveTo(x + Math.abs(r), y); P.arc(x, y, Math.max(0.1, Math.abs(r)), 0, 7); } return P; }
const ell = (x, y, a, b, r = 0) => { const P = new Path2D(); P.ellipse(x, y, a, b, r, 0, 7); box(P, x, y, Math.max(a, b)); return P; };

// a single drawn line that swells in the middle and tapers at both ends
function stroke(p, w, col, taper = 0) {
  const s = sample(p, 26), n = s.length - 1, L = [], R = [];
  s.forEach((q, i) => { const a = s[Math.max(0, i - 1)], b = s[Math.min(n, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = i / n;
    const k = w / 2 * (taper + (1 - taper) * Math.sin(Math.PI * clamp(u, 0.02, 0.98)) ** 0.7), nx = -(b[1] - a[1]) / d * k, ny = (b[0] - a[0]) / d * k; L.push([q[0] + nx, q[1] + ny]); R.unshift([q[0] - nx, q[1] - ny]); });
  g.fillStyle = col; const P = new Path2D(); [...L, ...R].forEach((q, i) => i ? P.lineTo(q[0], q[1]) : P.moveTo(q[0], q[1])); P.closePath(); g.fill(P);
}

const INK = '#1b1a30';
// ---------- a head you can turn: features sit on a ball and are projected, so yaw and pitch move them in depth
function ball(yaw, pitch, R) {
  const s = Math.sin(pitch * D), c = Math.cos(pitch * D);
  return (lon, lat, r = 1) => { const a = (lon + yaw) * D, b = lat * D, y0 = r * Math.sin(b), z = r * Math.cos(b) * Math.cos(a);
    return [R * r * Math.cos(b) * Math.sin(a), -R * (y0 * c + z * s), z * c - y0 * s]; };
}

function eye(c, w, h, o) {   // o: blink 0..1, happy 0..1 (closing arc direction), look [x,y], wide, side (-1 left, 1 right)
  const [x, y] = c, b = clamp(o.blink), hp = o.happy || 0, H1 = h * (1 + 0.16 * (o.wide || 0));
  const shutM = lerp(0.42, -0.34, hp) * h, shutE = lerp(0.12, 0.30, hp) * h;
  const top = lerp(-H1, shutM, b), bot = lerp(h * 0.86, shutM + 0.5, b), end = lerp(0.1 * h, shutE, b);
  const oy = o.side * o.dir > 0 ? 1 : 1;
  const L = [x - w, y + end], R = [x + w, y + end];
  const up = [L, [x - w * 0.62, y + lerp(top * 0.8, lerp(end, top, 0.72), b)], [x, y + top], [x + w * 0.62, y + lerp(top * 0.8, lerp(end, top, 0.72), b)], R];
  if (b < 0.93) {
    const shape = curve([[L[0], L[1], 0], up[1], up[2], up[3], R, [x + w * 0.6, y + bot * 0.86], [x, y + bot], [x - w * 0.6, y + bot * 0.86]]);
    g.save(); g.fillStyle = '#fff6ea'; g.fill(shape); g.clip(shape);
    const ix = x + o.look[0] * w * 0.5, iy = y + o.look[1] * h * 0.34 - h * 0.02, iw = Math.max(w * 0.66, h * 0.44) * (o.iris || 1), ih = h * 0.8 * (o.iris || 1);
    const gr = g.createLinearGradient(0, iy - ih, 0, iy + ih); gr.addColorStop(0, o.c1 || '#1d2440'); gr.addColorStop(0.5, o.c2 || '#7a4526'); gr.addColorStop(1, o.c3 || '#e79a45');
    g.fillStyle = gr; g.fill(ell(ix, iy, iw, ih)); g.lineWidth = h * 0.07; g.strokeStyle = '#1a1730'; g.stroke(ell(ix, iy, iw * 0.97, ih * 0.97));
    const pu = o.pupil || 0.5; g.fillStyle = '#15122a'; g.fill(ell(ix, iy + ih * 0.02, iw * pu * (o.slit || 1), ih * pu * 1.05));
    g.fillStyle = 'rgba(60,40,90,.30)'; g.fill(curve([[x - w * 1.2, y - H1 * 1.3], [x + w * 1.2, y - H1 * 1.3], [x + w * 1.1, y + top * 0.42], [x, y + top * 0.62], [x - w * 1.1, y + top * 0.42]]));
    g.fillStyle = '#fffdf6'; g.fill(ell(ix + iw * 0.36, iy - ih * 0.42, iw * 0.27, ih * 0.24, -0.4)); g.globalAlpha = 0.8; g.fill(ell(ix - iw * 0.34, iy + ih * 0.42, iw * 0.13, ih * 0.12));
    g.restore();
    stroke([[x - w * 0.5, y + bot * 0.93], [x, y + bot * 1.03], [x + w * 0.55, y + bot * 0.92]], h * 0.05, 'rgba(110,50,70,.55)');
  }
  // upper lash line: heavy, tapering, with a flick at the outer end
  const s = o.side, tip = [x + s * w * 1.16, y + end - h * 0.10 * (1 - hp * b)];
  const pts = s > 0 ? [up[0], up[1], up[2], up[3], tip] : [tip, up[1], up[2], up[3], up[4]];
  stroke(pts, h * lerp(0.27, 0.17, b), INK, 0.12);
  if (b < 0.6 && !o.plain) stroke([[x - w * 0.7, y + top * 1.02 - h * 0.12], [x, y + top - h * 0.24], [x + w * 0.7, y + top * 1.02 - h * 0.12]], h * 0.05, 'rgba(120,60,80,.6)');
}

function rnd(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }


/* src-human/3-space.js */
// Drawing in space: limbs, hulls, lines on the body.
function limb(p, n) {   // one smooth outline down both sides, plus a ball at every joint
  const P = new Path2D(), S = sample(p, n), A = [], B = [];
  S.forEach((q, i) => { const r = Math.max(0.1, Math.abs(q[2])), u = S[Math.max(0, i - 1)], v = S[Math.min(S.length - 1, i + 1)], dx = v[0] - u[0], dy = v[1] - u[1], d = Math.hypot(dx, dy); if (d < 0.05) return; const m = Math.atan2(dy, dx), k = Math.acos(clamp((Math.abs(u[2]) - Math.abs(v[2])) / d, -0.95, 0.95)); A.push([q[0] + r * Math.cos(m - k), q[1] + r * Math.sin(m - k)]); B.push([q[0] + r * Math.cos(m + k), q[1] + r * Math.sin(m + k)]); box(P, q[0], q[1], r); });
  if (A.length > 1) { [...A, ...B.reverse()].forEach((v, i) => i ? P.lineTo(v[0], v[1]) : P.moveTo(v[0], v[1])); P.closePath(); }
  for (const q of p) { const r = Math.max(0.1, Math.abs(q[2])); P.moveTo(q[0] + r, q[1]); P.arc(q[0], q[1], r, 0, 7); box(P, q[0], q[1], r); }
  return P;
}
const sw = (pts, n = 24) => limb(pts.map(p => { const q = pj(p); return [q[0], q[1], p[3] * cam.s]; }), Math.max(8, Math.round(n * 0.8)));      // a limb: balls swept along a curve in space
const at3 = (a, b, u) => a.map((v, i) => lerp(v, b[i], u)), add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k), sub = (a, b) => a.map((v, i) => v - b[i]), len = a => Math.hypot(...a), nrm = a => { const l = len(a) || 1; return a.map(v => v / l); };
const pt = p => { const q = pj(p); return [q[0], q[1]]; }, ln = (pts, w, c, tp = 0.1) => stroke(pts.map(pt), w * LW() / 2.7, c, tp);
const arcm = (p, r, a0, a1, w, c) => { const q = pj(p), R = r * cam.s; stroke([0, 0.33, 0.66, 1].map(u => { const a = lerp(a0, a1, u) * D; return [q[0] + R * Math.cos(a), q[1] + R * Math.sin(a)]; }), w * LW() / 2.7, c, 0.05); };
// outline of many balls pulled tight, for the chest and the shorts
function wrap(balls) {
  const P = []; for (const b of balls) { const q = pj(b), r = b[3] * cam.s, N = r > 60 ? 44 : 24; for (let i = 0; i < N; i++) P.push([q[0] + r * Math.cos(i * 2 * Math.PI / N), q[1] + r * Math.sin(i * 2 * Math.PI / N)]); }
  P.sort((a, b) => a[0] - b[0] || a[1] - b[1]); const x = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), half = A => { const h = []; for (const p of A) { while (h.length > 1 && x(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; };
  const hull = [...half(P), ...half(P.slice().reverse())], R = new Path2D(); hull.forEach((p, i) => { box(R, p[0], p[1]); i ? R.lineTo(p[0], p[1]) : R.moveTo(p[0], p[1]); }); R.closePath(); return R;
}


/* src-human/4-gait.js */
// The natural walk and run (concept/stride.js) as a function of step phase, for any leg length. Same answer shape as CharGait.pose.
const Stride = { ANK: 0.08, HEEL: 0.05, BALL: 0.125 };
const G2 = (() => {
  const TAU = 2 * Math.PI, LEG = 0.84, cl = clamp;
  function pc(k, u) {   // smooth curve through keys that never overshoots one
    const n = k.length; if (u <= k[0][0]) return k[0][1]; if (u >= k[n - 1][0]) return k[n - 1][1];
    let i = 0; while (u > k[i + 1][0]) i++;
    const sl = j => (k[j + 1][1] - k[j][1]) / (k[j + 1][0] - k[j][0]), m = j => { if (j === 0) return sl(0); if (j === n - 1) return sl(n - 2); const a = sl(j - 1), b = sl(j); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
    const h = k[i + 1][0] - k[i][0], s = (u - k[i][0]) / h, s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * k[i][1] + (s3 - 2 * s2 + s) * h * m(i) + (3 * s2 - 2 * s3) * k[i + 1][1] + (s3 - s2) * h * m(i + 1);
  }
  const STANCE = [[[0, -21], [0.13, 0], [0.5, 0], [0.67, 7], [0.85, 28], [1, 57]], [[0, -7], [0.12, 0], [0.38, 0], [0.62, 14], [0.82, 34], [1, 60]]];
  const SWING = [[[0, 57], [0.1, 62], [0.28, 36], [0.5, 2], [0.75, -15], [1, -21]], [[0, 60], [0.14, 78], [0.36, 98], [0.58, 62], [0.82, 6], [1, -7]]];
  const two = (A, u, r) => lerp(pc(A[0], u), pc(A[1], u), r);
  // stride in leg lengths and cycles per second measured from the approved clip
  const presets = {
    walk: { stride: 1.60, cadence: 0.926, duty: 0.61, bounce: 0.045, lean: 0.044, armSwing: 0.5, elbowBend: 0.3, run: 0 },
    jog: { stride: 2.25, cadence: 1.24, duty: 0.43, bounce: 0.06, lean: 0.12, armSwing: 0.7, elbowBend: 1.35, run: 0.62 },
    run: { stride: 2.92, cadence: 1.43, duty: 0.32, bounce: 0.045, lean: 0.175, armSwing: 1, elbowBend: 1.05, run: 1 },
    sneak: { stride: 1.25, cadence: 0.55, duty: 0.66, run: 0.0, crouch: 0.07, lean: 0.30 },
  };
  const cache = new Map();
  function build(p, k) {
    const { L, hx, by, bx } = k, S = p.stride * L * Math.sqrt(p.speed), r = p.run || 0, d = p.duty, U = L / LEG, n0 = presets[p.kind] || presets.walk;
    const soft = p.toeOff / k.base.toeOff, up = p.toeUp / k.base.toeUp, bob = p.bounce / k.base.bounce, lift = Math.sqrt(Math.max(0.35, p.clear * (0.5 + 0.5 * p.kneeLift / k.base.kneeLift)));
    const F0 = S * d * lerp(0.375, 0.33, r) + p.stanceShift2 * L;               // where the flat ankle lands ahead of the hips
    const st = u => { let th = two(STANCE, u, r); th *= th > 0 ? cl(soft, 0.3, 1.25) : cl(up, 0, 1.6); const a = Math.abs(th) * D, c = Math.cos(a), n = Math.sin(a), h = -hx, A = by;
      return th <= 0 ? { x: F0 - h + h * c - A * n, y: h * n + A * c, th } : { x: F0 + bx - bx * c + A * n, y: bx * n + A * c, th }; };
    const T = 1 - d, e = 0.02, a = st(1), a1 = st(1 - e), b = st(0), b1 = st(e), H = (q0, v, q1, w, u) => { const u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * q0 + (u3 - 2 * u2 + u) * v * T + (3 * u2 - 2 * u3) * q1 + (u3 - u2) * w * T; };
    const vx = (a.x - a1.x) / (e * d), vy = (a.y - a1.y) / (e * d), wx = (b1.x - b.x) / (e * d), wy = (b1.y - b.y) / (e * d);
    const world = s => { if (s < d) return st(s / d); const u = (s - d) / T; return { x: H(a.x, vx, b.x + S, wx, u) + lerp(0.045, 0, r) * U * Math.sin(Math.PI * Math.pow(u, 1.5)) ** 2, y: Math.max(by * 0.8, H(a.y, vy, b.y, wy, u) + lerp(0.05, 0.21, r) * U * lift * Math.sin(Math.PI * Math.pow(u, lerp(0.62, 0.8, r))) ** 2), th: (q => q < 0 ? q * cl(up, 0, 1.6) : q * (u < 0.5 ? cl(soft, 0.4, 1.2) : 1))(two(SWING, u, r)) }; };
    const leg = s => { const w = world(s); return { x: w.x - s * S, y: w.y, th: w.th }; };   // relative to the hips
    const hipAt = q => { const w = TAU * q; return k.ah + (lerp(0.815 + 0.018 * bob * Math.cos(2 * (w - 0.31 * TAU)), 0.777 - 0.028 * bob * Math.cos(2 * (w - 0.16 * TAU)), r)) * U - p.crouch * L; };
    // where a leg would run out of reach the hips sink a little, smoothly
    const N = 96, need = []; for (let i = 0; i < N; i++) { const q = i / N; let m = 0; for (const o of [0, 0.5]) { const s = (q - o + 1) % 1, f = leg(s), M = L * 0.998, dx = f.x; m = Math.max(m, hipAt(q) - f.y - Math.sqrt(Math.max(0, M * M - dx * dx))); } need.push(m); }
    const W = 6, mx = need.map((_, i) => { let v = 0; for (let j = -W; j <= W; j++) v = Math.max(v, need[(i + j + N) % N]); return v; }), low = mx.map((_, i) => { let v = 0, c = 0; for (let j = -W; j <= W; j++) { const w = 1 + Math.cos(Math.PI * j / (W + 1)); v += w * mx[(i + j + N) % N]; c += w; } return v / c; });
    const sink = q => { const f = (((q % 1) + 1) % 1) * N, i = Math.floor(f); return lerp(low[i % N], low[(i + 1) % N], f - i); };
    return { S, r, leg, root: q => hipAt(q) - sink(q) };
  }
  function pose(params, phase, ch, base) {
    const p = Object.assign({ toeUp: 0.38, toeOff: 0.55, clear: 1, kneeLift: 0.3, crouch: 0, stanceShift2: 0, twist: 1, speed: 1 }, params), pr = ch.proportions, L = pr.thigh + pr.shin;
    const k = { L, ah: pr.ankleHeight, by: pr.ankleHeight, hx: pr.heel[0], bx: pr.toe[0], base: params._base || { toeUp: p.toeUp, toeOff: p.toeOff, bounce: p.bounce || 0.045, kneeLift: p.kneeLift, armSwing: p.armSwing || 0.5, elbowBend: p.elbowBend || 0, lean: p.lean || 0 } };
    const key = [L, k.ah, k.hx, k.bx, p.stride, p.speed, p.run, p.duty, p.toeOff, p.toeUp, p.bounce, p.clear, p.kneeLift, p.crouch].map(v => Math.round((v || 0) * 1e5)).join(); let M = cache.get(key); if (!M) { if (cache.size > 300) cache.clear(); cache.set(key, M = build(p, k)); }
    const ph = phase - Math.floor(phase), w = TAU * ph, r = M.r, rx = ph * M.S, sw = cl(p.armSwing / k.base.armSwing, 0, 1.8), eb = p.elbowBend - k.base.elbowBend, legs = {}, arms = {};
    const lean = p.lean + lerp(0.8, 1.6, r) * D * Math.cos(2 * w);
    for (const [side, o, s] of [['near', 0, 1], ['far', 0.5, -1]]) { const f = M.leg((ph - o + 1) % 1), c = -Math.cos(w - 0.12) * s;
      legs[side] = { foot: [rx + f.x, f.y], footAngle: -f.th * D };
      arms[side] = { shoulder: (lerp(-3, -14, r) + lerp(21, 40, r) * sw * c) * D + lean + (p.armBias2 || 0), elbow: Math.max(0.05, (lerp(17, 94, r) + lerp(9, 12, r) * sw * c) * D + eb), wrist: 0.06 - 0.10 * c * (1 - r) }; }
    return { root: [rx, M.root(ph)], pelvisTilt: 0, spineLean: lean, chestTwist: lerp(6, 11, r) * D * p.twist * -Math.cos(w - 0.15) * 1.0, neck: -0.45 * lean, headTilt: -0.35 * lean + 1.2 * D * Math.cos(2 * w), legs, arms,
      face: { blink: 0, mouth: 'smile', eye: [0.3, 0], brow: 0.2 }, secondary: { hair: 0.1, hair2: 0.1, cloth: 0.05 }, meta: { stride: M.S, phase: ph, rate: p.cadence * Math.sqrt(p.speed), speed: M.S * p.cadence * Math.sqrt(p.speed) } };
  }
  return { presets, pose };
})();


/* src-human/5-wear.js */
// Colours, cloth, arms, legs and shoes.
let LX = 1, g = new SvgCtx(), C = {}, cam = { s: 560, x: 0, y: 0 }, sP = 0.58, cP = 0.8146, WEIGHT = 1;
const sT = Math.sin(6 * D), cT = Math.cos(6 * D);
// The body is turned toward the viewer by sliding depth sideways, so steps keep their full length and planted feet stay put.
// kF is how much of the forward direction still runs across the screen: 1 in the usual view, 0 when the person faces the camera.
let kF = 1, VW = 0;
const pj = p => [cam.x + (p[0] * kF - p[2] * sP) * cam.s, cam.y + (-p[1] * cT + p[2] * cP * sT) * cam.s, p[0] * sP + p[2] * cP];
const LW = () => 3.4 * WEIGHT;
const hex = c => { let h = c.replace('#', ''); if (h.length === 3) h = [...h].map(x => x + x).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); }, toHex = v => '#' + v.map(x => Math.round(clamp(x, 0, 255)).toString(16).padStart(2, '0')).join(''), mixC = (a, b, u) => { const p = hex(a), q = hex(b); return toHex(p.map((v, i) => lerp(v, q[i], u))); }, mulC = (a, k) => toHex(hex(a).map(v => v * k)), rgba = (c, a) => `rgba(${hex(c).join(',')},${a})`;
const lum = c => { const [r, q, b] = hex(c); return (0.3 * r + 0.59 * q + 0.11 * b) / 255; };
// one colour in, four out: fill, shade (cooler and darker), deep shade, warm rim
const fabric = c => Array.isArray(c) ? c : [c, mixC(mulC(c, 0.66), '#4a2a62', 0.26), mixC(mulC(c, 0.52), '#3a2060', 0.30), mixC(c, '#ffe6b4', 0.62)];
const skinOf = c => { const l = lum(c); return { skin: c, skinS: mixC(mulC(c, 0.72), '#8a3a56', 0.30), skinD: mixC(mulC(c, 0.55), '#5a2448', 0.30), rim: mixC(c, '#ffe2ab', l > 0.55 ? 0.72 : 0.55), nail: rgba(mixC(c, '#fff0e4', l > 0.5 ? 0.62 : 0.45), 0.85) }; };
const FOLD = 'rgba(40,24,60,.42)';
const cloth = (paths, c, o = {}) => form(paths, { fill: c[0], shade: c[1], shade2: c[2], sh: (o.sh || 0.045) * cam.s, rim: c[3] || '#ffe2ab', rw: (o.rw || 4.6) * WEIGHT, lw: LW(), ...o.x });
const R4 = (q, r) => [...q, r];
const ik3 = (a, b, l1, l2, pole) => { const d = sub(b, a), L0 = len(d), k = L0 > (l1 + l2) * 0.9995 ? L0 / ((l1 + l2) * 0.9995) : 1; l1 *= k; l2 *= k; const L = Math.max(L0, Math.abs(l1 - l2) + 1e-4), u = nrm(d), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), p = nrm(sub(pole, u.map(v => v * dot(pole, u)))); return a.map((v, i) => v + u[i] * x + p[i] * h); };
const hullOf = P => { P.sort((a, b) => a[0] - b[0] || a[1] - b[1]); const x = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), half = A => { const h = []; for (const p of A) { while (h.length > 1 && x(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; }, u = [...half(P), ...half(P.slice().reverse())], R = new Path2D(); u.forEach((p, i) => { box(R, p[0], p[1]); i ? R.lineTo(p[0], p[1]) : R.moveTo(p[0], p[1]); }); R.closePath(); return R; };
const disc = (p, d, r, n = 20) => { const u = nrm(d), a = nrm(cross(u, Math.abs(u[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), b = cross(u, a), o = []; for (let i = 0; i < n; i++) { const t = i * 2 * Math.PI / n; o.push(pt(p.map((v, k) => v + r * (Math.cos(t) * a[k] + Math.sin(t) * b[k])))); } return o; };
const rod = (p, q, r0, r1) => { const c = pj(p), R = r0 * cam.s, o = disc(q, sub(q, p), r1); for (let i = 0; i < 24; i++) o.push([c[0] + R * Math.cos(i * Math.PI / 12), c[1] + R * Math.sin(i * Math.PI / 12)]); return hullOf(o); };   // round at the joint, flat at the hem
const cyl = (p, q, r0, r1) => hullOf([...disc(p, sub(q, p), r0), ...disc(q, sub(q, p), r1)]);
const band = (p, d, hw, r, c, o = {}) => cloth([cyl(add(p, nrm(d), -hw), add(p, nrm(d), hw), r, r * (o.flare || 1.03))], c, { sh: 0.016, rw: 3, ...o });
const puff = (list, o) => form(list.map(([x, y, r]) => { const e = ell(x, y, r, r); e.bb = [x - r, y - r, x + r, y + r]; return e; }), o);
const clipTo = paths => { const c = new Path2D(); paths.forEach(p => c.addPath(p)); g.clip(c); };

// ---------- hands: the engine's finger curls become a pose of the locked hand
const HOPEN = { f: [[2, 8, 5], [3, 8, 5], [5, 10, 6], [8, 12, 8]], fan: 1.8, th: [[0.018, 0.022, 0.006], [0.044, 0.053, 0.010], [0.066, 0.077, 0.015], [0.086, 0.092, 0.018]], turn: 8, flex: 0 };
function handPose(v) {
  if (!v) return H3.relax;
  const mixF = (i, c) => c < 0.33 ? mixH(HOPEN.f[i], H3.relax.f[i], c / 0.33) : mixH(H3.relax.f[i], H3.fist.f[i], clamp((c - 0.33) / 1.3)), t = (v[1] + v[2]) / 2, th = t < 0.18 ? mixH(HOPEN.th, H3.relax.th, t / 0.18) : mixH(H3.relax.th, H3.fist.th, clamp((t - 0.18) / 0.58));
  return { f: [0, 1, 2, 3].map(i => mixF(i, (v[3 + 2 * i] + v[4 + 2 * i]) / 2)), fan: clamp(0.5 + v[11] * 9, 0.1, 2.6), th, turn: 8, flex: 2 };
}
function drawArm(a, i, B, o = {}) {   // bare arm and hand in one form
  if (B.mech) return gearArm(a, i, B, o);
  if (B.bare && !o.from) return bareArm(a, i, B);
  if (B.hole && !o.from) { let F; B.hole(i, () => { F = drawArm(a, i, Object.assign({}, B, { hole: null }), o); }); return F; }
  const t = B.arm, z = Math.sqrt(t), F = handFrame(a.hel || a.el, a.wr, i, { turn: a.hand.turn + (a.turn || 0), flex: a.hand.flex, dev: a.dev || 0 }), hd = hand3(F, a.hand, B.hand);
  const from = o.from || 0, all = [...(from >= 1 ? [] : from > 0 ? [sw([R4(at3(a.sh, a.el, from), 0.043 * t), R4(at3(a.sh, a.el, lerp(from, 1, 0.6)), 0.038 * t), R4(a.el, 0.037 * t)], 8)] : [sw([R4(a.sh, 0.050 * t), R4(at3(a.sh, a.el, 0.45), 0.045 * t), R4(at3(a.sh, a.el, 0.85), 0.038 * t), R4(a.el, 0.037 * t)], 14)]), from > 1 ? sw([R4(at3(a.el, a.wr, from - 1), 0.033 * t), R4(at3(a.el, a.wr, lerp(from - 1, 1, 0.5)), 0.029 * z), R4(a.wr, 0.0245 * z)], 8) : sw([R4(a.el, 0.037 * t), R4(at3(a.el, a.wr, 0.3), 0.039 * t), R4(at3(a.el, a.wr, 0.7), 0.030 * z), R4(a.wr, 0.0245 * z)], 14), ...hd.all];
  form(all, { fill: C.skin, lw: LW(), sh: 0 }); hd.details(); tint(all, 0.020); form(all, { fill: 'rgba(0,0,0,0)', lw: 0, sh: 0, rim: C.rim, rw: 3.4 * WEIGHT });
  if (B.glove) { const c = fabric(B.glove), old = C, d = nrm(sub(a.wr, a.el)); C = Object.assign({}, C, { skin: c[0], skinS: c[1], skinD: c[2], rim: c[3], nail: 'rgba(0,0,0,0)' }); form(hd.all, { fill: c[0], shade: c[1], sh: 0.012 * cam.s, rim: c[3], rw: 3, lw: LW() }); hd.details(); band(a.wr, d, 0.014 * B.hand, 0.0245 * z + 0.010, c, { sh: 0.01 }); C = old; }
  return F;
}
const VIEWD = [sP * cT, sT, cP * cT], TH0 = Math.asin(0.58), setView = v => { const a = lerp(TH0, Math.PI / 2, v); VW = v; sP = v ? Math.sin(a) : 0.58; cP = v ? Math.cos(a) : 0.8146; kF = v ? Math.cos(a) / Math.cos(TH0) : 1; VIEWD[0] = sP * cT; VIEWD[2] = cP * cT; }, opens = d => dot(nrm(d), VIEWD) > 0.06;
const HUGE = 'M-3000 -3000H3000V3000H-3000Z', poly = P => P.map((v, i) => (i ? 'L' : 'M') + F1(v[0]) + ' ' + F1(v[1])).join('') + 'Z';
const mouthClip = (p, d, r) => {   // hide what is still inside the tube: a box behind the opening, minus the opening itself
  const c = pj(p), e = pj(add(p, nrm(d), 0.1)), L = Math.hypot(e[0] - c[0], e[1] - c[1]) || 1, x = (e[0] - c[0]) / L, y = (e[1] - c[1]) / L, h = r * cam.s * 1.12, along = q => (q[0] - c[0]) * x + (q[1] - c[1]) * y, side = q => (q[1] - c[1]) * x - (q[0] - c[0]) * y;
  const back = disc(p, d, r, 28).filter(q => along(q) <= 0).sort((m, n) => side(m) - side(n)), at2 = (u, v) => [c[0] + x * u - y * v, c[1] + y * u + x * v];
  g.clip({ d: HUGE + poly([at2(0, h), at2(-h * 2.6, h), at2(-h * 2.6, -h), at2(0, -h), ...back]) }, 'evenodd'); };
const tint = (all, sh) => { g.save(); g.globalCompositeOperation = 'multiply'; form(all, { fill: 'rgba(255,255,255,0)', lw: 0, shade: '#cd9698', shade2: '#d8a8a4', sh: sh * cam.s }); g.restore(); };
// sleeve length: 0..1 = part of the upper arm, 1..2 = past the elbow toward the wrist
const sleeveP = (a, r, to) => { if (to > 1) { const e = at3(a.el, a.wr, to - 1); return [sw([R4(a.sh, r[0]), R4(at3(a.sh, a.el, 0.5), r[1]), R4(a.el, r[2])], 16), rod(a.el, e, r[2], r[3])]; } const e = at3(a.sh, a.el, to), d = nrm(sub(a.el, a.sh)); return [sw([R4(a.sh, r[0]), R4(add(a.sh, d, 0.02), r[0])], 4), rod(add(a.sh, d, 0.01), e, r[1], r[1] * 1.08)]; };

// ---------- legs. Feet are drawn at foot size k: the same shape, only larger or smaller
const sized = (k, fn) => { const o = cam; cam = { s: cam.s * k, x: cam.x, y: cam.y, k: 1 }; try { return fn(p => p.map(v => v / k)); } finally { cam = o; } };
const legIn = (l, q, k) => ({ hip: q(l.hip), knee: q(l.knee), ank: q(l.ank), foot: { ...l.foot, x: l.foot.x / k, y: l.foot.y / k, z: l.foot.z / k } });
function bareLeg(l0, i, t, k, from = 0) {   // thigh, shin and calf down into the locked foot
  // The foot's ankle-bone mark is made for the pure side view; this body is turned, so close marks are left out and the nails are set here.
  sized(k, q => { const l = legIn(l0, q, k), u = t / k, old = cam, z = cam.s > 480 ? cam.s / 480 : 1; if (z > 1) { g.save(); g.translate(cam.x, cam.y); g.scale(z, z); cam = { s: 480, x: 0, y: 0 }; }
    const K = l.knee, A = l.ank, S = v => at3(K, A, v), T = v => at3(l.hip, K, v), F = foot(l, i), all = [from > 1 ? sw([R4(S(from - 1), 0.040 * u), R4(S(lerp(from - 1, 1, 0.5)), lerp(0.036, 0.036 * u, 0.4)), R4(A, 0.033)], 10) : sw([R4(T(Math.max(0.25, from)), 0.082 * u), R4(T(0.7), 0.062 * u), R4(K, 0.054 * u), R4(S(0.4), 0.046 * u), R4(S(0.75), lerp(0.036, 0.036 * u, 0.4)), R4(A, 0.033)], 24), ...(from > 1.1 ? [] : [sw([R4(add(S(0.1), [-0.012, 0, 0]), 0.045 * u), R4(add(S(0.32), [-0.022, 0, 0]), 0.047 * u), R4(add(S(0.62), [-0.010, 0, 0]), 0.034)], 12)]), ...F.all];
    form(all, { fill: C.skin, lw: LW() / Math.max(1, z), sh: 0 }); F.details(all);
    for (const w of F.toes) { const n = pj(add(w.P[2], [w.r * 0.55, w.r * 0.45, 0])); g.fillStyle = C.nail; g.fill(ell(n[0], n[1], w.r * 0.46 * cam.s, w.r * 0.40 * cam.s)); }
    if (z > 1) { g.restore(); cam = old; } });
}
// an open sandal: the locked bare foot, a sole under it, a band over the instep and a strap to the toes
function chappal(l0, i, w, k) {
  sized(k, q => { const l = legIn(l0, q, k), P = footFrame(l, i), n = -Stride.ANK, c = fabric(w.color || '#7a4a2b'), strap = (L, b) => { const Q = L.map(pt); stroke(Q, b + 6, INK, 0.9); stroke(Q, b, c[0], 0.9); };
    flatSole(l, P, fabric(w.sole || mulC(c[0], 0.6)), 1.02, 0.014);
    strap([P.put(0.088, n + 0.052, 0), P.toe(0.120, n + 0.046, -0.006), P.toe(0.150, n + 0.030, -0.010)], 8);
    strap([P.put(0.070, n + 0.014, 0.043), P.put(0.078, n + 0.046, 0.027), P.put(0.082, n + 0.060, 0), P.put(0.078, n + 0.046, -0.029), P.put(0.070, n + 0.014, -0.045)], 15); });
}
function flatSole(l, P, c, w, hh) { const o = [], bend = (l.foot.toe || 0); for (const u of [0.001, hh]) for (const [f, q, r] of [[-0.022, 0, 0.037], [0.09, -0.004, 0.044]]) for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8; o.push(pt(P.put(f + r * w * Math.cos(a), -Stride.ANK + u, q + r * w * Math.sin(a)))); }
  const t = []; for (const u of [0.001, hh]) for (const [f, q, r] of [[0.115, -0.004, 0.046], [0.165, 0.004, 0.041]]) for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8; t.push(pt(P.toe(f + r * w * Math.cos(a), -Stride.ANK + u, q + r * w * Math.sin(a)))); }
  cloth([hullOf(o), hullOf(t)], c, { sh: 0.010, rw: 3 }); }
const SHOES = { sneaker: { high: 0.05, laces: 1, cap: 1 }, shoe: { high: 0.02 }, slipper: { high: 0 }, boot: { high: 0.14, wide: 1.12 }, sandal: { high: 0 }, chappal: { high: 0 } };
function shoe(l0, i, w, k) {   // fitted over the locked foot, so it bends where the foot bends
  const st = Object.assign({}, SHOES[w.style] || SHOES.shoe, w), openTop = dot(nrm(sub(l0.knee, l0.ank)), [sP * cT, sT, cP * cT]) > 0.06, c = fabric(w.color || st.color || '#5a4668');
  sized(k, q => { const l = legIn(l0, q, k), P = footFrame(l, i), n = -Stride.ANK, up = nrm(sub(l.knee, l.ank)), W = st.wide || 1, h = st.up && w.high === undefined ? len(sub(l.knee, l.ank)) * st.up : st.high;
    const U = [sw([R4(P.put(-0.024, n + 0.042, 0), 0.037 * W), R4(P.put(0.05, n + 0.045, -0.006), 0.037 * W), R4(P.put(0.11, n + 0.042, -0.004), 0.043 * W)], 14), sw([R4(P.put(0.10, n + 0.042, -0.004), 0.043 * W), R4(P.toe(0.13, n + 0.040, -0.002), 0.042 * W), R4(P.toe(0.165, n + 0.036, 0.004), 0.036 * W)], 8), cyl(P.put(0, -0.01, 0), add(l.ank, up, h + 0.012), 0.044 * W, (h > 0.08 ? 0.058 : 0.043) * W), sw([R4(P.put(0, 0, 0), 0.042 * W), R4(P.put(0.05, -0.020, 0), 0.036 * W), R4(P.put(0.10, -0.034, 0), 0.030 * W)], 10)];
    shoeShape(st, U, P, l, up, h, k); cloth(U, c, { sh: 0.026 });
    if (st.cap) { g.save(); clipTo(U); const z = pj(P.toe(0.178, n + 0.02, 0.004)); g.fillStyle = typeof st.toe === 'string' ? st.toe : '#fbeedb'; g.fill(ell(z[0], z[1], 0.050 * cam.s, 0.034 * cam.s)); g.restore(); }
    flatSole(l, P, fabric(w.sole || (st === null || w.style === 'sneaker' ? '#f4ead8' : mulC(c[0], 0.5))), W, 0.026);
    if (st.laces) for (const f of [0.055, 0.078, 0.100]) { const y = 0.016 - (f - 0.055) * 0.5; ln([P.put(f, y, -0.022), P.put(f + 0.004, y + 0.008, 0), P.put(f, y, 0.022)], 3, w.laceColor || '#fff6e6', 0.4); }
    shoeDetail(st, U, P, l, up, h, c, w, k); if (w.cuff) band(add(l.ank, up, h - 0.002), up, 0.022, 0.062 * W, fabric(w.cuff)); });
}


/* src-human/6-america.js */
// American figures: hats, heads, beards and hair, patterns, coats, hero suits, straw, tin, fur, fringe and moth wings.
// Runs only when one of its fields is present. Head parts use the drawing space of 6-head.js (head radius 100 round 0,0, the face looks
// toward +x); clothes use metres. The hooks: amSpec and amDress (sizes and clothes before drawing), amOutfit (wraps outfit()), amPattern, amBeast, amMothWing, amTin*.
const AM_STRAW = '#e3b552', AM_TIN = '#b7c3cd', AM_COPPER = '#c47a48';
for (const t of ['liberty', 'straw', 'funnel', 'pot', 'football', 'hero', 'powered', 'bonnet']) TALLHATS[t] = 1;   // raised hands pass beside them
for (const t of ['football', 'hero', 'powered', 'headwrap']) HATCOVERS[t] = 1;
for (const t of ['straw', 'bonnet', 'funnel', 'pot', 'aviator', 'bandana', 'sailor']) { HATPRESS[t] = 1; TUCKED[t] = 1; }
for (const t of ['liberty', 'diner']) HATLIGHT[t] = 1;
const amObj = v => typeof v === 'string' ? { color: v } : v === true ? {} : v;
// lon round the head -> a point on an upright band of radius r at height y (it dips toward the viewer in front)
const amRound = (k, lon, y, r, dip = 0.14) => { const a = (lon + k.h.yaw * 0.8) * D; return [r * Math.sin(a), y + r * dip * Math.cos(a), Math.cos(a)]; };
const amRivet = (k, x, y, r, c) => { fxDot(INK, x, y, r + 1.8); fxDot(mixC(c, '#ffffff', 0.35), x, y, r); fxDot(rgba(mulC(c, 0.55), 0.7), x - r * 0.25 * LX, y + r * 0.3, r * 0.5); };
// drawn inside shape P only
const amIn = (P, fn) => { g.save(); clipTo([].concat(P)); fn(); g.restore(); };

// ---------- hats
const amTopHat0 = HATS.tophat;
Object.assign(HATS, {
  tophat(k, w) {   // plain ones are the old drawing; stripe, stars or tall make the parade hat
    if (!w.stripe && !w.stars && !w.tall) return amTopHat0(k, w);
    const col = w.color || '#fbf6ea', c = fabric(col), T = clamp(w.tall === undefined ? 1.1 : w.tall, 0.6, 1.6), top = -72 - 168 * T, W = v => 84 + 3 * v + 12 * v ** 3, st = w.stars, bt = st ? -128 : -114;
    hatBrim(k, c, 152, -60, 9, 18);
    const Y = v => lerp(-70, top, v), side = m => [0, 0.3, 0.6, 0.85, 1].map(v => [m * W(v), Y(v), v === 0 || v === 1 ? 1 : 0]), P = [...side(-1), [-50, top - 17], [0, top - 21], [50, top - 17], ...side(1).reverse(), [0, -52]], C0 = curve(P);
    hatPart(k, P, c, { sh: 28 });
    if (w.stripe) { const s = fabric(w.stripe), n = 24; amIn(C0, () => { for (let i = 0; i < 360 / n; i += 2) { const l0 = i * n - 180 + 8, pts = [], back = []; let ok = 0; for (const v of [0, 0.25, 0.5, 0.75, 1.02]) { const a = amRound(k, l0, 0, 1), b = amRound(k, l0 + n, 0, 1); if (a[2] > 0 || b[2] > 0) ok = 1; const x = q => q[2] < 0 ? Math.sign(q[0]) * W(v) * 1.02 : q[0] * W(v), dip = q => 17 * Math.max(0, q[2]) - 17; pts.push([x(a), Y(v) + dip(a) + 9]); back.unshift([x(b), Y(v) + dip(b) + 9]); } if (ok) { g.fillStyle = s[0]; g.fill({ d: poly([...pts, ...back]) }); } } });
      form([C0], { fill: 'rgba(0,0,0,0)', lw: 0, shade: rgba('#5a2a5e', 0.30), shade2: rgba('#5a2a5e', 0.22), sh: 28, rim: 'rgba(255,240,205,.55)', rw: 4 }); }
    stroke([[-86, top + 13], [0, top + 25], [88, top + 13]], 4, rgba(c[2], 0.4), 0.1);
    hatPart(k, [[-85, -66, 1], [-86, bt, 1], [0, bt - 14 + 26], [87, bt, 1], [86, -66, 1], [0, -52]].map(([x, y, s], i) => [x, i === 2 ? bt + 14 : y, s]), w.band || (st ? '#28407e' : '#c23b4a'), { sh: 7 });
    if (st) for (let l = -180; l < 180; l += 40) { const p = amRound(k, l, (bt - 66) / 2 - 1, 86); if (p[2] > 0.22) { g.save(); g.translate(p[0], p[1]); g.scale(Math.max(0.45, p[2]), 1); hatStar(0, 2, 17.5, typeof st === 'string' ? st : '#fffaf0', 0, 0); g.restore(); } } },

  liberty(k, w) { const col = w.color || '#6fb9a0', c = fabric(col), s = k.s, m = k.q(0, 56, 1.14), x = m[0] * 0.55, o = lerp(0.88, 1, VW); if (hatBig(k)) g.translate(0, -26);
    // seven rays behind the band, like a sunrise; each has a lit and a shaded side
    for (const i of [0, 6, 1, 5, 2, 4, 3]) { const a = (i - 3) * 25.5 * D + s * 0.10, d = [Math.sin(a), -Math.cos(a)], n = [-d[1], d[0]], L = 208 - Math.abs(i - 3) * 5, C1 = [x * 0.6, -46], at = (r, v) => [C1[0] + (d[0] * r + n[0] * v) * o, C1[1] + d[1] * r + n[1] * v];
      hatPart(k, [[...at(66, -15), 1], [...at(L * 0.72, -8.5)], [...at(L, 0), 1], [...at(L * 0.72, 8.5)], [...at(66, 15), 1]], w.trim || col, { sh: 5, rw: 2.6 }); fxFill(rgba(c[2], 0.35), { d: poly([at(66, 1), at(L - 8, 0), at(66, LX < 0 ? 13 : -13)]) }); }
    // the diadem: a tall crescent with a row of little windows
    const band = [[-104, -44, 1], [-102, -76], [-70, -118], [x, -146], [74, -116], [104, -74], [105, -44, 1], [66, -74], [x + 4, -88], [-62, -74]]; hatPart(k, band, col, { sh: 13 });
    amIn(curve(band), () => { stroke([[-103, -56], [-62, -86], [x + 4, -100], [66, -86], [104, -56]], 4.6, rgba(c[2], 0.75), 0.6); stroke([[-100, -80], [-68, -112], [x, -139], [72, -110], [102, -78]], 4, rgba(c[3], 0.8), 0.4); });
    for (const l of [-56, -37, -18, 0, 18, 37, 56]) { const a = (l + k.h.yaw * 0.6) * D, z = Math.cos(a); if (z < 0.35) continue; const X = Math.sin(a) * 100, y = -119 + 26 * (X / 100) ** 2 + (Math.abs(X - x) / 100) ** 2 * 14; fxDot(w.gem || mulC(c[0], 0.42), X, y + 3, 6.2 * z ** 0.6, 8.6); fxDot(rgba('#ffffff', 0.55), X + 2 * LX, y, 1.8, 2.2); } },

  straw(k, w) { const col = w.color || AM_STRAW, c = fabric(col), line = rgba(mixC(c[2], '#7a4a20', 0.5), 0.5), r = rnd(21), rag = w.ragged;
    const N = rag ? 26 : 22, P = [], yb = a => -58 + 21 * Math.cos(a) + 13 * Math.sin(a * 2 + 0.6) * lerp(1, 0.5, VW) - 12 * Math.sin(a) ** 2;   // the brim: a wavy plate seen a little from above
    for (let i = 0; i < N; i++) { const a = i / N * 2 * Math.PI, tooth = rag ? (i % 2 ? 1 + 0.06 * r() : 0.945 - (i % 7 === 0 ? 0.07 : 0)) : 1 + 0.012 * (i % 2 ? 1 : -1); P.push([Math.sin(a) * 190 * tooth, yb(a) + (Math.cos(a) > 0 ? 11 : -13) * tooth, rag ? 1 : 0]); }
    hatPart(k, P, c, { sh: 13 }); const B = curve(P);
    amIn(B, () => { for (const f of [0.92, 0.80, 0.68, 0.56]) { const Q = []; for (let i = 0; i <= 28; i++) { const a = i / 28 * 2 * Math.PI; Q.push([Math.sin(a) * 190 * f, yb(a) + (Math.cos(a) > 0 ? 9 : -10) * f]); } g.strokeStyle = line; g.lineWidth = 3; g.stroke(curve(Q)); } for (let i = 0; i < 46; i++) { const a = (i + r() * 0.5) / 46 * 2 * Math.PI, f = 0.6 + 0.3 * r(); stroke([[Math.sin(a) * 190 * f, yb(a) + 9 * Math.cos(a) * f], [Math.sin(a + 0.02) * 190 * (f + 0.10), yb(a) + 11 * Math.cos(a) * (f + 0.10)]], 3, line, 0.3); } });
    const top = rag ? [[-90, -52, 1], [-92, -108], [-70, -146], [-34, -156], [-6, -146, 1], [6, -162, 1], [20, -148, 1], [58, -148], [86, -110], [92, -52, 1], [0, -38]] : [[-90, -52, 1], [-92, -112], [-64, -152], [0, -162], [64, -152], [92, -112], [92, -52, 1], [0, -38]];
    hatPart(k, top, c, { sh: 22 }); const T = curve(top); amIn(T, () => { for (const y of [-76, -96, -116, -135]) stroke([[-100, y - 8], [-50, y + 5], [0, y + 9], [50, y + 5], [100, y - 8]], 3, line, 0.5); for (let i = 0; i < 40; i++) { const x = -90 + r() * 180, y = -148 + r() * 84; stroke([[x, y], [x + 5, y + 9]], 3, line, 0.3); } });
    if (rag) for (const [x, y, dx, dy] of [[4, -154, -8, -24], [8, -152, 9, -20], [-122, -62, -20, 20], [128, -56, 22, 14], [176, -58, 24, 4], [-178, -62, -22, 6]]) { stroke([[x, y], [x + dx * 0.6, y + dy * 0.4], [x + dx, y + dy]], 9.5, INK, 0.3); stroke([[x, y], [x + dx * 0.6, y + dy * 0.4], [x + dx, y + dy]], 5, c[0], 0.3); }
    const b = w.band || (rag ? '#8a5a34' : '#c8433a'); hatPart(k, [[-92, -50, 1], [-93, -82, 1], [-46, -68], [0, -64], [46, -68], [93, -82, 1], [93, -50, 1], [46, -38], [0, -34], [-46, -38]], b, { sh: 6 }); },

  bonnet(k, w) { const col = w.color || '#f0a8b4', c = fabric(col), t = fabric(w.trim || mixC(c[0], '#ffffff', 0.55)), rib = w.band || mulC(c[0], 0.8), S = k.sway * 0.4;
    const open = hatOpening(-70, 128, lerp(-46, -86, VW), lerp(101, 86, VW)), fold = rgba(c[2], 0.6);
    // the soft crown, gathered behind the brim
    hatAround(open, () => { hatPart(k, hatMix([[-28, -150], [-96, -140], [-150, -84], [-158, -8], [-134, 52], [-96, 92], [-54, 96], [-30, 40]], [[0, -176], [-78, -158], [-128, -92], [-134, -10], [-118, 56], [118, 56], [134, -10], [128, -92], [78, -158]].slice(0, 8)), c, { sh: 24 });
      if (VW < 0.5) for (const [a, b, d] of [[[-52, -128], [-92, -108], [-132, -70]], [[-62, -92], [-104, -72], [-144, -30]], [[-68, -48], [-108, -30], [-142, 6]], [[-68, 0], [-102, 16], [-126, 44]]]) stroke([a, b, d], 4.6, fold, 0.05);
      // the deep brim with a frill along its edge
      const brim = hatMix([[-46, 96, 1], [-86, 34], [-92, -44], [-64, -118], [-4, -160], [66, -152], [122, -104], [136, -34], [120, 28, 1], [84, 30], [40, 60]], [[-74, 108, 1], [-126, 44], [-142, -36], [-112, -122], [-44, -164], [44, -164], [112, -122], [142, -36], [126, 44], [74, 108, 1], [0, 70]]), edge = brim.slice(1, 9);
      const fr = sample(edge.map(p => p.slice(0, 2)), 26), cx = lerp(26, 0, VW); cloth(fr.map(([x, y]) => { const d = Math.hypot(x - cx, y + 20) || 1; return ell(x + (x - cx) / d * 4, y + (y + 20) / d * 4, 15, 13); }), t, { x: { sh: 7, rw: 3, lw: k.h.lw } });
      hatPart(k, brim, c, { sh: 20 });
      amIn(curve(brim), () => { for (let i = 2; i < 25; i += 3) { const [x, y] = fr[i], d = Math.hypot(x - cx, y + 20) || 1; stroke([[x - (x - cx) / d * 6, y - (y + 20) / d * 6], [x - (x - cx) / d * 30, y - (y + 20) / d * 30]], 4, fold, 0.05); } }); });
    g.save(); g.clip(open); g.lineJoin = 'round'; g.strokeStyle = 'rgba(60,20,60,.26)'; g.lineWidth = 26; g.stroke(open); g.restore(); hatEdge(open, 13, INK); hatEdge(open, 7, t[0]);
    // ribbon: down the cheeks, tied under the chin
    const x = lerp(30, 0, VW), y = 124; hatPart(k, [[x - 3, y, 1], [x - 22, y + 26], [x - 30 + S, y + 68, 1], [x - 12 + S, y + 62, 1], [x + 2, y + 24]], rib, { sh: 6 }); hatPart(k, [[x + 3, y, 1], [x + 24, y + 24], [x + 36 + S, y + 60, 1], [x + 18 + S, y + 60, 1], [x + 2, y + 24]], rib, { sh: 6 });
    for (const d of [-1, 1]) hatPart(k, [[x, y], [x + d * 24, y - 22], [x + d * 50, y - 16], [x + d * 48, y + 14], [x + d * 22, y + 14]], rib, { sh: 7 }); hatForm(k, [ell(x, y, 12, 13)], rib, { sh: 4 }); },

  funnel(k, w) { const col = w.color || AM_TIN, c = fabric(col), x = lerp(-6, 0, VW), y = -72, sm = { sh: 20, rim: mixC(col, '#ffffff', 0.75), rw: 5 }, tl = lerp(-10, 0, VW);
    hatPart(k, [[x + tl - 13, -178, 1], [x + tl * 1.6 - 11, -246, 1], [x + tl * 1.6 + 13, -254, 1], [x + tl + 14, -178, 1]], c, { ...sm, sh: 8, rw: 3 });
    const P = [[x - 94, y, 1], [x - 74, y - 38], [x - 38, y - 84], [x + tl - 18, -178, 1], [x + tl + 18, -178, 1], [x + 40, y - 84], [x + 76, y - 38], [x + 94, y, 1], [x + 50, y + 10], [x, y + 14], [x - 50, y + 10]]; hatPart(k, P, c, sm);
    amIn(curve(P), () => { stroke([[x + 34 * LX, y + 6], [x + 22 * LX, y - 50], [x + 6 * LX + tl, -168]], 11, 'rgba(255,255,255,.5)', 0.1); stroke([[x - 46, y + 14], [x - 30, y - 50], [x + tl - 8, -172]], 4, rgba(c[2], 0.55), 0.2); });
    hatPart(k, [[x + tl - 21, -170, 1], [x + tl - 20, -186, 1], [x + tl + 20, -186, 1], [x + tl + 21, -170, 1], [x + tl, -164]], c, { sh: 5, rw: 2.6 });
    hatPart(k, [[x - 98, y - 2, 1], [x - 98, y - 16, 1], [x - 50, y - 6], [x, y - 2], [x + 50, y - 6], [x + 98, y - 16, 1], [x + 98, y - 2, 1], [x + 50, y + 10], [x, y + 15], [x - 50, y + 10]], mixC(col, '#ffffff', 0.15), { sh: 5, rw: 2.6 });
    for (const l of [-60, -30, 0, 30, 60]) { const p = amRound(k, l, y - 10, 96, 0.13); if (p[2] > 0.25) amRivet(k, x + p[0], p[1], 3.4, col); } },

  pot(k, w) { const col = w.color || '#9aa7b2', c = fabric(col), t = w.trim || '#5a4634', top = [[-100, -52, 1], [-103, -110], [-98, -160], [-80, -176], [0, -186], [80, -176], [98, -160], [103, -110], [100, -52, 1], [0, -38]];
    // the handle sticks out behind, with a ring at its end
    const hx = sd => [[sd * 96, -98, 12], [sd * 134, -104, 11], [sd * 178, -112, 12], [sd * 192, -114, 12]], sd = -1; hatForm(k, [tube(hx(sd), 34)], t, { sh: 7 }); fxDot(INK, sd * 184, -113, 5.6); hatPart(k, [[sd * 88, -122, 1], [sd * 116, -118, 1], [sd * 116, -88, 1], [sd * 88, -78, 1]], c, { sh: 5, rw: 2.6 }); for (const y of [-110, -92]) amRivet(k, sd * 104, y, 3.2, col);
    hatPart(k, top, c, { sh: 26, rim: mixC(col, '#ffffff', 0.7) });
    amIn(curve(top), () => { stroke([[52 * LX, -166], [58 * LX, -110], [54 * LX, -60]], 13, 'rgba(255,255,255,.42)', 0.1); stroke([[-98, -158], [-50, -170], [0, -173], [50, -170], [98, -158]], 4, rgba(c[2], 0.6), 0.4); for (const [x, y] of [[-44, -134], [10, -98]]) stroke([[x - 9, y], [x, y + 5], [x + 9, y - 1]], 4, rgba(c[2], 0.45), 0.1); });
    hatPart(k, [[-108, -48, 1], [-109, -66, 1], [-54, -52], [0, -47], [54, -52], [109, -66, 1], [108, -48, 1], [54, -34], [0, -29], [-54, -34]], mixC(col, '#ffffff', 0.12), { sh: 6 }); },

  football(k, w) { const col = w.color || '#1f8a8a', c = fabric(col), st = w.stripe, bar = w.trim || '#e9edf2', open = hatOpening(-52, 104, lerp(-50, -80, VW), lerp(112, 80, VW));
    const side = [[0, -156], [76, -138], [120, -80], [124, -30, 1], [104, -20], [60, 24], [34, 96, 1], [-10, 112], [-64, 100], [-116, 56], [-136, -20], [-128, -94], [-78, -142]], front = [[0, -158], [80, -138], [124, -74], [128, 0], [118, 62], [92, 108, 1], [70, 60], [-70, 60], [-92, 108, 1], [-118, 62], [-128, 0], [-124, -74], [-80, -138]], P = hatMix(side, front), C0 = curve(P);
    hatAround(open, () => { hatPart(k, P, c, { sh: 28, rw: 5 }); if (st) amIn(C0, () => { const L = hatMix([[134, -64], [84, -128], [8, -152], [-76, -136], [-138, -60]], [[0, -40], [0, -90], [0, -120], [0, -150], [0, -190]]); stroke(L, 40, INK, 1); stroke(L, 32, fabric(st)[0], 1); }); stroke(hatMix([[-96, -96], [-60, -128], [-16, -142]], [[-86, -92], [-62, -122], [-34, -138]]), 9, 'rgba(255,255,255,.55)', 0.1); });
    hatEdge(open, k.h.lw * 2.6);
    for (const sd of VW > 0.5 ? [-1, 1] : [-1]) { const x = sd * lerp(74, 118, VW), y = lerp(20, 18, VW); fxDot(INK, x, y, lerp(17, 8, VW), 17); fxDot(mulC(c[0], 0.4), x, y, lerp(12.5, 5, VW), 12.5); }
    // the cage: two bars round the front, below the eyes, joined at the sides
    const q = (l, a, r) => k.q(l, a, r), b1 = [-86, -58, -30, 0, 30, 58, 84].map(l => q(l, -17 - 3 * Math.cos(l * D), 1.30)), b2 = [-86, -58, -30, 0, 30, 58, 84].map(l => q(l, lerp(-34, -45, Math.cos(l * D)), 1.36)), tie = [-44, 44].map(l => [q(l, -19, 1.30), q(l, -30, 1.36), q(l, -40, 1.36)]), ends = [-82, 82].map(l => [q(l, -14, 1.22), q(l, -26, 1.32), q(l, -36, 1.32)]);
    const all = [b1, b2, ...tie, ...ends.slice(0, VW > 0.5 ? 2 : 1)]; for (const p of all) stroke(p, 19, INK, 0.92); for (const p of all) stroke(p, 11, fabric(bar)[0], 0.92); for (const p of [b1, b2]) stroke(p.slice(2, 6).map(([x, y]) => [x, y - 2.5]), 3.4, 'rgba(255,255,255,.8)', 0.2); },

  aviator(k, w, st) { const col = w.color || '#8a5632', c = fabric(col), fur = w.trim || '#ead9b8', line = rgba(c[2], 0.75), open = hatOpening(-66, 150, lerp(-52, -84, VW), lerp(112, 84, VW)), S = k.sway * 0.4;
    hatAround(open, () => { const P = hatMix([[-8, -146], [64, -130], [108, -84], [114, -34, 1], [80, -44], [-36, -36], [-30, 34], [-40, 92], [-72, 104], [-104, 68], [-120, 0], [-118, -78], [-74, -132]], [[0, -146], [70, -130], [114, -78], [120, -10], [112, 56], [92, 96, 1], [74, 40], [-74, 40], [-92, 96, 1], [-112, 56], [-120, -10], [-114, -78], [-70, -130]]); hatPart(k, P, c, { sh: 24 });
      amIn(curve(P), () => { stroke(hatMix([[118, -76], [40, -118], [-50, -118], [-124, -60]], [[0, -150], [0, -120], [0, -90], [0, -50]]), 4, line, 0.6); stroke(hatMix([[-112, -34], [-74, -40], [-34, -34]], [[-120, -30], [-100, -34], [-80, -36]]), 4, line, 0.4); if (VW > 0.5) stroke([[120, -30], [100, -34], [80, -36]], 4, line, 0.4); }); });
    hatEdge(open, 15, INK); g.save(); g.clip({ d: HUGE + poly([[-300, 60], [300, 60], [300, 400], [-300, 400]]) }, 'evenodd'); hatEdge(open, 8.5, fabric(fur)[0]); g.restore();
    // loose chin straps
    for (const sd of VW > 0.5 ? [-1, 1] : [-1]) { const x = sd * lerp(62, 92, VW), P = [[x, 90], [x + sd * 6 + S, 126], [x - sd * 2 + S * 1.6, 158]].map(p => fxHang(k, p, [x, 90])); stroke(P, 17, INK, 0.9); stroke(P, 10, c[0], 0.9); const p = fxHang(k, [x + sd * 2 + S, 132], [x, 90]); fxDot(INK, p[0], p[1], 7); fxDot('#f2c14e', p[0], p[1], 4.4); }
    g.save(); g.translate(0, -7); HATS.goggles(k, { color: w.peak || '#c9954a', band: w.band || '#4a3028', lens: w.lens || '#8fd6e4' }, st); g.restore(); },

  bandana(k, w) { const col = w.color || '#c8322f', c = fabric(col), dot = w.trim || '#fff4e0', S = k.sway * 0.6, dots = P => { if (w.pattern !== 'dots') return; amIn(P, () => { for (let i = -7; i <= 7; i++) for (let j = 0; j < 9; j++) fxDot(dot, (i + (j & 1) * 0.5) * 34 + (j - 4) * 2, -210 + j * 24, 6.4, 6.4); }); };
    if (w.knot === 'front') {   // a scarf folded wide round the head, its ends knotted over the brow; curls roll out in front
      const x = k.q(4, 60, 1.1)[0] * 0.75, H = { fill: k.H.fill, shade: k.H.shade, shade2: k.H.shade2, sh: 9, rim: k.H.rim, rw: 3.6, lw: k.h.lw };
      const back = [[-112, 2, 1], [-120, -62], [-90, -126], [-24, -156], [44, -150], [98, -112], [116, -58], [106, -20, 1], [84, -78], [20, -112], [-48, -98], [-88, -44]]; hatPart(k, back, c, { sh: 20 }); dots(curve(back)); amIn(curve(back), () => { for (const P of [[[-108, -30], [-90, -92], [-30, -136]], [[104, -44], [82, -100], [40, -136]]]) stroke(P, 4.6, rgba(c[2], 0.7), 0.05); });
      for (const [lx, ly, r, d] of [[-46, -98, 30, -1], [50, -100, 28, 1], [2, -108, 32, 1]]) { const X = lx + x * 0.5; form([ell(X, ly, r, r * 0.86)], H); stroke([[X + d * r * 0.62, ly + 4], [X + d * r * 0.1, ly + r * 0.5], [X - d * r * 0.5, ly + 2], [X - d * r * 0.05, ly - r * 0.38], [X + d * r * 0.24, ly - 2]], 5, rgba(k.H.line, 0.6), 0.1); }
      const y = -142; for (const d of [-1, 1]) { const P = [[x, y], [x + d * 20, y - 34], [x + d * 62 + S * 0.3, y - 52, 1], [x + d * 60, y - 12], [x + d * 24, y + 12]]; hatPart(k, P, c, { sh: 9 }); dots(curve(P)); stroke([[x + d * 10, y - 2], [x + d * 30, y - 16], [x + d * 44, y - 30]], 4, rgba(c[2], 0.6), 0.05); } hatForm(k, [ell(x, y, 17, 19)], col, { sh: 6 }); stroke([[x - 7, y - 10], [x - 2, y], [x - 6, y + 11]], 4, rgba(c[2], 0.65), 0.1); return; }
    const kx = lerp(-112, -96, VW), ky = lerp(-34, -30, VW);
    for (const [dx, dy, wd] of [[-58, 22, 1], [-40, 62, 1]]) hatPart(k, [[kx + 8, ky - 8], [kx + dx * 0.5 + S * 0.3, ky + dy * 0.3 - 14], [kx + dx + S, ky + dy - 10, 1], [kx + dx + 10 + S, ky + dy + 18, 1], [kx + dx * 0.4 + 6, ky + dy * 0.5 + 12], [kx + 8, ky + 10]], mulC(c[0], 0.9), { sh: 7 });
    const P = [[-114, -26, 1], [-116, -82], [-78, -130], [-6, -150], [66, -134], [108, -84], [111, -40, 1], [62, -56], [0, -62], [-60, -52]]; hatPart(k, P, c, { sh: 24 }); dots(curve(P));
    amIn(curve(P), () => { for (const L of [[[-112, -44], [-60, -84], [10, -104]], [[-112, -62], [-70, -112], [-14, -134]], [[104, -54], [70, -80], [34, -92]]]) stroke(L, 4.6, rgba(c[2], 0.65), 0.05); stroke([[-112, -40], [-58, -66], [0, -76], [62, -70], [110, -54]], 4, rgba(c[2], 0.5), 0.3); });
    hatForm(k, [ell(kx, ky, 16, 18)], col, { sh: 6 }); },

  headwrap(k, w) { const col = w.color || '#b8342e', c = fabric(col), t = fabric(w.trim || w.band || col), x = k.q(-8, 60, 1.1)[0], line = rgba(c[2], 0.72);
    const P = hatMix([[-116, 14, 1], [-132, -52], [-116, -118], [-62, -156], [8, -164], [72, -146], [112, -94], [114, -40, 1], [70, -58], [0, -66], [-62, -50], [-94, -8]], [[-114, 10, 1], [-122, -56], [-98, -120], [-50, -156], [0, -164], [50, -156], [98, -120], [122, -56], [114, 10, 1], [84, -46], [0, -66], [-84, -46]]); hatPart(k, P, c, { sh: 26 });
    amIn(curve(P), () => { for (const L of [[[-128, -10], [-92, -80], [x - 14, -112]], [[-132, -50], [-92, -118], [x - 10, -132]], [[-104, -122], [-50, -152], [x, -146]], [[116, -46], [82, -92], [x + 16, -108]], [[116, -92], [78, -130], [x + 14, -132]]]) stroke(L, 5.4, line, 0.05); if (w.trim) stroke([[-110, 0], [-84, -40], [0, -73], [72, -64], [118, -44]], 7, t[0], 0.9); });
    // the twisted knot above the brow
    for (const [a, b, r] of [[-24, -128, 26], [20, -136, 27], [-2, -156, 25]]) hatForm(k, [ell(x + a, b, r, r * 0.82, a * 0.02)], t[0], { sh: 9 }); stroke([[x - 38, -126], [x - 14, -138], [x + 6, -124]], 4.4, rgba(t[2], 0.7), 0.05); stroke([[x + 4, -140], [x + 24, -148], [x + 38, -132]], 4.4, rgba(t[2], 0.7), 0.05); stroke([[x - 18, -158], [x, -168], [x + 14, -156]], 4, rgba(t[2], 0.6), 0.05); },

  diner(k, w) { const c = fabric(w.color || '#fbf8f0'), t = w.trim || w.band || '#5fc0a8', b = hatBig(k) ? -22 : 0, x = lerp(16, 0, VW), y = -104 + b;
    hatPart(k, hatMix([[x - 74, y + 14, 1], [x - 80, y - 34, 1], [x - 20, y - 52], [x + 46, y - 46], [x + 78, y - 22, 1], [x + 66, y + 20, 1], [x, y + 2]], [[-66, y + 12, 1], [-72, y - 32, 1], [0, y - 58], [72, y - 32, 1], [66, y + 12, 1], [22, y - 2], [-22, y - 2]]), mulC(c[0], 0.94), { sh: 12 });
    const P = hatMix([[x - 78, y + 16, 1], [x - 84, y - 24, 1], [x - 30, y - 30], [x + 24, y - 22], [x + 80, y - 26, 1], [x + 70, y + 20, 1], [x + 20, y + 8], [x - 30, y + 6]], [[-70, y + 16, 1], [-76, y - 20, 1], [-30, y - 28], [0, y - 8, 1], [30, y - 28], [76, y - 20, 1], [70, y + 16, 1], [0, y + 8]]); hatPart(k, P, c, { sh: 10 });
    amIn(curve(P), () => { stroke(hatMix([[x - 88, y + 4], [x - 30, y - 6], [x + 24, y - 2], [x + 84, y + 6]], [[-80, y + 4], [-36, y - 2], [36, y - 2], [80, y + 4]]), 8.5, fabric(t)[0], 1); }); },

  sailor(k, w) { const c = fabric(w.color || '#fbf6ea'), b = fabric(w.band || c[0]), S = -7; g.save(); g.rotate(-0.09 * (1 - VW)); g.translate(0, S);
    hatPart(k, [[-84, -88], [-80, -138], [-44, -168], [2, -176], [48, -168], [82, -138], [88, -88], [0, -104]], c, { sh: 18 }); for (const L of [[[2, -172], [-26, -150], [-40, -118]], [[2, -172], [32, -148], [44, -116]]]) stroke(L, 4, rgba(c[2], 0.45), 0.05);
    const P = [[-96, -56, 1], [-108, -106, 1], [-56, -118], [0, -122], [58, -118], [110, -104, 1], [100, -54, 1], [52, -68], [0, -73], [-50, -68]]; hatPart(k, P, b, { sh: 13 }); amIn(curve(P), () => { stroke([[-110, -92], [-56, -106], [0, -110], [58, -106], [112, -90]], 3.6, rgba(c[2], 0.5), 0.4); stroke([[-100, -68], [-50, -80], [0, -85], [52, -80], [102, -66]], 3.6, rgba(c[2], 0.5), 0.4); if (w.trim) stroke([[-104, -80], [-56, -93], [0, -97], [58, -93], [106, -78]], 9, fabric(w.trim)[0], 1); }); g.restore(); },

  hero(k, w, st) { const col = w.color || '#7a2440', c = fabric(col), t = fabric(w.trim || '#f0b83a'), y0 = -16, line = rgba(c[2], 0.7);
    // eyes, nose and mouth stay free; the brow edge dips between the eyes
    const q = (l, a, r = 1.03) => k.q(l, a, r), L = [q(-60, -44), q(-66, -8), q(-58, 16), q(-30, 24)], R = [q(30, 24), q(58, 16), q(66, -8), q(60, -44)], ch = k.q(0, -66, 1.02), open = curve([...L, [...q(0, 13), 1], ...R, [ch[0] + 34, ch[1] + 4], [ch[0], ch[1] + 40], [ch[0] - 34, ch[1] + 4]]);
    const fin = sd => { const wing = w.fins === 'wings', x = sd * lerp(sd < 0 ? 84 : 100, 104, VW), z = sd > 0 ? lerp(0.55, 1, VW) : 1; if (wing) for (const [dx, dy, l] of [[0, 16, 58], [2, -2, 76], [4, -22, 92]]) hatPart(k, [[x, y0 + dy + 12], [x + sd * l * 0.5 * z - (1 - VW) * 26, y0 + dy - 26], [x + sd * l * 0.62 * z - (1 - VW) * 46, y0 + dy - l * 0.92, 1], [x - (1 - VW) * 16, y0 + dy - 30], [x - sd * 12, y0 + dy - 8]], t, { sh: 7, rw: 3 });
      else hatPart(k, [[x - sd * 8, y0 + 30], [x + sd * 20 * z - (1 - VW) * 8, y0 + 4], [x + sd * 34 * z - (1 - VW) * 54, y0 - 92, 1], [x - (1 - VW) * 22, y0 - 52], [x - sd * 14, y0 - 18]], t, { sh: 8, rw: 3 }); };
    if (w.fins && VW <= 0.5) fin(1);
    hatAround(open, () => { const P = hatMix([[0, -128], [72, -110], [108, -54], [106, 14], [92, 66], [66, 104], [32, 122], [-30, 118], [-76, 92], [-108, 36], [-116, -36], [-76, -106]], [[0, -128], [74, -108], [110, -46], [108, 20], [88, 76], [44, 114], [0, 122], [-44, 114], [-88, 76], [-108, 20], [-110, -46], [-74, -108]]); hatPart(k, P, c, { sh: 24, rw: 5 });
      amIn(curve(P), () => { const m = k.q(0, 13, 1.03), H = hatMix([[-118, -40], [-70, -110], [6, -127], [66, -96]], [[-1, -170], [0, -128], [0, -90], [0, -40]]); H.push([m[0], m[1] - 6]); stroke(H, 30, INK, 0.5); stroke(H, 22, t[0], 0.5); stroke([q(-88, -30), q(-80, 10), q(-72, 40)], 4, line, 0.1); stroke(hatMix([[30, -108], [62, -92], [84, -62]], [[40, -108], [66, -88], [84, -56]]).map(([x, y]) => [x * (LX < 0 && VW > 0.5 ? -1 : 1), y]), 9, 'rgba(255,255,255,.4)', 0.1); }); });
    hatEdge(open, k.h.lw * 2.5); if (w.lens) amGoggles(k, w, st); if (w.fins) { fin(-1); if (VW > 0.5) fin(1); } for (const sd of VW > 0.5 ? [-1, 1] : [-1]) { const x = sd * lerp(82, 104, VW); hatForm(k, [ell(x, y0 + 14, lerp(20, 10, VW), 22)], w.fins ? c[0] : t[0], { sh: 6 }); fxDot(rgba(t[0], 1), x, y0 + 14, lerp(9, 4, VW), 10); } },

  powered(k, w) { const col = w.color || '#1f7f86', c = fabric(col), t = fabric(w.trim || AM_COPPER), glow = w.lens || w.gem || '#ffd27a', open = hatOpening(-64, 100, lerp(-54, -78, VW), lerp(103, 78, VW)), line = rgba(c[2], 0.85);
    hatAround(open, () => { const P = hatMix([[0, -140], [74, -122], [114, -62], [114, 10], [100, 72], [72, 118, 1], [24, 134], [-30, 130], [-86, 104], [-118, 40], [-122, -44], [-78, -118]], [[0, -140], [78, -120], [118, -56], [118, 20], [100, 84], [56, 128, 1], [0, 136], [-56, 128, 1], [-100, 84], [-118, 20], [-118, -56], [-78, -120]]); hatPart(k, P, c, { sh: 26, rw: 5 });
      amIn(curve(P), () => { stroke(hatMix([[-124, 20], [-90, 34], [-58, 36]], [[-124, 24], [-104, 30], [-80, 32]]), 4.6, line, 0.3); stroke(hatMix([[-80, 104], [-62, 82], [-50, 60]], [[-60, 128], [-70, 96], [-70, 60]]), 4.6, line, 0.3); if (VW > 0.5) { stroke([[124, 24], [104, 30], [80, 32]], 4.6, line, 0.3); stroke([[60, 128], [70, 96], [70, 60]], 4.6, line, 0.3); } });
      hatPart(k, hatMix([[8, 104, 1], [40, 96], [84, 78, 1], [84, 112], [44, 134], [2, 134, 1]], [[-44, 96, 1], [0, 104], [44, 96, 1], [36, 130], [0, 142], [-36, 130]]), t, { sh: 8 }); });
    hatEdge(open, k.h.lw * 2.8);
    // the face plate, swung up over the brow, with one lit slit right across
    const V0 = hatMix([[-62, -66, 1], [-40, -128], [30, -160], [104, -134], [142, -84, 1], [92, -72], [18, -66]], [[-104, -62, 1], [-86, -126], [0, -158], [86, -126], [104, -62, 1], [44, -70], [-44, -70]]); hatPart(k, V0, t, { sh: 15, rw: 5 });
    amIn(curve(V0), () => { const P = hatMix([[-54, -92], [10, -112], [70, -110], [130, -96]], [[-100, -88], [-40, -104], [40, -104], [100, -88]]); stroke(P, 13, INK, 0.1); stroke(P, 6, fabric(glow)[0], 0.1); });
    for (const sd of VW > 0.5 ? [-1, 1] : [-1]) { const x = sd * lerp(74, 110, VW), y = lerp(-26, -30, VW), z = lerp(1, 0.6, VW); hatForm(k, [ell(x, y, 27 * z, 28)], t[0], { sh: 8 }); hatForm(k, [ell(x, y, 15 * z, 16)], c[0], { sh: 4 }); fxDot(fabric(glow)[0], x, y, 7 * z, 7.6); } },
});
HATBACK.bonnet = (k, w) => { if (VW < 0.5) return; const c = fabric(w.color || '#f0a8b4'); hatPart(k, [[-120, -60], [-128, 20], [-112, 96], [-60, 126], [60, 126], [112, 96], [128, 20], [120, -60]], mulC(c[0], 0.82), { sh: 14 }); };
HATBACK.headwrap = (k, w) => { const c = fabric(w.color || '#b8342e'); if (VW < 0.5) hatPart(k, [[-86, 30], [-126, 0], [-120, -60], [-60, -80]], mulC(c[0], 0.85), { sh: 8 }); };

// ---------- beards and hair
BEARDS.chin = (k, H, h) => {   // a chin curtain: from ear to ear under the jaw, the lip bare
  const s = k.s, o = (h.open || 0) * 9, q = (l, t, r) => k.q(l, t, r), x = 34 * s, P = curve([q(-88, 16, 1.03), q(-88, -8, 1.09), [-97, 54], [-88, 88], [-62, 110], [x - 44, 124 + o], [x - 8, 137 + o], [x + 24, 130 + o], [x + 50, 114 + o], [92, 84], [102 - 12 * s, 46], q(82, -6, 1.06), q(78, 16, 1.0), q(68, -16, 1.0), q(54, -44, 1.0), q(30, -61, 1.02), q(0, -65, 1.03), q(-30, -61, 1.02), q(-54, -44, 1.0), q(-72, -16, 1.0)]);
  form([P], { fill: H.fill, shade: H.shade, shade2: H.shade2, sh: 13, rim: H.rim, rw: 4, lw: h.lw });
  amIn(P, () => { const r = rnd(5); for (let i = 0; i < 30; i++) { const u = i / 29, a = lerp(-1.42, 1.42, u) + 0.05 * r(), X = x * 0.8 + Math.sin(a) * 92, Y = 26 + Math.cos(a) * 90; stroke([[X - Math.sin(a) * 6, Y - 10], [X + 2, Y], [X + Math.sin(a) * 6, Y + 12]], 4, i % 3 ? rgba(H.line, 0.5) : H.glint, 0.05); } });
};
BEARDS.point = (k, H, h) => {   // a long goatee that ends in one point, swept a little forward
  const s = k.s, o = (h.open || 0) * 10, S = k.sway * 0.5, m = k.q(0, -58, 1.04), x = m[0], y = m[1] - 2 + o * 0.6, w = 34, tip = fxHang(k, [x + 14 * s * 1.6 + S, 232 + o], [x, 100], 0.7);
  const P = curve([[x - w * 0.5, y, 1], [x - w - 6, y + 22], [x - w - 2, y + 56], [x - w * 0.52 + S * 0.3, y + 98], [tip[0], tip[1], 1], [x + w * 0.62 + 12 * s + S * 0.3, y + 94], [x + w + 6, y + 50], [x + w + 4, y + 20], [x + w * 0.5, y, 1], [x, y + 9]]);
  form([P], { fill: H.fill, shade: H.shade, shade2: H.shade2, sh: 15, rim: H.rim, rw: 4, lw: h.lw });
  for (const [a, b] of [[-0.62, 0.5], [-0.24, 0.72], [0.2, 0.66], [0.58, 0.44]]) stroke([[x + a * w, y + 22], [x + a * w * 1.1, y + 52], [lerp(x + a * w * 0.7, tip[0], b * 0.7), lerp(y + 56, tip[1], b)]], 4.4, rgba(H.line, 0.5), 0.05);
};
FX_NOEARS.push('queue'); FX_BEHIND.push('queue', 'twinbraids');
const amBow = (k, x, y, r, col, o = {}) => { const c = fabric(col), S = k.sway * 0.3, z = o.z || 1; for (const d of [-1, 1]) { hatPart(k, [[x, y + 2, 1], [x + d * r * 0.5 * z, y + r * 0.8], [x + d * r * 0.8 * z + S, y + r * 1.7, 1], [x + d * r * 0.25 * z + S, y + r * 1.5]], mulC(c[0], 0.92), { sh: 4, rw: 2.4 }); hatPart(k, [[x, y], [x + d * r * 0.6 * z, y - r * 0.7], [x + d * r * 1.2 * z, y - r * 0.5], [x + d * r * 1.15 * z, y + r * 0.45], [x + d * r * 0.55 * z, y + r * 0.42]], c, { sh: 5, rw: 2.6 }); } hatForm(k, [ell(x, y, r * 0.30, r * 0.36)], col, { sh: 3, rw: 2 }); };
const amBald0 = HAIR.balding;
Object.assign(HAIR, {
  balding: {   // with a length the ring of hair at the sides falls long
    back(k) { if (!k.st.length) return amBald0.back(k); const L = k.st.length * 100, S = k.sway; k.put([curve([[-70, -62], [-106, -30], [-120, 20], [-124 + S * 0.4, L * 0.7], [-112 + S, L, 1], [-84 + S, L - 14], [-52 + S * 0.8, L + 4, 1], [0, L - 16], [52 + S * 0.8, L + 2, 1], [82 + S * 0.8, L - 12], [104 + S * 0.8, L - 4, 1], [112, L * 0.6], [108, 10], [96, -34]])], { fill: k.H.shade, shade: k.H.line, shade2: null }); },
    front(k) { if (!k.st.length) return amBald0.front(k); const L = k.st.length * 94, S = k.sway * 0.8, lk = (x, d, w) => curve([[x - w * 0.5 * d, -52], [x + w * 0.9 * d, -36], [x + w * 1.1 * d, 8], [x + w * 0.9 * d + S * 0.4, L * 0.6], [x + w * 1.2 * d + S, L, 1], [x + w * 0.1 * d + S, L - 8], [x - w * 0.55 * d + S * 0.7, L - 20, 1], [x - w * 0.35 * d + S * 0.3, L * 0.5], [x - w * 0.6 * d, 4], [x - w * 0.8 * d, -26]]), P = [lk(-86, -1, 24), lk(lerp(98, 88, VW), 1, lerp(11, 22, VW))]; k.put(P, { sh: 12 }); for (const [x, d] of [[-92, -1], ...(VW > 0.4 ? [[94, 1]] : [])]) for (const e of [0, 11]) stroke([[x - e * d * 0.9, -30], [x + (9 - e) * d, 24], [x + (4 - e) * d + S * 0.7, L * 0.8]], 4, rgba(k.H.line, 0.45), 0.05); },
  },
  queue: {   // eighteenth century: brushed back, rolled at the sides, tied behind with a ribbon
    back(k) { const S = k.sway, v = VW, x = lerp(-104, -20, v), L = (k.st.length || 1.6) * 100, P = curve([[x + 24, 10], [x - 8, 26], [x - 26 + S * 0.3, 66], [x - 24 + S * 0.8, L * 0.8], [x - 6 + S * 1.1, L + 8, 1], [x + 8 + S * 0.8, L * 0.76], [x + 14, 66]]); if (v < 0.5) { k.put([P], { sh: 10 }); for (const d of [-6, 5]) stroke([[x + d, 52], [x - 8 + d + S * 0.4, 84], [x - 6 + d * 0.4 + S, L * 0.86]], 4, rgba(k.H.line, 0.45), 0.05); }
      headBack(k, 0.46); if (v < 0.5) amBow(k, x - 6, 40, 27, k.st.tie || '#23233a', { z: 0.75 }); else amBow(k, 0, 112, 44, k.st.tie || '#23233a'); },
    front(k) { const q = k.q, P = [curve([[-104, 4], [-114, -46], [-80, -108], [-20, -132], [44, -128], [92, -88], [106, -38], q(74, 4, 1.04), q(64, 36, 1.05), q(40, 54, 1.08), q(10, 58, 1.10), q(-20, 54, 1.08), q(-46, 40, 1.05), q(-66, 6, 1.04)])]; k.put(P); for (const [a, b] of [[-44, -60], [2, 2], [46, 56]]) stroke([q(a, 56, 1.09), q(lerp(a, b, 0.5), 66, 1.14), q(b, 76, 1.14)], 4, rgba(k.H.line, 0.32), 0.05);
      const roll = (x, y, a, b) => { const e = ell(x, y, a, b); k.put([e], { sh: 7, rw: 3 }); stroke([[x + a * 0.55, y + 3], [x + a * 0.1, y + b * 0.48], [x - a * 0.5, y], [x - a * 0.05, y - b * 0.42], [x + a * 0.26, y - 1]], 4, rgba(k.H.line, 0.6), 0.1); };
      const v = VW; for (const [y, z] of [[20, 0.92], [-10, 1]]) { roll(lerp(-84, -106, v), y, lerp(31, 21, v) * z, 19 * z); if (v > 0.5) roll(106, y, 21 * z, 19 * z); } } },
  twinbraids: {   // a parting in the middle and two plaits with bows, one in front of each shoulder
    tail(k, sd) { const b = k.B(sd * 88, -8, 1.10), v = VW, x = clamp(b[0], -100, 100), o = sd < 0 ? -1 : 1, S = k.sway, L = (k.st.length || 1.7) * 100, e = [x + o * lerp(-10, 12, v) + S, L]; plait(k, [[x, b[1] - 4], [x + o * 14 + S * 0.2, 52], [x + o * lerp(4, 18, v) + S * 0.6, lerp(52, L, 0.55)], e], 23, k.st.tie || '#5aa0d8'); amBow(k, e[0], e[1] + 1, 21, k.st.tie || '#5aa0d8'); amBow(k, x + o * 4, b[1] + 6, 17, k.st.tie || '#5aa0d8', { z: v > 0.5 ? 1 : 0.8 }); },
    back(k) { headBack(k); HAIR.twinbraids.tail(k, 1); if (VW > 0.5) HAIR.twinbraids.tail(k, -1); },
    front(k) { const q = k.q, P = [k.cap(44), k.side(-76, -4, 13, 22), ...(k.st.fringe ? fringeOf(k, k.st.fringe) : [curve([q(2, 72, 1.12), q(-20, 50, 1.10), q(-52, 26, 1.08), q(-76, 0, 1.05), q(-80, 34, 1.06), q(-40, 70, 1.12)]), curve([q(2, 72, 1.12), q(24, 50, 1.10), q(52, 26, 1.08), q(72, 0, 1.05), q(78, 34, 1.06), q(44, 70, 1.12)])])]; k.put(P); k.glints(P); if (!k.st.fringe) stroke([q(2, 50, 1.1), q(1, 70, 1.14), q(0, 88, 1.16)], 4.4, k.H.line, 0.1); if (VW <= 0.5) HAIR.twinbraids.tail(k, -1); } },
});

// ---------- whole heads
// a shaggy outline: points of fur along a closed line; deep(i) says how long each one is
const amShag = (pts, n, deep, seed = 3, lean = 0.5) => { const S = sample([...pts, pts[0]], n), r = rnd(seed), cx = pts.reduce((a, p) => a + p[0], 0) / pts.length, cy = pts.reduce((a, p) => a + p[1], 0) / pts.length, P = []; for (let i = 0; i < n; i++) { const a = S[i], b = S[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l, o = nx * (a[0] - cx) + ny * (a[1] - cy) > 0 ? 1 : -1, d = (typeof deep === 'function' ? deep(i / n, a) : deep) * (0.7 + 0.6 * r()); P.push([a[0], a[1], 0], [lerp(a[0], b[0], 0.55) + nx * o * d, lerp(a[1], b[1], 0.55) + ny * o * d + Math.abs(d) * lean, 1]); } return curve(P); };
const amTuftIn = (c, list, len = 15, w = 4.4) => { for (const [x, y, dx = 0] of list) stroke([[x - 5 + dx * 0.2, y - len * 0.5], [x, y + len * 0.1], [x + dx, y + len * 0.6]], w, c, 0.05); };
let AM_X = null;                     // the figure being drawn, for what moves by itself (mist, embers)
const amTime = () => AM_X && AM_X.time || 0;

HEADS.none = (k, h, st) => {   // no head: a tall collar, and mist (or embers) rising out of it
  const col = st.collar || '#2b2140', c = fabric(col), lin = fabric(st.lining || '#6a3a86'), mist = st.mist || '#b9a6ec', v = VW, t = amTime(), x = lerp(8, 0, v), top = 34, S = k.sway * 0.25;
  const rim = (y, w, d) => ell(x, y, w, d);
  // the inside of the collar, seen from a little above
  hatPart(k, [[x - 88, top + 4, 1], [x - 70, top - 30], [x, top - 42], [x + 70, top - 30], [x + 88, top + 4, 1], [x + 60, top + 52], [x - 60, top + 52]], mulC(lin[0], 0.62), { sh: 16 });
  g.save(); g.globalAlpha = 0.55; fxFill(mist, rim(top + 8, 62, 18)); g.restore();
  // the mist: soft rounded wisps, thinner as they climb
  const wisp = (dx, hgt, w, p, a, colr) => { const W = [], n = 7; for (let i = 0; i <= n; i++) { const u = i / n, y = top + 20 - hgt * u, s2 = Math.sin(t * 1.5 + p + u * 4.2) * 24 * u; W.push([x + dx * (1 - 0.35 * u) + s2 - S * 2 * u, y, Math.max(1.2, w * (1 - u) ** 0.8 * (1 + 0.18 * Math.sin(p + u * 9 - t)))]); } g.save(); g.globalAlpha = a; g.fillStyle = colr; g.fill(tube(W, 40)); g.restore(); };
  for (const [dx, H1, w, p] of [[-26, 150, 30, 0], [28, 132, 28, 2.1], [0, 196, 32, 4.0]]) wisp(dx, H1, w * 1.28, p, 0.30, mist);
  for (const [dx, H1, w, p] of [[-26, 128, 20, 0], [28, 112, 19, 2.1], [0, 168, 22, 4.0]]) wisp(dx, H1, w, p, 0.55, mixC(mist, '#ffffff', 0.35));
  wisp(4, 110, 12, 4.3, 0.8, mixC(mist, '#ffffff', 0.75));
  if (st.embers !== false) { const e = typeof st.embers === 'string' ? st.embers : '#ffb347', r = rnd(17); for (let i = 0; i < 11; i++) { const p = r(), q = r(), u = (p + t * (0.20 + 0.12 * q)) % 1, X = x + (q - 0.5) * 120 * (1 - 0.3 * u) + Math.sin(t * 2 + i * 1.7) * 12 * u, Y = top + 6 - u * 188, z = (1 - u) ** 0.5 * (4 + 3.4 * q); g.save(); g.globalAlpha = 0.32; fxDot(e, X, Y, z * 2.3); g.globalAlpha = 0.95; fxDot(e, X, Y, z); fxDot('#fff3c0', X, Y, z * 0.45); g.restore(); } }
  // the collar: two wings that stand up and open in front
  const f = lerp(38, 0, v), W = (sd, o) => hatPart(k, [[f + x * 0.3 + sd * 3, 150, 1], [f + x * 0.4 + sd * 5, 112], [f + x * 0.4 + sd * lerp(sd > 0 ? 22 : 40, 34, v), 74], [x + sd * lerp(sd > 0 ? 82 : 76, 84, v), top - 22, 1], [x + sd * 94, top + 22], [x + sd * 88, 92], [x + sd * lerp(86, 92, v), 150, 1], [x + sd * 40, 162]], c, { sh: 15, ...o });
  W(1); W(-1); for (const sd of [-1, 1]) stroke([[f + x * 0.4 + sd * 13, 118], [f + x * 0.4 + sd * lerp(sd > 0 ? 28 : 46, 42, v), 80], [x + sd * lerp(sd > 0 ? 78 : 72, 80, v), top - 4]], 4.4, rgba(st.trim ? fabric(st.trim)[0] : c[3], st.trim ? 1 : 0.7), 0.4);
  if (st.clasp !== false) { const cl = typeof st.clasp === 'string' ? st.clasp : '#c9a24a'; hatForm(k, [ell(f + x * 0.35, 134, 13, 13)], cl, { sh: 4 }); fxDot(mist, f + x * 0.35, 134, 6); }
};
HEADS.tin = (k, h, st) => {   // the tin man: a round can with a jaw on a hinge, rivets, and quite human eyes
  const c = st.color || AM_TIN, s = k.s, e = st.eyes, dk = mixC(mulC(c, 0.5), '#26305a', 0.4), T = fxToned(c, { shade: mixC(mulC(c, 0.72), '#3a3a72', 0.28), shade2: mixC(mulC(c, 0.87), '#4a4a82', 0.16), rim: mixC(c, '#fffaf0', 0.8) }), drop = (h.open || 0) * 20, mx = 38 * s;
  // the neck ring and the jaw behind the face plate
  fxForm(k, [curve([[-46 + mx * 0.4, 84, 1], [46 + mx * 0.4, 84, 1], [52 + mx * 0.3, 118, 1], [-52 + mx * 0.3, 118, 1]])], mulC(c, 0.8), { sh: 8 });
  if (drop > 2) fxFill('#4a1c38', curve([[mx - 58, 50, 1], [mx + 58, 50, 1], [mx + 52, 74 + drop], [mx - 52, 74 + drop]]));
  const J = curve([[mx - 60, 58 + drop, 1], [mx - 30, 64 + drop], [mx, 66 + drop], [mx + 30, 64 + drop], [mx + 60, 58 + drop, 1], [mx + 56, 86 + drop], [mx + 30, 103 + drop], [mx, 107 + drop], [mx - 30, 103 + drop], [mx - 56, 86 + drop]]);
  // the head itself
  const P = curve([[0, -110], [56, -106], [92, -86], [101, -40], [102, 20], [96, 56], [mx + 58, 74, 1], [mx + 30, 62], [mx, 58], [mx - 30, 62], [mx - 58, 74, 1], [-94, 58], [-102, 20], [-101, -40], [-92, -86], [-56, -106]]);
  fxForm(k, [J], mixC(c, '#ffffff', 0.10), { ...T, fill: mixC(c, '#ffffff', 0.10), sh: 10 }); fxForm(k, [P], c, { ...T, sh: 24, rw: 5 });
  amIn(P, () => { stroke([[-88, -66], [-40, -84], [20, -86], [94, -68]], 4.6, rgba(dk, 0.55), 0.6); stroke([[-88, -62], [-40, -80], [20, -82], [94, -64]], 2.6, 'rgba(255,255,255,.55)', 0.6); const x = lerp(-62, -80, VW); stroke([[x, -76], [x - 4, 0], [x + 2, 66]], 4.6, rgba(dk, 0.5), 0.6); stroke([[58 * LX + 12 * s, -100], [74 * LX + 8 * s, -50], [76 * LX + 6 * s, 30]], 13, 'rgba(255,255,255,.4)', 0.05); });
  for (const l of [-60, -30, 0, 30, 60]) { const p = k.B(l, 58, 1.08); if (p[2] > 0.05) amRivet(k, p[0], p[1] + 2, 4, c); } { const x = lerp(-62, -80, VW); for (const y of [-40, -4, 32]) amRivet(k, x - 12, y, 3.6, c); }
  fxBlush(k, st.blushColor || '#f0866a', 0.55);
  fxEyes(k, h, e, (p, sd, z, o) => { const w = 100 * e.w * z ** 0.85, H = 100 * e.h, ring = ell(p[0], p[1] - 1, w * 1.28, H * 1.18); fxLine(ring, k.h.lw * 2, INK); fxFill(mixC(c, '#ffffff', 0.32), ring); fxEye(e, [p[0], p[1]], w, H, o); });
  fxBrows(k, h, st, dk, { t: 8, lift: 1, r: 1.08 });
  // a little spout of a nose
  const n = k.B(0, -14, 1.12), nx = n[0], ny = n[1]; fxForm(k, [curve([[nx - 17 + 4 * s, ny - 11, 1], [nx + 9 * s, ny - 14], [nx + 10 + 15 * s, ny - 10, 1], [nx + 11 + 16 * s, ny + 10, 1], [nx + 8 * s, ny + 15], [nx - 17 + 4 * s, ny + 12, 1]])], mixC(c, '#ffffff', 0.18), { ...T, sh: 7 }); if (VW < 0.5) fxForm(k, [ell(nx + 11 + 15 * s, ny, 5.6, 11)], mulC(c, 0.8), { sh: 3 }); else fxDot(rgba(dk, 0.7), nx, ny + 1, 6);
  // the smile sits on the jaw plate; its hinges are round bolts
  const mw = 30 * Math.cos(h.yaw * D * 0.9), sm = (h.smile || 0) * 9, my = 80 + drop; stroke([[mx - mw, my - sm * 0.7], [mx - mw * 0.4, my + sm * 0.3], [mx + mw * 0.4, my + sm * 0.3], [mx + mw, my - sm * 0.7]], 5.4, INK, 0.3);
  const bolt = (x, y, z) => { hatForm(k, [ell(x, y, 15 * z, 15)], mixC(c, '#ffffff', 0.15), { sh: 5 }); stroke([[x - 8 * z, y + 5], [x + 8 * z, y - 5]], 4.4, dk, 0.8); }; bolt(mx - 58, 62, 1); bolt(mx + 58, 62, lerp(0.6, 1, VW));
};
const amSack0 = HEADS.sack;
HEADS.sack = (k, h, st) => {   // painted: a friendly face in paint on the cloth; straw: tufts out of the neck
  if (st.straw) { const c = fabric(typeof st.straw === 'string' ? st.straw : AM_STRAW); amStrawFan(k, 24 * k.s - 4, 92, 17, 112, 62, c, 5); }
  if (!st.painted) return amSack0(k, h, st);
  const c = st.color || '#dcb878', s = k.s, rope = st.rope || '#8a5a34', dk = mixC(mulC(c, 0.45), '#3a1c3c', 0.4), pn = typeof st.painted === 'string' ? st.painted : '#2f6fb0', e = st.eyes;
  const P = curve([HX(0, -1.10), [-62, -98], HX(-1.02, -0.52), HX(-1.10, 0.02), HX(-0.98, 0.52), [-60 + 20 * s, 90], [-30 + 26 * s, 97], [32 + 26 * s, 97], [64 + 20 * s, 90], HX(1.02, 0.48), HX(1.08 - 0.05 * s, 0.0), HX(1.0, -0.54), [64, -98]]);
  fxForm(k, [P], c, { sh: 25, rw: 4.6 });
  amIn(P, () => { const r = rnd(9); for (let i = 0; i < 60; i++) { const x = -110 + r() * 220, y = -108 + r() * 200; stroke(i & 1 ? [[x - 7, y], [x + 7, y + 1]] : [[x, y - 7], [x + 1, y + 7]], 2.6, rgba(dk, 0.26), 0.3); } const x = lerp(-64, -84, VW); stroke([[x, -100], [x - 8, -20], [x + 4, 88]], 4, rgba(dk, 0.6), 0.3); for (let i = 0; i < 8; i++) { const y = -76 + i * 22; stroke([[x - 13, y - 2], [x + 5, y + 3]], 3.6, rgba(dk, 0.75), 0.3); } for (const d of [-34, -10, 16, 40]) stroke([[d + 28 * s, 98], [d * 1.2 + 26 * s, 82], [d * 1.5 + 22 * s, 70]], 4, rgba(dk, 0.5), 0.05); });
  for (const l of [-42, 42]) { const p = k.B(l, -26, 1); if (p[2] > 0.15) { fxDot(rgba('#d8503c', 0.72), p[0], p[1], 21 * p[2] ** 0.7, 17); for (const d of [-8, 3]) stroke([[p[0] - 12, p[1] + d + 3], [p[0] + 12, p[1] + d]], 2.6, rgba(c, 0.6), 0.2); } }
  fxEyes(k, h, e, (p, sd, z, o) => { const w = 100 * e.w * z ** 0.85, H = 100 * e.h; fxFill(pn, ell(p[0], p[1] - 1, w * 1.36, H * 1.24)); for (const a of [-0.7, 0, 0.7]) stroke([[p[0] + Math.sin(a) * w * 1.25, p[1] - Math.cos(a) * H * 1.16], [p[0] + Math.sin(a) * w * 1.62, p[1] - Math.cos(a) * H * 1.52]], 6.5, pn, 0.3); fxEye(e, [p[0], p[1]], w, H, o); });
  fxBrows(k, h, st, dk, { t: 7.5, lift: 15 });
  const n = k.B(0, -16, 1.06); fxShape(k, [[n[0] - 15, n[1] + 11], [n[0], n[1] - 17, 1], [n[0] + 15, n[1] + 11], [n[0], n[1] + 15]], '#c8452f', 0.55);
  const m = fxAt(k, 0, -42, 1.02); if ((h.open || 0) > 0.05) mouthOn(m, h, { ...st, lips: '#a8322c', mouth: 1.2 }, h.lw); else { const mw = 45 * Math.cos(h.yaw * D * 0.9), sm = 6 + (h.smile || 0) * 14, L = [[m[0] - mw, m[1] - sm * 0.8], [m[0] - mw * 0.45, m[1] + sm * 0.35], [m[0] + mw * 0.45, m[1] + sm * 0.35], [m[0] + mw, m[1] - sm * 0.8]]; stroke(L, 8, '#a8322c', 0.5); for (const q of [L[0], L[3]]) stroke([[q[0] - 4, q[1] + 8], [q[0], q[1]], [q[0] + 4, q[1] - 8]], 5.4, '#a8322c', 0.4); }
  if (st.knot !== false) { const rp = [[-58 + 22 * s, 89], [-20 + 30 * s, 101], [30 + 30 * s, 101], [64 + 20 * s, 88]]; stroke(rp, 21, INK, 0.85); stroke(rp, 13, rope, 0.85); }
};
// a fan of straw pointing down (or any way): n stalks round (x, y), half of the angle in degrees each side
function amStrawFan(k, x, y, n, half, L, c, seed = 3, dir = 90) { const r = rnd(seed), q = []; for (let i = 0; i < n; i++) { const a = (dir + lerp(-half, half, (i + 0.5) / n) + (r() - 0.5) * 12) * D, l = L * (0.66 + 0.5 * r()); q.push([[x, y], [x + Math.cos(a) * l * 0.55, y + Math.sin(a) * l * 0.55 - 4], [x + Math.cos(a) * l, y + Math.sin(a) * l + 3], r()]); } q.sort((a, b) => a[3] - b[3]); for (const [a, b, d] of q) { stroke([a, b, d], 15, INK, 0.45); stroke([a, b, d], 9, r() > 0.4 ? c[0] : r() > 0.5 ? c[3] : mixC(c[0], c[1], 0.35), 0.45); } }

// more kinds of animal head (face.beast.type), drawn here because their faces are flat, not a muzzle on a skull
const AM_BEASTS = {
  ape(k, h, st) { const V = st.beast, pal = Object.assign({ coat: '#8a4a2a', face: '#c99a78', mark: '#4a2418' }, V.palette), c = fabric(pal.coat), f = pal.face, s = k.s, v = VW, S = k.sway * 0.4, e = st.eyes, op = h.open || 0;
    // shaggy head, wider at the jaw, with a crest
    const O = [[0, -122], [-52, -112], [-94, -74], [-112, -14], [-122 + S * 0.4, 48], [-106 + S, 104], [-54 + S, 136], [24 * s, 146], [66 + S * 0.6, 130], [106 + S * 0.6, 92], [118, 40], [108, -20], [88, -78], [48, -112]];
    const F = amShag(O, 34, (u, p) => p[1] < -60 ? 13 : p[1] > 60 ? 25 : 17, 7, 0.35); form([F], { fill: c[0], shade: c[1], shade2: c[2], sh: 26, rim: c[3], rw: 4.6, lw: h.lw });
    k.put([curve([[-20, -112], [-26, -140], [-6 + S, -160, 1], [6, -140], [22 + S, -164, 1], [28, -136], [48 + S, -146, 1], [40, -110]])], { fill: c[0], shade: c[1], shade2: c[2], rim: c[3], sh: 9 });
    amTuftIn(rgba(c[2], 0.7), [[-86, -40, -4], [-96, 6, -4], [-92, 52, -3], [-72, 92, -2], [-34, 118, 0], [70, 108, 4], [96, 62, 4], [-62, -84, -5], [-20, -98, -2], [30, -96, 3]], 24, 5.5); amTuftIn(rgba(c[3], 0.75), [[-74, -58, -4], [-82, 24, -3], [-60, 110, -1], [14, -104, 2], [84, 84, 4]], 20, 4.4);
    // small round ears half under the fur
    for (const sd of [-1, 1]) { const p = k.B(sd * 92, 0, 1.04); if (p[2] > -0.5) { const x = clamp(p[0], -100, 100); fxForm(k, [ell(x, p[1], 15, 21)], f, { sh: 6 }); fxDot(rgba(pal.mark, 0.4), x + 2 * sd, p[1] + 1, 7, 12); } }
    // the bare face: two round eye hollows and a broad muzzle in one form
    const q = (l, a, r = 1.03) => k.q(l, a, r), mz = k.B(0, -34, 1.12), W = 100, mx = mz[0], my = mz[1] + 6 + op * 6;
    const P = curve([q(0, 36), q(-20, 45), q(-48, 38), q(-62, 12), q(-56, -14), [mx - 58, my - 4], [mx - 56, my + 34 + op * 10], [mx - 26, my + 52 + op * 14], [mx + 26, my + 52 + op * 14], [mx + 56, my + 34 + op * 10], [mx + 58, my - 4], q(56, -14), q(62, 12), q(48, 38), q(20, 45)]);
    fxForm(k, [P], f, { sh: 14, rw: 4, shade: mixC(mulC(f, 0.75), pal.coat, 0.4), shade2: mixC(f, pal.coat, 0.25) });
    fxForm(k, [ell(mx, my + 12 + op * 4, 54 * lerp(0.96, 1, v), 37 + op * 8)], mixC(f, '#fff0d8', 0.26), { sh: 9, lw: 0 });
    fxBlush(k, '#e2543c', 0.5); fxEyes(k, h, e, (p, sd, z, o) => fxEye(e, [p[0], p[1]], 100 * e.w * z ** 0.85, 100 * e.h, o));
    for (const sd of [-1, 1]) { const L = sd * e.gap, p = k.B(L, e.y + 24, 1.10), up = (h.brow || 0) * 6, tl = (h.browTilt || 0) * 7; if (p[2] < 0.1) continue; const y = p[1] - up; form([curve([[p[0] - 32 * sd * -1, y + 2 + tl, 1], [p[0] + 14 * sd, y - 14], [p[0] - 8 * sd, y - 17 + tl * 0.4], [p[0] - 28 * sd, y - 6 + tl, 1], [p[0] - 18 * sd, y + 4 + tl], [p[0] - 6 * sd, y - 1, 1], [p[0] + 6 * sd, y + 5], [p[0] + 16 * sd, y + 1, 1], [p[0] + 24 * sd, y + 7]])], { fill: mixC(c[0], pal.mark, 0.35), shade: c[2], sh: 5, lw: h.lw * 0.8, rim: c[3], rw: 2.4 }); }
    const n = k.B(0, -17, 1.16), nx = n[0], ny = n[1]; fxForm(k, [curve([[nx - 26, ny + 5], [nx - 13, ny - 10], [nx, ny - 13], [nx + 13, ny - 10], [nx + 26, ny + 5], [nx + 14, ny + 12], [nx, ny + 9], [nx - 14, ny + 12]])], mixC(f, pal.mark, 0.5), { sh: 5, lw: h.lw * 0.8 }); for (const d of [-1, 1]) fxDot('#2c1420', nx + d * 12, ny + 4, 5, 3.8, d * 0.4); fxDot('rgba(255,240,220,.5)', nx + 5 * LX, ny - 7, 7, 2.8);
    mouthOn([mx, my + 20], h, { ...st, lips: null, mouth: 1.5 }, h.lw);
    // the fringe of the crest falls over the brow
    k.put([curve([[-60, -100], [-50, -66], [-36, -78, 1], [-26, -50], [-8, -72, 1], [8 + 14 * s, -48], [22 + 10 * s, -74, 1], [42 + 8 * s, -58], [54, -86, 1], [62, -96], [30, -118], [-24, -120]])], { fill: c[0], shade: c[1], shade2: c[2], rim: c[3], sh: 10 }); },
  moth(k, h, st) { const V = st.beast, pal = Object.assign({ coat: '#4a3d44', ruff: '#8a7a78', mark: '#241c28' }, V.palette), c = fabric(pal.coat), rf = fabric(pal.ruff), gl = V.glow || '#ff3b2f', s = k.s, v = VW, S = k.sway * 0.5;
    // feathery antennae
    const ant = sd => { const b = k.B(sd * 24, 62, 1.02), o = b[0] < 0 || sd < 0 && v > 0.5 ? -1 : 1, A = [[b[0], b[1] + 8], [b[0] + o * 14 + S * 0.4, b[1] - 46], [b[0] + o * 50 + S, b[1] - 92], [b[0] + o * 96 + S * 1.5, b[1] - 104]], Q = sample(A, 13), L = [], R = [], r = i => 27 * Math.sin(Math.PI * clamp((i - 0.6) / 13.2)) ** 0.8; Q.forEach((p, i) => { if (i < 2) return; const a = Q[i - 1], d = Q[Math.min(13, i + 1)], dx = d[0] - a[0], dy = d[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, tx = dx / l, ty = dy / l, w = r(i); L.push([p[0] + nx * w * 0.35 - tx * 5, p[1] + ny * w * 0.35 - ty * 5, 1], [p[0] + nx * w + tx * 9, p[1] + ny * w + ty * 9, 1]); R.unshift([p[0] - nx * w + tx * 9, p[1] - ny * w + ty * 9, 1], [p[0] - nx * w * 0.35 - tx * 5, p[1] - ny * w * 0.35 - ty * 5, 1]); });
      stroke(A, 15, INK, 0.75); form([curve([...L, [Q[13][0], Q[13][1], 1], ...R])], { fill: rf[0], shade: rf[1], sh: 6, rim: rf[3], rw: 2.6, lw: h.lw * 0.9 }); stroke(A, 7, pal.mark, 0.5); };
    ant(1); ant(-1);
    // the soft ruff of a moth under the chin, then the fuzzy head
    form([amShag([[-96, 60], [-116, 96], [-92, 128], [-36, 146], [20 * s, 150], [50, 142], [98, 122], [110, 92], [90, 58], [0, 40]], 26, 17, 5, 0.6)], { fill: rf[0], shade: rf[1], shade2: rf[2], sh: 20, rim: rf[3], rw: 4.4, lw: h.lw }); amTuftIn(rgba(rf[2], 0.7), [[-76, 108, -3], [-44, 126, -2], [-6, 132, 0], [34, 126, 2], [70, 108, 3]], 20, 5);
    const H = amShag([[0, -112], [-54, -100], [-92, -58], [-106, 0], [-94, 54], [-58, 88], [22 * s, 98], [58, 86], [96, 50], [104, -4], [92, -58], [54, -100]], 38, 9, 9, 0.2); form([H], { fill: c[0], shade: c[1], shade2: c[2], sh: 25, rim: mixC(c[0], '#ffcaa0', 0.45), rw: 4.6, lw: h.lw });
    amIn(H, () => { amTuftIn(rgba(c[3], 0.5), [[-78, -40, -3], [-86, 10, -3], [-70, 54, -2], [-46, -84, -3], [0, -96, 0], [40, -86, 3], [82, -34, 3], [14, 84, 1]], 18, 4.4); });
    // the eyes: great red lamps
    const e = Object.assign({}, st.eyes); fxEyes(k, h, e, (p, sd, z, o) => { const w = 40 * z ** 0.75, hh = 44 * (1 + 0.1 * (o.wide || 0)), x = p[0], y = p[1] + 2, op = 1 - o.blink; g.save(); g.globalAlpha = 0.20; fxDot(gl, x, y, w * 1.42, hh * 1.36); g.globalAlpha = 0.22; fxDot(gl, x, y, w * 1.22, hh * 1.18); g.restore();
      if (op < 0.15 || o.happy > 0.3) { const L = [[x - w * 0.9, y + 6], [x, y + (o.happy > 0.3 ? -16 : 18)], [x + w * 0.9, y + 6]]; stroke(L, 15, INK, 0.5); stroke(L, 8, gl, 0.4); return; }
      const E = ell(x, y, w, hh, sd * -0.16); fxLine(E, k.h.lw * 2.2, INK); fxFill(gl, E); g.save(); g.clip(E); const ix = x + o.look[0] * w * 0.3, iy = y + o.look[1] * hh * 0.3; fxDot(mixC(gl, '#5a0a20', 0.45), x, y - hh * 0.62, w * 1.1, hh * 0.52); fxDot(mixC(gl, '#ffb060', 0.55), ix, iy + hh * 0.22, w * 0.72, hh * 0.6); fxDot(mixC(gl, '#ffe9a0', 0.8), ix, iy + hh * 0.30, w * 0.42, hh * 0.36); for (let i = -2; i <= 2; i++) stroke([[x + i * w * 0.42, y - hh], [x + i * w * 0.5, y], [x + i * w * 0.42, y + hh]], 2, rgba('#5a0a20', 0.22), 0.5); fxDot('#fffaf0', x + w * 0.34 * LX, y - hh * 0.42, w * 0.22, hh * 0.18, -0.4); fxDot('rgba(255,255,255,.8)', x - w * 0.36 * LX, y + hh * 0.46, w * 0.1, hh * 0.08);
      if (o.blink > 0.04) { const yy = y - hh - 6 + o.blink * hh * 1.7; fxFill(c[0], curve([[x - w - 9, y - hh - 16, 1], [x + w + 9, y - hh - 16, 1], [x + w + 9, yy - 6], [x, yy + 7], [x - w - 9, yy - 6]])); stroke([[x - w - 4, yy - 6], [x, yy + 7], [x + w + 4, yy - 6]], 6, INK, 0.5); } g.restore(); }, 33, (e.y || 4) + 2);
    if (V.brows !== false) fxBrows(k, h, st, mixC(pal.ruff, '#ffffff', 0.1), { t: 8, lift: 22, w: 12, r: 1.08 });
    const m = fxAt(k, 0, -48, 1.02); if ((h.open || 0) > 0.05) mouthOn(m, h, { ...st, lips: null, mouth: 0.6 }, h.lw); else { const mw = 14 * Math.cos(h.yaw * D), sm = 3 + (h.smile || 0) * 5, L = [[m[0] - mw, m[1] - sm], [m[0], m[1] + sm * 0.5], [m[0] + mw, m[1] - sm]]; stroke(L, 7, INK, 0.3); stroke(L, 3.4, rf[3], 0.2); } },
};

// ---------- cloth patterns that follow the limb: stripes, pinstripes, gingham, plaid
const AM_PATTERN = { stripes: 1, pinstripes: 1, gingham: 1, plaid: 1 };
const amShade = (paths, c = '#5a2a5e', k = 1) => form(paths, { fill: 'rgba(0,0,0,0)', lw: 0, shade: rgba(c, 0.30 * k), shade2: rgba(c, 0.20 * k), sh: 0.05 * cam.s, rim: 'rgba(255,240,205,.45)', rw: 4.6 * WEIGHT });
// the grid of a check, turned to run along d (a direction on the page) from the point o
function amGrid(paths, o, d, kind, col, base, q) { const a = Math.atan2(d[1], d[0]) - Math.PI / 2, n = (kind === 'gingham' ? 17 : 46) * q, R = 700, bands = (w, off) => { let s = ''; for (let i = -14; i < (kind === 'gingham' ? 46 : 16); i++) s += `M${F1(-R)} ${F1((i + off) * n)}h${2 * R}v${F1(w * n)}h${-2 * R}Z`; return s; }, cols = (w, off) => { let s = ''; for (let i = -14; i < 14; i++) s += `M${F1((i + off) * n)} ${F1(-R)}h${F1(w * n)}v${2 * R}h${F1(-w * n)}Z`; return s; };
  g.save(); clipTo(paths); g.translate(o[0], o[1]); g.rotate(a); if (kind === 'gingham') { const c = rgba(col || '#fff8ea', 0.52); g.fillStyle = c; g.fill({ d: bands(0.5, 0) }); g.fill({ d: cols(0.5, 0) }); } else { const c = col || '#241c2c', l = mixC(base, '#ffe2a0', 0.55); g.fillStyle = rgba(c, 0.50); g.fill({ d: bands(0.46, 0) }); g.fill({ d: cols(0.46, 0) }); g.fillStyle = rgba(l, 0.75); g.fill({ d: bands(0.045, 0.70) }); g.fill({ d: cols(0.045, 0.70) }); } g.restore(); }
// at: 'arm' or 'leg' with its number i (undefined = both legs), or nothing for the trunk
function amPattern(X, paths, kind, col, base, at, i) {
  const { S, T, legs, arms } = X, q = Math.pow(S.h, 0.8), st = kind === 'stripes', w = (st ? 24 : 4.4) * q, line = P => { const D1 = P.map(pt); g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = col || (st ? '#c8322f' : '#3a4a86'); g.stroke(curve(D1, false)); };
  const grid = (P, a, b) => { const o = pt(a), e = pt(b), L = Math.hypot(e[0] - o[0], e[1] - o[1]) || 1; amGrid(P, o, L < 6 ? [0, 1] : [(e[0] - o[0]) / L, (e[1] - o[1]) / L], kind, col, base, q); };
  // along a limb of points A with radii r: a stripe at each angle round it
  const along = (P, A, r, n) => { g.save(); clipTo(P); const D3 = A.map(pt), nn = A.map((p, j) => nrm(cross(sub(A[Math.min(j + 1, A.length - 1)], A[Math.max(0, j - 1)]), VIEWD))); for (let k = 0; k < n; k++) { const f = (k + 0.5) / n * Math.PI - Math.PI / 2, v = Math.sin(f); const C3 = A.map((p, j) => pt(add(add(p, nn[j], r[j] * v), VIEWD, r[j] * Math.cos(f)))), hw = j => (st ? r[j] * cam.s * Math.cos(f) * Math.PI / n * 0.27 : w * 0.5) , nx = j => { const a = D3[Math.max(0, j - 1)], b = D3[Math.min(D3.length - 1, j + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; }; g.fillStyle = col || (st ? '#c8322f' : '#3a4a86'); g.fill(curve([...C3.map((p, j) => [p[0] + nx(j)[0] * hw(j), p[1] + nx(j)[1] * hw(j)]), ...C3.map((p, j) => [p[0] - nx(j)[0] * hw(j), p[1] - nx(j)[1] * hw(j)]).reverse()])); } g.restore(); };
  if (at === 'arm') { const a = arms[i], P = paths; if (!P[0]) return; if (st || kind === 'pinstripes') along(P, [add(a.sh, sub(a.el, a.sh), -0.25), a.sh, at3(a.sh, a.el, 0.5), a.el, at3(a.el, a.wr, 0.5), a.wr], [0.07, 0.068, 0.062, 0.054, 0.046, 0.042].map(v => v * S.armT), st ? 5 : 6); else { g.save(); if (P[1]) outside(P[1]); grid([P[0]], a.sh, a.el); g.restore(); if (P[1]) grid([P[1]], a.el, a.wr); } if (VW >= 0.5 || !i) amShade(P, '#5a2a5e', 0.8); return; }
  if (at === 'leg') { const one = j => { const l = legs[j], r0 = S.rH * 0.95, HZ = VW < 0.5 ? 0.35 : 1, up2 = T(0.34, 0.01, (j ? -1 : 1) * S.hipW * HZ), hp = T(0.02, 0.01, (j ? -1 : 1) * S.hipW * HZ), rw = r0 * lerp(1.45, 1, VW), rk = 0.054 * S.legT + 0.014; if (st || kind === 'pinstripes') along(paths, [up2, hp, at3(l.hip, l.knee, 0.6), l.knee, at3(l.knee, l.ank, 0.5), l.ank], [rw, rw, lerp(r0, rk, 0.6), rk, 0.060 * S.legT, 0.036 * S.legT + 0.024], st ? 6 : 9); else grid(paths, l.hip, l.knee); };
    if (i !== undefined) one(i); else if (VW < 0.5) one(0); else for (const j of [1, 0]) { const a = pt(at3(legs[0].hip, legs[1].hip, 0.5)), b = pt(at3(legs[0].ank, legs[1].ank, 0.5)), s = Math.sign(pt(legs[j].hip)[0] - a[0]) || 1; g.save(); g.clip({ d: poly([[a[0], a[1] - 400], a, b, [b[0], b[1] + 200], [b[0] + s * 900, b[1] + 200], [a[0] + s * 900, a[1] - 400]]) }); one(j); g.restore(); }
    amShade(paths); return; }
  if (st || kind === 'pinstripes') { g.save(); clipTo(paths); const n = st ? 24 : 34; for (let k = 0; k < n; k++) { const a = (k + 0.5) / n * 2 * Math.PI, P = []; for (const u of [1.08, 0.94, 0.75, 0.55, 0.35, 0.15, 0.03]) { const p = X.ring(Math.min(u, 0.99), a, 0.004); if (p) P.push(u > 1 ? add(p, X.up, 0.05) : p); } if (P.length < 4) continue; const m = X.ring(0.55, a, 0.004); if (!m || dot(nrm([Math.cos(a), 0, Math.sin(a)]), VIEWD) < -0.05) continue; const e = P[P.length - 1]; P.push(add(e, [0, -0.25 * S.h, 0]), add(e, [0, -0.6 * S.h, 0])); line(P); } g.restore(); } else grid(paths, T(1, 0, 0), T(0, 0, 0));
  amShade(paths);
}
// the skirt: pleats (every other fold in the trim colour) and the patterns above
function amSkirt(X, paths, lg, c) {
  if (AM_PATTERN[lg.pattern]) amPattern(X, paths, lg.pattern, lg.trim, c[0]); if (!lg.pleats) return;
  const b = paths[0].bb, t = paths[1].bb, y0 = t[1] + (t[3] - t[1]) * 0.15, tr = lg.trim && fabric(lg.trim), n = 9, at = (f, y) => { const v = Math.sin(f), k = clamp((y - y0) / (b[3] - y0)); return [lerp(lerp(t[0], t[2], 0.5 + v / 2), lerp(b[0], b[2], 0.5 + v / 2), k ** 0.9), y + 3]; };
  g.save(); clipTo(paths); for (let i = 0; i < n; i++) { const f0 = (i + 0.10) / n * Math.PI - Math.PI / 2, f1 = (i + 0.62) / n * Math.PI - Math.PI / 2; if (tr) { g.fillStyle = tr[0]; g.fill({ d: poly([at(f0, lerp(y0, b[3], 0.10)), at(f1, b[3] + 20), at(f0 - 0.03, b[3] + 20)]) }); } stroke([at(f0, y0 + 6), at(f0, lerp(y0, b[3], 0.5)), at(f0 - 0.02, b[3])], LW() * 1.3, rgba(c[2], 0.9), 0.4); } g.restore(); amShade(paths);
}

// a cord or ring round a limb: only the half that faces the viewer
// ---------- shaggy fur: locks added to a garment's shape where a ray from inside the limb leaves it. The rays come from the pose, so the locks stay put while it moves.
let AM_RAYS = null;
const amFlat = p => { const O = [], K = p.d.match(/[a-zA-Z]|-?[\d.]+(?:e-?\d+)?/g) || []; let c = [], x = 0, y = 0, m = ''; const N = () => +K[i++]; let i = 0; while (i < K.length) { if (/[a-zA-Z]/.test(K[i])) m = K[i++]; if (m === 'M') { if (c.length > 2) O.push(c); x = N(); y = N(); c = [[x, y]]; m = 'L'; } else if (m === 'L') { x = N(); y = N(); c.push([x, y]); } else if (m === 'C') { const [a, b, d, e, X, Y] = [N(), N(), N(), N(), N(), N()]; for (const t of [0.34, 0.67, 1]) { const s = 1 - t; c.push([s * s * s * x + 3 * s * s * t * a + 3 * s * t * t * d + t * t * t * X, s * s * s * y + 3 * s * s * t * b + 3 * s * t * t * e + t * t * t * Y]); } x = X; y = Y; } else if (m === 'A') { i += 5; x = N(); y = N(); c.push([x, y]); } else if (m === 'Z' || m === 'z') continue; else return []; } if (c.length > 2) O.push(c); return O; };
const amHit = (c, x, y) => { let k = false; for (let i = 0, j = c.length - 1; i < c.length; j = i++) if ((c[i][1] > y) !== (c[j][1] > y) && x < (c[j][0] - c[i][0]) * (y - c[i][1]) / (c[j][1] - c[i][1]) + c[i][0]) k = !k; return k; };
function amFurred(paths) {
  const list = Array.isArray(paths) ? paths : [paths], F = list.flatMap(amFlat), P = new Path2D(), inn = (x, y) => F.some(c => amHit(c, x, y)); if (!F.length) return paths; let any = false;
  for (const { o, n, d, lim, l, w } of AM_RAYS) { if (!inn(o[0], o[1])) continue; let t = 0; while (t < lim && inn(o[0] + n[0] * (t + 4), o[1] + n[1] * (t + 4))) t += 4; if (t >= lim) continue;
    const e = [o[0] + n[0] * (t - 7), o[1] + n[1] * (t - 7)], a = [e[0] - d[0] * w, e[1] - d[1] * w], b = [e[0] + d[0] * w, e[1] + d[1] * w], z = [e[0] + n[0] * (l * 0.55 + 7) + d[0] * (l * 0.55 + w * 0.6), e[1] + n[1] * (l * 0.55 + 7) + d[1] * (l * 0.55 + w * 0.6)], Q = [a, [(a[0] + z[0]) / 2 + n[0] * l * 0.13, (a[1] + z[1]) / 2 + n[1] * l * 0.13], z, b]; if ((b[0] - a[0]) * (z[1] - a[1]) - (b[1] - a[1]) * (z[0] - a[0]) > 0) Q.reverse();
    Q.forEach((v, i) => { box(P, v[0], v[1]); i ? P.lineTo(v[0], v[1]) : P.moveTo(v[0], v[1]); }); P.closePath(); any = true; }
  return any ? [...list, P] : paths;
}
// big round goggles worn on the eyes, over a hood: the lenses are the eyes, so they look and blink
function amGoggles(k, w, st) { const h = k.h, e = Object.assign({ gap: 26, y: -4, c: [] }, st && st.eyes), c = fabric(w.lens), rim = fabric(w.rim || w.trim || '#3a404c'), a0 = k.B(-e.gap - 2, e.y + 1, 1.10), a1 = k.B(e.gap + 2, e.y + 1, 1.10); stroke([[a0[0], a0[1] - 4], [(a0[0] + a1[0]) / 2, a0[1] - 9], [a1[0], a1[1] - 4]], 20, INK, 1); stroke([[a0[0], a0[1] - 4], [(a0[0] + a1[0]) / 2, a0[1] - 9], [a1[0], a1[1] - 4]], 11, rim[0], 1);
  fxEyes(k, h, e, (p, sd, z, o) => { const a = 40 * z ** 0.8, b = 41, x = p[0], y = p[1], P = ell(x, y, a, b); g.lineWidth = 20; g.strokeStyle = INK; g.stroke(P); g.lineWidth = 12; g.strokeStyle = rim[0]; g.stroke(P); fxFill(c[0], P); g.save(); g.clip(P); fxDot(c[1], x, y - b * 0.75, a * 1.25, b * 0.62); fxDot(mixC(c[0], '#ffe9a0', 0.5), x + o.look[0] * 5, y + b * 0.42, a * 0.66, b * 0.42);
    if (o.happy > 0.3 || o.blink > 0.85) stroke([[x - a * 0.62, y + 7], [x, y + (o.happy > 0.3 ? -15 : 17)], [x + a * 0.62, y + 7]], 11, INK, 0.5); else { const q = 1 - o.blink, ix = x + o.look[0] * a * 0.35, iy = y + o.look[1] * b * 0.28; fxDot(INK, ix, iy, a * 0.30 * (1 + 0.4 * (o.wide || 0)), b * 0.62 * Math.max(0.12, q)); fxDot('#fffaf0', ix + 5, iy - b * 0.26 * q, 5.4, 6.4 * q); }
    stroke([[x - a * 0.72, y - 3], [x - a * 0.5, y - b * 0.52], [x - a * 0.02, y - b * 0.74]], 7, 'rgba(255,252,235,.85)', 0.1); g.restore(); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke(P); }, e.gap + 2, e.y + 1); }
const amHoop = (p, d, r, w, col) => { const P = disc(p, d, r, 28), a = pt(p), e = pt(add(p, nrm(d), 0.1)), x = e[0] - a[0], y = e[1] - a[1], L = Math.hypot(x, y) || 1, face = dot(nrm(d), VIEWD) > 0 ? 1 : -1, F = P.map(v => [v, ((v[0] - a[0]) * x + (v[1] - a[1]) * y) / L * face, (v[0] - a[0]) * -y / L + (v[1] - a[1]) * x / L]).filter(v => v[1] >= -0.01).sort((m, n) => m[2] - n[2]).map(v => v[0]); if (F.length > 2) { stroke(F, w + 6, INK, 0.9); stroke(F, w, col, 0.9); } };

// ---------- clothes that are worn over (or instead of) the usual garments
const AM_WEAR = ['tailcoat', 'cravat', 'jabot', 'straw', 'fringe', 'chaps', 'tattoo', 'hero', 'cracks', 'flightarmor', 'shag_', 'chevron_', 'coat_'];
// what the new clothes need from the ordinary ones, and football pads, which change the shoulders themselves
function amDress(w, S) {
  if (w.pads) { const k = typeof w.pads === 'number' ? w.pads : 1; S.shW *= 1 + 0.20 * k; S.rS *= 1 + 0.30 * k; S.rib = Object.assign({}, S.rib, { r: S.rib.r * (1 + 0.10 * k) }); }
  if (!(w.tailcoat || w.hero || w.flightarmor || w.fur && w.fur.color !== undefined || w.fur && w.fur.full || w.top && w.top.chevron)) return w;
  const o = Object.assign({}, w), top = w.top || {};
  if (w.tailcoat) { const t = amObj(w.tailcoat); o.coat_ = { shirt: top.color || '#fbf6ea' }; o.top = { color: t.color || '#2c3866', sleeves: 1.80, length: 0.12, collar: 'none', loose: top.loose || 0.1 }; delete o.vest; }
  if (w.hero) { const h = amObj(w.hero), c = h.color || '#8fc93a'; o.top = Object.assign({ collar: 'none' }, top, { color: c, sleeves: 1.92, length: 0.1, loose: -0.55 }); o.legs = Object.assign({}, w.legs, { color: c, length: 1.92 }); if (w.belt === undefined) o.belt = h.trim || h.second || '#2f3440'; }
  if (w.flightarmor) { const f = amObj(w.flightarmor), c = f.color || '#1f7f86'; o.top = { color: c, sleeves: 1.86, length: 0.1, collar: 'none', loose: 0.1 }; o.legs = { color: c, length: 1.9 }; }
  if (w.fur && typeof w.fur === 'object') { const f = w.fur; if (f.full) { delete o.fur; const c = f.color || '#8a4a2a'; o.shag_ = { color: c, tip: f.tip }; o.top = { color: c, sleeves: 1.84, length: 0.16, collar: 'none', loose: 0.5 }; o.legs = { color: c, length: 1.80, wide: 0.5 }; } else o.fur = f.color || '#8a4a2a'; }
  if (top.chevron) o.chevron_ = top.chevron;
  return o;
}
function amOutfit(X, wear, G, d) {
  if (!AM_WEAR.some(k => wear[k])) return G;
  const { S, T, legs, arms, flow, up } = X, { q, px, E, onLeg, onArm, inflate, ring, armR, legR, strap } = d, base = Object.assign({}, G), on = n => wear[n] && amObj(wear[n]), fat = 1 + 0.5 * S.w, far = (i, c) => i && VW < 0.5 ? fabric(mulC(c[0], 0.86)) : c;
  const dotB = (p, r, c, e = 2.6) => { fxDot(INK, p[0], p[1], (r + e) * q); fxDot(c, p[0], p[1], r * q); fxDot('rgba(255,250,225,.8)', p[0] + r * 0.3 * q * LX, p[1] - r * 0.35 * q, r * 0.28 * q); };
  const armLine = (a, u0, u1, v) => [0, 0.25, 0.5, 0.75, 1].map(k => { const u = lerp(u0, u1, k), n = nrm(cross(u <= 1 ? sub(a.el, a.sh) : sub(a.wr, a.el), VIEWD)); return add(add(onArm(a, u), n, armR(u) * v), VIEWD, armR(u) * 0.9); });
  const legLine = (l, u0, u1, v) => [0, 0.25, 0.5, 0.75, 1].map(k => { const u = lerp(u0, u1, k), n = nrm(cross(sub(l.ank, l.hip), VIEWD)); return add(add(onLeg(l, u), n, legR(u) * v), VIEWD, legR(u) * 0.9); });
  const armShape = (a, u0, u1, pad = 0.004) => { const o = [], n = 6; for (let i = 0; i <= n; i++) { const u = lerp(u0, u1, i / n); o.push(R4(onArm(a, u), armR(u) + pad)); } return sw(o, 18); };
  const legShape = (l, u0, u1, pad = 0.004) => { const o = [], n = 7; for (let i = 0; i <= n; i++) { const u = lerp(u0, u1, i / n); o.push(R4(onLeg(l, u), legR(u) + pad)); } return sw(o, 20); };
  const armTube = (a, u0, u1, p0, p1 = p0) => cyl(onArm(a, u0), onArm(a, u1), armR(u0) + p0, armR(u1) + p1), legTube = (l, u0, u1, p0, p1 = p0) => cyl(onLeg(l, u0), onLeg(l, u1), legR(u0) + p0, legR(u1) + p1);
  const toward = a => dot(nrm(sub(a.wr, a.el)), VIEWD) > 0.8, bodyClip = fn => { g.save(); X.clip(); fn(); g.restore(); };
  const wrap_ = (k, fn) => { const o = G[k]; G[k] = (...a) => fn(o ? () => o(...a) : () => {}, ...a); };

  // ---- the tailcoat: the garment itself is the coat; here come its open front, its tails and its cuffs
  const tc = on('tailcoat'); if (tc) {
    const c = fabric(tc.color || '#2c3866'), un = fabric(tc.under || '#f2ead6'), sh = fabric(wear.coat_.shirt), lap = fabric(tc.trim || mulC(c[0], 0.84)), bt = tc.buttons === true || !tc.buttons ? '#f2c14e' : tc.buttons, fc = tc.facings && fabric(tc.facings), cf = tc.cuffs && fabric(tc.cuffs === true ? (tc.facings || c[0]) : tc.cuffs), L = (tc.length === undefined ? 1 : tc.length) * lerp(0.40, 0.46, clamp(S.h - 0.6)) * S.h, frock = !!tc.frock || !!tc.facings || !!tc.cuffs;
    const W = T(0.17, S.waist.f * 0.6, 0), H = T(0.0, -0.004, 0), dn = len(sub(H, W)), edge = e => (frock ? lerp(34, 66, smooth(e * 1.1)) : lerp(58, 114, smooth(e * 1.2))) * D;
    const legX = (y, m) => { const xs = legs.map(l => { const f = y > l.knee[1] ? clamp((l.hip[1] - y) / ((l.hip[1] - l.knee[1]) || 1)) : 1 + clamp((l.knee[1] - y) / ((l.knee[1] - l.ank[1]) || 1)); return onLeg(l, f)[0]; }); return m < 0 ? Math.min(...xs) : Math.max(...xs); };
    const at = (th, e, s = 1) => { const m = e * (L + dn), k = smooth(m / (dn * 1.1)), y = m < dn ? at3(W, H, m / dn) : add(H, [0, -(m - dn), 0]), ex = Math.max(0, m - dn), rx = lerp(S.waist.r + 0.010, S.rH * 1.10 + 0.012, k) + ex * 0.10, rz = lerp(S.waist.w + S.waist.r + 0.010, S.hipW + S.rH * 0.98 + 0.012, k) + ex * 0.12, co = Math.cos(th); let p = add(y, [co * rx - flow * 0.42 * ex, 0.10 * Math.abs(flow) * ex, s * Math.sin(th) * rz]); if (co < 0) p[0] = lerp(p[0], Math.min(p[0], legX(p[1], -1) - 0.055 * S.legT - ex * 0.10), smooth(ex / 0.12) * (frock ? Math.min(1, -co * 1.6) : clamp((-co - 0.45) * 2))); p[1] = Math.max(p[1], 0.05); if (k < 1) { const w0 = X.ring(0.17, s * th, -0.010); if (w0) p = at3(w0, p, k); } return p; };
    const E9 = [0, 0.12, 0.26, 0.42, 0.6, 0.8, 1], cornered = P => P.map((p, i) => [...pt(p), i === 0 || i === P.length - 1 ? 1 : 0]);
    const flap = (s, col, to = Math.PI) => { const ed = E9.map(e => at(VW >= 0.5 ? Math.max(edge(e), Math.PI / 2) : edge(e), e, s)), hem = [0.25, 0.5].map(v => at(lerp(VW >= 0.5 ? Math.max(edge(1), Math.PI / 2) : edge(1), to, v), 1, s)), back_ = e => { if (VW >= 0.5 || s < 0) return at(to, e, s); let b = null; for (let t = 180; t >= Math.max(96, edge(e) / D + (frock ? 3 : 40 * Math.min(1, e * 2))); t -= 6) { const v = at(t * D, e, s); if (!b || pj(v)[0] < pj(b)[0]) b = v; } return b; }, bk = E9.slice().reverse().map(back_), fat_ = !frock && s > 0 && VW < 0.5 && ed.forEach((p, j) => { const d = 0.075 * S.h * smooth(E9[j] * 2.4) - (pj(p)[0] - pj(bk[6 - j])[0]) * LX / cam.s; if (d > 0) p[0] += d * 1.2; }), FL = curve([...cornered(ed), ...hem.map(pt), ...bk.map((p, i) => [...pt(p), i === 6 ? 1 : 0])]); cloth([FL], col, { sh: 0.035 }); g.save(); clipTo([FL]); if (fc) { g.save(); stroke(ed.slice(3).map(pt), 0.05 * cam.s, fc[0], 0.7); g.restore(); } stroke([0.25, 0.5, 0.75, 0.97].map(e => pt(at(lerp(edge(e), to, 0.5), e, s))), LW() * 0.95, FOLD, 0.1); g.restore(); };
    wrap_('back', o => { o(); flap(-1, fabric(mulC(c[0], VW < 0.5 ? 0.72 : 0.66))); if (VW >= 0.5) flap(1, fabric(mulC(c[0], 0.66))); });
    const sideOf = (m, u) => m * q * fat * (u > 0.75 ? lerp(0.088, 0.066, (u - 0.75) / 0.3) : u > 0.4 ? lerp(0.066, 0.088, (u - 0.4) / 0.35) : lerp(0.092, 0.066, u / 0.4));
    const front = () => { const us = [1.04, 0.92, 0.76, 0.58, 0.40, 0.24, 0.13], e2 = m => us.map((u, i) => i ? E(u, sideOf(m, u), 0.012) : pt(T(1.07, 0.02, m * 0.062 * q * fat))), A = e2(1), B = e2(-1), low = [E(0.065, 0.034 * q, 0.012), E(0.115, 0, 0.012), E(0.065, -0.034 * q, 0.012)];
      if (VW < 0.5) flap(1, c); else for (const s of [-1, 1]) { const ed = E9.map(e => [edge(e), e]).filter(v => v[0] < 1.5), P = ed.map(([t, e]) => at(t, e, s)), top2 = ed[ed.length - 1][1], bk = E9.filter(e => e <= top2).reverse().map(e => at(Math.PI / 2, e, s)), F = curve([...cornered(P), ...cornered(bk)]); cloth([F], c, { sh: 0.02 }); if (fc) { g.save(); clipTo([F]); stroke(P.slice(3).map(pt), 0.05 * cam.s, fc[0], 0.7); g.restore(); } }
      { const hi = pt(T(0.62, 0, 0)), low2 = pt(T(0.10, 0, 0)), dx = low2[0] - hi[0], dy = low2[1] - hi[1], l = Math.hypot(dx, dy) || 1, n = [-dy / l * 300, dx / l * 300]; g.save(); g.clip({ d: poly([[low2[0] + n[0], low2[1] + n[1]], [low2[0] - n[0], low2[1] - n[1]], [hi[0] - n[0], hi[1] - n[1]], [hi[0] + n[0], hi[1] + n[1]]]) }); cloth(inflate(0.012), c, { sh: 0.055, rw: 5 }); g.restore(); }
      g.save(); clipTo(inflate(0.014)); const V = curve([...A.map((p, i) => [...p, i === 0 ? 1 : 0]), [...low[0], 1], [...low[1], 1], [...low[2], 1], ...B.slice().reverse().map((p, i) => [...p, i === 6 ? 1 : 0])]); cloth([V], un, { sh: 0.03 });
      // the shirt in the neck of the waistcoat, then its buttons
      const w = 0.060 * q * fat, VS = curve([[...pt(T(1.07, 0.02, w)), 1], E(0.90, w * 0.92, 0.014), [...E(0.70, 0, 0.014), 1], E(0.90, -w * 0.92, 0.014), [...pt(T(1.07, 0.02, -w)), 1], pt(T(1.0, 0.075 * q, 0))]); g.save(); clipTo([V]); cloth([VS], sh, { sh: 0.015 }); if (tc.plaid) amGrid([V], E(0.6, 0), [0, 1], 'plaid', undefined, un[0], q * 0.5); g.restore();
      for (const u of [0.60, 0.46, 0.32, 0.19]) dotB(E(u, 0.004, 0.014), 4.6, bt, 2.2);
      // edges, facings or lapels
      for (const [P, m] of [[A, 1], [B, -1]]) { if (fc) { const O = us.map((u, i) => i ? E(u, sideOf(m, u) + m * 0.050 * q * fat * lerp(0.7, 1, clamp(1 - u)), 0.012) : pt(T(1.07, 0.02, m * 0.105 * q * fat))); cloth([curve([...P.map((p, i) => [...p, i === 0 || i === 6 ? 1 : 0]), ...O.slice().reverse().map((p, i) => [...p, i === 6 || i === 0 ? 1 : 0])])], fc, { sh: 0.012 }); for (const j of [1, 2, 3, 4, 5]) dotB([lerp(P[j][0], O[j][0], 0.62), lerp(P[j][1], O[j][1], 0.62)], 5.4, bt, 2.4); }
        else { const z = v => m * v * q * fat; cloth([curve([[...pt(T(1.09, -0.012, z(0.075))), 1], E(0.955, z(0.112), 0.014), [...E(0.885, z(0.160), 0.014), 1], [...E(0.855, z(0.122), 0.016), 1], [...E(0.835, z(0.158), 0.016), 1], E(0.66, z(0.112), 0.016), [...E(0.46, sideOf(m, 0.46), 0.016), 1], E(0.66, sideOf(m, 0.66) * 0.96, 0.016), E(0.90, sideOf(m, 0.9), 0.014)])], lap, { sh: 0.012 }); for (const u of [0.40, 0.27]) dotB(E(u, sideOf(m, u) + z(0.040), 0.012), 6.4, bt); } }
      g.restore();
      // the coat's standing collar round the back of the neck
      const R = [-150, -115, -80, 80, 115, 150].map(v => v * D), ck = (a, y) => T(y, 0.074 * q * fat * Math.cos(a) + 0.004, 0.082 * q * fat * Math.sin(a)); for (const s of [1, -1]) { const P = [58, 85, 115, 150].map(v => ck(s * v * D, 1.075)); if (s < 0 && VW < 0.5) continue; stroke(P.map(pt), 0.052 * cam.s * q + 6, INK, 0.75); stroke(P.map(pt), 0.052 * cam.s * q, (fc || lap)[0], 0.75); }
      for (const s of [1, -1]) cloth([curve([[...pt(T(1.13, 0.050 * q * fat, s * 0.052 * q)), 1], [...pt(T(1.12, 0.080 * q * fat, s * 0.012 * q)), 1], [...pt(T(1.03, 0.098 * q * fat, s * 0.038 * q)), 1], [...pt(T(1.05, 0.060 * q * fat, s * 0.074 * q)), 1]])], sh, { sh: 0.008, rw: 2.6 }); };
    wrap_('collar', o => { front(); o(); });
    if (cf) wrap_('armOver', (o, i, a) => { o(); if (toward(a)) return; const k = far(i, cf), dd = sub(a.wr, a.el); cloth([armTube(a, 1.50, 1.80, 0.010, 0.020)], k, { sh: 0.016 }); const n = nrm(cross(dd, VIEWD)); for (const v of [-0.4, 0.4]) { const p = add(add(onArm(a, 1.60), n, armR(1.6) * v), VIEWD, armR(1.6)); dotB(pt(p), 4.4, bt, 2); } });
  }
  // ---- what is tied at the throat
  const cr = on('cravat') || on('jabot'); if (cr) wrap_('collar', o => { o(); const c = fabric(cr.color || '#fdfaf2'), jb = !!wear.jabot, R = [-70, -35, 0, 35, 70, 105, 140].map(v => (v - 20 * VW) * D), nk = (a, y) => T(y, 0.066 * q * fat * Math.cos(a) + 0.012, 0.070 * q * fat * Math.sin(a)), P = R.map(a => pt(nk(a, 1.10 - 0.03 * Math.cos(a)))); stroke(P, 0.062 * cam.s * q + 7, INK, 0.85); stroke(P, 0.062 * cam.s * q, c[0], 0.85); stroke(R.map(a => pt(nk(a, 1.115 - 0.03 * Math.cos(a)))), LW() * 0.8, rgba(c[2], 0.6), 0.2);
    const n = jb ? 4 : 2, u0 = 0.99; for (let j = n - 1; j >= 0; j--) { const u = u0 - (j + 1) * (jb ? 0.082 : 0.085), w = (0.034 + 0.010 * j) * q * fat, a = pt(X.front(u0 - j * 0.06, w * 0.35, 0.020) || T(1, 0.08, 0)), b = pt(X.front(u0 - j * 0.06, -w * 0.35, 0.020) || T(1, 0.08, 0)), Q = []; for (let i = 0; i <= 6; i++) Q.push([...E(u + (i % 2 ? 0.012 : -0.022), lerp(w * 1.25, -w * 1.25, i / 6), 0.022), i % 2]); cloth([curve([[...b, 1], [...a, 1], ...Q])], c, { sh: 0.010, rw: 3 }); for (const v of [-0.4, 0.3]) stroke([[lerp(a[0], b[0], 0.5 + v * 0.4), lerp(a[1], b[1], 0.5) + 6], E(u + 0.02, -w * 1.2 * v, 0.022)], LW() * 0.8, rgba(c[2], 0.55), 0.1); }
    const k = pt(X.front(0.99, 0, 0.024) || T(1, 0.09, 0)); cloth([ell(k[0], k[1] - 4, 0.026 * cam.s * q, 0.022 * cam.s * q)], c, { sh: 0.008, rw: 3 }); if (cr.gem) dotB([k[0], k[1] - 3], 7, cr.gem); });

  // ---- straw that pushes out of the clothes
  const sw_ = on('straw'); if (sw_) { const c = fabric(sw_.color || AM_STRAW), rope_ = (p, dd, R, dk) => amHoop(p, dd, R, 7 * q, mulC(sw_.rope || '#8a5a34', dk)); const stalks = (p, dir, n, spread, L, seed, dk = 1, cone = 0) => { const r = rnd(seed), a0 = pt(p), a1 = pt(add(p, nrm(dir), 0.1)), base0 = Math.atan2(a1[1] - a0[1], a1[0] - a0[0]), Q = []; for (let i = 0; i < n; i++) { const v = (i + 0.5) / n * 2 - 1, a = base0 + (v * spread + (r() - 0.5) * 16) * D, l = L * (0.62 + 0.55 * r()) * cam.s, o = [a0[0] - Math.sin(base0) * v * cone * cam.s, a0[1] + Math.cos(base0) * v * cone * cam.s]; Q.push([o, [o[0] + Math.cos(a) * l * 0.55, o[1] + Math.sin(a) * l * 0.55 - 2], [o[0] + Math.cos(a) * l, o[1] + Math.sin(a) * l + 4 * v * v], r()]); } Q.sort((x, y) => x[3] - y[3]); for (const [x, y, z, k] of Q) { stroke([x, y, z], 9.5 * q, INK, 0.5); stroke([x, y, z], 5.4 * q, mulC(k > 0.6 ? c[3] : k > 0.25 ? c[0] : mixC(c[0], c[1], 0.4), dk), 0.5); } };
    wrap_('armOver', (o, i, a) => { o(); const u = Math.min(1.86, G.sleeve || 1.8), dd = sub(a.wr, a.el), dk = i && VW < 0.5 ? 0.88 : 1; stalks(onArm(a, u - 0.05), dd, 11, 38, 0.082 * q, 3 + i, dk, 0.030 * q); rope_(onArm(a, u - 0.12), dd, armR(u - 0.12) + 0.004, dk); });
    wrap_('legOver', (o, i) => { o(); const l = legs[i], u = Math.min(1.8, (wear.legs && wear.legs.length || 1.8)) - 0.02, dd = sub(l.ank, l.knee), dk = i && VW < 0.5 ? 0.88 : 1; stalks(onLeg(l, u), dd, 13, 42, 0.095 * q, 7 + i, dk, 0.045 * q); rope_(onLeg(l, u - 0.10), dd, legR(u - 0.1) + 0.004, dk); });
    wrap_('scarf', o => { const n0 = T(1.04, 0.03, 0); for (const [z, sd, s2] of [[0.055, 1, 11], [-0.055, -1, 13]]) stalks(T(1.03, 0.035, z * q), sub(T(0.78, 0.10, z * 1.6 * q), T(1.03, 0.035, z * q)), 9, 48, 0.115 * q, s2, 1, 0.035 * q); o(); });
  }
  // ---- leather fringe on the sleeves, across the chest and along the hem
  const fr = on('fringe'); if (fr) { const c = fabric(fr.color || (wear.top && mulC(wear.top.color || '#b98a56', 0.9)) || '#b98a56'), L = 0.085 * q * (fr.length || 1), strand = (p, l, dk = 1, ph = 0, n = [0, 0, 0]) => { const a = pt(p), e = pt(add(add(p, n), [-clamp(flow, -1, 1) * 0.45 * l + 0.004 * Math.sin(ph * 2.1), -l, 0])), m = [(a[0] + e[0]) / 2 + 2 * Math.sin(ph), (a[1] + e[1]) / 2]; stroke([a, m, e], 12 * q, INK, 0.6); stroke([a, m, e], 7.6 * q, mulC(ph % 3 ? c[0] : c[1], dk), 0.55); };
    wrap_('sleeveOver', (o, i, a) => { const mul = (v, k) => v.map(x => x * k), dk = i && VW < 0.5 ? 0.88 : 1, top2 = Math.min(1.72, G.sleeve || 1.7); for (let u = 0.22, j = 0; u < top2; u += 0.052, j++) { const dd = nrm(u <= 1 ? sub(a.el, a.sh) : sub(a.wr, a.el)), v = clamp(-dd[1]), bk = VW < 0.5 ? [-1, 0, 0] : [0, 0, i ? -1 : 1], p = add(onArm(a, u), at3([0, -armR(u) * 0.55, 0], mul(bk, armR(u) * 0.8), v)); if (toward(a) && u > 1) break; strand(p, lerp(armR(u) * 0.5 + L * (0.85 + 0.2 * Math.sin(j * 1.9)), L * (0.62 + 0.12 * Math.sin(j * 1.9)), v), dk, j, mul(bk, v * L * 0.55)); } o(); });
    wrap_('over', o => { o(); const low = wear.top && wear.top.length > 0.2 ? wear.top.length : 0.16, hem = G.hull ? 0 : 0; bodyClip(() => {}); g.save(); clipTo([...X.torso(true), ...(low > 0.2 ? [G.hull(0, 0.035 * S.h, low + 0.5, 0.012)] : [])]); const Y = [-1, -0.8, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8, 1]; const yoke = v => X.front(0.80 - 0.13 * (1 - Math.abs(v)), v * (S.rib.w + S.rib.r * 0.72), 0.014); for (let j = 0; j <= 26; j++) strand(yoke(j / 13 - 1), L * 0.95, 1, j); g.restore(); bodyClip(() => { stroke(Y.map(v => pt(yoke(v))), LW() * 3.2, INK, 0.9); stroke(Y.map(v => pt(yoke(v))), LW() * 1.7, c[1], 0.9); });
      if (low > 0.2) { const h = add(at3(onLeg(legs[0], low), onLeg(legs[1], low), 0.5), [0, 0.02, 0]), wz = S.hipW + S.rH * 0.95 + 0.030 * S.h, wx = S.rH * 1.0 + 0.030 * S.h; for (let j = 0; j <= 22; j++) { const a = lerp(-60, 150, j / 22) * D - 54.5 * VW * D * 0.8; strand(add(h, [Math.cos(a) * wx, 0, Math.sin(a) * wz]), L * 0.9, 1, j); } } }); }
  // ---- riding chaps over the trousers
  const ch = on('chaps'); if (ch) { const c = fabric(ch.color || '#a8703c'), t = fabric(ch.trim || mulC(c[0], 0.72)); wrap_('legOver', (o, i) => { o(); const l = legs[i], k = far(i, c), kt = far(i, t), s = i ? -1 : 1, u1 = 1.84, wd = u => legR(Math.min(u, 1.8)) + 0.010 + 0.018 * smooth((u - 1) / 0.8), dk = i && VW < 0.5 ? 0.86 : 1;
      const P = [sw([0.16, 0.4, 0.7, 1, 1.3, 1.6, u1 - 0.06].map(u => R4(onLeg(l, u), wd(u))), 20), cyl(onLeg(l, 1.3), onLeg(l, u1), wd(1.3), wd(u1))];
      // the outer edge of the leg on the page, for the fringe
      const n = nrm(cross(sub(l.ank, l.hip), VIEWD)), oz = VW > 0.4 ? Math.sign((pt(add(l.knee, n, 0.1))[0] - pt(l.knee)[0]) * (pt(l.hip)[0] - pt(legs[1 - i].hip)[0])) || 1 : (pt(add(l.knee, n, 0.1))[0] < pt(l.knee)[0] ? 1 : -1), eg = u => add(onLeg(l, u), n, oz * wd(u) * 0.90);
      if (ch.fringe !== false) for (let u = 0.30, j = 0; u < u1; u += 0.055, j++) { const p = eg(u), e = add(add(p, n, oz * 0.050 * q), [-flow * 0.03, -0.030 * q, 0]), a = pt(p), b = pt(e); stroke([a, b], 9 * q, INK, 0.55); stroke([a, b], 5 * q, kt[j % 2], 0.55); }
      cloth(P, k, { sh: 0.05 }); g.save(); clipTo(P); const seam = [0.2, 0.7, 1.2, u1].map(u => pt(add(onLeg(l, u), n, oz * wd(u) * 0.62))); stroke(seam, LW(), rgba(k[2], 0.8), 0.4); for (const u of [0.62, 1.0, 1.38]) dotB(pt(add(add(onLeg(l, u), n, oz * wd(u) * 0.62), VIEWD, wd(u) * 0.7)), 5.4, ch.buttons || '#e8d6a8', 2.2); g.restore(); });
    wrap_('over', o => { o(); const R = ring(0.10, 0.016); if (R.length > 2) { g.save(); clipTo(inflate(0.02)); strap(R, 24, t[0], 0.96); g.restore(); const p = E(0.10, 0, 0.022); cloth([ell(p[0], p[1], 14 * q, 12 * q)], fabric(ch.buckle || '#d8dfe6'), { sh: 0.006, rw: 2.4 }); fxDot(t[1], p[0], p[1], 7 * q, 5 * q); } }); }
  // ---- a simple tattoo on a bare forearm
  const tt = on('tattoo'); if (tt) wrap_('armOver', (o, i, a) => { o(); if ((G.sleeve || 0) > 1.25 || toward(a)) return; const col = rgba(tt.color || '#2f6f86', 0.85), m = add(onArm(a, 1.36), VIEWD, armR(1.36)), p = pt(m), e = pt(onArm(a, 1.6)), ang = Math.atan2(e[1] - p[1], e[0] - p[0]) - Math.PI / 2, z = armR(1.36) * cam.s * 0.72; g.save(); clipTo([armShape(a, 1.05, 1.95, 0)]); g.translate(p[0], p[1]); g.rotate(ang); const L = (P, w) => stroke(P, w * z / 16, col, 0.6);
    if ((tt.type || (i ? 'star' : 'anchor')) === 'star') hatStar(0, 0, z * 0.95, col); else { fxLine(ell(0, -z * 0.95, z * 0.20, z * 0.20), 3.4 * z / 16, col); L([[0, -z * 0.72], [0, z * 0.95]], 4.6); L([[-z * 0.42, -z * 0.45], [z * 0.42, -z * 0.45]], 4.4); L([[-z * 0.78, z * 0.25], [-z * 0.52, z * 0.80], [0, z * 1.0], [z * 0.52, z * 0.80], [z * 0.78, z * 0.25]], 5); for (const s of [-1, 1]) L([[s * z * 0.98, z * 0.46], [s * z * 0.78, z * 0.22], [s * z * 0.50, z * 0.38]], 4); } g.restore(); });

  // ---- V stripes across the chest
  if (wear.chevron_) wrap_('body', o => { o(); const c = fabric(wear.chevron_), w = S.rib.w + S.rib.r; g.save(); clipTo(X.torso(true)); for (const [u, k] of [[0.74, 34], [0.60, 12]]) { const P = [-1.2, -0.6, 0, 0.6, 1.2].map(v => [...E(u + 0.20 * Math.abs(v), v * w * 0.8, 0.006), v === 0 ? 1 : 0]); g.lineJoin = 'miter'; g.lineWidth = (k + 7) * q; g.strokeStyle = INK; g.stroke(curve(P, false)); g.lineWidth = k * q; g.strokeStyle = c[0]; g.stroke(curve(P, false)); } g.restore(); });

  // ---- a hero's two-colour suit
  const hs = on('hero'); if (hs) { const c = fabric(hs.color || '#8fc93a'), s2 = fabric(hs.second || '#3a3f4c'), tr = fabric(hs.trim || mixC(s2[0], '#ffffff', 0.7)), sty = hs.style || 'panels', w = S.rib.w + S.rib.r;
    const part = (P, col) => { cloth(P, col, { sh: 0.02, rw: 3.4, x: { lw: LW() * 0.8 } }); };
    wrap_('body', o => { o(); bodyClip(() => {
      if (sty === 'scales') { gearScale([...X.torso(true), X.hips()], pt(T(1, 0, 0)), Math.sqrt(S.h) * 0.8, rgba(c[2], 0.75)); const V = [[0.99, 0.50], [0.80, 0.62], [0.55, 0.50], [0.30, 0.42], [0.05, 0.30]], P = [...V.map(([u, z]) => E(u, z * w, 0.006)), ...V.slice().reverse().map(([u, z]) => E(u, -z * w, 0.006))]; part([curve(P)], s2); g.save(); clipTo([curve(P)]); for (const u of [0.86, 0.73, 0.60, 0.47, 0.34, 0.21]) stroke([-0.6, -0.3, 0, 0.3, 0.6].map(z => E(u + 0.05 * z * z, z * w, 0.008)), LW() * 1.2, mixC(s2[0], c[0], 0.55), 0.5); g.restore(); }
      else if (sty === 'plates') { for (const m of [-1, 1]) part([curve([[...E(0.92, m * 0.06 * w, 0.010), 1], E(0.955, m * 0.45 * w, 0.010), E(0.86, m * 0.86 * w, 0.010), E(0.68, m * 0.80 * w, 0.010), [...E(0.60, m * 0.06 * w, 0.010), 1]])], s2); for (const [u, h, k] of [[0.50, 0.10, 0.52], [0.36, 0.10, 0.46], [0.22, 0.09, 0.40]]) for (const m of [-1, 1]) part([curve([[...E(u + h / 2, m * 0.06 * w, 0.010), 1], [...E(u + h / 2, m * k * w, 0.010), 0], [...E(u - h / 2, m * k * 0.92 * w, 0.010), 0], [...E(u - h / 2, m * 0.06 * w, 0.010), 1]])], s2); }
      else for (const m of [-1, 1]) { const Q = [[0.97, 0.98], [0.86, 0.76], [0.66, 0.60], [0.42, 0.44], [0.20, 0.42], [0.00, 0.30]].map(([u, z]) => E(Math.min(u, 1.02), m * z * w, 0.006)), O = [[-0.02, 1.7], [0.3, 1.9], [0.7, 1.9], [0.95, 1.7]].map(([u, z]) => pt(T(u, 0, m * z * w))); part([curve([...Q.map((p, i) => [...p, i === 0 || i === 5 ? 1 : 0]), ...O.map(p => [...p, 1])])], s2); stroke(Q.slice(1), LW() * 2.2, tr[0], 0.7); } }); });
    wrap_('collar', o => { o(); const P = [-40, 0, 40, 80, 120, 150].map(v => { const a = (v - 54 * VW) * D; return pt(T(1.055 - 0.035 * Math.cos(a), 0.070 * q * fat * Math.cos(a), 0.074 * q * fat * Math.sin(a))); }); strap(P, 22, s2[0], 0.92); });
    wrap_('armOver', (o, i, a) => { o(); const k = far(i, s2), kc = far(i, c), kt = far(i, tr); if (sty === 'scales') gearScale([armShape(a, 0.32, 1.34, -0.013)], pt(onArm(a, 0.5)), Math.sqrt(S.h) * 0.8, rgba(kc[2], 0.75)); if (sty === 'plates') { if (jointHang(a) > 0.2) part([armShape(a, 0.28, 0.72, 0.006)], k); } if (toward(a)) return; part([armTube(a, 1.30, 1.92, 0.004, 0.003)], k); band(onArm(a, 1.32), sub(a.wr, a.el), 0.008 * q, armR(1.32) + 0.006, kt, { sh: 0.004 }); if (sty !== 'scales') for (const v of [1.5, 1.66]) band(onArm(a, v), sub(a.wr, a.el), 0.003 * q, armR(v) + 0.004, kt, { sh: 0.002, rw: 1 }); });
    wrap_('legOver', (o, i) => { o(); const l = legs[i], k = far(i, s2), kc = far(i, c), kt = far(i, tr); if (sty === 'scales') gearScale([legShape(l, 0.15, 1.75, -0.004)], pt(onLeg(l, 0.5)), Math.sqrt(S.h) * 0.8, rgba(kc[2], 0.75)); else if (sty === 'plates') { part([legShape(l, 0.34, 0.76, -0.002)], k); part([legShape(l, 1.22, 1.62, 0.002)], k); } else { g.save(); clipTo([legShape(l, 0.06, X.boot || 1.88, -0.001)]); const v = VW > 0.4 ? (i ? -1 : 1) * Math.sign(pt(legs[0].hip)[0] - pt(legs[1].hip)[0] || 1) * 0.78 : 0.05, P = legLine(l, 0.05, 1.85, 0).map((p, j) => { const n = pt(p), R = px(legR([0.05, 0.5, 0.95, 1.4, 1.85][j])); return [n[0] + v * R, n[1]]; }); stroke(P, 0.062 * cam.s * q, INK, 0.9); stroke(P, 0.062 * cam.s * q - 7, k[0], 0.9); g.restore(); } });
  }
  // ---- smooth powered armour with a round light in the chest
  const fa = on('flightarmor'); if (fa) { const c = fabric(fa.color || '#1f7f86'), t = fabric(fa.trim || AM_COPPER), gl = fa.glow || '#ffd27a', dk = fabric(mixC(mulC(c[0], 0.42), '#1a1a34', 0.4)), w = S.rib.w + S.rib.r, seam = (P, z = 1) => stroke(P, LW() * 1.25 * z, rgba(c[2], 0.95), 0.3), glow = (p, r) => { g.save(); g.globalAlpha = 0.28; fxDot(gl, p[0], p[1], r * 1.75 * q); g.restore(); fxDot(INK, p[0], p[1], (r + 7.5) * q); fxDot(t[0], p[0], p[1], (r + 5) * q); fxDot(t[2], p[0], p[1], (r + 1.2) * q); fxDot(gl, p[0], p[1], r * q); fxDot('#fffdf0', p[0], p[1], r * 0.55 * q); };
    wrap_('body', o => { o(); bodyClip(() => {
      // a dark flexible waist between the breastplate and the hips
      const lo = [-1.5, -0.9, -0.4, 0, 0.4, 0.9, 1.5], line_ = (u, dip, z = 1) => lo.map(v => E(u - dip * (1 - Math.min(1, v * v)), v * w * z, 0.006)); part2_([curve([...line_(0.50, 0.10).map((p, i) => [...p, i === 0 || i === 6 ? 1 : 0]), ...line_(0.18, 0.05).reverse().map((p, i) => [...p, i === 0 || i === 6 ? 1 : 0])])], dk); for (const u of [0.39, 0.31, 0.24]) stroke(line_(u, 0.08), LW() * 1.1, rgba(c[0], 0.6), 0.5);
      // breastplate: a trim panel from the collar down to the light, seams that follow the ribs
      part2_([curve([[...E(1.0, 0.30 * w, 0.010), 1], E(0.86, 0.40 * w, 0.010), E(0.70, 0.34 * w, 0.010), [...E(0.565, 0.0, 0.010), 1], E(0.70, -0.34 * w, 0.010), E(0.86, -0.40 * w, 0.010), [...E(1.0, -0.30 * w, 0.010), 1], E(0.965, 0, 0.010)])], t); for (const m of [-1, 1]) { seam([E(0.86, m * 0.42 * w), E(0.80, m * 0.8 * w), E(0.66, m * 1.1 * w)]); seam([E(0.62, m * 0.20 * w), E(0.60, m * 0.7 * w), E(0.52, m * 1.05 * w)]); } });
      glow(E(0.775, 0, 0.014), 17); });
    const part2_ = (P, col) => cloth(P, col, { sh: 0.02, rw: 3.6, x: { lw: LW() * 0.9 } });
    wrap_('collar', o => { o(); const P = [-40, 0, 40, 80, 120, 150].map(v => { const a = (v - 54 * VW) * D; return pt(T(1.065 - 0.035 * Math.cos(a), 0.078 * q * fat * Math.cos(a), 0.082 * q * fat * Math.sin(a))); }); strap(P, 26, t[0], 0.92); });
    wrap_('over', o => { o(); const R = ring(0.13, 0.014); g.save(); clipTo(inflate(0.016)); strap(R, 26, t[0], 0.96); g.restore(); const p = E(0.13, 0, 0.02); cloth([curve([[p[0] - 15 * q, p[1] - 13 * q, 1], [p[0] + 15 * q, p[1] - 13 * q, 1], [p[0] + 10 * q, p[1] + 15 * q], [p[0] - 10 * q, p[1] + 15 * q]])], c, { sh: 0.006, rw: 2.6 }); });
    wrap_('armOver', (o, i, a) => { o(); const k = far(i, c), kt = far(i, t), kd = far(i, dk), dd = sub(a.wr, a.el); if (jointHang(a) > 0.2) { const u = 0.40; band(onArm(a, u), sub(a.el, a.sh), 0.008 * q, armR(u) + 0.003, kt, { sh: 0.004 }); } cloth([sw([R4(onArm(a, 0.86), armR(0.86) + 0.001), R4(a.el, armR(1) + 0.004), R4(onArm(a, 1.10), armR(1.1) + 0.002)], 10)], kd, { sh: 0.014, rw: 3 }); if (toward(a)) return; cloth([armTube(a, 1.16, 1.90, 0.010, 0.022)], k, { sh: 0.022 }); band(onArm(a, 1.20), dd, 0.008 * q, armR(1.2) + 0.012, kt, { sh: 0.004 }); band(onArm(a, 1.86), dd, 0.010 * q, armR(1.86) + 0.023, kt, { sh: 0.004 }); const p = pt(add(onArm(a, 1.52), VIEWD, armR(1.5) + 0.014)); fxDot(INK, p[0], p[1], 9 * q); fxDot(gl, p[0], p[1], 5.6 * q); });
    wrap_('legOver', (o, i) => { o(); const l = legs[i], k = far(i, c), kt = far(i, t), kd = far(i, dk), dd = sub(l.ank, l.knee); cloth([sw([R4(onLeg(l, 0.84), legR(0.84) - 0.002), R4(l.knee, legR(1) + 0.002), R4(onLeg(l, 1.14), legR(1.14))], 10)], kd, { sh: 0.02, rw: 3 }); band(onLeg(l, 0.78), sub(l.knee, l.hip), 0.009 * q, legR(0.78) + 0.004, kt, { sh: 0.005 }); cloth([legTube(l, 1.20, 1.86, 0.006, 0.020)], k, { sh: 0.03 }); band(onLeg(l, 1.82), dd, 0.012 * q, legR(1.82) + 0.021, kt, { sh: 0.005 }); g.save(); clipTo([legTube(l, 1.20, 1.86, 0.006, 0.020)]); const P = legLine(l, 1.22, 1.8, 0.05).map(pt); stroke(P, 0.030 * cam.s * q + 6, INK, 0.6); stroke(P, 0.030 * cam.s * q, kt[0], 0.6); g.restore(); const p = pj(add(l.knee, VIEWD, legR(1) * 0.6)), r = px(0.040 * q * Math.sqrt(S.legT)); cloth([ell(p[0], p[1], r, r * 1.1)], k, { sh: 0.012, rw: 3 }); fxDot(kt[0], p[0], p[1], r * 0.34); });
  }
  // ---- light that breaks through the skin
  const ck = on('cracks'); if (ck) { const c = ck.color || '#ffa030', crack = (P, w = 1) => { const z = q * w; g.lineJoin = 'miter'; for (const [k, col, a] of [[20, c, 0.22], [12, c, 0.35]]) { g.save(); g.globalAlpha = a; stroke2(P, k * z, col); g.restore(); } stroke2(P, 7.5 * z, mixC(c, '#5a1420', 0.35)); stroke2(P, 5 * z, c); stroke2(P, 2.2 * z, '#fff2c0'); }, stroke2 = (P, w, col) => { for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], t0 = 1 - (i - 1) / P.length * 0.8, t1 = 1 - i / P.length * 0.8, l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * w / 2, ny = (b[0] - a[0]) / l * w / 2; g.fillStyle = col; g.fill({ d: poly([[a[0] + nx * t0, a[1] + ny * t0], [b[0] + nx * t1, b[1] + ny * t1], [b[0] - nx * t1, b[1] - ny * t1], [a[0] - nx * t0, a[1] - ny * t0]]) }); fxDot(col, b[0], b[1], w / 2 * t1); } };
    X.cracks = c; const w = S.rib.w + S.rib.r;
    wrap_('body', o => { if (G.bareChest) { g.save(); clipTo(X.torso(true)); for (const L of [[[0.93, 0.62], [0.84, 0.50], [0.80, 0.62], [0.70, 0.44], [0.62, 0.50], [0.54, 0.34]], [[0.80, 0.62], [0.74, 0.86], [0.66, 0.84]], [[0.88, -0.55], [0.80, -0.40], [0.74, -0.50], [0.66, -0.30]], [[0.74, -0.50], [0.68, -0.72]], [[0.44, -0.10], [0.36, -0.24], [0.28, -0.14], [0.20, -0.26]], [[0.40, 0.62], [0.32, 0.50], [0.24, 0.58]]]) crack(L.map(([u, z]) => E(u, z * w, 0.004)), 1 + 0.4 * S.w); g.restore(); } o(); });
    wrap_('armOver', (o, i, a) => { o(); const top2 = G.sleeve || 0; g.save(); clipTo([armShape(a, 0.12, 1.92, 0)]); for (const L of [[[0.34, 0.3], [0.48, -0.1], [0.56, 0.35], [0.74, 0.0]], [[0.56, 0.35], [0.66, 0.7]], [[1.12, -0.3], [1.26, 0.2], [1.36, -0.15], [1.56, 0.25], [1.72, 0.0]], [[1.36, -0.15], [1.44, -0.6]]]) if (L[0][0] > top2) crack(L.map(([u, v]) => pt(add(add(onArm(a, u), nrm(cross(u <= 1 ? sub(a.el, a.sh) : sub(a.wr, a.el), VIEWD)), armR(u) * v), VIEWD, armR(u) * 0.8))), 0.9 + 0.4 * S.w); g.restore(); });
  }
  // ---- fur from the neck to the ankles: locks that break every outline
  const fu = wear.shag_; if (fu) { const c = fabric(fu.color), tip = fu.tip && fabric(fu.tip), r = rnd(23), J = []; for (let i = 0; i < 160; i++) J.push(r());
    // the locks at the edges belong to the garment's own shape (see amFurred), so they share its ink and its shade
    const poly2 = P => ({ d: poly(P) }), ray = (o, n, d, lim, i) => ({ o, n, d, lim, l: px(0.058 * q) * (0.75 + 0.5 * J[i % 160]), w: px(0.030 * q) }), un = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], L = Math.hypot(x, y) || 1; return [x / L, y / L]; };
    const limbRays = (at, R, u0, u1, s0, only) => { const O = []; for (let u = u0, i = 0; u < u1; u += 0.105, i++) { const p = pt(at(u)), e = un(pt(at(u - 0.06)), pt(at(u + 0.06))), d = un([0, 0], [e[0] * 0.75, e[1] * 0.75 + 0.45]); for (const m of only ? [only] : [-1, 1]) O.push(ray(p, [-e[1] * m, e[0] * m], d, px(R(u)) * 2.8 + 34, s0 + 1 + i * 3 + m)); } return O; };
    const furry = (rays, o) => { AM_RAYS = rays; try { o(); } finally { AM_RAYS = null; } }, armRays = (i, a) => limbRays(u => onArm(a, u), armR, 0.14, 1.7, i * 31), legRays = i => limbRays(u => onLeg(legs[i], u), legR, 0.24, 1.70, 11 + i * 17);
    const trunkRays = () => { const O = [], e = un(pt(T(0.8, 0, 0)), pt(T(0.1, 0, 0))); for (let u = 0.92, i = 0; u > -0.12; u -= 0.088, i++) for (const m of [-1, 1]) O.push(ray(pt(T(u, 0, 0)), [-e[1] * m, e[0] * m], un([0, 0], [e[0], e[1] + 0.3]), px(0.42 * S.h), 60 + i * 5 + m)); return O; };
    const marks = (list, k) => { for (const [p, l] of list) for (const [dx, dy, z] of [[-9, -5, 0.8], [6, 3, 1]]) { const x = p[0] + dx * q, y = p[1] + dy * q, h = l * z, w = 8 * q; g.fillStyle = rgba(k[1], 0.45); g.fill(curve([[x - w, y - h * 0.5, 1], [x - w * 0.5, y + h * 0.1], [x + 2 * q, y + h * 0.6, 1], [x + w * 0.9, y], [x + w, y - h * 0.5, 1]])); stroke([[x - w, y - h * 0.4], [x - w * 0.5, y + h * 0.1], [x + 2 * q, y + h * 0.6]], 4 * q, rgba(k[2], 0.75), 0.05); stroke([[x + w * 0.95, y - h * 0.15], [x + w * 0.7, y + h * 0.2], [x + 2 * q, y + h * 0.6]], 3 * q, rgba(k[2], 0.5), 0.05); } };
    const skirtOf = (p, dd, R, k, s0, L) => { const n = nrm(cross(dd, VIEWD)), D2 = nrm(dd), N = 6, P = []; for (let i = 0; i <= N; i++) { const v = i / N * 2 - 1; P.push([...pt(add(add(p, n, v * R * 1.12), D2, 0.012 * (1 - v * v))), 0]); if (i < N) P.push([...pt(add(add(p, n, (v + 1 / N) * R * 1.22), D2, L * (0.75 + 0.5 * J[(i + s0) % 160]))), 1]); } const T0 = pt(add(add(p, n, R), D2, -0.05)), T1 = pt(add(add(p, n, -R), D2, -0.05)); g.fillStyle = k[0]; g.fill(curve([...P, [...T0, 1], [...T1, 1]])); for (let i = 0; i < P.length - 1; i++) stroke([P[i], P[i + 1]], LW() * 1.3, INK, 0.7); };
    wrap_('sleeveOver', (o, i, a) => furry(armRays(i, a), () => o(i, a)));
    wrap_('armOver', (o, i, a) => { furry(armRays(i, a), o); const k = far(i, c), kt = tip ? far(i, tip) : k; marks([0.42, 0.66, 0.94, 1.22, 1.5].map((u, j) => [pt(add(add(onArm(a, u), nrm(cross(sub(a.wr, a.sh), VIEWD)), armR(u) * (j % 2 ? 0.35 : -0.35)), VIEWD, armR(u))), 30 * q]), k); if (!toward(a)) skirtOf(onArm(a, 1.76), sub(a.wr, a.el), armR(1.8) + 0.014, kt, i * 9, 0.050 * q); });
    const legMarks = i => marks([0.45, 0.8, 1.15, 1.45].map((u, j) => [pt(add(add(onLeg(legs[i], u), VIEWD, legR(u)), nrm(cross(sub(legs[i].ank, legs[i].hip), VIEWD)), legR(u) * (j % 2 ? 0.4 : -0.4))), 32 * q]), far(i, c));
    wrap_('leg', (o, i) => { furry(legRays(i), o); if (VW < 0.5) legMarks(i); });
    wrap_('legOver', (o, i) => { furry(legRays(i), o); const l = legs[i], k = far(i, c), kt = tip ? far(i, tip) : k; skirtOf(onLeg(l, 1.72), sub(l.ank, l.knee), legR(1.75) + 0.020, kt, 5 + i * 9, 0.070 * q); });
    wrap_('body', o => { furry([...trunkRays(), ...(VW < 0.5 ? [] : legRays(1)), ...legRays(0)], o); for (const i of VW < 0.5 ? [0] : [1, 0]) legMarks(i);
      // no hem across the belly: the coat runs on into the legs
      const w = (S.rib.w + S.rib.r) * 0.62, B = [[0.16, w], [0.16, -w], [-0.06, -w * 0.96]].map(([u, z]) => pt(X.front(u, z, 0.01))), m = VW < 0.5 ? [0] : [1, 0], F = m.map(i => pt(onLeg(legs[i], 0.42))), hb = X.hips().bb, x0 = lerp(hb[0], hb[2], 0.17), x1 = lerp(hb[0], hb[2], 0.86), yb = Math.max(...F.map(p => p[1])), Z = [[x0, B[0][1]], [x1, B[0][1]]], N = 7; for (let i = 0; i <= N * 2; i++) { const v = 1 - i / (N * 2); Z.push([lerp(x0, x1, v) + (i % 2 ? 0 : 3 * q), yb + px(0.03 * q) - (Math.abs(v - 0.5) < 0.12 && VW >= 0.5 ? px(0.05 * q) : 0) + (i % 2 ? px(0.022 * q) : -px(0.022 * q))]); } g.save(); clipTo([X.hips(), ...legs.slice(0, VW < 0.5 ? 1 : 2).map(l => sw([R4(onLeg(l, 0.05), legR(0.1)), R4(onLeg(l, 0.6), legR(0.6))], 8))]); g.fillStyle = c[0]; g.fill(poly2(Z)); g.restore();
      bodyClip(() => marks([[0.86, 0.5], [0.86, -0.4], [0.72, 0.05], [0.64, 0.8], [0.62, -0.75], [0.52, 0.35], [0.46, -0.35], [0.32, 0.05], [0.28, 0.75], [0.24, -0.6], [0.10, 0.3], [0.08, -0.25]].map(([u, z]) => [E(u, z * (S.rib.w + S.rib.r) * 0.8, 0.004), 36 * q]), c)); });
  }
  return G;
}
const amFaceCracks = k => { const c = AM_X && AM_X.cracks; if (!c) return; for (const L of [[[-58, 40], [-50, 26], [-56, 16], [-47, 4]], [[52, 34], [46, 22], [54, 12]], [[16, 62], [10, 50], [18, 42]]]) { const P = L.map(([l, a]) => k.q(l, a, 1.02)); stroke(P, 17, rgba(c, 0.35), 0.2); stroke(P, 8, mixC(c, '#5a1420', 0.35), 0.15); stroke(P, 5, c, 0.1); stroke(P, 2.2, '#fff2c0', 0.1); } };

// ---------- the tin man's body: a riveted barrel (wear.machine.tin)
function amTinTorso(X, mc, nk) {
  const { S, T } = X, q = Math.pow(S.h, 0.8), c = fabric(mc.color), j = fabric(mc.joint), at = (u, z, r, f = 0) => [R4(T(u, f, z), r), R4(T(u, f, -z), r)], E = (u, z, p = 0.014) => pt(X.front(u, z, p)), ring = (u, pad) => { const o = []; for (let a = -70; a <= 170; a += 12) { const p = X.ring(u, (a - 54.5 * VW) * D, pad); if (p) o.push(pt(p)); } return o; };
  cloth(nk, j, { sh: 0.02 }); for (const u of [1.10, 1.17]) { const w = 0.054 * q; ln([T(u, 0.02, -w), T(u - 0.012, w * 1.05, 0), T(u, 0.02, w)], 3.4, j[2], 0.3); }
  cloth([X.hipsLow()], fabric(mulC(c[0], 0.9)), { sh: 0.04 });
  const B = [wrap([...at(0.90, S.shW * 0.62, S.rib.r * 1.04, 0), ...at(0.60, S.rib.w * 1.10, S.rib.r * 1.24, S.rib.f)]), wrap([...at(0.60, S.rib.w * 1.10, S.rib.r * 1.24, S.rib.f), ...at(0.26, S.rib.w * 0.92, S.rib.r * 1.06, S.rib.f * 0.5)])], C2 = { x: { rim: mixC(c[0], '#ffffff', 0.75) } }; cloth(B, c, { sh: 0.07, rw: 6, ...C2 });
  g.save(); clipTo(B); const hoop = u => { const L = (VW < 0.5 ? [-0.55, -0.35, -0.15, 0.1, 0.4, 0.8, 1.25] : [-1.25, -0.8, -0.4, 0, 0.4, 0.8, 1.25]).map(v => { const p = E(u - 0.05 * (1 - Math.min(1, v * v)), v * (S.rib.w + S.rib.r * 0.8), 0.02); return p; }); stroke(L, LW() * 1.4, rgba(c[2], 0.9), 0.8); stroke(L.map(([x, y]) => [x, y + 5]), LW() * 0.8, 'rgba(255,255,255,.6)', 0.7); const SP = sample(L, 60); let was = null; for (const s of SP) { if (was && Math.hypot(s[0] - was[0], s[1] - was[1]) < 24 * q || was && Math.abs(s[0] - was[0]) < 13 * q) continue; was = s; fxDot(INK, s[0], s[1] + 13 * q, 5.4 * q); fxDot(c[3], s[0], s[1] + 13 * q, 3.4 * q); } }; hoop(0.90); hoop(0.30);
  const zs = lerp(S.rib.w * 1.0, S.rib.w * 0.95, VW), V = [0.80, 0.66, 0.52, 0.38].map(u => E(u, zs, 0.016)); stroke(V, LW() * 1.3, rgba(c[2], 0.9), 0.5); for (const p of V) { fxDot(INK, p[0] - 10 * q, p[1], 5 * q); fxDot(c[3], p[0] - 10 * q, p[1], 3.2 * q); }
  { const s = LX * (1 - VW) * 0 + 1, P = [E(0.82, -S.rib.w * 0.9 * s, 0.02), E(0.6, -S.rib.w * 1.15 * s, 0.02), E(0.4, -S.rib.w * 0.95 * s, 0.02)]; stroke(P, 15 * q, 'rgba(255,255,255,.35)', 0.05); } g.restore();
  if (mc.heart) { const p = E(0.66, lerp(0.02, 0.0, VW) * q, 0.03), r = 25 * q, h = curve([[p[0], p[1] + r, 1], [p[0] - r * 0.95, p[1] - r * 0.05], [p[0] - r * 0.55, p[1] - r * 0.85], [p[0], p[1] - r * 0.40, 1], [p[0] + r * 0.55, p[1] - r * 0.85], [p[0] + r * 0.95, p[1] - r * 0.05]]); cloth([h], fabric(mc.heart === true ? '#d8433f' : mc.heart), { sh: 0.012, rw: 3 }); fxDot('rgba(255,255,255,.7)', p[0] - r * 0.4, p[1] - r * 0.42, r * 0.18, r * 0.13, -0.5); }
}
// ---------- a moth's wings, folded down the back like a cloak: scalloped, dusty, an eye spot on each
function amMothWing(M, cc, w, i) {
  const q = VW, t = fabric(w.trim || mixC(cc[0], '#e8cfa8', 0.45)), eyeC = w.gem || '#d8503c', O = [[0, 0.03, 1], [0.10, 0.12], [0.24, 0.10], [0.33, -0.04], [0.39, -0.24], [0.42, -0.45, 1], [0.375, -0.485], [0.37, -0.555, 1], [0.315, -0.575], [0.295, -0.64, 1], [0.235, -0.64], [0.205, -0.70, 1], [0.14, -0.68], [0.09, -0.72, 1], [0.04, -0.60], [0.0, -0.36]], P = gearShape(M, O);
  cloth([P], cc, { sh: 0.040, rw: 5 }); g.save(); g.clip(P); const band_ = (k, w2, col) => gearInk(M, [[0.46 * k, -0.24], [0.40 * k, -0.52 * k - 0.06], [0.24 * k, -0.66 * k - 0.04], [0.02, -0.70 * k - 0.03]], w2, col, 0.7); band_(0.92, 0.030, rgba(t[0], 0.9)); band_(0.80, 0.012, rgba(cc[2], 0.8)); for (const e of [[0.30, 0.02], [0.375, -0.42], [0.29, -0.60], [0.14, -0.66]]) gearInk(M, [[0.02, 0.0], [e[0] * 0.55, e[1] * 0.45], e], 0.009, rgba(cc[2], 0.55), 0.4); g.restore();
  const s = (u, v, r, col) => gearFill(gearBall(M, u, v, r), col); s(0.215, -0.235, 0.062, INK); s(0.215, -0.235, 0.054, t[0]); s(0.215, -0.235, 0.036, eyeC); s(0.215, -0.235, 0.018, INK); s(0.224, -0.222, 0.008, '#fff6e0');
}

// `legs.waist: true`: trousers or a skirt end in a straight line at the belt instead of a rounded top.
const waistRing = (X, VW) => { const P = []; for (let a = -50 - 54.5 * VW; a <= 151 - 54.5 * VW; a += 10) { const v = X.ring(0.17, a * D, 0.006); if (v) P.push(pt(v)); } return P; };
function waistCut(X, T, VW, limbs, clipTo) {
  const P = waistRing(X, VW); if (P.length < 2) return; const o = pt(T(0.17, 0, 0)), q = pt(T(-0.8, 0, 0)), L = Math.hypot(q[0] - o[0], q[1] - o[1]) || 1, d = [(q[0] - o[0]) / L * 1500, (q[1] - o[1]) / L * 1500];
  if (P[0][0] * -d[1] + P[0][1] * d[0] > P[P.length - 1][0] * -d[1] + P[P.length - 1][1] * d[0]) P.reverse();
  const a = P[0], z = P[P.length - 1], s = [-d[1], d[0]], Q = [[a[0] - s[0] + d[0], a[1] - s[1] + d[1]], [a[0] - s[0], a[1] - s[1]], ...P, [z[0] + s[0], z[1] + s[1]], [z[0] + s[0] + d[0], z[1] + s[1] + d[1]]].reverse(); // same turning direction as the limbs, or the overlap would cancel out
  clipTo([{ d: 'M' + Q.map(p => F1(p[0]) + ' ' + F1(p[1])).join('L') + 'Z' }, ...limbs]);
}
const waistLine = (X, VW) => { g.save(); X.clip(); stroke(waistRing(X, VW), 3.4 * LW() / 2.7, INK, 0.9); g.restore(); };


/* src-human/6-costume.js */
// Costume hats: every special hat, helmet and crown.
// Hats listed here stand taller than usual, so raised hands pass beside them (7-body.js).
const TALLHATS = { wizard: 1, horned: 1, knight: 1, kabuto: 1, galea: 1, cowboy: 1, tophat: 1, tricorn: 1, santa: 1, gnome: 1, fire: 1, crown: 1, nemes: 1, bubble: 1 };
// Same drawing space as 6-head.js: head radius 100 round 0,0, the face looks toward +x. VW is 1 facing the camera.
const HATBACK = {};   // what a hat shows behind the head and body
// hats that hide all the hair, and hats that keep the hair but press it under their edge
const HATCOVERS = { hood: 1, knight: 1, kabuto: 1, galea: 1, nemes: 1, turban: 1, jet: 1 };
const HATPRESS = { wizard: 1, horned: 1, cowboy: 1, fedora: 1, tophat: 1, tricorn: 1, robin: 1, deerstalker: 1, santa: 1, gnome: 1, fire: 1, police: 1 };
const HATLIGHT = { crown: 1, tiara: 1, circlet: 1, laurel: 1, goggles: 1, visor: 1, bubble: 1 };   // no shadow on the forehead
Object.assign(TUCKED, HATPRESS);
const hatHair = (hr, hat) => HATCOVERS[hat.type] ? Object.assign({}, hr, { style: 'bald', was: hr.style }) : HATPRESS[hat.type] && (hr.style === 'afro' || hr.style === 'highpony') ? Object.assign({}, hr, { style: hr.style === 'afro' ? 'curly' : 'ponytail' }) : hr;
// how far a hat follows a bowed head: things that sit on the face stay with the face
const hatSlide = w => w.type === 'hood' || w.type === 'visor' || w.type === 'bubble' || (w.type === 'goggles' && w.on) ? 0 : 1;

const hatPart = (k, pts, c, o) => part2(pts, fabric(c), k, o);
const hatForm = (k, paths, c, o = {}) => { const f = fabric(c); form(paths, { fill: f[0], shade: f[1], shade2: f[2], sh: 8, rim: f[3], rw: 3.4, lw: k.h.lw, ...o }); };
const hatSpot = (x, y, a, b, col, r = 0) => { g.fillStyle = col; g.fill(ell(x, y, a, b, r)); };
const hatGem = (k, x, y, r, c) => { hatForm(k, [ell(x, y, r, r * 1.15)], c, { sh: r * 0.45, lw: k.h.lw * 0.8 }); hatSpot(x + r * 0.3, y - r * 0.45, r * 0.28, r * 0.24, '#fffdf6'); };
const hatStar = (x, y, r, col, a = 0, ink = 0) => { const P = []; for (let i = 0; i < 10; i++) { const t = a + i * Math.PI / 5 - Math.PI / 2, z = i & 1 ? r * 0.48 : r; P.push([x + Math.cos(t) * z, y + Math.sin(t) * z, 1]); } const p = curve(P); if (ink) { g.lineJoin = 'round'; g.lineWidth = ink; g.strokeStyle = INK; g.stroke(p); } g.fillStyle = col; g.fill(p); };
// a row of points on the head ball: a band that wraps round with the head
const hatRow = (k, lat, a, b, r = 1.08, n = 6) => Array.from({ length: n + 1 }, (_, i) => k.q(lerp(a, b, i / n), lat, r));
const hatBand = (k, lat, half, c, o = {}, r = 1.08) => { const lo = hatRow(k, lat - half, -100, 100, r), hi = hatRow(k, lat + half, -100, 100, r).reverse(); lo[0] = [...lo[0], 1]; lo[lo.length - 1] = [...lo[lo.length - 1], 1]; hi[0] = [...hi[0], 1]; hi[hi.length - 1] = [...hi[hi.length - 1], 1]; hatPart(k, [...lo, ...hi], c, { sh: 5, ...o }); };
// two shapes for the two views, blended
const hatMix = (side, front) => side.map((p, i) => [lerp(p[0], front[i][0], VW), lerp(p[1], front[i][1], VW), p[2] || 0]);
// the face opening of anything that wraps the head
const hatOpening = (top, bottom, L = lerp(-60, -86, VW), R = lerp(101, 86, VW)) => { const c = (L + R) / 2, w = (R - L) / 2; return curve([[c, top], [c + w * 0.74, top + 20], [R, 4], [c + w * 0.9, bottom * 0.64], [c + w * 0.42, bottom * 0.95], [c, bottom], [c - w * 0.42, bottom * 0.95], [c - w * 0.9, bottom * 0.64], [L, 4], [c - w * 0.74, top + 20]]); };
const hatAround = (open, fn) => { g.save(); g.clip({ d: HUGE + open.d }, 'evenodd'); fn(); g.restore(); };
const hatEdge = (open, w, col = INK) => { g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = col; g.stroke(open); };
const hatBig = k => k.st.style === 'afro' || k.st.style === 'curly' ? 1 : 0;
// a brim: one flat lens, a little lower at the front
const hatBrim = (k, c, w, y, up = 0, thick = 20) => hatPart(k, [[-w, y - up], [-w * 0.6, y - thick - 4], [0, y - thick - 12], [w * 0.62, y - thick - 4], [w + 8, y - up - 2], [w * 0.66, y + thick * 0.35], [0, y + thick * 0.55], [-w * 0.66, y + thick * 0.3]], c, { sh: 12 });

HATBACK.hood = (k, w) => { const c = fabric(w.color || '#4a3a5e'), p = clamp(w.point || 0); part2(hatMix([[-70, -124], [-124 - p * 36, -92 - p * 30, p > 0.5 ? 1 : 0], [-146, -20], [-138, 80], [-150 + k.sway * 0.5, 162], [-60, 178], [60, 172], [128, 146], [108, 80], [116, -40], [56, -116]], [[-48, -124], [-108, -96], [-128, -20], [-130, 80], [-144, 164], [-56, 178], [56, 178], [144, 164], [130, 80], [128, -20], [66, -114]]), [c[1], c[2], c[2], c[1]], k, { sh: 16 }); };
// the hood's short cape and anything that hangs out over it; painted with the head and again over the near shoulder
const hoodDrape = (k, w, st) => { const c = fabric(w.color || '#4a3a5e'), S = k.sway * 0.4, fold = rgba(c[2], 0.8);
  hatPart(k, hatMix([[-104, 100], [-40, 132], [20, 138], [74, 104], [118, 136], [140 + S, 180], [84, 196], [34, 180], [-22, 212], [-84, 188], [-152 + S, 190], [-130, 144]], [[-96, 102], [-42, 130], [42, 130], [96, 102], [132, 146], [154 + S, 184], [92, 198], [34, 182], [-32, 204], [-92, 188], [-154 + S, 184], [-132, 146]]), c, { sh: 18 });
  stroke([[lerp(-84, -86, VW), 128], [lerp(-108, -112, VW), 176]], 6, fold, 0.05); stroke([[lerp(84, 88, VW), 130], [lerp(104, 114, VW), 176]], 5, fold, 0.05); stroke([[-14, 150], [-28, 192]], 5, fold, 0.05);
  if (st && st.beard && st.beard !== 'stubble' && BEARDS[st.beard]) { const x = lerp(16, 0, VW), L = lerp(-64, -88, VW), R = lerp(104, 88, VW); g.save(); g.clip(curve([[L + 20, 70], [x - 26, 58], [x + 26, 58], [R - 18, 70], [R - 4, 112], [x + 62, 250], [x - 62, 250], [L + 4, 112]])); BEARDS[st.beard](k, HAIRC(st.beardColor || k.st.color || '#5a3420'), k.h); g.restore(); } };
// for 7-body.js, after the near arm: what a hat lays over the shoulder
const hatOver = (h, st, hr, hat) => { if (hat && hat.type === 'hood') hoodDrape(hairKit(h, hatHair(hr, hat)), hat, st); };
// the hair inside a glass helmet stays inside the glass
const hatGlass = k => { const r = hatBig(k) || k.st.was === 'afro' ? 184 : 158; return [lerp(6, 0, VW), -12, r]; };
const hatClip = (hat, k, fn) => { if (!hat || hat.type !== 'bubble') return fn(); const [x, y, r] = hatGlass(k); g.save(); g.clip(ell(x, y, r - 2, r - 2)); fn(); g.restore(); };
HATBACK.nemes = (k, w) => { const c = w.color || '#f2c14e', P = hatMix([[-30, -132], [-126, -80], [-160, 40], [-196 + k.sway * 0.4, 138, 1], [-110, 150], [-40, 132], [80, 122], [128, 116, 1], [112, 20], [98, -80], [50, -128]], [[0, -136], [-112, -92], [-148, 20], [-184, 134, 1], [-118, 146], [-50, 130], [50, 130], [118, 146], [184, 134, 1], [148, 20], [112, -92]]); hatPart(k, P, c, { sh: 18 }); g.save(); clipTo([curve(P)]); const s = fabric(w.stripe || '#24508f'); for (let y = -70; y < 160; y += 40) stroke([[-220, y + 30], [-60, y], [60, y], [220, y + 30]], 17, s[1], 1); g.restore(); };
HATBACK.kabuto = (k, w) => { const c = w.color || '#3a2f48', t = w.trim || '#f2b63c'; for (let i = 2; i >= 0; i--) { const e = 126 + i * 17, y = 6 + i * 31; hatPart(k, [[-e * 0.6, y - 34], [-e - 4, y + 16, 1], [-e * 0.55, y + 30], [0, y + 22], [e * 0.55, y + 30], [e - lerp(22, 0, VW), y + 16, 1], [e * 0.55, y - 34]], c, { sh: 8 }); stroke([[-e + 6, y + 15], [-e * 0.55, y + 25], [0, y + 18]], 5, t, 0.4); stroke([[0, y + 18], [e * 0.5, y + 25], [e - lerp(28, 6, VW), y + 15]], 5, t, 0.4); } };
HATBACK.knight = (k, w) => { const f = fabric(w.plume || '#d8433f'), S = k.sway, v = lerp(0, 1, VW); hatPart(k, hatMix([[-10, -136], [-30, -208], [-96, -232], [-166 + S, -196], [-196 + S * 1.6, -112, 1], [-158 + S, -140], [-140 + S, -96, 1], [-112, -138], [-62, -148]], [[-18, -132], [-46, -188], [-78, -232], [-42, -266], [0 + S * v, -274], [42, -266], [78, -232], [46, -188], [18, -132]]), f, { sh: 16 }); };

Object.assign(HATS, {
  wizard(k, w) { const col = w.color || '#3d3a8c', c = fabric(col), S = k.sway * 0.6;
    hatBrim(k, c, 188, -58, -6, 24);
    const cone = [[-96, -72, 1], [-70, -150], [-46, -228], [-58, -286], [-108 + S, -306], [-166 + S * 1.6, -268, 1], [-122 + S, -340], [-44 + S * 0.5, -352], [18, -296], [50, -190], [98, -72, 1], [0, -90]];
    hatPart(k, cone, c, { sh: 24 });
    stroke([[-48, -228], [-24, -252], [6, -250]], 5, rgba(c[2], 0.75), 0.05); stroke([[-56, -148], [-30, -160], [-4, -154]], 4, rgba(c[2], 0.6), 0.05);
    if (w.stars) { const s = typeof w.stars === 'string' ? w.stars : '#f2c14e'; for (const [x, y, r, a] of [[30, -150, 20, 0.2], [-42, -190, 13, -0.3], [-14, -298, 16, 0.4], [-48, -124, 10, 0]]) hatStar(x, y, r, s, a); }
    hatPart(k, [[-100, -66, 1], [-90, -108, 1], [0, -122], [88, -108, 1], [101, -66, 1], [0, -84]], w.band || '#8a5a34', { sh: 7 });
    const b = k.q(6, 44, 1.2); hatForm(k, [curve([[b[0] - 16, -110, 1], [b[0] + 16, -110, 1], [b[0] + 16, -78, 1], [b[0] - 16, -78, 1]])], w.trim || '#f2c14e', { sh: 4 }); hatSpot(b[0], -94, 6, 8, fabric(w.band || '#8a5a34')[2]); },

  hood(k, w, st) { const col = w.color || '#4a3a5e', c = fabric(col), p = clamp(w.point || 0), L = lerp(-64, -88, VW), R = lerp(104, 88, VW), m = (L + R) / 2, half = (R - L) / 2, x = lerp(16, 0, VW);
    // a teardrop: pointed at the top, wide at the brow, loose beside the cheeks, a small V under the chin
    const left = [[m, -108], [m - half * 0.62, -88], [L - 3, -44], [L + 7, 14], [L + 17, 66], [x - 30, 104]], right = [[m, -108], [m + half * 0.62, -88], [R + 3, -44], [R - 5, 14], [R - 17, 66], [x + 30, 104]];
    const open = curve([[m, -108, 1], ...right.slice(1), [x, 122, 1], ...left.slice(1).reverse()]);
    if (w.shadow) { g.save(); g.clip(open); g.fillStyle = 'rgba(24,12,48,.42)'; g.fillRect(-160, -130, 320, 320); g.fillStyle = 'rgba(24,12,48,.34)'; g.fill(curve([[-170, -160], [170, -160], [150, -2], [m, -30], [-150, -2]])); g.restore(); }
    else { const was = k.st.was; if (was && !['bald', 'balding', 'buzz', 'wisp'].includes(was)) { g.save(); g.clip(open); if (was === 'curly' || was === 'afro' || was === 'locs') puff([-62, -40, -18, 4, 26, 48, 68].map((l, i) => { const q = k.q(l, 45 + (i & 1) * 5, 1.04); return [q[0], q[1] - 7, 19]; }), { fill: k.H.fill, shade: k.H.shade, sh: 9, rim: k.H.rim, rw: 4, lw: k.h.lw }); else k.put([k.cap(), ...fringeOf(k, k.st.fringe || (was === 'short' || was === 'spiky' ? 'short' : 'side'))]); g.restore(); } }
    // the cloth's shadow just inside the edge
    g.save(); g.clip(open); g.lineJoin = 'round'; g.strokeStyle = 'rgba(28,12,48,.34)'; g.lineWidth = 24; g.stroke(open); g.translate(0, 9); g.lineWidth = 15; g.stroke(open); g.restore();
    const side = [[-42, -146], [36, -136], [100, -96], [124, -28], [116, 62], [102, 122], [40, 150], [-48, 150], [-110, 126], [-134, 56], [-140, -24], [-124 - p * 62, -94 - p * 50, p > 0.3 ? 1 : 0], [-100 - p * 10, -130 - p * 12]],
      front = [[44, -134], [98, -100], [120, -36], [116, 50], [106, 122], [44, 150], [-44, 150], [-106, 122], [-116, 50], [-120, -36], [-92, -104], [-20, -144 - p * 50], [18, -142]];
    hatAround(open, () => { hatPart(k, hatMix(side, front), c, { sh: 24 }); const fold = rgba(c[2], 0.85);
      stroke([[L, -46], [lerp(-96, -106, VW), -34], [lerp(-118, -114, VW), 6], [lerp(-120, -108, VW), 52]], 7.5, fold, 0.05); stroke([[-46, -130], [lerp(-88, -62, VW), -112], [lerp(-112, -92, VW), -80]], 4.4, rgba(c[2], 0.55), 0.05); });
    // one soft lip of cloth, thick beside the cheeks and thin at its ends, crossing under the chin
    const lip = w.trim || mixC(c[0], '#ffe6b4', 0.14);
    for (const pts of [[...left, [x + 12, 126]], [...right, [x - 14, 130]]]) { stroke(pts, 23, INK, 0.3); stroke(pts, 14, lip, 0.22); }
    hoodDrape(k, w, st); },

  horned(k, w) { const c = w.color || '#8d9bb0', band = w.band || '#8a5a34', horn = w.trim || '#f4e6c4';
    for (const sd of [-1, 1]) { const x = sd * lerp(sd < 0 ? 84 : 100, 96, VW), P = [[x, -76, 27], [x + sd * 50, -92, 22], [x + sd * 80, -134, 14], [x + sd * 74, -196, 3]]; hatForm(k, [tube(P, 30)], horn, { sh: 9 }); for (const u of [0.2, 0.4]) { const a = sample(P, 20)[Math.round(u * 20)]; stroke([[a[0] - sd * 8, a[1] - a[2] * 0.85], [a[0] + sd * 8, a[1] + a[2] * 0.75]], 4, rgba('#8a6a4a', 0.7), 0.1); } }
    hatPart(k, [[-112, -46, 1], [-108, -104], [-64, -146], [0, -160], [64, -146], [108, -100], [112, -46, 1], [0, -62]], c, { sh: 26 });
    stroke([[0, -158], [lerp(16, 0, VW), -112], [lerp(30, 0, VW), -70]], 17, INK, 0.9); stroke([[0, -156], [lerp(16, 0, VW), -112], [lerp(30, 0, VW), -72]], 10, fabric(band)[0], 0.9);
    hatPart(k, [[-116, -36, 1], [-116, -70, 1], [-56, -86], [4, -92], [62, -86], [116, -68, 1], [116, -36, 1], [60, -56], [0, -62], [-56, -56]], band, { sh: 8 });
    for (const x of [-92, -48, 4, 54, 96]) hatSpot(x, -76 + x * x * 0.0026, 6, 6, '#ffd98a'); },

  knight(k, w) { const c = w.color || '#9fb0c6', f = fabric(c), open = hatOpening(-58, 90, lerp(-56, -80, VW), lerp(100, 80, VW));
    hatAround(open, () => hatPart(k, [[0, -146], [76, -126], [116, -62], [116, 34], [96, 104], [44, 134], [-20, 138], [-84, 114], [-118, 46], [-120, -56], [-76, -126]], c, { sh: 26 }));
    hatEdge(open, k.h.lw * 2.4);
    const x = lerp(20, 0, VW); stroke([[x - lerp(34, 0, VW), -144], [x, -112], [x + 6 * (1 - VW), -70]], 6, rgba(f[2], 0.8), 0.1);
    // the raised visor
    hatPart(k, hatMix([[-70, -62, 1], [-44, -124], [30, -154], [100, -126], [140, -84, 1], [88, -74], [16, -68]], [[-108, -62, 1], [-84, -122], [0, -148], [84, -122], [108, -62, 1], [46, -70], [-46, -70]]), mixC(f[0], '#ffffff', 0.12), { sh: 14 });
    for (let i = 0; i < 3; i++) stroke(hatMix([[2 + i * 30, -116 + i * 5], [22 + i * 30, -112 + i * 7]], [[-60 + i * 46, -100 - (i === 1 ? 8 : 0)], [-32 + i * 46, -100 - (i === 1 ? 8 : 0)]]), 8, INK, 0.5);
    const rv = hatMix([[-62, -70]], [[-96, -70]])[0]; hatGem(k, rv[0], rv[1], 11, w.trim || '#f2c14e'); if (VW > 0.5) hatGem(k, 96, -70, 11, w.trim || '#f2c14e');
    for (const [a, b] of [[-84, 70], [-60, 108], [-20, 124]]) hatSpot(lerp(a, a, VW), b, 5, 5, f[2]); },

  kabuto(k, w) { const c = w.color || '#3a2f48', t = w.trim || '#f2b63c', f = fabric(c);
    hatPart(k, [[-112, -50, 1], [-106, -108], [-60, -148], [0, -160], [62, -148], [106, -108], [112, -50, 1], [0, -68]], c, { sh: 28 });
    const m = k.q(0, 60, 1.1)[0];
    for (const x of [-70, -36, 34, 70]) stroke([[x * 0.2 + m * 0.3, -157], [x * 0.85 + m * 0.3, -124], [x + m * 0.2, -76]], 4.4, rgba(f[3], 0.55), 0.1);
    for (const sd of [-1, 1]) { const x = sd * lerp(sd < 0 ? 100 : 108, 110, VW); hatPart(k, [[x - sd * 14, -62, 1], [x + sd * 30, -90, 1], [x + sd * 46, -44], [x + sd * 8, -22, 1]], c, { sh: 7 }); hatSpot(x + sd * 20, -55, 9, 11, fabric(t)[0]); }
    hatPart(k, [[-112, -46, 1], [-112, -70, 1], [-50, -90], [m * 0.6, -94], [70, -88], [116, -66, 1], [114, -42, 1], [56, -58], [m * 0.6, -62], [-56, -60]], mulC(f[0], 0.82), { sh: 7 });
    for (const sd of [-1, 1]) hatPart(k, [[m + sd * 10, -86, 1], [m + sd * 50, -112], [m + sd * 76, -160], [m + sd * 80, -226, 1], [m + sd * 96, -168], [m + sd * 76, -106], [m + sd * 30, -74, 1]], t, { sh: 9 });
    hatForm(k, [ell(m, -86, 22, 22)], t, { sh: 8 }); hatSpot(m, -86, 10, 10, '#d8433f'); },

  galea(k, w) { const c = w.color || '#d8a24a', f = fabric(c), crest = w.plume || w.band || '#d8433f', S = k.sway * 0.5;
    // brush crest: along the top from the side, a tall fan from the front
    const P = hatMix([[90, -128], [96, -186], [44, -232], [-32, -238], [-104 + S, -206], [-156 + S, -140], [-164 + S, -72, 1], [-118, -84], [-86, -128], [-30, -156], [40, -154]], [[40, -138], [104, -180], [94, -236], [0, -262], [-94, -236], [-104, -180], [-40, -138], [-20, -144], [-10, -150], [10, -150], [20, -144]]);
    hatPart(k, P, crest, { sh: 18 });
    const o = hatMix([[10, -150]], [[0, -140]])[0]; for (let i = 0; i < 9; i++) { const a = P[0], t = i / 8, e = lerp(-1, 1, t); const tip = hatMix([[[86, -176], [62, -212], [26, -228], [-14, -230], [-54, -224], [-90, -210], [-120, -184], [-142, -150], [-150, -108]][i]], [[[82, -172], [86, -206], [68, -230], [36, -246], [0, -252], [-36, -246], [-68, -230], [-86, -206], [-82, -172]][i]])[0]; stroke([[lerp(o[0], tip[0], 0.55), lerp(o[1], tip[1], 0.55)], [tip[0], tip[1]]], 4, rgba(fabric(crest)[2], 0.7), 0.1); }
    stroke(hatMix([[80, -132], [30, -158], [-40, -156], [-100, -120]], [[-28, -146], [-10, -154], [10, -154], [28, -146]]), 22, INK, 0.8); stroke(hatMix([[78, -132], [30, -156], [-40, -154], [-98, -120]], [[-26, -146], [-10, -152], [10, -152], [26, -146]]), 13, f[0], 0.8);
    // neck guard and dome
    hatPart(k, hatMix([[-100, -60], [-124, 0], [-150, 50, 1], [-108, 52], [-76, 30], [-70, -40]], [[-106, -60], [-116, 0], [-132, 46, 1], [-112, 48], [-94, 30], [-90, -40]]), c, { sh: 8 });
    hatPart(k, [[-112, -44, 1], [-106, -108], [-58, -146], [6, -156], [68, -142], [108, -100], [112, -48, 1], [0, -66]], c, { sh: 26 });
    for (const sd of [-1, 1]) { const top = k.q(sd * 72, 30, 1.1), x = sd < 0 ? lerp(-78, -94, VW) : lerp(102, 94, VW), n = sd < 0 ? lerp(1.15, 1, VW) : lerp(0.6, 1, VW); hatPart(k, [[x - 24 * n, -56, 1], [x + 22 * n, -58, 1], [x + 14 * n - sd * 3, -6], [x - sd * 14 * n, 34], [x - sd * 12 * n, 78, 1], [x + sd * 16 * n, 58], [x + sd * 22 * n, 6]], c, { sh: 9 }); hatSpot(x + sd * 4, -34, 7 * n, 7, f[2]); }
    hatPart(k, [[-116, -38, 1], [-116, -64, 1], [-56, -86], [8, -92], [66, -84], [118, -62, 1], [116, -36, 1], [60, -60], [4, -66], [-58, -58]], mixC(f[0], '#fff2c0', 0.25), { sh: 7 }); },

  cowboy(k, w) { const col = w.color || '#a8703c', c = fabric(col);
    hatPart(k, [[-196, -106], [-168, -68], [-98, -62], [0, -68], [98, -64], [170, -70], [200, -110], [204, -76], [172, -38], [94, -30], [0, -40], [-94, -30], [-170, -38], [-200, -74]], c, { sh: 14 });
    hatPart(k, [[-92, -54, 1], [-96, -110], [-76, -158], [-42, -168], [2, -146], [46, -168], [80, -156], [98, -108], [94, -54, 1], [0, -70]], c, { sh: 24 });
    stroke([[-30, -156], [2, -141], [34, -156]], 5, rgba(c[2], 0.8), 0.05);
    hatPart(k, [[-94, -54, 1], [-95, -86, 1], [0, -102], [97, -86, 1], [96, -54, 1], [0, -70]], w.band || mulC(c[0], 0.6), { sh: 6 });
    const b = k.q(4, 40, 1.15); hatStar(b[0], -82, 14, fabric(w.trim || '#f2c14e')[0], 0, 7); },

  fedora(k, w) { const col = w.color || '#5a5468', c = fabric(col);
    hatBrim(k, c, 156, -56, 4, 20);
    hatPart(k, [[-92, -62, 1], [-88, -122], [-62, -164], [-24, -168], [6, -148], [36, -168], [70, -158], [88, -122], [94, -62, 1], [0, -80]], c, { sh: 24 });
    stroke([[-30, -156], [4, -138], [42, -156]], 5, rgba(c[2], 0.8), 0.05); stroke([[58, -140], [66, -116]], 4, rgba(c[2], 0.6), 0.1);
    hatPart(k, [[-94, -60, 1], [-91, -100, 1], [0, -116], [91, -100, 1], [95, -60, 1], [0, -78]], w.band || '#2a2438', { sh: 7 }); },

  tophat(k, w) { const col = w.color || '#2e2942', c = fabric(col);
    hatBrim(k, c, 146, -60, 8, 18);
    hatPart(k, [[-82, -70, 1], [-84, -150], [-96, -232, 1], [-50, -248], [0, -252], [50, -248], [96, -232, 1], [84, -150], [84, -70, 1], [0, -86]], c, { sh: 28 });
    stroke([[-86, -229], [0, -218], [88, -229]], 4, rgba(c[3], 0.7), 0.1);
    hatPart(k, [[-84, -68, 1], [-85, -112, 1], [0, -126], [86, -112, 1], [86, -68, 1], [0, -84]], w.band || '#c23b4a', { sh: 7 }); },

  tricorn(k, w) { const col = w.color || '#33283e', c = fabric(col), t = fabric(w.trim || '#f2b63c'), m = lerp(30, 0, VW);
    hatPart(k, [[-100, -70], [-92, -136], [-40, -172], [20, -174], [78, -148], [104, -76], [0, -90]], c, { sh: 22 });
    const P = [[-184, -112, 1], [-112, -110], [-62, -152], [m, -184], [66 + m * 0.6, -148], [118, -108], [186, -116, 1], [150, -64], [96, -44], [m + 6, -54], [-70, -42], [-146, -60]];
    hatPart(k, P, c, { sh: 18 });
    stroke([[-178, -110], [-112, -107], [-60, -149], [m, -180]], 9, t[0], 0.5); stroke([[m, -180], [66 + m * 0.6, -145], [118, -105], [180, -114]], 9, t[0], 0.5);
    if (w.badge) { const x = m, y = -116, bone = '#fbf4e4';
      for (const d of [-1, 1]) { const Q = [[x - 36, y + 12 - d * 4 + d * 22], [x + 36, y + 12 - d * 4 - d * 22]]; stroke(Q, 17, INK, 1); stroke(Q, 8.5, bone, 1); for (const [a, b] of Q) { hatSpot(a, b - 4, 7, 7, INK); hatSpot(a, b + 4, 7, 7, INK); hatSpot(a, b - 4, 4.4, 4.4, bone); hatSpot(a, b + 4, 4.4, 4.4, bone); } }
      form([curve([[x - 23, y - 6], [x - 14, y - 24], [x + 14, y - 24], [x + 23, y - 6], [x + 13, y + 6], [x + 11, y + 17, 1], [x - 11, y + 17, 1], [x - 13, y + 6]])], { fill: bone, shade: '#c9b8b0', sh: 5, lw: k.h.lw * 0.8 }); hatSpot(x - 9, y - 6, 6.4, 7, INK); hatSpot(x + 9, y - 6, 6.4, 7, INK); hatSpot(x, y + 5, 2.6, 3.4, INK); } },

  robin(k, w) { const col = w.color || '#3f8a4c', c = fabric(col), f = fabric(w.feather || '#e8483a'), S = k.sway * 0.5, x = lerp(-48, -70, VW);
    hatPart(k, [[x, -100, 1], [x - 24, -168], [x - 76 + S, -222], [x - 148 + S * 1.6, -236, 1], [x - 130 + S, -200], [x - 90 + S, -158], [x - 26, -108]], f, { sh: 12 }); stroke([[x - 6, -108], [x - 56 + S * 0.6, -182], [x - 138 + S * 1.4, -230]], 4.4, rgba(f[2], 0.75), 0.1);
    hatPart(k, hatMix([[-124, -60, 1], [-110, -120], [-58, -168], [10, -180], [66, -146], [106, -104], [172, -66, 1], [96, -52], [0, -64]], [[-118, -60, 1], [-104, -120], [-56, -172], [0, -198, 1], [56, -172], [104, -120], [118, -60, 1], [50, -58], [-50, -58]]), c, { sh: 24 });
    hatPart(k, hatMix([[-124, -58, 1], [-112, -96, 1], [-30, -102], [56, -96], [120, -84], [174, -66, 1], [100, -46], [20, -60], [-60, -58]], [[-120, -58, 1], [-116, -98, 1], [-60, -100], [-14, -84], [0, -68, 1], [14, -84], [60, -100], [116, -98, 1], [120, -58, 1]]), mixC(c[0], '#dfe8a0', 0.16), { sh: 9 }); },

  deerstalker(k, w) { const col = w.color || '#9a7750', c = fabric(col), line = rgba(w.band || mulC(c[0], 0.55), 0.75);
    hatPart(k, hatMix([[-88, -74], [-132, -62], [-174, -28, 1], [-124, -30], [-84, -48]], [[-60, -74], [-80, -62], [-100, -50, 1], [-76, -50], [-50, -56]]), c, { sh: 8 });
    const dome = [[-108, -48, 1], [-106, -110], [-58, -152], [4, -162], [66, -148], [106, -104], [110, -50, 1], [0, -68]];
    hatPart(k, dome, c, { sh: 26 });
    g.save(); clipTo([curve(dome)]); for (const x of [-72, -24, 26, 76]) stroke([[x * 0.4, -170], [x * 0.9, -112], [x * 1.06, -40]], 5, line, 1); for (const y of [-128, -88]) stroke([[-130, y + 16], [0, y - 10], [130, y + 16]], 5, line, 1); g.restore();
    hatPart(k, hatMix([[62, -82, 1], [120, -74], [176, -40, 1], [118, -42], [66, -58]], [[-72, -68, 1], [-54, -42], [0, -34], [54, -42], [72, -68, 1]]), mulC(c[0], 0.9), { sh: 8 });
    // ear flaps tied up on top
    for (const sd of [-1, 1]) { const x = sd * lerp(sd < 0 ? 100 : 106, 110, VW); hatPart(k, [[x - sd * 14, -44, 1], [x - sd * 30, -96], [x - sd * 58, -140], [x - sd * 82, -158], [x - sd * 46, -156], [x - sd * 6, -118], [x + sd * 14, -54, 1]], mulC(c[0], 0.82), { sh: 7 }); }
    const bow = w.trim || '#e8623f'; for (const d of [-1, 1]) hatPart(k, [[0, -163], [d * 26, -186], [d * 36, -160], [d * 14, -154]], bow, { sh: 5 }); hatForm(k, [ell(0, -163, 9, 9)], bow, { sh: 3 }); },

  santa(k, w) { const col = w.color || '#d23a3a', c = fabric(col), fur = w.band || w.trim || '#fbf4ea', S = k.sway, tip = [-168 + S * 1.2, -46];
    hatPart(k, [[-102, -68, 1], [-108, -108], [-134, -124], [-146 + S * 0.8, -96], [tip[0] + 22, tip[1] - 2, 1], [tip[0] - 18, tip[1] + 2, 1], [-180 + S, -122], [-134 + S * 0.6, -180], [-62, -204], [14, -198], [70, -164], [100, -112], [104, -68, 1], [0, -84]], c, { sh: 20 });
    stroke([[-128, -128], [-96, -164], [-44, -176]], 5.5, rgba(c[2], 0.75), 0.05);
    const o = { fill: fabric(fur)[0], shade: '#cdbfd0', sh: 9, rim: '#fffaf0', rw: 3, lw: k.h.lw };
    const list = []; for (let i = 0; i <= 8; i++) { const x = lerp(-100, 104, i / 8); list.push([x, -68 - 20 * Math.sin(Math.PI * i / 8), 25]); } puff(list, o);
    puff([[tip[0], tip[1] + 18, 30], [tip[0] - 14, tip[1] + 8, 18], [tip[0] + 14, tip[1] + 28, 18]], o); },

  gnome(k, w) { const col = w.color || '#d8433f', c = fabric(col), S = k.sway * 0.7;
    hatPart(k, [[-116, -44, 1], [-104, -116], [-74, -200], [-54, -286], [-70 + S * 0.6, -340], [-106 + S, -362, 1], [-40 + S * 0.7, -364], [6, -312], [46, -210], [94, -126], [118, -46, 1], [56, -66], [0, -72], [-56, -66]], c, { sh: 34 });
    stroke([[-56, -284], [-34, -266], [-6, -270]], 5, rgba(c[2], 0.7), 0.05); stroke([[-84, -150], [-58, -134], [-24, -134]], 4.4, rgba(c[2], 0.55), 0.05);
    if (w.band) hatPart(k, [[-118, -42, 1], [-113, -82, 1], [-56, -102], [0, -108], [58, -102], [114, -82, 1], [119, -44, 1], [56, -66], [0, -72], [-56, -66]], w.band, { sh: 7 }); },

  fire(k, w) { const col = w.color || '#d8382f', c = fabric(col), t = w.trim || '#f2c14e';
    hatPart(k, hatMix([[-96, -78], [-154, -52], [-196, -2, 1], [-132, -16], [-90, -36], [0, -68], [96, -48], [140, -52, 1], [108, -80]], [[-100, -78], [-134, -50], [-154, -16, 1], [-118, -30], [-80, -44], [0, -68], [80, -44], [154, -16, 1], [116, -76]]), c, { sh: 12 });
    hatPart(k, [[-110, -54, 1], [-104, -116], [-58, -158], [2, -170], [62, -158], [104, -112], [112, -54, 1], [0, -72]], c, { sh: 28 });
    stroke(hatMix([[78, -142], [30, -172], [-30, -170], [-96, -130]], [[0, -176], [0, -160], [0, -130], [0, -100]]), 24, INK, 0.75); stroke(hatMix([[78, -142], [30, -172], [-30, -170], [-94, -130]], [[0, -174], [0, -160], [0, -130], [0, -100]]), 15, c[0], 0.75);
    hatPart(k, [[-116, -48, 1], [-112, -70, 1], [-50, -88], [10, -92], [66, -86], [118, -64, 1], [118, -44, 1], [60, -60], [0, -66], [-56, -60]], mulC(c[0], 0.86), { sh: 7 });
    const x = k.q(2, 50, 1.14)[0]; hatForm(k, [curve([[x - 36, -138, 1], [x - 14, -134], [x, -148, 1], [x + 14, -134], [x + 36, -138, 1], [x + 32, -96], [x, -68, 1], [x - 32, -96]])], t, { sh: 9 }); hatStar(x, -108, 19, fabric(col)[0], 0, 5); },

  police(k, w) { const col = w.color || '#2a4170', c = fabric(col), t = fabric(w.trim || '#f2c14e'), a = k.q(-50, 33, 1.12), z = k.q(56, 33, 1.12), m = k.q(6, 18, 1.42); m[1] = Math.min(m[1], lerp(-18, -40, VW));
    hatPart(k, [[-104, -86], [-134, -126], [-86, -152], [-34, -156], [2, -166], [38, -156], [90, -152], [136, -126], [106, -86], [0, -102]], c, { sh: 22 });
    hatPart(k, [[-108, -38, 1], [-112, -90, 1], [0, -108], [112, -88, 1], [108, -38, 1], [0, -58]], w.band || mulC(c[0], 0.62), { sh: 8 });
    stroke([[-108, -52], [-56, -68], [0, -72], [56, -68], [108, -50]], 9, t[0], 0.9);
    hatPart(k, [[a[0], a[1] - 8, 1], [(a[0] + z[0]) / 2, a[1] - 24], [z[0], z[1] - 8, 1], [m[0] + 40, m[1] + 6], [m[0], m[1] + 15], [m[0] - 50, m[1] + 4]], '#1c1e32', { sh: 12, rim: '#8fb0d8' });
    const e = k.q(4, 56, 1.22); hatStar(e[0], -104, 27, t[0], 0, 8); hatSpot(e[0], -104, 7, 7, t[1]); },

  crown(k, w) { const col = w.color || '#ffc53d', c = fabric(col), gem = w.gem || '#e0405a', x = lerp(4, 0, VW);
    if (hatBig(k)) g.translate(0, -32);
    const P = [[x - 80, -88, 1], [x - 98, -176, 1], [x - 55, -132, 1], [x - 42, -188, 1], [x - 17, -138, 1], [x + 2, -204, 1], [x + 21, -138, 1], [x + 46, -188, 1], [x + 59, -132, 1], [x + 100, -176, 1], [x + 82, -88, 1], [x + 42, -78], [x, -74], [x - 42, -78]];
    hatPart(k, P, c, { sh: 18 });
    for (const [a, b] of [[-98, -178], [-42, -190], [2, -206], [46, -190], [100, -178]]) hatForm(k, [ell(x + a, b, 10, 10)], col, { sh: 4, lw: k.h.lw * 0.8 });
    stroke([[x - 80, -104], [x - 40, -93], [x, -90], [x + 42, -93], [x + 82, -104]], 4, rgba(c[2], 0.75), 0.4);
    hatGem(k, x + lerp(12, 0, VW), -109, 15, gem); hatSpot(x - 46, -105, 8, 9, fabric(w.trim || '#4a9ad8')[0]); hatSpot(x + lerp(62, 48, VW), -105, 8, 9, fabric(w.trim || '#4a9ad8')[0]); },

  tiara(k, w) { const col = w.color || '#e8eef8', c = fabric(col), m = k.q(0, 56, 1.14), x = m[0];
    if (hatBig(k)) g.translate(0, -30);
    hatPart(k, [[x - 84, -74, 1], [x - 52, -108], [x - 38, -130, 1], [x - 20, -112], [x, -162, 1], [x + 20, -112], [x + 38, -130, 1], [x + 52, -108], [x + lerp(66, 84, VW), -76, 1], [x + 42, -92], [x, -101], [x - 42, -92]], c, { sh: 7 });
    hatGem(k, x, -119, 13, w.gem || '#ff6fa0'); for (const d of [-1, 1]) hatSpot(x + d * 37, -110, 5.5, 6, fabric(w.gem || '#ff6fa0')[0]); },

  circlet(k, w) { const col = w.color || '#f2c14e';
    hatBand(k, 37, 4.6, col, { sh: 4, lw: k.h.lw * 0.9 });
    const e = k.q(0, 36, 1.11); hatForm(k, [curve([[e[0], e[1] - 27, 1], [e[0] + 20, e[1]], [e[0], e[1] + 23, 1], [e[0] - 20, e[1]]])], col, { sh: 6 }); hatGem(k, e[0], e[1] - 1, 10.5, w.gem || '#3fb8c8'); },

  laurel(k, w) { const c = fabric(w.color || '#5f9a3e');
    for (const sd of [-1, 1]) { const at = t => k.q(sd * lerp(108, 9, t), lerp(10, 54, smooth(t * 1.15)), 1.13);
      stroke([at(0), at(0.3), at(0.6), at(0.95)], 8, mulC(c[0], 0.7), 0.5);
      for (let i = 0; i < 6; i++) { const t = i / 6 + 0.04, p = at(t), q = at(t + 0.13), a = Math.atan2(q[1] - p[1], q[0] - p[0]); for (const d of [-1, 1]) { const b = a + d * 0.62, l = 36, m = [p[0] + Math.cos(b) * l * 0.55, p[1] + Math.sin(b) * l * 0.55], nx = -Math.sin(b) * 11, ny = Math.cos(b) * 11; hatForm(k, [curve([[p[0], p[1], 1], [m[0] + nx, m[1] + ny], [p[0] + Math.cos(b) * l, p[1] + Math.sin(b) * l, 1], [m[0] - nx, m[1] - ny]])], c[0], { sh: 4, rw: 2.4, lw: k.h.lw * 0.75 }); } } }
    if (w.gem) { const e = k.q(0, 55, 1.14); hatGem(k, e[0], e[1], 10, w.gem); } },

  nemes(k, w) { const col = w.color || '#f2c14e', s = fabric(w.stripe || '#24508f'), S = k.sway * 0.4, open = hatOpening(-60, 128, lerp(-62, -87, VW), lerp(101, 87, VW));
    const stripes = P => { g.save(); clipTo([P]); for (let y = -118; y < 220; y += 36) stroke([[-200, y + 22], [-60, y - 2], [40, y - 6], [200, y + 22]], 15, s[0], 1); g.restore(); };
    hatAround(open, () => { const cap = hatMix([[-112, 30, 1], [-124, -54], [-84, -120], [-4, -142], [72, -126], [116, -68], [112, -20, 1], [80, -50], [20, -64], [-60, -40]], [[-124, 30, 1], [-126, -54], [-80, -120], [0, -140], [80, -120], [126, -54], [124, 30, 1], [80, -50], [0, -64], [-80, -50]]); hatPart(k, cap, col, { sh: 24 }); stripes(curve(cap)); });
    const lap = (side, front) => { const P = hatMix(side, front); hatPart(k, P, col, { sh: 9 }); stripes(curve(P)); };
    lap([[94, -46], [118, -10], [120, 80], [122, 170, 1], [86, 172, 1], [92, 80], [100, 10]], [[88, -40], [124, -10], [126, 80], [116, 178, 1], [66, 178, 1], [82, 80], [88, 0]]);
    lap([[-66, -52], [-114, -30], [-112 + S, 60], [-92 + S, 172, 1], [-30 + S, 178, 1], [-46, 82], [-54, 10]], [[-88, -40], [-124, -10], [-126, 80], [-116, 178, 1], [-66, 178, 1], [-82, 80], [-88, 0]]);
    hatEdge(open, 0);
    hatBand(k, 39, 5.5, w.trim || w.stripe || '#24508f', { sh: 4 });
    if (w.cobra) { const e = k.q(0, 43, 1.14), x = e[0], y = e[1], t = w.trim ? col : '#ffc53d';
      hatForm(k, [curve([[x - 8, y + 12, 1], [x - 12, y - 8], [x - 34, y - 36], [x - 24, y - 64], [x, y - 74], [x + 24, y - 64], [x + 34, y - 36], [x + 12, y - 8], [x + 8, y + 12, 1]])], t, { sh: 9 });
      hatForm(k, [ell(x + 3, y - 66, 13, 16)], t, { sh: 5 }); hatSpot(x - 1, y - 68, 3.2, 3.8, INK); hatSpot(x + 10, y - 68, 3, 3.6, INK); for (const d of [0, 1, 2]) stroke([[x - 15 + d * 3, y - 40 + d * 14], [x, y - 36 + d * 14], [x + 15 - d * 3, y - 40 + d * 14]], 4, '#c23b4a', 0.3); } },

  turban(k, w) { const col = w.color || '#f4ead6', c = fabric(col), x = k.q(0, 50, 1.14)[0];
    hatPart(k, [[-116, -18, 1], [-132, -90], [-100, -156], [-34, -196], [40, -196], [104, -154], [130, -90], [112, -34, 1], [68, -62], [x, -70], [-60, -52]], c, { sh: 30 });
    const fold = rgba(c[2], 0.75);
    for (const [a, b, e] of [[[-124, -66], [-40, -132], [x + 4, -124]], [[-122, -110], [-56, -168], [x - 4, -152]], [[126, -70], [80, -126], [x + 8, -110]], [[116, -122], [62, -166], [x, -150]], [[-86, -172], [0, -190], [70, -176]], [[-118, -34], [-60, -88], [x - 14, -88]]]) stroke([a, b, e], 6, fold, 0.05);
    hatPart(k, [[-118, -20, 1], [-124, -54], [-66, -80], [x - 6, -96], [x + 14, -96], [70, -84], [122, -60], [112, -34, 1], [68, -62], [x, -72], [-60, -52]], w.band || col, { sh: 8 });
    if (!w.plain) { hatForm(k, [ell(x, -102, 20, 24)], w.trim || '#f2c14e', { sh: 7 }); hatGem(k, x, -102, 12.5, w.gem || '#e0405a'); }
    if (w.feather) { const f = fabric(w.feather); hatPart(k, [[x, -126, 1], [x - 24, -186], [x - 8 + k.sway * 0.5, -236, 1], [x + 20, -190], [x + 8, -128, 1]], f, { sh: 9 }); stroke([[x + 2, -128], [x - 2, -180], [x - 8 + k.sway * 0.5, -228]], 4, rgba(f[2], 0.7), 0.1); } },

  goggles(k, w, st) { const col = w.color || '#b9803c', on = !!w.on, e = (st && st.eyes) || { gap: 26, y: -4 }, lat = on ? e.y : 40, gap = on ? e.gap : 23, r = on ? 1.12 : hatBig(k) ? 1.3 : 1.18, W = on ? 33 : 30;
    const strap = hatRow(k, on ? lat + 2 : lat - 2, -112, 112, on ? 1.05 : r - 0.05, 8); stroke(strap, 25, INK, 0.92); stroke(strap, 16, fabric(w.band || '#4a3028')[0], 0.92);
    const L = [-1, 1].map(sd => { const p = k.B(sd * gap, lat, r), z = Math.max(0.45, Math.cos((sd * gap + k.h.yaw) * D)) ** 0.8; return [p[0], p[1], W * z, W * (on ? 1.04 : 0.94)]; });
    stroke([[L[0][0], L[0][1]], [(L[0][0] + L[1][0]) / 2, (L[0][1] + L[1][1]) / 2 - 8], [L[1][0], L[1][1]]], 15, INK, 1);
    for (const [x, y, a, b] of L) { const q = ell(x, y, a + 1, b + 1); if (on) { g.fillStyle = rgba(w.lens || '#7fd4e8', 0.22); g.fill(q); g.lineWidth = 18; g.strokeStyle = INK; g.stroke(q); g.lineWidth = 11; g.strokeStyle = fabric(col)[0]; g.stroke(q); } else { hatForm(k, [ell(x, y, a + 9, b + 9)], col, { sh: 7 }); g.fillStyle = fabric(w.lens || '#7fd4e8')[0]; g.fill(q); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(q); } stroke([[x - a * 0.6, y - 2], [x - a * 0.4, y - b * 0.55], [x + a * 0.1, y - b * 0.66]], 7, 'rgba(255,255,255,.85)', 0.1); } },

  visor(k, w) { const col = w.color || '#35e0ff', e = -3, l = [-74, -52, -28, 0, 28, 52, 74];
    const top = l.map(a => k.q(a, e + 14 - Math.abs(a) * 0.04, 1.11)), bot = l.map(a => k.q(a, e - 13 + Math.abs(a) * 0.04 + (a === 0 ? 5 : 0), 1.11)).reverse();
    top[0] = [...top[0], 1]; top[6] = [...top[6], 1]; bot[0] = [...bot[0], 1]; bot[6] = [...bot[6], 1];
    const P = curve([...top, ...bot]), strap = hatRow(k, e, -112, 112, 1.07, 8); stroke(strap, 20, INK, 0.92); stroke(strap, 11, fabric(w.band || '#3a3450')[0], 0.92);
    g.lineJoin = 'round'; g.lineWidth = 34; g.strokeStyle = rgba(col, 0.2); g.stroke(P); g.lineWidth = 20; g.strokeStyle = rgba(col, 0.3); g.stroke(P); g.lineWidth = 11; g.strokeStyle = INK; g.stroke(P); g.fillStyle = col; g.fill(P);
    g.save(); g.clip(P); stroke(l.map(a => k.q(a, e, 1.11)), 13, mixC(col, '#ffffff', 0.6), 0.2); g.restore();
    stroke([k.q(-58, e + 8, 1.11), k.q(-40, e + 10, 1.11), k.q(-22, e + 10, 1.11)], 5.5, '#ffffff', 0.1); },

  bubble(k, w) { const col = w.color || '#dfe6f0', [x, y, r] = hatGlass(k), glass = ell(x, y, r, r);
    const gr = g.createRadialGradient(x, y, r * 0.5, x, y, r); gr.addColorStop(0, 'rgba(190,232,255,.04)'); gr.addColorStop(1, 'rgba(160,215,255,.34)'); g.fillStyle = gr; g.fill(glass);
    g.lineWidth = k.h.lw * 2.8; g.strokeStyle = INK; g.stroke(glass); g.lineWidth = k.h.lw * 1.2; g.strokeStyle = '#cdeeff'; g.stroke(glass);
    const at = (a, f) => [x + Math.cos(a * D) * r * f, y + Math.sin(a * D) * r * f];
    stroke([at(196, 0.85), at(218, 0.87), at(244, 0.86)], 17, 'rgba(255,255,255,.8)', 0.1); stroke([at(177, 0.86), at(184, 0.86)], 12, 'rgba(255,255,255,.75)', 0.4); stroke([at(16, 0.89), at(32, 0.9), at(48, 0.89)], 7, 'rgba(255,255,255,.5)', 0.1);
    const b = y + r, W = r * 0.72;
    hatPart(k, [[x - W, b - 46, 1], [x - W * 0.55, b - 22], [x, b - 14], [x + W * 0.55, b - 22], [x + W, b - 46, 1], [x + W * 0.96, b - 8], [x + W * 0.55, b + 18], [x, b + 26], [x - W * 0.55, b + 18], [x - W * 0.96, b - 8]], col, { sh: 12 });
    stroke([[x - W * 0.94, b - 24], [x - W * 0.5, b + 1], [x, b + 8], [x + W * 0.5, b + 1], [x + W * 0.94, b - 24]], 8, fabric(w.band || '#e8623f')[0], 0.8); },

  jet(k, w) { const col = w.color || '#e4e8ee', c = fabric(col), open = hatOpening(-62, 118, lerp(-54, -88, VW), lerp(102, 88, VW));
    hatAround(open, () => { const P = hatMix([[-4, -158], [72, -138], [118, -76], [114, 8], [100, 52, 1], [60, 30], [-30, 70], [-78, 74, 1], [-122, 24], [-128, -60], [-86, -130]], [[0, -156], [76, -136], [118, -72], [120, 6], [108, 62, 1], [80, 36], [-80, 36], [-108, 62, 1], [-120, 6], [-118, -72], [-76, -136]]); hatPart(k, P, col, { sh: 26 }); g.save(); clipTo([curve(P)]); stroke(hatMix([[-150, -40], [-80, -116], [10, -146], [110, -140]], [[0, -180], [0, -140], [0, -100], [0, -40]]), 24, fabric(w.band || '#e8623f')[0], 1); g.restore(); });
    hatEdge(open, k.h.lw * 2.2);
    // visor pushed up over the forehead
    hatPart(k, hatMix([[-48, -74], [-20, -122], [50, -142], [112, -100], [128, -52, 1], [66, -68], [10, -66]], [[-106, -62], [-80, -114], [0, -134], [80, -114], [106, -62, 1], [44, -70], [-44, -70]]), w.lens || '#35507e', { sh: 14, rim: '#a8d8ff' });
    stroke(hatMix([[-14, -102], [24, -122], [62, -124]], [[-72, -90], [-40, -112], [-4, -118]]), 9, 'rgba(255,255,255,.75)', 0.1);
    for (const sd of VW > 0.5 ? [-1, 1] : [-1]) { const x = sd * lerp(82, 106, VW); hatForm(k, [ell(x, lerp(8, 4, VW), lerp(26, 18, VW), 34)], col, { sh: 9 }); hatForm(k, [ell(x, lerp(8, 4, VW), lerp(13, 8, VW), 19)], w.trim || '#3a3450', { sh: 4 }); }
    const mic = [[lerp(-66, -100, VW), 30], [lerp(-40, -84, VW), 86], [lerp(14, -40, VW), 92]]; stroke(mic, 11, INK, 0.9); hatForm(k, [ell(mic[2][0] + 6, mic[2][1], 14, 10)], w.trim || '#3a3450', { sh: 4 }); },
});
