/* CharAI human renderer modules 2/4 from c9d07f2164db328e68bba929c2d8cb22748a74f3; keep order and source headers. */

/* src-human/6-divine.js */
// Gods, goddesses and epic heroes: tall crown, peacock feather, elephant head, extra faces, aura, third eye, crescent,
// garland, snake, stole, waist cloth, anklets and animal-skin cloth. Runs only when one of its fields is present.
// Head parts use the drawing space of 6-head.js (head radius 100 round 0,0, the face looks toward +x); clothes use metres.
const DV_GOLD = '#f2b632';
TALLHATS.mukut = 1; HATPRESS.mukut = 1; TUCKED.mukut = 1; HATLIGHT.mukut = 1; FX_NOEARS.push('curls'); FX_BEHIND.push('curls');
const dvColor = (v, d) => typeof v === 'string' ? v : d, dvObj = v => typeof v === 'string' ? { color: v } : v === true ? {} : v;

// ---------- a peacock feather: grows from (x, y), leans a degrees from upright, l long
function dvFeather(k, x, y, a, l = 150) {
  const S = k.sway * 0.35, t = a * D, u = [Math.sin(t), -Math.cos(t)], n = [Math.cos(t), Math.sin(t)], P = (v, w) => { const b = 16 * Math.sin(v * Math.PI * 0.6); return [x + u[0] * l * v + n[0] * (w + b) + S * v * v, y + u[1] * l * v + n[1] * (w + b)]; }, W = l / 150;
  const eye_ = (c, w, lo, hi) => curve([[...P(lo, 0), 1], P(lerp(lo, hi, 0.30), -w * 0.80), P(lerp(lo, hi, 0.68), -w), P(hi, -w * 0.16), P(hi, w * 0.16), P(lerp(lo, hi, 0.68), w), P(lerp(lo, hi, 0.30), w * 0.80)]);
  stroke([P(-0.02, 0), P(0.25, 0), P(0.6, 0)], 10 * W, INK, 0.8); stroke([P(-0.02, 0), P(0.25, 0), P(0.6, 0)], 5 * W, '#d8c06a', 0.8);
  // the vane: a round leaf with soft notched barbs along both sides, then the eye
  const side = m => { const row = [], prof = [[0.24, 7], [0.36, 19], [0.50, 30], [0.65, 38], [0.80, 41], [0.94, 35], [1.05, 21]]; for (let i = 0; i < prof.length; i++) { const [v, w] = prof[i]; row.push([...P(v + 0.045, m * (w + 4) * W), 1], P(v + 0.055, m * (w - 2) * W)); } return row; };
  fxForm(k, [curve([[...P(0.16, 0), 1], ...side(-1), P(1.15, 0), ...side(1).reverse()])], '#2f8f5b', { sh: 7, rw: 3 });
  for (const m of [-1, 1]) for (const v of [0.36, 0.50, 0.64]) stroke([P(v, 0), P(v + 0.06, m * 14 * W), P(v + 0.13, m * 27 * W)], 3, 'rgba(16,64,52,.5)', 0.1);
  fxFill('#d9a83a', eye_(0, 29 * W, 0.46, 1.03)); fxFill('#2bb3c0', eye_(0, 21 * W, 0.55, 0.98)); const c = P(0.80, 0), r = 13 * W, h = (a0, b0) => [c[0] + n[0] * a0 * r + u[0] * b0 * r, c[1] + n[1] * a0 * r + u[1] * b0 * r];
  fxFill('#22307c', curve([[...h(0, -1.25), 0], h(-0.95, -0.35), h(-0.75, 0.75), [...h(0, 0.42), 1], h(0.75, 0.75), h(0.95, -0.35)])); fxDot('rgba(255,255,255,.8)', c[0] + 5 * W * LX, c[1] - 5 * W, 2.6 * W);
}

// ---------- the tall crown
HATS.mukut = (k, w) => {
  const col = w.color || DV_GOLD, c = fabric(col), gem = w.gem || '#d8304a', gem2 = w.trim || '#2f9e8f', t = clamp(w.tall === undefined ? 1 : w.tall, 0.6, 1.6), yaw = k.h.yaw, line = rgba(c[2], 0.7), lw = k.h.lw;
  // where something on the front of the band sits: lon round the head, e = height above the band's lower edge
  const at = (lon, e, r = 97) => { const a = (lon + yaw) * D; return { x: r * Math.sin(a), y: -51 - 25 * Math.max(0, Math.cos(a)) - e, z: Math.cos(a) }; };
  const Y = v => -96 - v * (60 + 106 * t);   // 0 the top of the band, 1 the tip
  if (w.rays) { const rc = w.rays === true ? mixC(col, '#fff0b0', 0.25) : w.rays, R0 = 84, cy = Y(0.36), sy = lerp(0.92, 1.22, (t - 0.6)), P = []; for (let i = 0; i <= 24; i++) { const a = lerp(194, -14, i / 24) * D, r = i & 1 ? R0 * 1.02 : (i % 4 ? 126 : 152); P.push([Math.cos(a) * r, cy - Math.sin(a) * r * sy, 1]); } hatPart(k, [...P, [40, -84, 1], [-40, -84, 1]], rc, { sh: 6, rw: 3 }); }
  // side fans, behind the crown and over the ears
  for (const sd of [1, -1]) { const z = sd > 0 ? lerp(0.8, 1, VW) : 1, x = sd * 98, y = -66, lf = (deg, l, wd) => { const b = (90 - sd * deg) * D, u = [Math.cos(b), -Math.sin(b)], n = [-u[1], u[0]], q = (v, m) => [x + (u[0] * l * v + n[0] * wd * m) * z, y + u[1] * l * v + n[1] * wd * m]; return curve([[...q(-0.05, -0.55), 0], q(0.45, -1.05), q(0.82, -0.72), [...q(1.06, 0), 1], q(0.82, 0.72), q(0.45, 1.05), q(-0.05, 0.55)]); };
    for (const [d, l, wd] of [[86, 46, 12], [18, 58, 13], [52, 64, 15]]) hatForm(k, [lf(d, l, wd)], col, { sh: 5, rw: 3 });
    for (const [d, l] of [[86, 34], [18, 46], [52, 50]]) { const b = (90 - sd * d) * D; stroke([[x + Math.cos(b) * l * 0.3 * z, y - Math.sin(b) * l * 0.3], [x + Math.cos(b) * l * z, y - Math.sin(b) * l]], 4, line, 0.1); } }
  // the tower: one tall bud that swells over the band and draws in to a point, with two raised rings and a ball on top
  const wAt = v => { const W = [[-0.06, 84], [0.10, 91], [0.24, 87], [0.42, 69], [0.58, 47], [0.72, 31], [0.86, 19], [0.95, 9]]; let i = 0; while (i < W.length - 2 && v > W[i + 1][0]) i++; return lerp(W[i][1], W[i + 1][1], clamp((v - W[i][0]) / (W[i + 1][0] - W[i][0]))); }, V_ = [-0.06, 0.10, 0.24, 0.42, 0.58, 0.72, 0.86, 0.95];
  if (w.feather) dvFeather(k, 56, -120, 34, 132 + 26 * t);
  hatPart(k, [...V_.map((v, i) => [-wAt(v), Y(v), i ? 0 : 1]), ...V_.slice().reverse().map((v, i) => [wAt(v), Y(v), i === 7 ? 1 : 0])], col, { sh: 18 });
  for (const lon of [-62, -31, 0, 31, 62]) { const a = Math.sin((lon + yaw * 0.7) * D), z = Math.cos((lon + yaw * 0.7) * D); if (z < 0.15) continue; for (const [a0, b0] of [[0.02, 0.33], [0.42, 0.62]]) stroke([0, 0.5, 1].map(u => { const v = lerp(a0, b0, u); return [a * wAt(v) * 0.97, Y(v) - 6 * z]; }), 4.4, line, 0.15); }
  for (const [v, h] of [[0.36, 11 * Math.sqrt(t)], [0.66, 8.5 * Math.sqrt(t)]]) { const W = wAt(v) - 0.5, y = Y(v); hatPart(k, [[-W, y + h * 0.5], [-W - 3, y - h * 0.2], [-W * 0.9, y - h * 0.75], [0, y - h - 5], [W * 0.9, y - h * 0.75], [W + 3, y - h * 0.2], [W, y + h * 0.5], [W * 0.6, y + h * 0.15], [0, y - 2], [-W * 0.6, y + h * 0.15]], mixC(col, '#fff0b8', 0.25), { sh: 4, rw: 2.6 }); }
  hatPart(k, [[-13, Y(0.90)], [-19, Y(0.945) - 2], [-9, Y(1)], [0, Y(1) - 6], [9, Y(1)], [19, Y(0.945) - 2], [13, Y(0.90)], [0, Y(0.90) + 3]], col, { sh: 5 }); hatForm(k, [ell(0, Y(1) - 11, 9.5, 11)], w.gem || '#d8304a', { sh: 4 }); hatSpot(3, Y(1) - 15, 2.6, 2.6, '#fffdf6');
  // three pointed leaves stand on the band, the middle one with the great jewel
  const leaf = (lon, h, wd, big) => { const a = at(lon, 20, 94), z = clamp(a.z * 1.15, 0, 1); if (a.z < 0.22) return; const x = a.x * 0.96, y = a.y, W = wd * z ** 0.7; hatPart(k, [[x - W * 0.72, y + 8, 1], [x - W * 1.04, y - h * 0.26], [x - W * 0.66, y - h * 0.62], [x, y - h, 1], [x + W * 0.66, y - h * 0.62], [x + W * 1.04, y - h * 0.26], [x + W * 0.72, y + 8, 1]], mixC(col, '#fff0b8', 0.22), { sh: 7 });
    stroke([[x - W * 0.62, y - h * 0.20], [x - W * 0.42, y - h * 0.56], [x, y - h * 0.80], [x + W * 0.42, y - h * 0.56], [x + W * 0.62, y - h * 0.20]], 4.2, line, 0.25); if (big) hatGem(k, x, y - h * 0.36, 14.5, gem); else hatGem(k, x, y - h * 0.32, 7.5 * z ** 0.5, gem2); };
  const H = lerp(62, 100, clamp((t - 0.6) / 1)); leaf(62, H * 0.66, 23); leaf(-62, H * 0.66, 23); leaf(0, H * 1.12, 35, 1);
  // the band: arched over the brow, with a row of stones
  const lo = [[-101, -46, 1], [-84, -57], [-46, -72], [0, -78], [46, -72], [84, -57], [101, -46, 1]], hi = lo.map(([x, y, q]) => [x * 1.005, y - 31, q]); hatPart(k, [...lo, ...hi.reverse()], col, { sh: 7 });
  for (const e of [6.5, 24.5]) stroke(lo.map(([x, y]) => [x * 0.985, y - e]), 3.6, line, 0.7);
  for (const lon of [-50, -25, 0, 25, 50]) { const a = at(lon, 16.5, 100), i = Math.abs(lon); if (a.z < 0.2) continue; const x = a.x * 0.98, r = i === 0 ? 10 : i === 25 ? 5 : 7.5; if (i === 25) { fxDot(INK, x, a.y, (r + 2.2) * a.z ** 0.4, r + 2.2); fxDot('#fff6e0', x, a.y, r * a.z ** 0.4, r); } else hatGem(k, x, a.y, r * a.z ** 0.25, i ? gem2 : gem); }
  for (const sd of [-1, 1]) { hatForm(k, [ell(sd * 101, -61, 17, 21)], mixC(col, '#fff0b8', 0.18), { sh: 6 }); hatGem(k, sd * 101, -61, 7.5, gem2); }   // round clasps close the band
};

// ---------- hair ornaments. The knot of each style: [x, y of its middle, its half width, y of its foot]
const dvKnot = k => ({ jata: [VW * 14 - 14 + k.sway * 0.25, -160, 46, -116], sage: [VW * 20 - 20 + k.sway * 0.3, -152, 48, -114], topknot: [VW * 26 - 50, -146, 34, -120], bun: [VW * 50 - 46, -118, 46, -104], odango: null })[k.st.style] || [lerp(-14, 0, VW), -108, 0, -108];
function dvHairBack(k, hr) {   // flowers round a low knot lie behind the head
  if (!hr.flowers || hr.style !== 'chignon') return; const x = lerp(-108, -84, VW), P = []; for (let i = 0; i < 11; i++) { const a = i / 11 * 2 * Math.PI + 0.2; P.push([x + Math.cos(a) * 47, 26 + Math.sin(a) * 47, 13]); } dvBlooms(k, P, dvColor(hr.flowers, '#c22f3a'));
}
// little round flowers in a row, for the hair
function dvBlooms(k, P, c) { const f = fabric(c), pet = ([x, y, r], s = 1) => { let d = ''; for (let j = 0; j < 6; j++) d += ell(x + Math.cos(j * 1.047) * r * 0.56, y + Math.sin(j * 1.047) * r * 0.56, r * 0.52 * s, r * 0.52 * s).d; return d; };
  for (const p of P) { fxFill(INK, { d: pet(p, 1.42) + ell(p[0], p[1], p[2] * 0.8, p[2] * 0.8).d }); fxFill(f[0], { d: pet(p) }); fxFill(rgba(f[1], 0.8), ell(p[0], p[1], p[2] * 0.46, p[2] * 0.46)); fxDot('#ffd66a', p[0], p[1], p[2] * 0.27); } }
function dvHair(k, hr, hat) {
  const crown = hat && hat.type === 'mukut', [x, y, w, foot] = dvKnot(k);
  if (hr.stream) { const S = k.sway * 0.6, c = dvColor(hr.stream, '#8fd3ea'), top = y - (w ? 44 : 6), P = [[x + 4, top + 12, 4], [x - 2, top - 12, 7], [x - 26, top - 25, 9], [x - 58 + S * 0.3, top - 4, 10], [x - 76 + S * 0.5, top + 44, 9.5], [x - 92 + S * 0.8, top + 92, 9], [x - 90 + S, top + 132, 6], [x - 98 + S, top + 158, 1]], P2 = P.map(([u, v, r], i) => [u + [0, 1, 5, 11, 14, 17, 9, 15][i], v + [2, 7, 13, 13, 8, 2, -6, -16][i], r * 0.55]); fxForm(k, [tube(P, 70), tube(P2, 70)], c, { sh: 4, rim: '#ffffff', rw: 3, shade: mixC(c, '#3a78b8', 0.42), shade2: null, lw: k.h.lw * 0.85 });
    for (const [d, w1] of [[-2, 3.4], [6, 2.8]]) stroke(P.slice(1, 7).map((p, i) => [p[0] + d * (i > 1 ? 1 : 0.3), p[1] + (i < 2 ? d : 0)]), w1, 'rgba(255,255,255,.8)', 0.05); const e = P[7]; for (const [dx, dy, r] of [[-14, 2, 5.4], [11, 6, 6], [-3, 22, 6.6]]) fxForm(k, [curve([[e[0] + dx, e[1] + dy - r * 1.9, 1], [e[0] + dx + r, e[1] + dy + r * 0.2], [e[0] + dx, e[1] + dy + r], [e[0] + dx - r, e[1] + dy + r * 0.2]])], c, { sh: 2, lw: k.h.lw * 0.7, rw: 2, shade2: null }); }
  if (hr.moon) { const c = dvColor(hr.moon, '#fbf3d2'), a = crown ? [lerp(48, 40, VW), -214, 27] : [x + (w ? w * 0.62 : 40), y - (w ? 14 : 12), 31], R = a[2], n = -62 * D, q = (r, d, o = 0) => [a[0] + R * (Math.cos(n) * (o + r * Math.cos(d * D)) - Math.sin(n) * r * Math.sin(d * D)), a[1] + R * (Math.sin(n) * (o + r * Math.cos(d * D)) + Math.cos(n) * r * Math.sin(d * D))], P = []; for (let i = 0; i <= 10; i++) P.push([...q(1, lerp(50.3, 309.7, i / 10)), i % 10 ? 0 : 1]); for (let i = 1; i < 8; i++) P.push(q(0.8, lerp(285.9, 74.1, i / 8), 0.42));
    g.save(); g.globalAlpha = 0.35; g.lineJoin = 'round'; g.lineWidth = 17; g.strokeStyle = '#fff2b8'; g.stroke(curve(P)); g.restore(); fxForm(k, [curve(P)], c, { sh: 4, rim: '#ffffff', rw: 2.6, shade: mixC(c, '#b9a0d8', 0.45), shade2: null }); }
  if (hr.flowers && hr.style !== 'chignon') { const P = [], n = w ? 7 : 9; if (w) for (let i = 0; i < n; i++) { const u = lerp(-1, 1, i / (n - 1)); P.push([x + u * (w + 3), foot + 8 * (1 - u * u) - 2, 12.5]); } else for (let i = 0; i < n; i++) { const p = k.q(lerp(-84, 84, i / (n - 1)), lerp(40, 66, Math.sin(i / (n - 1) * Math.PI)), 1.14); P.push([p[0], p[1], 12.5]); } dvBlooms(k, P, dvColor(hr.flowers, '#c22f3a')); }
  if (hr.feather && !crown) { const p = w ? [x + w * 0.4, foot + 2] : k.q(lerp(18, 30, VW), 62, 1.10); dvFeather(k, p[0], p[1], 24, 150); for (const [dx, c] of [[-13, '#fff6e0'], [13, '#fff6e0'], [0, '#d8304a']]) { fxDot(INK, p[0] + dx, p[1] + 3 + Math.abs(dx) * 0.15, 9.6); fxDot(c, p[0] + dx, p[1] + 3 + Math.abs(dx) * 0.15, 7); } }
}
// a round curly head is pressed down by the tall crown: soft curls to the chin show below it
const dvPress = (hr, hat) => hat.type === 'mukut' && hr.style === 'curly' ? Object.assign({}, hr, { style: 'curls', length: 1.05, crop: 1, fringe: 'none' }) : hr;
// soft curls to the shoulder
HAIR.curls = {
  back(k) { const S = k.sway, L = (k.st.length || 1.45) * 100, P = [[0, -30, 100]], n = 6; for (let i = 0; i <= n; i++) { const u = i / n, y = lerp(-46, L - 24, u), b = 1 + 0.10 * Math.sin(u * Math.PI); P.push([-98 * b + 8 * u + S * 0.9 * u, y, 27 + 3 * Math.sin(i * 2.3)], [(96 - 7 * k.s) * b - 10 * u + S * 0.8 * u, y - 4, 25 + 3 * Math.sin(i * 2.9)]); if (u > 0.55) for (const x of [-56, -14, 30, 64]) P.push([x + S * 0.85 * u, y + 8 * Math.sin(x), 27]); } puff(P, { fill: k.H.shade, shade: k.H.line, sh: 14, rim: k.H.rim, rw: 3.6, lw: k.h.lw });
    for (let i = 0; i < 7; i++) { const u = 0.2 + i * 0.12, y = lerp(-40, L - 20, u), sd = i & 1 ? 1 : -1, x = sd * 100 + S * u; stroke([[x - 12, y - 8], [x - 1, y + 10], [x + 12, y + 2], [x + 6, y - 8]], 4, rgba(k.H.line, 0.7), 0.1); } },
  front(k) { const S = k.sway, q = k.q, rows = [], tuck = k.st.fringe === 'none';
    for (const sd of [-1, 1]) { const a = k.B(sd * (sd < 0 ? 78 : 80), 30, 1.08); if (sd > 0 && a[2] < -0.45) continue; for (let i = 0; i < 6; i++) { const u = i / 5; rows.push([clamp(a[0], -101, 99) + sd * (9 * Math.sin(u * 3.0) + (i & 1 ? 8 : -4)) + (sd > 0 ? 15 * (1 - VW) : 0) + S * 0.8 * u, lerp(-46, k.st.crop ? 62 : 112, u), [23, 20, 24, 20, 23, 18][i] * (sd > 0 ? lerp(0.82, 1, VW) : 1)]); } }
    const top = [[-90, -58, 27], [-64, -90, 30], [-26, -108, 30], [18, -110, 30], [56, -96, 28], [86, -66, 25], [-40, -96, 30], [4, -100, 32], [44, -92, 30]], fr = (tuck ? [[-62, 40], [-40, 48], [-16, 52], [10, 52], [34, 49], [58, 42]] : [[-64, 26], [-44, 36], [-20, 41], [4, 37], [26, 43], [48, 38], [66, 28]]).map(([l, a], i) => { const p = q(l, a, 1.05); return [p[0], p[1] - 4, tuck ? 15 : 19 + (i & 1) * 2]; });
    puff([...rows, ...top, ...fr], { fill: k.H.fill, shade: k.H.shade, shade2: k.H.shade2, sh: 13, rim: k.H.rim, rw: 4.4, lw: k.h.lw });
    const swirl = (x, y, r, c = lum(k.H.fill) < 0.3 ? rgba(mixC(k.H.fill, '#d8a8a0', 0.45), 0.6) : rgba(k.H.line, 0.6)) => stroke([[x - r, y + r * 0.7], [x - r * 0.8, y - r * 0.5], [x + r * 0.2, y - r], [x + r, y - r * 0.2]], 4.4, c, 0.05);
    for (const p of [...fr, ...rows]) swirl(p[0], p[1], p[2] * 0.5); for (const [x, y, r] of [[-62, -84, 15], [-18, -96, 15], [28, -94, 15], [66, -76, 13]]) { swirl(x, y, r); stroke([[x - r * 0.9, y - r * 0.9], [x, y - r * 1.35], [x + r * 0.8, y - r]], 6, k.H.glint, 0.05); } },
};

// ---------- on the face: a calm eye that stands upright on the forehead
function dvThirdEye(k) { const [x, y] = fxAt(k, 0, 37, 1.03), z = Math.max(0.6, Math.cos(k.h.yaw * D)), W = 12 * z, H = 20, P = curve([[x, y - H, 1], [x + W * 0.8, y - 8], [x + W, y], [x + W * 0.8, y + 8], [x, y + H, 1], [x - W * 0.8, y + 8], [x - W, y], [x - W * 0.8, y - 8]]);
  fxLine(P, 7.6, INK); fxFill('#fff4e2', P); g.save(); g.clip(P); fxFill('#7a4520', ell(x, y + 0.5, 8.4 * z, 10)); fxFill(INK, ell(x, y + 0.5, 4.4 * z, 6)); fxFill('#fffdf8', ell(x + 2.6 * z * LX, y - 4, 2.6, 3)); fxFill('rgba(120,50,80,.20)', ell(x, y - H, W * 1.2, H * 0.62)); g.restore(); }

// ---------- behind everything: the aura, then the extra faces
// a vanara face (Hanuman): a human face with a pale, softly raised mouth area and a small broad nose. face.vanara: true or a colour
function dvMuzzle(k, st) {
  const c = typeof st.vanara === 'string' ? st.vanara : mixC(C.skin, '#fff0d4', 0.62), P = curve(fxQ(k, [[0, -9], [13, -11], [27, -22], [36, -40], [33, -60], [18, -76], [0, -80], [-18, -76], [-33, -60], [-36, -40], [-27, -22], [-13, -11]], 1.03));
  form([P], { fill: c, shade: mixC(c, C.skinS, 0.5), sh: 9, rim: 'rgba(255,250,236,.7)', rw: 3, lw: 0 });
  for (const s of [-1, 1]) stroke(fxQ(k, [[s * 13, -12], [s * 26, -22], [s * 34.5, -38], [s * 33, -54]], 1.03), 3.4, rgba(mixC(C.skinD, '#40101e', 0.3), 0.6), 0.1);
}
function dvAura(h, st, hat) { const o = dvObj(st.aura), c = o.color || '#f7c94a', y = hat && hat.type === 'mukut' ? -52 : -22, R = 178, edge = mixC(c, '#c06a1c', 0.45), rays = o.rays;
  if (rays) { const rc = dvColor(rays, mixC(c, '#fff0b8', 0.12)), P = [], n = 32; for (let i = 0; i < n * 2; i++) { const a = i / n * Math.PI - Math.PI / 2, r = i & 1 ? R + 4 : (i % 4 ? R + 34 : R + 62); P.push([Math.cos(a) * r, y + Math.sin(a) * r, 1]); } const Q = curve(P); fxLine(Q, 8, edge); fxFill(rc, Q); }
  const d = ell(0, y, R, R); fxLine(d, 9, edge); fxFill(c, d); fxFill(mixC(c, '#fff4cc', 0.5), ell(0, y, R - 17, R - 17)); fxFill(mixC(c, '#fff8e0', 0.72), ell(0, y, R - 46, R - 46)); }
function dvHeads(h, st, hr, hat) {
  const V0 = VW, L0 = LX; for (const sd of [1, -1]) { const x = sd * lerp(112, 122, VW), m = sd, yaw = sd > 0 ? 60 : clamp(60 - h.yaw * 0.5, 40, 60);
    const h2 = { ...h, yaw, sway: (h.sway || 0) * m, roll: (h.roll || 0) * m, blink: Math.max(h.blink || 0, 0.30), open: 0, wide: 0, look: [0.2, 0.1], smile: clamp((st.smile || 0) * 0.6 + 0.2, -1, 1), brow: 0.2, browTilt: st.brow && st.brow.tilt || 0 }, s2 = { ...st, heads: 0, aura: null, blush: 0.6 };
    g.save(); g.translate(x, 6); g.scale(m * 0.84, 0.84); LX = L0 * m; VW = 0; try { drawHead(h2, s2, hr, hat, 'back'); drawHead(h2, s2, hr, hat, 'front'); } finally { VW = V0; LX = L0; } g.restore(); }
}

// ---------- the elephant's head on a person
function dvElephant(k, h, st) {
  const V = st.beast, pal = Object.assign({ coat: C.skin, inner: '#efb0a0', mark: null }, V.palette), z = V.size || 1.04, yaw = h.yaw + (V.yaw === undefined ? 9 : V.yaw) * (1 - VW), pitch = (h.pitch || 0), H = headFrame(yaw, pitch, 4), X = p => H.xy(p), lw = h.lw / z, coat = coatOf(pal.coat), line = inkOf(pal.coat), open = clamp(h.open || 0), S = k.sway;
  const tr = Object.assign({ side: 'far', len: 1 }, V.trunk === true ? {} : V.trunk), sg = tr.side === 'near' || tr.side === 'right' ? -1 : 1, tl = clamp(tr.len || 1, 0.5, 1.6), ts = V.tusks === false ? null : Object.assign({ color: '#fff3dc' }, dvObj(V.tusks)), er = Object.assign({ len: 1 }, V.ears), eC = er.color || pal.coat;
  Object.assign(k, hairKit({ ...h, yaw }, k.st));   // marks and crown follow the turned head
  g.save(); g.scale(z, z);
  // fan ears. t = how far they stand out from the skull; neither is ever seen edge-on
  const ear = side => { const E = 1.18 * er.len, flap = Math.sin((h.roll || 0) * 4) * 4 + S * 0.10 * side, t = ((side < 0 ? Math.max(lerp(34, 66, VW), 38 - yaw) : Math.max(66, yaw + 34)) + flap) * D, P = (x, y) => X([0.02 - Math.cos(t) * x * E, 0.50 - y * E * 0.98 + 0.06 * x, side * (0.80 + Math.sin(t) * x * E)]);
    const out = [[-0.04, 0.02], [0.14, -0.22], [0.46, -0.30], [0.80, -0.14], [0.99, 0.20], [0.95, 0.56], [0.76, 0.86], [0.50, 1.10], [0.30, 1.04], [0.12, 0.84], [-0.02, 0.62]], inn = [[0.08, 0.10], [0.24, -0.08], [0.50, -0.14], [0.74, 0.02], [0.86, 0.26], [0.81, 0.53], [0.64, 0.76], [0.47, 0.92], [0.32, 0.84], [0.14, 0.62]], O = curve(out.map(p => P(...p))), c = coatOf(side > 0 && yaw > 12 ? mulC(eC, 0.92) : eC);
    form([O], { ...c, sh: 11, rw: 3.8, lw }); g.save(); g.clip(O); fxFill(er.inner || pal.inner, curve(inn.map(p => P(...p)))); for (const [a, b, e, f] of [[0.20, 0.16, 0.62, 0.10], [0.20, 0.30, 0.68, 0.36], [0.22, 0.44, 0.56, 0.62]]) stroke([P(a, b), P((a + e) / 2, (b + f) / 2 + 0.03), P(e, f)], 4, rgba(mixC(mulC(er.inner || pal.inner, 0.7), '#7a2a5a', 0.3), 0.6), 0.1); g.restore(); form([O], { fill: 'rgba(0,0,0,0)', lw: 0, sh: 0, rim: c.rim, rw: 3.8 }); };
  const front = yaw > 12; ear(1); if (!front) ear(-1);
  // skull with its two domes and full cheeks
  const skull = [[0, 0, 0, 1], [0.04, 0.34, -0.27, 0.70], [0.04, 0.34, 0.27, 0.70], [0.20, -0.36, -0.34, 0.58], [0.20, -0.36, 0.34, 0.58]].map(b => H.tb([b, [b[0] + 0.001, b[1], b[2], b[3]]], 2));
  // the lower lip shows under the cheeks and drops when talking
  const jy = -0.80 - 0.24 * open, jaw = H.tb([[0.36, -0.60, 0, 0.42], [0.62, jy, 0, 0.27]], 10); form([jaw], { ...coatOf(mixC(pal.coat, pal.inner, 0.30)), sh: 7, rw: 3, lw });
  form(skull, { ...coat, sh: 20, rw: 4.4, lw });
  for (const l of [-50, 50]) { const p = H.q(H.surf(l, -22)); if (p[2] < 0.1) continue; const gr = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], 27); gr.addColorStop(0, rgba('#ee6a66', 0.42 * (st.blush === undefined ? 1 : st.blush))); gr.addColorStop(1, rgba('#ee6a66', 0)); g.fillStyle = gr; g.fillRect(p[0] - 30, p[1] - 30, 60, 60); }
  // the mouth runs out from under the trunk on both sides
  const sm = h.smile === undefined ? 0.4 : h.smile, mp = (s, u) => { const c = H.surf(s * 40, 0, 1.0); return X([c[0] * 1.02 + 0.02, u, c[2] * 0.98]); };
  { const L = X([0.62, -0.62 + 0.13 * sm, -0.70]), R = X([0.62, -0.62 + 0.13 * sm, 0.70]), M = X([0.86, -0.86, 0]), dn = 34 * open; if (open > 0.05) { const Q = curve([[...L, 1], [lerp(L[0], M[0], 0.5), lerp(L[1], M[1], 0.75)], M, [lerp(R[0], M[0], 0.5), lerp(R[1], M[1], 0.75)], [...R, 1], [lerp(R[0], M[0], 0.45), M[1] + dn * 0.75], [M[0], M[1] + dn], [lerp(L[0], M[0], 0.45), M[1] + dn * 0.75]]); fxLine(Q, lw * 1.5, INK); fxFill('#7a2540', Q); g.save(); g.clip(Q); fxFill('#ee7a78', ell(M[0], M[1] + dn + 4, 46, 15)); g.restore(); }
    else stroke([[L[0], L[1]], [lerp(L[0], M[0], 0.4), lerp(L[1], M[1], 0.72)], M, [lerp(R[0], M[0], 0.4), lerp(R[1], M[1], 0.72)], [R[0], R[1]]], 5, INK, 0.12); for (const [p, s] of [[L, -1], [R, 1]]) stroke([[p[0] - 5 * s, p[1] - 8], [p[0] + 3 * s, p[1]], [p[0] - 1 * s, p[1] + 7]], 4, line, 0.1); }
  // tusks
  const tusk = side => { if (!ts || H.q([0.9, -0.6, 0.55 * side])[2] < -0.05) return; const cut = ts.broken === (side < 0 ? 'near' : 'far'), q = tr.tusk || 1, P = [[0.70, -0.34, 0.42, 0.105], [0.94, -0.50, 0.53, 0.100], [1.14, -0.64, 0.66, 0.078], [1.28, -0.66, 0.80, 0.026]].map(([f, u, s, r]) => [f, u, s * side, r]), c = coatOf(ts.color, { shade: '#c9a5a0' });
    if (cut) { const Q = [P[0], at3(P[0], P[1], 0.6), at3(P[1], P[2], 0.12)], e = H.q(Q[2]), r = Q[2][3] * 100, b = X(Q[0]), a = Math.atan2(e[1] - b[1], e[0] - b[0]); form([H.tb(Q, 12)], { ...c, sh: 6, rw: 3, lw }); hatForm(k, [ell(e[0] + Math.cos(a) * r * 0.55, e[1] + Math.sin(a) * r * 0.55, r * 0.45, r * 0.92, a)], mixC(ts.color, '#e0b98a', 0.45), { sh: 0, lw: lw * 0.8 }); }
    else form([H.tb(P, 20)], { ...c, sh: 7, rw: 3, lw }); };
  tusk(1); tusk(-1);
  // the trunk: grows out of the brow without a line, hangs down the chest and curls to one side
  const root = X([0.96, -0.30, 0]), pts = [[0.40, 0.06, 0, 0.44], [0.78, -0.14, 0, 0.43], [0.98, -0.48, 0, 0.385], [1.08, -0.92, 0, 0.325], [1.07, -1.36, -0.05 * sg, 0.275], [1.02, -1.74, 0.10 * sg, 0.235], [1.04, -1.98, 0.42 * sg, 0.205], [1.12, -1.90, 0.76 * sg, 0.175], [1.18, -1.62, 0.88 * sg, 0.15], [1.18, -1.42, 0.74 * sg, 0.135]].map(([f, u, s, r], i) => { const v = X([f, u < -0.48 ? -0.48 + (u + 0.48) * tl : u, (s * lerp(1, 0.80, VW) - sg * 0.13 * VW * smooth((-u - 0.5) / 0.8)) * (0.6 + 0.4 * tl)]), w = clamp((v[1] - root[1]) / 170), p = fxHang(k, v, root, w); return [p[0] + S * 0.55 * w * w, p[1], r * 100]; });
  const T = sample(pts, 60), N = T.length - 1, nrmAt = i => { const a = T[Math.max(0, i - 1)], b = T[Math.min(N, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]; }, side2 = (i, m) => { const n = nrmAt(i); return [T[i][0] + n[0] * T[i][2] * m, T[i][1] + n[1] * T[i][2] * m]; };
  const trunk = limb(pts, 60), i0 = 19, cutY = T[i0][1], J = `M-600 -600H600V${F1(cutY)}H-600Z`, low = limb(T.filter((_, i) => i >= 9 && !(i % 2)).map((p, j, A) => { const i = 9 + j * 2 + 1, kk = smooth((i - 9) / 18), n = nrmAt(Math.min(N, i)), m = n[0] * LX < 0 ? 1 : -1, r = p[2]; return [p[0] + n[0] * m * r * (1 - kk), p[1] + n[1] * m * r * (1 - kk), Math.max(0.5, r * kk)]; }), 50), flat_ = { fill: coat.fill, sh: 0, lw };
  if (DV_H) { const [cx, cy, an, sc] = DV_H(), ca = Math.cos(an) * sc * z, sa = Math.sin(an) * sc * z; const F = sample(pts.map(([x, y, r]) => [cx + x * ca - y * sa, cy + x * sa + y * ca, (r + 7) * sc * z]), 13).slice(2), ro = ([x, y, r]) => [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(i => [x + r * Math.cos(i * Math.PI / 6), y + r * Math.sin(i * Math.PI / 6)]); DV_TRUNK = F.slice(1).map((p, i) => hullOf([...ro(F[i]), ...ro(p)])); }
  g.save(); g.clip({ d: HUGE + J }, 'evenodd'); form([trunk], flat_); g.restore(); g.save(); skull.forEach(outside); form([trunk], flat_); g.restore(); form([trunk], { ...flat_, lw: 0 });
  g.save(); clipTo([low]); form([low], { fill: 'rgba(0,0,0,0)', shade: coat.shade, shade2: coat.shade2, sh: 15, lw: 0 }); g.restore(); g.save(); g.clip({ d: HUGE + J }, 'evenodd'); form([trunk], { fill: 'rgba(0,0,0,0)', lw: 0, sh: 0, rim: coat.rim, rw: 4 }); g.restore();
  for (const m of [-1, 1]) stroke([side2(i0 + 3, m), side2(i0, m), side2(i0 - 4, m * 0.99), side2(i0 - 9, m * 0.95)], lw * 1.7, INK, 0);
  g.save(); clipTo([trunk]); for (let i = 16; i < N - 3; i += 4) { const b = side2(i, 0.98), a = side2(i, -0.98), q = nrmAt(i), d = [q[1], -q[0]], r = T[i][2] * 0.26, w = i < 20 ? 0.45 : 0.72, mid = [T[i][0] + d[0] * r, T[i][1] + d[1] * r]; for (const [e, z1] of [[b, 1], [a, 1]]) stroke([e, [lerp(e[0], mid[0], 0.5) + d[0] * r * 0.45, lerp(e[1], mid[1], 0.5) + d[1] * r * 0.45], [lerp(e[0], mid[0], w), lerp(e[1], mid[1], w)]], 3.6, line, 0.05); } g.restore();
  { const e = T[N], n = nrmAt(N), d = [n[1], -n[0]], r = e[2]; for (const y of [-0.34, 0.34]) fxFill('rgba(74,22,52,.8)', ell(e[0] + d[0] * r * 0.55 + n[0] * r * y, e[1] + d[1] * r * 0.55 + n[1] * r * y, r * 0.26, r * 0.19, Math.atan2(n[1], n[0]))); }
  // kind eyes with a crease above and below, and soft brows
  const e = st.eyes, eyeAt = V.eyes || {}, lon = eyeAt.lon || 40, lat = eyeAt.lat || 4, EW = eyeAt.w || 18, EH = eyeAt.h || 21, ec = eyeAt.c || e.c, up = (h.brow || 0) * 6;
  for (const sd of [1, -1]) { const lo = lon * sd, d = H.dep(lo, lat); if (d < 0.16) continue; const p = H.q(H.surf(lo, lat, 0.99)), kk = clamp(d * 1.14); g.save(); clipTo(skull); eye([p[0], p[1]], EW * kk ** 0.8, EH, { side: sd, dir: 1, plain: 1, blink: h.blink || 0, happy: h.happy || 0, wide: h.wide || 0, look: h.look || [0, 0], iris: 1.12, pupil: 0.52, c1: ec[0], c2: ec[1], c3: ec[2] }); g.restore();
    stroke([H.on(lo - sd * 15, lat - 15, 1.02), H.on(lo, lat - 19, 1.02), H.on(lo + sd * 14, lat - 15, 1.02)], 3.6, line, 0.05); const tl2 = (h.browTilt || 0) * 5 + clamp(Math.abs(h.pitch || 0) / 30, 0, 1) * 9; stroke([H.on(lo - sd * 14, lat + 20 + up + tl2, 1.03), H.on(lo, lat + 25 + up, 1.03), H.on(lo + sd * 15, lat + 19 + up - tl2, 1.03)], 7.5, pal.mark || mixC(mulC(pal.coat, 0.5), '#40142e', 0.45), 0.2); }
  if (st.paint && (st.paint.type === 'tilak' || st.paint.type === 'naam')) indiaMark({ ...k, q: (l, a, r_) => k.q(l, a - 11, r_), B: (l, a, r_) => k.B(l, a - 11, r_) }, st);
  if (front) ear(-1);
  g.restore();
}

// ---------- animal-skin cloth, drawn on any painted garment: 'tiger' stripes or 'leopard' rosettes
const PELT = { tiger: '#3a2420', leopard: '#4a2c20' };
function pelt(paths, kind, col) {
  const c = col || PELT[kind], q = Math.pow(cam.s / S0, 1), o = pt(JOINT_MID0()), r = rnd(9); g.save(); clipTo(paths);
  if (kind === 'tiger') for (let i = -13; i < 26; i++) for (let j = -4; j <= 4; j++) { const x = o[0] + (j + (i & 1) * 0.5) * 92 * q + (r() - 0.5) * 22, y = o[1] + i * 25 * q + (r() - 0.5) * 7, L = (50 + r() * 34) * q * (i + j & 1 ? 1 : -1), h = (7 + r() * 8) * q; stroke([[x, y], [x + L * 0.5, y + h], [x + L, y + h * 0.3]], (10 + r() * 5) * q, c, 0.02); if (r() > 0.55) stroke([[x + L * 0.45, y + h], [x + L * 0.75, y + h * 2.1], [x + L * 1.05, y + h * 2]], 7 * q, c, 0.02); }
  else for (let i = -15; i < 30; i++) for (let j = -7; j <= 7; j++) { const x = o[0] + (j + (i & 1) * 0.5) * 46 * q + (r() - 0.5) * 10, y = o[1] + i * 29 * q + (r() - 0.5) * 9, R = (10 + r() * 3) * q, a0 = r() * 6; fxFill(rgba('#a8602c', 0.75), ell(x, y, R * 0.8, R * 0.7)); for (let n = 0; n < 4; n++) if (n !== 2 || r() > 0.4) { const a = a0 + n * 1.57; fxFill(c, ell(x + Math.cos(a) * R, y + Math.sin(a) * R * 0.9, 6 * q, 4 * q, a + 1.57)); } }
  g.restore();
}
let DV_T = null, DV_H = null, DV_TRUNK = null; const JOINT_MID0 = () => DV_T ? DV_T(0.9, 0, 0) : [0, 1, 0];

// ---------- clothes and ornaments on the body. G = the hooks of outfit(), d = what it knows about the body
const DV_WEAR = ['garland', 'snake', 'waistcloth', 'stole', 'anklets'];
function divineWear(X, wear, G, d) {
  const { S, T, legs, flow, up } = X, { q, px, E, onLeg, onArm, inflate, ring } = d, on = n => wear[n] && dvObj(wear[n]), base = Object.assign({}, G);
  const ga = on('garland'), sn = on('snake'), wc = on('waistcloth'), so = on('stole'), an = on('anklets'), lay = 0.012 + (wear.top || wear.drape || wear.sari ? 0.012 : 0), fat = 1 + 0.5 * S.w;
  // a point that hangs in front of the body, e metres under the hips; when the body bows it hangs from the neck instead
  const bow = smooth((0.88 - up[1]) / 0.35) * (1 - smooth((0.62 - (legs[0].hip[1] - Math.min(legs[0].knee[1], legs[1].knee[1])) / S.thigh) / 0.2)), sit = smooth((0.62 - (legs[0].hip[1] - Math.min(legs[0].knee[1], legs[1].knee[1])) / S.thigh) / 0.25), hipY = T(0, 0, 0)[1], neck = T(1.0, 0.06, 0);
  const chest = (m, z, pad) => { const TL = len(sub(T(1, 0, 0), T(0, 0, 0))), u = 1 - m / TL; let p; if (u > 0.04) p = X.front(Math.min(u, 1.0), z, pad); else { const b = X.front(0.04, z, pad), e = -u * TL + 0.04 * TL, y = b[1] - e, xs = legs.map(l => { const f = y > l.knee[1] ? (l.hip[1] - y) / ((l.hip[1] - l.knee[1]) || 1) : 1 + (l.knee[1] - y) / ((l.knee[1] - l.ank[1]) || 1); return onLeg(l, clamp(f, 0, 1.9))[0] + S.rH * lerp(0.98, 0.62, clamp(f / 1.6)); }), x = lerp(b[0], Math.max(b[0] - 0.02, ...xs), smooth(e / (0.35 * S.h))) + pad * 0.5; p = [x - flow * 0.55 * e, y + 0.06 * Math.abs(flow) * e, z * (1 - 0.05 * e)]; if (sit) { const e2 = 0.15 * S.h * Math.tanh(e / (0.15 * S.h)); p = at3(p, [b[0] + e2 * 0.9 + 0.02, Math.max(b[1] - e2 * 0.42, 0.05), z * (1 - 0.8 * e2)], sit); } }
    return bow ? at3(p, [neck[0] + pad + 0.02 - flow * 0.3 * m, Math.max(0.05, neck[1] - m), z], bow * smooth(m / 0.25)) : p; };

  // ---- a thick garland of round flowers
  const garland = () => {
    const c = fabric(ga.color || '#f29a1f'), c2 = fabric(ga.second || '#c22f3a'), L = ga.length === undefined ? 1 : ga.length, TL = len(sub(T(1, 0, 0), T(0, 0, 0))), knee = TL + S.thigh * 0.98, Dp = L <= 1 ? TL * 0.86 * lerp(0.6, 1, clamp((L - 0.5) / 0.5)) : lerp(TL * 0.86, knee, clamp(L - 1)), W = 0.108 * q * fat, r = 0.030 * q * (1 + 0.12 * S.w), pad = lay + 0.012;
    const half = [[0.10, 0.92, 0.00], [0.55, 0.985, 0.00], [0.86, 0.90, 0], [1.0, 0.66, 0], [0.98, 0.36, 0], [0.86, 0.13, 0]].map(([z, m]) => chest(Dp * m, z * W, pad)), top = [T(1.02, 0.045 * fat, 0.082 * q * fat), T(1.09, -0.02, 0.080 * q * fat)], one = m => [...half, ...top].map((p, i) => { if (m > 0) return p; const zz = i < 6 ? [0.10, 0.55, 0.86, 1.0, 0.98, 0.86][i] * W : 0; return i < 6 ? chest(Dp * [0.92, 0.985, 0.90, 0.66, 0.36, 0.13][i], -zz, pad) : i === 6 ? T(1.02, 0.045 * fat, -0.082 * q * fat) : T(1.09, -0.02, -0.080 * q * fat); });
    // walk both strands at an even step, from the shoulders down
    const strand = m => { const P = [...one(m).reverse(), chest(Dp, 0, pad)], F = sample(P, 90), o = []; let s = 0, want = 0; for (let i = 0; i < F.length; i++) { if (i) s += len(sub(F[i], F[i - 1])); if (s >= want) { o.push(F[i]); want += r * 1.36; } } return o; };
    const seen_ = p => pj(p)[2] - pj(T(0.6, 0, 0))[2] > -0.02 || VW > 0.4, list = [...strand(-1).filter(seen_).map((p, i) => [p, i]), ...strand(1).map((p, i) => [p, i])], R = px(r) , mk = ([p, i]) => { const v = pt(p); return [v[0], v[1], i]; }, F2 = list.map(mk);
    const scal = (x, y, a, rr, n = 9) => { let s = ''; for (let j = 0; j < n; j++) s += ell(x + Math.cos(a + j * 2 * Math.PI / n) * rr * 0.72, y + Math.sin(a + j * 2 * Math.PI / n) * rr * 0.72, rr * 0.36, rr * 0.36).d; return s + ell(x, y, rr * 0.8, rr * 0.8).d; };
    const bloom = (x, y, i, k, col) => { const a = i * 0.7; g.fillStyle = INK; g.fill({ d: scal(x, y, a, k + 3.6 * WEIGHT) }); g.fillStyle = col[1]; g.fill({ d: scal(x, y, a, k) }); g.fillStyle = col[0]; g.fill({ d: scal(x + k * 0.10 * LX, y - k * 0.09, a, k * 0.90) }); g.fillStyle = rgba(col[1], 0.75); g.fill({ d: scal(x, y, a + 0.4, k * 0.56, 7) }); g.fillStyle = mixC(col[0], '#fff0b0', 0.28); g.fill({ d: scal(x + k * 0.05 * LX, y - k * 0.05, a + 0.4, k * 0.46, 7) }); };
    for (const [x, y, i] of F2) bloom(x, y, i, R, i % 4 === 3 ? c2 : c);
    const b = pt(chest(Dp + 0.012, 0, pad + 0.012)), e = pt(chest(Dp + 0.10 * q, 0, pad)), t0 = [e[0] - b[0], e[1] - b[1]], tl = Math.hypot(...t0) || 1, tk = clamp(tl, R * 2.2, R * 2.8) / tl, t = [t0[0] * tk, t0[1] * tk]; for (const m of [-1, 0, 1]) cloth([curve([[b[0], b[1], 1], [b[0] + t[0] * 0.6 + m * R * 0.75 - R * 0.32, b[1] + t[1] * 0.6], [b[0] + t[0] + m * R * 0.95, b[1] + t[1] * (m ? 0.88 : 1.1), 1], [b[0] + t[0] * 0.6 + m * R * 0.75 + R * 0.32, b[1] + t[1] * 0.6]])], fabric(ga.leaf || '#4f9a4a'), { sh: 0.008, rw: 2.4 }); bloom(b[0], b[1], 2, R * 1.45, c2); };

  // ---- a cloth laid over both shoulders, its ends hanging in front
  const stole = () => { const c = fabric(so.color || '#f2b632'), t = fabric(so.trim || mixC(c[0], '#fff0c8', 0.6)), TL = len(sub(T(1, 0, 0), T(0, 0, 0))), Dp = TL * 1.0 + 0.16 * S.h, Z = S.shW;
    for (const m of [-1, 1]) { const rows = [[1.10, -0.035, 0.34, 0.66], [1.045, 0.035, 0.34, 0.92]].map(([u, f, a, b]) => [T(u, f, m * Z * a), T(u - 0.03 * (b - a), f - 0.012, m * Z * b)]); for (const [k, a, b] of [[0.13, 0.36, 0.98], [0.32, 0.36, 0.90], [0.55, 0.36, 0.84], [0.78, 0.38, 0.84], [1, 0.38, 0.88]]) rows.push([chest(Dp * k, m * Z * a, lay), chest(Dp * k, m * Z * b, lay)]);
      if (VW < 0.5 && m < 0) rows.shift(); const A = rows.map(r => pt(r[0])), B = rows.map(r => pt(r[1])), n = rows.length - 1, on_ = (k, v) => { const s = k * n, i = Math.min(n - 1, Math.floor(s)), w = s - i, a = [lerp(A[i][0], A[i + 1][0], w), lerp(A[i][1], A[i + 1][1], w)], b = [lerp(B[i][0], B[i + 1][0], w), lerp(B[i][1], B[i + 1][1], w)]; return [lerp(a[0], b[0], v), lerp(a[1], b[1], v)]; };
      const P = curve([...A.map((p, i) => i === 0 || i === n ? [...p, 1] : p), ...B.slice().reverse().map((p, i) => i === 0 || i === n ? [...p, 1] : p)]); const e0 = on_(1, 0), e1 = on_(1, 1); for (let i = 0; i < 6; i++) { const x = lerp(e0[0], e1[0], (i + 0.5) / 6), y = lerp(e0[1], e1[1], (i + 0.5) / 6); stroke([[x, y - 3], [x - px(flow * 0.02), y + 17 * q]], 8.6 * q, INK, 0.7); stroke([[x, y - 3], [x - px(flow * 0.02), y + 15 * q]], 4.4 * q, t[0], 0.7); }
      cloth([P], c, { sh: 0.022, rw: 4 }); g.save(); g.clip(P); for (const v of [0.36, 0.66]) stroke([0.12, 0.35, 0.6, 0.82].map(k => on_(k, v + 0.05 * Math.sin(k * 9))), 3.6 * q, rgba(c[2], 0.6), 0.05); for (const v of [0.05, 0.95]) stroke([0, 0.2, 0.4, 0.6, 0.8, 1].map(k => on_(k, v)), 9 * q, t[0], 0.95); for (const [k, w] of [[0.945, 20], [0.875, 5]]) stroke([on_(k, -0.2), on_(k, 0.5), on_(k, 1.2)], w * q, t[0], 1); stroke([on_(0.945, -0.2), on_(0.945, 0.5), on_(0.945, 1.2)], 4 * q, c[1], 1); g.restore(); } };

  // ---- a cloth tied round the hips, knotted at the near side with two hanging ends
  const waist = () => { const c = fabric(wc.color || '#c8322f'), t = fabric(wc.trim || DV_GOLD), hem = 0.022, big = b => R4(b, b[3] + hem), W = [wrap([...X.mid, ...X.hipB].map(big)), wrap([...(X.belB || X.hipB), ...X.hipB].map(big))], R = (u, a) => pt(X.ring(u, a * D, hem) || T(u, S.rH, 0)), hi = [], lo = [], A = lerp(-64, -108, VW), Bq = lerp(154, 108, VW);
    for (let i = 0; i <= 8; i++) { const a = lerp(A, Bq, i / 8), sag = Math.exp(-Math.pow((a - lerp(8, 0, VW)) / 48, 2)); hi.push(R(0.150 - 0.025 * sag, a)); lo.push(R(0.035 - 0.085 * sag, a)); } const ext = P => { const n = P.length - 1, m = P[0][0] < P[n][0] ? 1 : -1; return [[P[0][0] - 60 * m, P[0][1]], ...P, [P[n][0] + 60 * m, P[n][1]]]; }, H = ext(hi), Lo = ext(lo), mid = v => H.map((p, i) => [lerp(p[0], Lo[i][0], v), lerp(p[1], Lo[i][1], v)]), zone = { d: poly([...sample(H, 40), ...sample(Lo, 40).reverse()]) };
    g.save(); g.clip(zone); cloth(W, c, { sh: 0.05, rw: 5 }); clipTo(W); for (const v of [0.34, 0.58]) stroke(mid(v), 4 * q, rgba(c[2], 0.65), 0.6); stroke(mid(0.90), 13 * q, t[0], 1); stroke(mid(0.80), 3 * q, rgba(t[2], 0.8), 1); g.restore(); g.save(); clipTo(W); for (const P of [H, Lo]) stroke(P, LW() * 1.15, INK, 0.95); g.restore();
    const a0 = lerp(46, 40, VW), k0 = X.ring(0.075, a0 * D, 0.034) || T(0.075, S.rH, 0.06), k = pt(k0), tail = (dz, len_, w, lag) => { const pr = v => { const y = k0[1] - len_ * v, f = clamp(-(T(0, 0, 0)[1] - y) / S.thigh * -1, 0, 1), l = legs[0], out = Math.max(0, onLeg(l, f)[0] - l.hip[0]); const yy = y + 0.05 * Math.abs(flow) * v, over = Math.max(0, 0.03 - yy); return [k0[0] + out * 0.7 * v * (1 - sit) - flow * lag * v * v + over * 0.5, yy + over, k0[2] + dz * v]; }, C1 = [0, 0.35, 0.7, 1].map(v => pt(pr(v))), wd = v => px(w * lerp(0.30, 1, Math.pow(v, 0.7))), L_ = C1.map((p, i) => [p[0] - wd(i / 3), p[1]]), R_ = C1.map((p, i) => [p[0] + wd(i / 3), p[1] + (i === 3 ? 7 * q : 0)]);
      const P = curve([[...L_[0], 1], L_[1], L_[2], [...L_[3], 1], [C1[3][0] - wd(1) * 0.35, C1[3][1] + 10 * q], [C1[3][0] + wd(1) * 0.3, C1[3][1] + 1 * q], [...R_[3], 1], R_[2], R_[1], [...R_[0], 1]]); cloth([P], c, { sh: 0.014 }); g.save(); g.clip(P); for (const m of [-0.35, 0.3]) stroke([0, 1, 2, 3].map(i => [C1[i][0] + wd(i / 3) * m, C1[i][1]]), 3.4 * q, rgba(c[2], 0.65), 0.05); const y = lerp(C1[2][1], C1[3][1], 0.62), x = lerp(C1[2][0], C1[3][0], 0.62); stroke([[x - 90, y], [x, y + 5], [x + 90, y + 2]], 13 * q, t[0], 1); g.restore(); };
    tail(-0.020, 0.30 * S.h, 0.040 * q, 0.30); tail(0.026, 0.22 * S.h, 0.036 * q, 0.42); const z = px(0.036 * q); cloth([ell(k[0], k[1], z, z * 0.84, -0.25)], c, { sh: 0.014 }); stroke([[k[0] - z * 0.5, k[1] - z * 0.3], [k[0], k[1] + z * 0.05], [k[0] + z * 0.5, k[1] - z * 0.15]], 3.4 * q, rgba(c[2], 0.8), 0.1); };

  // ---- a cobra round the neck: the tail lies on the far side of the chest, the hood stands up beside the near shoulder
  const snake = () => { const c = fabric(sn.color || '#5d8a4e'), pale = mixC(c[0], '#fff0c0', 0.62), r = 0.0235 * q, sh = S.shW, sw_ = -flow * 0.06, ringP = a => T(1.030 - 0.055 * Math.cos(a * D), 0.088 * q * fat * Math.cos(a * D) + 0.006, 0.108 * q * fat * Math.sin(a * D)), z = sh * lerp(1.02, 1.0, VW), lift = 0.17 * S.h, b0 = T(1.055, -0.015, z * 0.82), Hd = [b0[0] - 0.050 + sw_, b0[1] + lift, z + 0.035];
    const body = [[X.front(0.47, -sh * 0.10, 0.016), 0.16], [X.front(0.46, -sh * 0.26, 0.018), 0.36], [X.front(0.54, -sh * 0.42, 0.022), 0.58], [X.front(0.68, -sh * 0.50, 0.026), 0.78], [X.front(0.82, -sh * 0.50, 0.028), 0.90], [X.front(0.94, -sh * 0.38, 0.030), 1], [ringP(-20), 1.05], [ringP(18), 1.08], [ringP(54), 1.08], [T(1.070, -0.012, z * 0.74), 1.06], [T(1.085, -0.035, z * 0.98), 1.0], [[lerp(b0[0], Hd[0], 0.45) - 0.012, b0[1] + lift * 0.36, z + 0.050], 0.92], [[Hd[0], Hd[1] - lift * 0.30, Hd[2]], 0.86], [Hd, 0.8]].map(([p, k]) => R4(p, r * k));
    const P = sample(body, 80), TB = p => { const v = pj(p); return [v[0], v[1], p[3] * cam.s]; }, F = P.map(TB), tb = limb(body.map(TB), 80), h = pt(Hd), k = px(0.050 * q), M = (x, y) => [h[0] + x * k, h[1] + y * k];
    // the hood opens behind the head, wide in the middle and closing into the neck
    const hood = curve([[...M(-0.30, 1.75)], M(-0.72, 1.05), M(-1.02, 0.30), M(-0.78, -0.42), M(-0.10, -0.72), M(0.62, -0.46), M(0.92, 0.26), M(0.66, 1.05), M(0.30, 1.75)]); cloth([tb, hood], c, { sh: 0.012, rw: 3.6 });
    g.save(); g.clip(tb); let sp = 99; for (let i = 5; i < 66; i++) { sp += Math.hypot(F[i][0] - F[i - 1][0], F[i][1] - F[i - 1][1]); if (sp < 21 * q) continue; sp = 0; const a = F[i], b = F[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, n = [-dy / l, dx / l], w = a[2]; fxFill(rgba(pale, 0.75), ell(a[0], a[1], w * 0.42, w * 0.62, Math.atan2(dy, dx))); } g.restore();
    // paler belly scales on the inside of the hood, and its mark
    const bel = curve([M(-0.20, 1.7), M(-0.40, 1.0), M(-0.50, 0.35), M(-0.02, 0.10), M(0.46, 0.35), M(0.36, 1.0), M(0.20, 1.7)]); fxFill(pale, bel); g.save(); g.clip(bel); for (const y of [0.55, 0.85, 1.15, 1.45]) stroke([M(-0.6, y), M(0, y + 0.10), M(0.6, y)], 3 * q, rgba(c[1], 0.7), 0.2); g.restore(); for (const x of [-0.70, 0.62]) fxFill(rgba(c[2], 0.7), ell(...M(x, 0.30), k * 0.12, k * 0.20, x > 0 ? -0.2 : 0.2));
    const hd = curve([M(-0.46, -0.32), M(-0.36, -0.78), M(0.05, -0.96), M(0.46, -0.76), M(0.58, -0.30), M(0.40, 0.10), M(0.10, 0.22), M(-0.26, 0.08)]); const tg = M(0.16, 0.22); stroke([tg, M(0.20, 0.44), M(0.10, 0.62)], 4.6 * q, '#d8405a', 0.4); stroke([M(0.19, 0.40), M(0.30, 0.50), M(0.34, 0.62)], 3.6 * q, '#d8405a', 0.2); cloth([hd], c, { sh: 0.010, rw: 3 });
    for (const x of [-0.16, 0.36]) { const e = M(x, -0.42); fxFill(INK, ell(e[0], e[1], k * 0.155, k * 0.185)); fxFill('#ffe9a8', ell(e[0], e[1], k * 0.115, k * 0.145)); fxFill(INK, ell(e[0] + k * 0.02, e[1], k * 0.060, k * 0.105)); fxFill('#fff', ell(e[0] + k * 0.045 * LX, e[1] - k * 0.05, k * 0.030, k * 0.034)); } stroke([M(-0.14, -0.02), M(0.12, 0.08), M(0.38, -0.03)], 3 * q, INK, 0.15); };

  const face_ = () => { if (VW < 0.5 || !DV_H) return; const [cx, cy, an, sc] = DV_H(); if (cy + 96 * sc > pt(T(1.0, 0.04, 0))[1]) outside(ell(cx, cy, 90 * sc, 94 * sc, an)); };
  const layers = () => { if (so) stole(); if (ga) garland(); };
  G.over = () => { base.over(); if (wc) waist(); layers(); if (sn) snake(); };
  if (so || ga || sn) { const old = X.ontop; X.ontop = () => { if (old) old(); g.save(); face_(); if (DV_TRUNK) { DV_TRUNK.forEach(outside); } layers(); g.restore(); }; }
  // a sari or a wrap comes over the far shoulder after the body: the garland and the stole go on top of it again
  const over2 = VW >= 0.5 && (so || ga) && (wear.sari || wear.drape), a1 = X.arms[1];
  if (sn || over2) X.crest = () => { if (over2) { g.save(); face_(); clipTo([sw([R4(T(1.0, 0.02, -S.shW * 0.40), 0.075 * S.h), R4(at3(a1.sh, a1.el, 0.1), 0.085 * S.h)], 8)]); layers(); g.restore(); } if (sn) { g.save(); face_(); snake(); g.restore(); } };
  // ---- anklets with little bells
  if (an) X.ankle = i => { const l = legs[i], c = fabric(i && VW < 0.5 ? mulC(an.color || DV_GOLD, 0.9) : an.color || DV_GOLD), dir = sub(l.ank, l.knee), r = 0.036 * S.foot * (1 + 0.3 * S.w) + 0.004; if (dot(nrm(dir), VIEWD) > 0.8) return; for (const u of [1.80, 1.865]) band(onLeg(l, u), dir, 0.0085 * q, r + (u - 1.8) * 0.02, c, { sh: 0.005, rw: 2.4 }); const s = nrm(cross(nrm(dir), VIEWD)), f = nrm(cross(s, nrm(dir))), p = onLeg(l, 1.90), sg = dot(f, VIEWD) < 0 ? -1 : 1; for (let j = -2; j <= 2; j++) { const t = j * 0.52, b = pt(add(add(p, s, r * Math.sin(t)), f, sg * r * Math.cos(t))); fxDot(INK, b[0], b[1], 6.6 * q); fxDot(c[0], b[0], b[1], 4.6 * q); fxDot('rgba(255,255,255,.75)', b[0] + 1.3 * LX, b[1] - 1.5, 1.4); } };
  return G;
}


/* src-human/6-faces.js */
// Costume faces: masks, ears, horns, marks, more hair, and whole other heads (robot, skull, pumpkin, beast).
// Same drawing space as 6-head.js: head radius 100 round 0,0, the face looks toward +x. drawHead calls the fx* hooks; all do
// nothing unless a new field is present.
const FX_BEARD = { full: 1, long: 1, braided: 1 };                                   // beards the mouth is drawn over
const FX_EARS = { elf: 1, long: 1, goblin: 1 }, FX_TOPEARS = { cat: 1, wolf: 1, fox: 1, bunny: 1 };
const FX_BEHIND = ['long', 'wavy', 'ponytail', 'braid', 'locs', 'twintails'];        // back hair that still shows out of a cowl
const FX_NOEARS = ['bob', 'long', 'wavy', 'locs', 'bowl', 'drill', 'snakes'];
const fxCowl = st => !!(st.mask && st.mask.type === 'cowl');
const fxToned = (c, o = {}) => ({ fill: c, shade: mixC(mulC(c, 0.68), '#4a2a62', 0.24), shade2: mixC(mulC(c, 0.84), '#5a3a72', 0.16), rim: mixC(c, '#ffe6b4', 0.62), ...o });
const fxForm = (k, paths, c, o = {}) => form(paths, { ...fxToned(c), sh: 12, rw: 3.6, lw: k.h.lw, ...o });
const fxAt = (k, l, a, r = 1) => { const v = k.B(l, a, r); return [v[0], v[1]]; };
const fxQ = (k, list, r = 1.05) => list.map(([l, a, c]) => [...k.q(l, a, r), c || 0]);
const fxFill = (c, P) => { g.fillStyle = c; g.fill(P); };
const fxDot = (c, x, y, a, b = a, r = 0) => fxFill(c, ell(x, y, a, b, r));
const fxLine = (P, w, c) => { g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = c; g.stroke(P); };
const fxShape = (k, pts, fill, w = 0.75) => { const P = curve(pts); fxLine(P, k.h.lw * w * 2, INK); fxFill(fill, P); return P; };   // small flat thing with an ink edge

// ---------- eyes: a coloured white, a narrow pupil, or a lamp with no pupil at all
function fxGlowEye(c, w, h, o) {
  const [x, y] = c, col = o.glow, open = 1 - clamp(o.blink || 0), H = h * (1 + 0.14 * (o.wide || 0)) * 0.86, X = x + o.look[0] * w * 0.28, Y = y + o.look[1] * h * 0.2;
  if (open < 0.16 || (o.happy || 0) > 0.3) { const up = (o.happy || 0) > 0.3 ? -1 : 0.35, P = [[X - w, Y + 4], [X, Y + 4 + h * 0.34 * up], [X + w, Y + 4]]; stroke(P, h * 0.36, INK, 0.45); stroke(P, h * 0.17, col, 0.35); return; }
  g.save(); g.globalAlpha = 0.3; fxDot(col, X, Y, w * 1.34, H * open * 1.3); g.restore();
  const E = ell(X, Y, w * 0.96, Math.max(3, H * open)); fxLine(E, h * 0.2, INK); fxFill(col, E);
  g.save(); g.clip(E); fxDot(mixC(col, '#ffffff', 0.6), X + w * 0.12, Y - H * open * 0.12, w * 0.6, H * open * 0.58); g.restore();
  fxDot('#ffffff', X + w * 0.34, Y - H * open * 0.42, w * 0.2, H * open * 0.17, -0.4);
}
function fxEye(e, c, w, h, o) {
  if (e.glow) return fxGlowEye(c, w, h, { ...o, glow: typeof e.glow === 'string' ? e.glow : e.c[2] });
  if (e.slit) Object.assign(o, { pupil: 0.76, slit: e.slit * 0.64 });
  const n = g.o.length; eye(c, w, h, o);
  if (e.white) for (let i = n; i < g.o.length; i++) g.o[i] = g.o[i].replace('fill="#fff6ea"', `fill="${e.white}"`);
}

// ---------- ears and horns
function fxPointEar(k, st, v, sd) {   // elf, long, goblin: a skin ear with a point, in place of the round one
  const t = st.ears, x = clamp(v[0], -90, 90), y = v[1], q = (a, b, c) => [x + a * sd, y + b, c || 0];
  const P = t === 'goblin' ? [q(-6, -18), q(20, -28), q(48, -36), q(86, -34, 1), q(62, -12), q(34, 6), q(14, 22), q(-4, 20), q(-10, 6)] : t === 'long' ? [q(-6, -18), q(14, -30), q(36, -48), q(68, -76, 1), q(46, -34), q(24, 4), q(6, 24), q(-8, 8)] : [q(-6, -19), q(12, -30), q(40, -52, 1), q(29, -20), q(17, 8), q(3, 24), q(-9, 8)];
  form([curve(P)], { fill: C.skin, shade: C.skinS, sh: 10, rim: C.rim, rw: 3.4, lw: k.h.lw });
  const tip = t === 'goblin' ? [66, -29] : t === 'long' ? [46, -52] : [28, -35];
  stroke([[x + 4 * sd, y + 8], [x + 6 * sd, y - 9], [x + tip[0] * sd * 0.6, y + tip[1] * 0.6], [x + tip[0] * sd, y + tip[1]]], 4.2, rgba(mixC(C.skinD, '#40101e', 0.3), 0.8), 0.05);
}
function fxSideEars(k, st, pass) {   // pass 'back' draws the ear round the far side, 'front' those in view
  if (!FX_EARS[st.ears]) return;
  for (const sd of [1, -1]) { const v = k.B(sd * 92, -6, 1.02), behind = v[2] < -0.2; if (behind === (pass === 'back') && v[2] > -0.62) fxPointEar(k, st, v, sd); }
}
function fxTopEar(k, st, sd) {
  const t = st.ears, c = st.earColor || k.H.fill, bunny = t === 'bunny', v = bunny ? k.B(sd * lerp(sd > 0 ? 38 : 50, 68, VW), 70, 1.04) : k.B(sd * lerp(sd > 0 ? 62 : 74, 68, VW), 52, 0.98), x = v[0], y = v[1] + 6;
  const L = bunny ? 122 : t === 'fox' ? 104 : t === 'wolf' ? 98 : 88, W = bunny ? 21 : t === 'fox' ? 38 : 33, lean = bunny ? Math.atan2(x, 130) - (sd < 0 ? 0.18 : -0.04) + k.sway * 0.003 : Math.atan2(x, -y) * 0.95;
  const d = [Math.sin(lean), -Math.cos(lean)], n = [-d[1], d[0]], at = (u, a, q) => [x + n[0] * u + d[0] * a, y + n[1] * u + d[1] * a, q || 0];
  const out = bunny ? [at(-W * 0.7, -6), at(-W, L * 0.5), at(-W * 0.78, L * 0.9), at(0, L + 4), at(W * 0.78, L * 0.9), at(W, L * 0.5), at(W * 0.7, -6)] : [at(-W, -10), at(-W * 0.88, L * 0.42), at(0, L, 1), at(W * 0.88, L * 0.42), at(W, -10), at(0, -20)];
  const P = curve(out); fxForm(k, [P], c, { sh: 10 });
  g.save(); g.clip(P);
  fxFill(st.earInner || mixC(c, '#ffb4a8', 0.62), curve(bunny ? [at(-W * 0.4, 14), at(-W * 0.52, L * 0.55), at(0, L * 0.9), at(W * 0.52, L * 0.55), at(W * 0.4, 14)] : [at(-W * 0.54, 2), at(-W * 0.42, L * 0.4), at(0, L * 0.74, 1), at(W * 0.42, L * 0.4), at(W * 0.54, 2)]));
  if (t === 'fox') fxFill(mulC(c, 0.42), curve([at(-W, L * 0.64), at(0, L * 0.74), at(W, L * 0.64), at(W, L * 1.3), at(-W, L * 1.3)]));
  g.restore();
  if (!bunny) for (const u of [-0.3, 0.14]) stroke([at(W * u, 0), at(W * (u + 0.08), L * 0.14), at(W * (u + 0.26), L * 0.24)], 5, mixC(c, '#fff2de', 0.55), 0.05);
}
function fxHorn(k, st, sd) {
  const t = st.horns, c = st.hornColor || (t === 'antennae' ? '#5a4668' : '#efe2c2'), S = k.sway;
  const rings = (P, list) => { const s = sample(P, 20); for (const i of list) { const a = s[i - 1], b = s[i + 1], p = s[i], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, r = p[2] * 0.8, n = [-dy / d * r, dx / d * r]; stroke([[p[0] - n[0], p[1] - n[1]], [p[0] + dx / d * 4, p[1] + dy / d * 4], [p[0] + n[0], p[1] + n[1]]], 3.4, rgba(mixC(c, '#5a2a40', 0.6), 0.6), 0.05); } };
  if (t === 'antennae') { const v = k.B(sd * 26, 66, 1.02), o = v[0] < 0 ? -1 : 1, e = [v[0] + o * 34 + S * 0.7, v[1] - 66], P = [[v[0], v[1] + 8], [v[0] + o * 6, v[1] - 40], [e[0], e[1]]]; stroke(P, 13, INK, 0.75); stroke(P, 6.5, c, 0.7); fxForm(k, [ell(e[0], e[1], 15, 15)], st.hornColor || '#f2b63c', { sh: 6 }); fxDot('rgba(255,255,255,.8)', e[0] + 5 * LX, e[1] - 6, 4, 3); return; }
  if (t === 'oni') { const v = k.B(sd * 25, 46, 1.07), x = v[0], y = v[1]; if (v[2] < 0.15) return; fxForm(k, [curve([[x - 17, y + 8], [x - 10, y - 24], [x + sd * 5, y - 54, 1], [x + 12, y - 22], [x + 17, y + 8], [x, y + 15]])], c, { sh: 8 }); stroke([[x - 13, y - 6], [x, y - 2], [x + 13, y - 7]], 3.4, rgba(mixC(c, '#5a2a40', 0.6), 0.6), 0.05); return; }
  if (t === 'ram') { const v = k.B(sd * 56, 48, 1.06), back = sd < 0 ? -1 : 1, cx = clamp(v[0], -84, 84) + back * 14, cy = v[1] + 34, P = [];
    for (let i = 0; i <= 10; i++) { const u = i / 10, a = -Math.PI / 2 + back * (-0.7 + u * 5.1), r = 56 * (1 - 0.62 * u); P.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r, lerp(23, 5, u)]); }
    fxForm(k, [tube(P, 56)], c, { sh: 9 }); rings(P, [3, 6, 9, 12, 15]); return; }
  const big = t === 'curved', v = k.B(sd * (big ? 46 : 30), big ? 55 : 52, 1.07), o = v[0] < 0 ? -1 : 1, x = v[0], y = v[1] + 8;
  const P = big ? [[x, y + 6, 20], [x + o * 24, y - 22, 17], [x + o * 36, y - 54, 11], [x + o * 24, y - 82, 2.5]] : [[x, y + 4, 14], [x + o * 8, y - 18, 10], [x + o * 8, y - 36, 2.5]];
  fxForm(k, [tube(P, 40)], c, { sh: 7 }); rings(P, big ? [5, 8, 11] : [7, 11]);
}
const fxOnTop = (st, sd) => st.horns === 'oni' || st.horns === 'small' || sd < 0 || VW > 0.5;
// ---------- what hangs behind the head
function fxBack(k, h, st) {
  if (st.horns && !fxOnTop(st, 1)) fxHorn(k, st, 1);
  fxSideEars(k, st, 'back');
  if (st.mask) { const t = st.mask.type, c = st.mask.color || '#2c2a48', S = k.sway, p = k.q(-92, t === 'ninja' ? 26 : -2, 1.02);
    if (t === 'domino' || t === 'ninja' || t === 'bandana') for (const [dx, dy] of t === 'bandana' ? [[-44, 6], [-36, 30]] : [[-52, 10], [-40, 36]]) fxForm(k, [curve([[p[0] + 8, p[1] - 6], [p[0] + dx * 0.5 + S * 0.4, p[1] + dy * 0.2], [p[0] + dx + S, p[1] + dy - 6], [p[0] + dx + S * 1.1 + 8, p[1] + dy + 12], [p[0] + dx * 0.45, p[1] + dy * 0.5 + 8], [p[0] + 6, p[1] + 8]])], mulC(c, 0.88), { sh: 6 }); }
}
// ---------- under the eyes: paint and the masks the eyes look out of
function fxUnder(k, h, st, face) {
  const e = st.eyes, G = e.gap, Y = e.y;
  if (st.paint) { const t = st.paint.type || 'stripes', c = st.paint.color || '#d8433f'; g.save(); g.clip(face);
    if (t === 'tilak' || t === 'naam') indiaMark(k, st); else if (t === 'bar') fxFill(c, curve(fxQ(k, [[-92, Y + 10], [-40, Y + 15], [0, Y + 9], [40, Y + 15], [92, Y + 10], [92, Y - 14], [40, Y - 17], [0, Y - 9], [-40, Y - 17], [-92, Y - 14]], 1.02)));
    else if (t === 'star') { const p = k.B(-G, Y, 1), z = Math.cos((h.yaw - G) * D), P = []; for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, r = i & 1 ? 23 : 52; P.push([p[0] + Math.cos(a) * r * z, p[1] + Math.sin(a) * r, 1]); } fxFill(c, curve(P)); }
    else for (const sd of [-1, 1]) { const p = k.B(sd * 36, -24, 1); if (p[2] < 0.12) continue; const z = Math.max(0.55, p[2]); if (t === 'dots') for (const [a, b, r] of [[-18, -3, 6.6], [0, 4, 8], [18, -2, 6]]) fxDot(c, p[0] + a * z, p[1] + b, r * z, r); else for (const dy of [-6, 11]) stroke([[p[0] - sd * 20 * z, p[1] + dy + 3], [p[0] + sd * 8 * z, p[1] + dy], [p[0] + sd * 38 * z, p[1] + dy - 8]], 12, c, 0.3); }
    g.restore(); }
  if (!st.mask) return; const m = st.mask, t = m.type, c = m.color || (t === 'half' ? '#f4efe4' : '#2c2a48');
  if (t === 'domino') { const P = curve(fxQ(k, [[-G - 42, Y + 20, 1], [-G - 12, Y + 21], [-G + 12, Y + 18], [0, Y + 9], [G - 12, Y + 18], [G + 12, Y + 21], [G + 42, Y + 20, 1], [G + 24, Y - 8], [G + 5, Y - 20], [9, Y - 9], [0, Y - 5], [-9, Y - 9], [-G - 5, Y - 20], [-G - 24, Y - 8]], 1.04)); fxForm(k, [P], c, { sh: 8, rw: 3 }); }
  if (t === 'half') { const P = curve([...fxQ(k, [[4, 62], [-30, 58], [-62, 42], [-82, 16], [-72, -10], [-50, -30], [-28, -30], [-14, -20], [-7, -4], [0, Y + 4], [3, 30]], 1.02)]); fxForm(k, [P], c, { sh: 9, shade: mixC(c, '#8a6aa0', 0.3), shade2: null, rw: 3 }); }
  if (t === 'cowl') { const pts = [HX(-0.72, 0.8), HX(-1.06, 0.3), HX(-1.17, -0.4), HX(-0.88, -0.98), HX(-0.02, -1.22), HX(0.76, -1.0), HX(1.07, -0.5), HX(1.04 - 0.06 * k.s, -0.02), ...fxQ(k, [[68, -8], [G + 12, -20], [11, -11], [0, Y + 6], [-11, -11], [-G - 6, -21], [-54, -15], [-70, -28], [-70, -48]], 1.02), HX(-0.44, 0.7)];
    fxForm(k, [curve(pts)], c, { sh: 18, rw: 4.4 });
    fxForm(k, [curve(fxQ(k, [[-70, 26, 1], [-48, 50], [-20, 62], [0, 65], [20, 62], [48, 50], [70, 26, 1], [40, 41], [16, 46], [0, 45], [-16, 46], [-40, 41]], 1.1))], m.trim || '#f2c14e', { sh: 6, rw: 3 });
    stroke(fxQ(k, [[-86, 12], [-78, -18], [-66, -38]], 1.05), 4, rgba(mixC(c, '#100820', 0.5), 0.6), 0.1); }
}
// ---------- on the skin, over the eyes
function fxMarks(k, h, st) { amFaceCracks(k);
  const e = st.eyes, G = e.gap, Y = e.y;
  if (st.bags) for (const sd of [-1, 1]) { const p = k.B(sd * G, Y - 17, 1); if (p[2] < 0.15) continue; const w = 100 * e.w * p[2] ** 0.6; for (const [d, a] of [[0, 0.75], [8, 0.35]]) stroke([[p[0] - w, p[1] + d - 2], [p[0], p[1] + d + 6], [p[0] + w, p[1] + d - 2]], 4.6, rgba(mixC(C.skinD, '#4a2a72', 0.5), a), 0.1); }
  if (st.scar) { const c = mixC(C.skin, '#8a1c3a', 0.66); for (const P of [[[-G - 15, Y + 30], [-G - 11, Y + 23], [-G - 9, Y + 16]], [[-G - 6, Y - 17], [-G - 1, Y - 28], [-G + 8, Y - 40]]]) stroke(P.map(([l, a]) => fxAt(k, l, a, 1.04)), 9, c, 0.2);
    for (const [l, a] of [[-G - 12, Y + 23], [-G - 3, Y - 23], [-G + 2, Y - 32]]) stroke([fxAt(k, l - 8, a - 3, 1.05), fxAt(k, l + 8, a + 3, 1.05)], 4.4, c, 0.15); }
  if (st.stitches) for (const [a, b, n] of [[[-64, -10], [-32, -33], 4], [[14, 46], [46, 34], 3]]) { const P = [0, 0.5, 1].map(u => fxAt(k, lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 3 * Math.sin(Math.PI * u), 1.03)); stroke(P, 4.4, INK, 0.4);
    for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, l = lerp(a[0], b[0], u), q = lerp(a[1], b[1], u) - 3 * Math.sin(Math.PI * u); stroke([fxAt(k, l - 3, q - 5, 1.03), fxAt(k, l + 3, q + 5, 1.03)], 4, INK, 0.35); } }
}
// ---------- moustaches by name
function fxMoustache(k, H, h, type) {
  const n = fxAt(k, 0, -31, 1.12), z = sd => Math.max(0.6, 1 - Math.max(0, sd * k.s) * 0.55), c = mixC(H.fill, '#ffc080', 0.15), o = { fill: c, shade: H.shade, sh: 8, rim: H.rim, rw: 3, lw: h.lw };
  if (type === 'curl') { const half = sd => { const w = z(sd), P = [[0, 0, 7], [26, 5, 8], [52, 3, 6], [68, -10, 4.5], [64, -24, 3.5], [52, -20, 2.5]].map(([x, y, r]) => [n[0] + sd * x * w, n[1] + y, r]); return tube(P, 44); }; form([half(-1), half(1)], o); return; }
  n[1] -= 4; const half = sd => { const w = z(sd) * 1.08; return curve([[n[0], n[1] - 13], [n[0] + sd * 30 * w, n[1] - 14], [n[0] + sd * 54 * w, n[1] + 2], [n[0] + sd * 72 * w, n[1] + 34, 1], [n[0] + sd * 54 * w, n[1] + 25], [n[0] + sd * 48 * w, n[1] + 40, 1], [n[0] + sd * 30 * w, n[1] + 17], [n[0] + sd * 2, n[1] + 9]]); };
  form([half(-1), half(1)], o); for (const sd of [-1, 1]) stroke([[n[0] + sd * 8, n[1] - 3], [n[0] + sd * 30 * z(sd), n[1]], [n[0] + sd * 52 * z(sd), n[1] + 20]], 4, rgba(H.line, 0.5), 0.05);
}
// ---------- at the mouth: teeth that poke out, and cloth that covers it
function fxAtMouth(k, h, st, m) {
  const mw = 100 * (0.17 + 0.09 * Math.max(0, h.smile || 0)) * Math.cos(h.yaw * D * 0.9) * (st.mouth || 1), sm = (h.smile || 0) * 10, op = h.open || 0;
  if (st.fangs) for (const sd of [-1, 1]) { const x = m[0] + sd * mw * 0.5, y = m[1] - sm * 0.05 + 1; fxShape(k, [[x - 6.5, y - 1], [x + 6.5, y - 1], [x + sd * 0.5, y + 17, 1]], '#fffaf0', 0.5); }
  if (st.tusks) for (const sd of [-1, 1]) { const x = m[0] + sd * mw * 0.82, y = m[1] - sm * 0.4 + 7 + op * 22; fxShape(k, [[x - 6 * sd, y + 2], [x - 1 * sd, y - 9], [x + 8 * sd, y - 18, 1], [x + 8 * sd, y - 5], [x + 6 * sd, y + 4], [x, y + 6]], '#fff4dc', 0.6); }
  const mt = st.mask && st.mask.type; if (mt !== 'ninja' && mt !== 'bandana') return;
  const c = st.mask.color || (mt === 'ninja' ? '#2c2a48' : '#d8433f'), jy = 76, ch = st.chin * 100 + op * 12, s = k.s;
  const top = fxQ(k, [[-92, -6], [-48, -15], [-14, -12], [0, -9], [14, -12], [48, -15], [92, -6]], 1.07);
  const low = mt === 'ninja' ? [HX(0.99 - 0.04 * s, 0.34), [(st.jaw + 0.28 * s) * 100, jy + 9 + 5 * s], [34 * s, ch + 9], [(-st.jaw + 0.23 * s) * 100, jy + 9 - 5 * s], HX(-st.cheek - 0.04 + 0.05 * s, 0.38)]
    : [HX(0.96 - 0.05 * s, 0.3), [(0.6 + 0.3 * s) * 100, jy + 8], [44 * s + 14, ch + 14], [36 * s, ch + 44, 1], [34 * s - 18, ch + 14], [(-0.6 + 0.3 * s) * 100, jy + 6], HX(-0.98, 0.26)];
  const P = curve([...top, ...low]); fxForm(k, [P], c, { sh: 14 });
  g.save(); g.clip(P);
  if (mt === 'bandana') { const r = rnd(5); for (let i = 0; i < 16; i++) fxDot(mixC(c, '#fff6e6', 0.7), -90 + (i % 6) * 36 + r() * 12, 26 + Math.floor(i / 6) * 36 + r() * 10, 4.4); }
  stroke([[top[0][0], top[0][1] + 13], [top[3][0], top[3][1] + 13], [top[6][0], top[6][1] + 13]], 3.6, rgba(mixC(c, '#100820', 0.55), 0.55), 0.1);
  g.restore();
  const y = m[1] + 4, dk = mixC(c, '#100820', 0.6);   // the mouth shows through the cloth as a fold that opens when talking
  if (op > 0.08) fxFill(dk, curve([[m[0] - mw * 0.9, y - sm * 0.4, 1], [m[0], y - 2], [m[0] + mw * 0.9, y - sm * 0.4, 1], [m[0], y + 5 + op * 20]]));
  else stroke([[m[0] - mw * 0.9, y - sm * 0.5], [m[0], y + sm * 0.25], [m[0] + mw * 0.9, y - sm * 0.5]], 4.6, dk, 0.1);
}
// cat, wolf and fox ears grow out from under the hair
function fxUnderHair(k, st) { if (FX_TOPEARS[st.ears] && st.ears !== 'bunny') for (const sd of [1, -1]) fxTopEar(k, st, sd); }
// ---------- over the hair
function fxTop(k, h, st) {
  const e = st.eyes, G = e.gap, Y = e.y, m = st.mask;
  if (m && m.type === 'ninja') { const c = m.color || '#2c2a48', P = curve(fxQ(k, [[-92, 40], [-45, 42], [0, 43], [45, 42], [92, 40], [92, 24], [45, 26], [0, 27], [-45, 26], [-92, 23]], 1.13)); fxForm(k, [P], c, { sh: 7 }); const p = k.q(-92, 31, 1.13); fxForm(k, [ell(p[0] + 3, p[1], 12, 14, -0.3)], c, { sh: 4 }); }
  if (m && m.type === 'visorband') { const c = m.color || '#3fd0e8', P = curve(fxQ(k, [[-92, Y + 14], [-40, Y + 18], [0, Y + 17], [40, Y + 18], [92, Y + 14], [92, Y - 14], [40, Y - 18], [10, Y - 16], [0, Y - 12], [-10, Y - 16], [-40, Y - 18], [-92, Y - 14]], 1.09));
    g.save(); g.globalAlpha = 0.38; fxFill(c, P); g.restore(); fxLine(P, k.h.lw * 2.2, INK); fxLine(P, k.h.lw * 0.9, c); stroke(fxQ(k, [[-52, Y + 4], [-40, Y + 11], [-14, Y + 12]], 1.1), 6, 'rgba(255,255,255,.8)', 0.1); }
  if (st.horns) for (const sd of [1, -1]) if (fxOnTop(st, sd)) fxHorn(k, st, sd);
  if (st.ears === 'bunny') for (const sd of [1, -1]) fxTopEar(k, st, sd);
  fxSideEars(k, st, 'front');
  if (st.sunglasses) { const c = st.sunglasses === true ? '#1b1a30' : st.sunglasses, lens = sd => { const p = k.B(sd * G, Y, 1.1), w = 37 * Math.max(0.4, Math.cos((sd * G + h.yaw) * D)) ** 0.8; return { p, w, P: curve([[p[0] - w, p[1] - 22], [p[0], p[1] - 26], [p[0] + w, p[1] - 22], [p[0] + w * 0.9, p[1] + 12], [p[0] + w * 0.3, p[1] + 27], [p[0] - w * 0.6, p[1] + 24], [p[0] - w * 0.98, p[1] + 4]]) }; }, a = lens(-1), b = lens(1);
    const bar = [[a.p[0] + a.w, a.p[1] - 15], [(a.p[0] + a.w + b.p[0] - b.w) / 2, a.p[1] - 21], [b.p[0] - b.w, b.p[1] - 15]]; stroke(bar, 11, INK, 0.9); stroke([[a.p[0] - a.w, a.p[1] - 16], [(a.p[0] - a.w - 92) / 2, -13], [-94, -12]], 10, INK, 0.8);
    for (const L of [a, b]) { fxFill(c, L.P); g.save(); g.clip(L.P); fxFill('rgba(150,190,255,.28)', curve([[L.p[0] - L.w * 1.2, L.p[1] + 8], [L.p[0] + L.w * 1.2, L.p[1] - 14], [L.p[0] + L.w, L.p[1] + 34], [L.p[0] - L.w, L.p[1] + 34]])); g.restore(); fxLine(L.P, 6.5, INK); stroke([[L.p[0] - L.w * 0.6, L.p[1] - 4], [L.p[0] - L.w * 0.46, L.p[1] - 16], [L.p[0] - L.w * 0.08, L.p[1] - 19]], 5.5, 'rgba(255,255,255,.9)', 0.1); } }
  if (st.eyepatch) { const c = typeof st.eyepatch === 'string' ? st.eyepatch : '#222038', p = k.B(G, Y, 1.08), w = 30 * Math.max(0.55, Math.cos((G + h.yaw) * D));
    for (const P of [[[G, Y + 12], [-6, Y + 34], [-48, Y + 38], [-92, Y + 26]], [[G + 8, Y - 6], [G + 30, Y - 12], [92, Y - 14]]]) stroke(fxQ(k, P, 1.1), 9, c, 0.85);
    fxForm(k, [curve([[p[0] - w, p[1] - 18], [p[0], p[1] - 25], [p[0] + w, p[1] - 16], [p[0] + w * 0.86, p[1] + 14], [p[0], p[1] + 28], [p[0] - w * 0.9, p[1] + 12]])], c, { sh: 8 }); }
  if (st.monocle) { const c = typeof st.monocle === 'string' ? st.monocle : '#f2c14e', p = k.B(-G, Y, 1.1), w = 33 * Math.max(0.4, Math.cos((h.yaw - G) * D)) ** 0.6, E = ell(p[0], p[1], w, 34), ch = [[p[0] - w * 0.8, p[1] + 24], [p[0] - w - 16, p[1] + 66], [p[0] - w - 8, p[1] + 104], [p[0] - w - 22, p[1] + 132]];
    stroke(ch, 7, INK, 0.9); stroke(ch, 3.6, c, 0.9); fxFill('rgba(200,240,255,.16)', E); fxLine(E, 12, INK); fxLine(E, 6, c); stroke([[p[0] - w * 0.55, p[1] - 5], [p[0] - w * 0.38, p[1] - 20], [p[0] - w * 0.02, p[1] - 25]], 5, 'rgba(255,255,255,.85)', 0.1); }
  if (st.bindi || st.tikka || st.nosering) indiaFace(k, h, st); if (st.thirdeye) dvThirdEye(k);
  if (st.gem) { const c = typeof st.gem === 'string' ? st.gem : '#8fd0ff', p = fxAt(k, 0, 37, 1.14), z = Math.max(0.6, Math.cos(h.yaw * D)), [x, y] = p;
    fxShape(k, [[x, y - 23, 1], [x + 17 * z, y, 1], [x, y + 23, 1], [x - 17 * z, y, 1]], '#f2c14e', 0.7); fxFill(c, curve([[x, y - 16, 1], [x + 11 * z, y, 1], [x, y + 16, 1], [x - 11 * z, y, 1]])); fxFill(mixC(c, '#ffffff', 0.55), curve([[x, y - 16, 1], [x + 11 * z, y, 1], [x, y, 1]])); fxDot('#ffffff', x + 3 * LX, y - 6, 3, 3.6); }
}
function fxPipe(k, h, st) {
  const m = fxAt(k, 0, st.moustache ? -46 : -40, 1.04), x = m[0] + 14 * Math.cos(h.yaw * D), y = m[1] + 3, S = [[x - 3, y], [x + 24, y + 10], [x + 42, y + 36], [x + 66, y + 34]], wood = typeof st.pipe === 'string' ? st.pipe : '#8a4a28';
  stroke(S, 15, INK, 0.85); stroke(S, 8.5, '#3a2430', 0.85);
  fxForm(k, [curve([[x + 52, y + 4], [x + 92, y + 4], [x + 90, y + 30], [x + 78, y + 46], [x + 58, y + 46], [x + 50, y + 30]])], wood, { sh: 9 });
  fxForm(k, [ell(x + 72, y + 5, 22, 7.5)], '#efd9a8', { sh: 4 }); fxDot('#4a2a30', x + 72, y + 5, 13, 3.8);
}
function fxLast(k, h, st, hat) {
  if (st.pipe) fxPipe(k, h, st);
  if (st.halo) { const c = typeof st.halo === 'string' ? st.halo : '#ffe08a', y = hat ? -186 : -160, E = ell(-4, y, 68, 19, -0.06); g.save(); g.globalAlpha = 0.28; fxLine(E, 30, c); g.restore(); fxLine(E, 17, INK); fxLine(E, 10, c); stroke([[-46, y - 9], [-6, y - 17], [34, y - 14]], 4, '#fffdf2', 0.05); }
}

// what hangs stays near upright when the head rolls (h.roll, radians, as the head is rotated): p turns about o by w
const fxHang = (k, p, o, w = 1) => { const a = -0.7 * (k.h.roll || 0) * clamp(w), c = Math.cos(a), s = Math.sin(a), x = p[0] - o[0], y = p[1] - o[1]; return [o[0] + x * c - y * s, o[1] + x * s + y * c, ...p.slice(2)]; };
// ---------- long beards
const fxBeardTop = (k, h) => { const q = (l, t, r) => { const p = k.B(clamp(l, -118, 92 - h.yaw), t, r); return [p[0], p[1]]; }; return [q(-86, 12, 1.03), q(-84, -14, 1.10)]; };
const fxBeardRim = (k, h) => { const q = (l, t, r) => { const p = k.B(clamp(l, -118, 92 - h.yaw), t, r); return [p[0], p[1]]; }; return [q(76, -12, 1.06), q(72, 12, 1.0), q(58, -18, 1.0), q(32, -28, 1.02), q(0, -26, 1.04), q(-32, -28, 1.02), q(-62, -18, 1.0)]; };
BEARDS.long = (k, H, h) => { const s = k.s, x = 36 * s, o = (h.open || 0) * 14, S = k.sway, L = h.beardLength || 1;
  const hg = p => fxHang(k, L > 1 ? [p[0], p[1] > 100 ? 100 + (p[1] - 100) * L : p[1], ...p.slice(2)] : p, [x, 80], (p[1] - 80) / 90);
  form([curve([...fxBeardTop(k, h), [-102, 62], ...[[-96, 110 + o], [x - 70 + S * 0.3, 158 + o], [x - 46 + S * 0.6, 206 + o], [x - 14 + S * 0.8, 214 + o], [x + 6 + S, 252 + o, 1], [x + 24 + S * 0.8, 210 + o], [x + 52 + S * 0.6, 194 + o], [x + 64 + S * 0.3, 148 + o], [100, 108 + o]].map(hg), [106 - 10 * s, 58], ...fxBeardRim(k, h)])], { fill: H.fill, shade: H.shade, shade2: H.shade2, sh: 24, rim: H.rim, rw: 4.4, lw: h.lw });
  for (const [a, b, e] of [[-66, 64, -1], [-36, 110, -1], [14, 126, 1], [52, 92, 1], [-6, 164, 1], [24, 176, 0]]) stroke([[a + x * 0.4 - e * 4, b - 24 + o * 0.5], [a + x * 0.5 + e * 9, b + o * 0.5], [a + x * 0.6 + S * 0.4, b + 30 + o]].map(hg), 4.6, rgba(H.line, 0.55), 0.05); };
BEARDS.braided = (k, H, h) => { const s = k.s, x = 34 * s, o = (h.open || 0) * 12, S = k.sway;
  form([curve([...fxBeardTop(k, h), [-106, 66], [-98, 104 + o], [x - 52, 132 + o], [x - 12, 130 + o], [x, 146 + o, 1], [x + 12, 130 + o], [x + 54, 128 + o], [101, 100 + o], [108 - 12 * s, 58], ...fxBeardRim(k, h)])], { fill: H.fill, shade: H.shade, shade2: H.shade2, sh: 22, rim: H.rim, rw: 4.4, lw: h.lw });
  for (const [a, b, e] of [[-64, 68, -1], [-28, 102, -1], [30, 102, 1], [66, 70, 1]]) stroke([[a - e * 5, b - 22], [a + e * 8, b], [a, b + 20]], 4.4, rgba(H.line, 0.55), 0.05);
  const fk = { put: (P, p = {}) => form(P, { fill: H.fill, shade: H.shade, sh: 8, rim: H.rim, rw: 3, lw: h.lw, ...p }), sway: S, h };
  for (const sd of [-1, 1]) plait(fk, [[x + sd * 34, 116 + o], [x + sd * 46 + S * 0.4, 158 + o], [x + sd * 46 + S * 0.8, 194 + o]].map(p => fxHang(k, p, [x + sd * 34, 116 + o])), 19, '#f2b63c'); };
// 7-body.js calls this in the head frame after the near arm, so a long beard lies over it. Nothing for any other face.
function beardOver(h, st, hr) {
  if ((st.beard !== 'long' && st.beard !== 'braided') || st.kind || st.beast) return;
  const k = hairKit(h, hr), H = HAIRC(st.beardColor || hr.color || '#5a3420'), m = fxAt(k, 0, -49, 1.06), a = h.roll || 0, c = Math.cos(a), s = Math.sin(a);
  g.save(); g.clip(curve([[-400, 46], [400, 46], [400, st.beardLength > 1 ? 900 : 500], [-400, st.beardLength > 1 ? 900 : 500]].map(([x, y]) => [x * c + y * s, y * c - x * s, 1])));   // below the nose only
  // hair that hangs in front of the beard stays in front: its outlines are collected (the drawing is thrown away) and cut out
  const low = [], n = g.o.length, front = (HAIR[hr.style] || HAIR.short).front; if (front) front({ ...k, put: P => low.push(...P), glints() {}, part() {} }); g.o.length = n;
  for (const P of low) if (P.bb && P.bb[3] > 46) g.clip({ d: HUGE + P.d }, 'evenodd');
  BEARDS[st.beard](k, H, st.beardLength ? { ...h, beardLength: st.beardLength } : h);
  (typeof st.moustache === 'string' ? fxMoustache : moustache)(k, H, h, typeof st.moustache === 'string' ? st.moustache : 1);
  mouthOn(m, { ...h, open: Math.max(h.open || 0, 0.16) }, { ...st, lips: null, mouth: 0.9 }, h.lw); fxAtMouth(k, h, st, m); if (st.pipe) fxPipe(k, h, st);
  g.restore();
}

// ---------- more hair
const fxScalp = () => curve([HX(0, -1.01), HX(-0.73, -0.73), HX(-0.99, -0.08), HX(-0.8, 0.34), HX(0, 0.5), HX(0.97, -0.02), HX(0.98, -0.3), HX(0.73, -0.73)]);   // a shaved head shows no hair outside the skull
const fxTail = (k, pts) => { k.put([curve(pts)]); };
Object.assign(HAIR, {
  bowl: { back(k) { headBack(k, 0.4); }, front(k) { const q = k.q, P = [curve([HX(-0.98, 0.5), HX(-1.19, 0.1), HX(-1.14, -0.55), HX(-0.72, -1.08), HX(0.02, -1.25), HX(0.74, -1.06), HX(1.13, -0.52), [...q(70, 12, 1.09), 1], q(46, 28, 1.11), q(16, 30, 1.12), q(-14, 30, 1.12), q(-44, 26, 1.11), q(-62, 12, 1.1), q(-72, -20, 1.09), HX(-0.78, 0.5)])]; k.put(P); k.glints(P); k.part([[30, 24, 34], [-4, -8, 34], [-38, -46, 30]]); } },
  topknot: { back(k) { headBack(k, 0.2); }, front(k) { const q = k.q, S = k.sway * 0.5, v = VW * 26, P = [curve([HX(-1.07, 0.18), HX(-1.1, -0.45), HX(-0.72, -0.98), HX(0, -1.14), HX(0.7, -0.96), HX(1.03, -0.45), q(64, 22, 1.04), q(36, 46, 1.05), q(8, 50, 1.06), q(-20, 47, 1.05), q(-46, 38, 1.05), q(-64, 14, 1.04), q(-76, -18, 1.04), HX(-0.84, 0.3)])];
      k.put(P); for (const l of [-46, -16, 16, 44]) stroke([q(l, 48, 1.08), q(l * 0.6 - 16, 68, 1.1), [-26 + v, -108]], 3.4, rgba(k.H.line, 0.55), 0.05);
      k.put([curve([[-40 + v, -120], [-74 + v, -138], [-86 + v + S, -168], [-58 + v + S, -178], [-26 + v, -162], [-12 + v, -134], [-18 + v, -114]])]);
      const c = fabric(k.st.tie || '#e8623f'); form([ell(-30 + v, -116, 25, 11, -0.16)], { fill: c[0], shade: c[1], sh: 5, lw: k.h.lw }); stroke([[-58 + v, -150], [-46 + v, -146], [-34 + v, -130]], 4, rgba(k.H.line, 0.6), 0.1); } },
  sidecut: { back(k) { k.put([k.backMass(0.55, 1.08)], { fill: k.H.shade, shade: k.H.line, shade2: null }); }, front(k) { const q = k.q, S = k.sway;
      const sh = curve([HX(-1.04, 0.05), HX(-1.06, -0.52), HX(-0.66, -1.0), HX(0, -1.12), q(10, 66, 1.05), q(-14, 50, 1.02), q(-48, 40, 1.02), q(-66, 14, 1.02), q(-78, -14, 1.02), HX(-0.88, 0.22)]); g.save(); g.clip(fxScalp()); g.globalAlpha = 0.5; fxFill(k.H.fill, sh); g.restore();
      const r = rnd(3); g.save(); g.clip(fxScalp()); g.clip(sh); for (let i = 0; i < 44; i++) { const x = -108 + r() * 96, y = -104 + r() * 112; stroke([[x, y], [x + 4, y - 5]], 2.6, rgba(k.H.line, 0.55), 0.3); } g.restore();
      const P = [curve([[-62, -104], [-10, -134], [52, -128], [98, -96], [116, -42], [110 + S * 0.3, 14], [120 + S, 66, 1], [88 + S * 0.5, 40], [76, 2], q(46, 22, 1.1), q(12, 34, 1.11), q(-20, 48, 1.11), q(-30, 66, 1.08)])]; k.put(P);
      for (const [a, b, c] of [[[-46, -106], [30, -112], [98, -44]], [[-34, -88], [28, -78], [80, -30]], [[0, -126], [74, -108], [108, -20]]]) stroke([a, b, c], 3.4, rgba(k.H.line, 0.55), 0.05); stroke([[0, -117], [42, -106], [68, -84]], 9, k.H.glint, 0.05); } },
  flame: { tongue(x, y, tx, ty, w, lean = 0) { const dx = tx - x, dy = ty - y, L = Math.hypot(dx, dy) || 1, nx = -dy / L * w, ny = dx / L * w; return curve([[x + nx, y + ny], [x + dx * 0.4 + nx * (1 + lean), y + dy * 0.4 + ny * (1 + lean)], [tx, ty, 1], [x + dx * 0.5 - nx * (0.55 - lean), y + dy * 0.5 - ny * (0.55 - lean)], [x - nx, y - ny]]); },
    cols(k) { const a = k.st.color && k.st.color !== '#4a2c22' ? k.st.color : '#f2622a'; return [a, k.st.tie || '#ffd04a']; },
    back(k) { const [a] = HAIR.flame.cols(k), T = HAIR.flame.tongue, S = k.sway; fxForm(k, [T(-70, -30, -168 + S, -86, 40, 0.5), T(-80, 6, -158 + S, -4, 32, 0.4), T(-30, -80, -112 + S * 0.8, -178, 42, 0.4), T(20, -90, -10 + S * 0.6, -206, 44, -0.4), T(60, -70, 112 + S * 0.4, -150, 32, -0.3)], a, { shade: mixC(mulC(a, 0.82), '#a02060', 0.3), shade2: null }); },
    front(k) { const [a, b] = HAIR.flame.cols(k), T = HAIR.flame.tongue, S = k.sway, q = k.q;
      fxForm(k, [k.cap(46, -0.06), T(-62, -80, -112 + S * 0.7, -152, 34, 0.4), T(-14, -96, -38 + S * 0.8, -196, 40, 0.45), T(36, -94, 52 + S * 0.6, -178, 36, -0.4), T(70, -74, 108 + S * 0.4, -126, 24, -0.3)], a, { shade: mixC(mulC(a, 0.84), '#a02060', 0.25), shade2: null, rim: mixC(a, '#ffe070', 0.7) });
      fxFill(b, curve([q(50, 56, 1.1), [52 + S * 0.4, -130, 1], q(24, 60, 1.1), [0 + S * 0.6, -162, 1], [-16, -108], [-46 + S * 0.6, -146, 1], q(-34, 54, 1.1), [-86 + S * 0.4, -112, 1], q(-62, 40, 1.08), q(-30, 50, 1.09), q(0, 46, 1.09), q(30, 52, 1.09)])); } },
  drill: { curl(k, x, y, z) { const S = k.sway, P = []; for (let i = 0; i < 5; i++) { const u = i / 4, w = (34 - 17 * u) * z, cx = x + S * u * 0.9, cy = y + i * 33 * z; P.push(curve([[cx - w, cy - 14], [cx - w * 0.2, cy - 17], [cx + w * 0.9, cy - 2], [cx + w, cy + 16], [cx + w * 0.2, cy + 26], [cx - w * 0.85, cy + 12]])); } for (let i = 4; i >= 0; i--) k.put([P[i]], { sh: 10 }); const e = [x + S * 0.9, y + 148 * z]; k.put([curve([[e[0] - 11, e[1]], [e[0] + 12, e[1]], [e[0] + 3 + S * 0.2, e[1] + 30 * z, 1]])], { sh: 5 }); },
    place(k, sd) { const b = k.B(sd * 94, 10, 1.1); HAIR.drill.curl(k, clamp(b[0], -106, 106) + (sd < 0 ? -10 : 10), b[1] + 12, 1); },
    back(k) { headBack(k, 0.3); HAIR.drill.place(k, 1); if (VW > 0.5) HAIR.drill.place(k, -1); }, front(k) { const P = [k.cap(44), k.side(-76, -4, 13, 20), ...fringeOf(k, k.st.fringe || 'full')]; k.put(P); k.glints(P); k.part(PARTL); if (VW <= 0.5) HAIR.drill.place(k, -1); const c = fabric(k.st.tie || '#e8623f'); for (const sd of VW > 0.5 ? [-1, 1] : [-1]) { const b = k.B(sd * 94, 10, 1.1); form([ell(clamp(b[0], -106, 106) + sd * 8, b[1] + 6, 19, 11, sd * 0.4)], { fill: c[0], shade: c[1], sh: 5, lw: k.h.lw }); } } },
  heroic: { back(k) { const S = k.sway; k.put([curve([[-20, -112], [-92, -150], [-196 + S, -146, 1], [-138, -96], [-214 + S, -52, 1], [-134, -40], [-184 + S * 1.2, 40, 1], [-104, 8], [-118 + S * 0.8, 88, 1], [-66, 30], [-30, -30]])], { fill: k.H.shade, shade: k.H.line, shade2: null }); },
    front(k) { const S = k.sway * 0.7, q = k.q, P = [curve([HX(-0.9, 0.28), HX(-1.1, -0.1), [-158 + S, -40, 1], [-112, -68], [-190 + S, -112, 1], [-104, -112], [-140 + S, -182, 1], [-52, -142], [-34 + S, -214, 1], [18, -146], [96 + S, -184, 1], [82, -118], [128 + S * 0.5, -96, 1], [98, -66], HX(1.02, -0.3), q(66, 26, 1.08), [...q(46, 52, 1.1), 1], q(30, 40, 1.1), [...q(8, 20, 1.13), 1], q(-4, 46, 1.11), [...q(-34, 34, 1.11), 1], q(-42, 52, 1.09), q(-62, 26, 1.06), q(-70, -6, 1.06), q(-82, -26, 1.04)])];
      k.put(P); k.glints(P); for (const L of [[[28, -116], [-30, -126], [-88, -156]], [[0, -84], [-60, -92], [-136, -108]], [[-30, -54], [-82, -54], [-134, -46]], [[52, -112], [52, -138], [76, -156]]]) stroke(L, 4, rgba(k.H.line, 0.6), 0.05); } },
  twintails: { tail(k, sd) { const b = k.B(sd * 88, 34, 1.08), o = sd < 0 ? -1 : 1, x = clamp(b[0], -104, 104), y = b[1], S = k.sway, L = (k.st.length || 2.5) * 100;
      fxTail(k, [[x - o * 12, y - 22], [x + o * 34, y - 26], [x + o * 72 + S * 0.3, y + 24], [x + o * 68 + S * 0.7, y + L * 0.45], [x + o * 86 + S * 1.1, y + L * 0.78], [x + o * 74 + S * 1.5, y + L, 1], [x + o * 48 + S, y + L * 0.74], [x + o * 30 + S * 0.6, y + L * 0.4], [x + o * 20 + S * 0.2, y + 34], [x - o * 8, y + 16]].map(p => fxHang(k, p, [x, y], (p[1] - y) / 70)));
      stroke([[x + o * 34, y], [x + o * 52 + S * 0.5, y + L * 0.3], [x + o * 56 + S, y + L * 0.62]].map(p => fxHang(k, p, [x, y], (p[1] - y) / 70)), 4.4, rgba(k.H.line, 0.55), 0.05); const c = fabric(k.st.tie || '#e8623f'); form([ell(x + o * 8, y - 6, 14, 20, o * 0.6)], { fill: c[0], shade: c[1], sh: 6, lw: k.h.lw }); },
    back(k) { headBack(k); HAIR.twintails.tail(k, 1); if (VW > 0.5) HAIR.twintails.tail(k, -1); }, front(k) { const P = [k.cap(44), k.side(-76, -4, 11, 30), k.side(74, 4, 9, 40), ...fringeOf(k, k.st.fringe || 'full')]; k.put(P); k.glints(P); k.part(PARTL); if (VW <= 0.5) HAIR.twintails.tail(k, -1); } },
  odango: { bun(k, sd) { const v = k.B(sd * lerp(56, 62, VW), 58, 1.2), x = v[0], y = v[1] - 6, e = ell(x, y, 39, 37); k.put([e], { sh: 12 }); stroke([[x - 24, y - 6], [x - 4, y - 24], [x + 20, y - 12], [x + 16, y + 12], [x - 4, y + 12], [x - 8, y - 2]], 4.4, rgba(k.H.line, 0.55), 0.1); const c = fabric(k.st.tie || '#e8623f'), a = Math.atan2(y, x); form([ell(x - Math.cos(a) * 30, y - Math.sin(a) * 30, 9, 27, a)], { fill: c[0], shade: c[1], sh: 5, lw: k.h.lw }); },
    back(k) { headBack(k, 0.2); if (VW <= 0.5) HAIR.odango.bun(k, 1); }, front(k) { const P = [k.cap(44), k.side(-76, -4, 10, 34), k.side(74, 4, 8, 34), ...fringeOf(k, k.st.fringe || 'full')]; k.put(P); k.glints(P); k.part(PARTL); if (VW > 0.5) HAIR.odango.bun(k, 1); HAIR.odango.bun(k, -1); } },
  mohawk: { back(k) { }, front(k) { const q = k.q, S = k.sway * 0.6;
      const sh = curve([HX(-1.03, 0.02), HX(-1.04, -0.5), HX(-0.64, -0.96), HX(0.02, -1.08), HX(0.66, -0.92), HX(0.98, -0.46), q(56, 34, 1.01), q(14, 50, 1.01), q(-30, 46, 1.01), q(-62, 18, 1.01), q(-78, -16, 1.01), HX(-0.86, 0.18)]); g.save(); g.clip(fxScalp()); g.globalAlpha = 0.34; fxFill(k.H.fill, sh); g.restore();
      const side = [[...q(2, 46, 1.04), 0], [76 + S * 0.3, -150, 1], [38, -116], [32 + S, -196, 1], [-4, -124], [-44 + S, -204, 1], [-52, -118], [-118 + S, -168, 1], [-88, -92], [-160 + S, -84, 1], [-100, -48], [-138 + S, -4, 1], [-90, -6], [-84, -44], [-62, -82], [-20, -100], q(-6, 58, 1.06)];
      const front = [[...q(-13, 46, 1.04), 0], [-44 + S, -130, 1], [-22, -128], [-36 + S, -178, 1], [-10, -152], [0 + S, -212, 1], [12, -152], [36 + S, -178, 1], [22, -128], [44 + S, -130, 1], q(13, 46, 1.04), q(6, 52, 1.05), q(0, 50, 1.05), q(-6, 52, 1.05), q(-8, 50, 1.05), q(-10, 48, 1.05), q(-12, 46, 1.05)];
      const P = [curve(side.map((p, i) => [lerp(p[0], front[i][0], VW), lerp(p[1], front[i][1], VW), p[2] || 0]))]; k.put(P, { sh: 12 }); for (const i of [3, 5, 7]) stroke([[side[i][0] * (1 - VW) * 0.9 + front[i][0] * VW * 0.8, lerp(side[i][1], front[i][1], VW) * 0.92], [lerp(side[i + 1][0] * 0.8, 0, VW), lerp(side[i + 1][1], -110, VW) * 0.95]], 4, k.H.glint, 0.05); } },
  snakes: { col(k) { return k.st.color && k.st.color !== '#4a2c22' ? k.st.color : '#5cb466'; },
    snake(k, pts, c, look) { const P = pts.map((p, i) => [p[0] + k.sway * 0.12 * i, p[1], lerp(16, 10.5, i / (pts.length - 1))]); fxForm(k, [tube(P, 40)], c, { sh: 7 });
      const e = P[P.length - 1], a = P[P.length - 2], d = Math.atan2(e[1] - a[1], e[0] - a[0]) * 0.4 + (e[0] < a[0] ? (Math.atan2(e[1] - a[1], e[0] - a[0]) > 0 ? 1 : -1) * Math.PI * 0.6 : 0), hx = e[0] + Math.cos(d) * 9, hy = e[1] + Math.sin(d) * 9, f = Math.cos(d) < 0 ? -1 : 1;
      if (look) { stroke([[hx + f * 16, hy + 5], [hx + f * 29, hy + 8], [hx + f * 36, hy + 5]], 4.4, '#e8485a', 0.3); }
      fxForm(k, [ell(hx, hy, 19, 15, d * 0.3)], c, { sh: 6 }); if (!look) return; for (const [dx, r] of [[-4, 6.4], [10, 5.8]]) { fxDot(INK, hx + f * dx, hy - 5, r + 1.6); fxDot('#fff6ea', hx + f * dx, hy - 5, r); fxDot(INK, hx + f * (dx + 1.6), hy - 4.4, r * 0.55); fxDot('#ffffff', hx + f * (dx + 2.6), hy - 6, 1.7); } stroke([[hx + f * 2, hy + 7], [hx + f * 10, hy + 10], [hx + f * 17, hy + 5]], 2.6, INK, 0.1); },
    back(k) { const c = HAIR.snakes.col(k), d = mixC(mulC(c, 0.8), '#20506a', 0.2), N = HAIR.snakes.snake; k.put([curve([HX(-0.3, -1.1), HX(-1.1, -0.6), HX(-1.16, 0.2), HX(-0.6, 0.6), HX(0.2, -0.2)])], { fill: mulC(c, 0.66), shade: mulC(c, 0.5), shade2: null });
      N(k, [[-80, 10], [-134, 34], [-132, 80], [-166, 100]], d, 1); N(k, [[-90, -30], [-148, -34], [-156, 10], [-192, 16]], d, 1); N(k, [[-70, -70], [-104, -122], [-150, -108], [-176, -136]], d, 1); N(k, [[60, -70], [110, -96], [112, -144], [148, -156]], d, 1); N(k, [[86, -20], [128, 0], [120, 48], [150, 66]], d, 1); },
    front(k) { const c = HAIR.snakes.col(k), N = HAIR.snakes.snake, P = [k.cap(46, -0.04)]; fxForm(k, P, c, { sh: 16 });
      N(k, [[20, -104], [24, -150], [62, -160], [66, -190]], c, 1); N(k, [[-34, -104], [-60, -146], [-30, -176], [-52, -206]], c, 1); N(k, [[64, -84], [104, -96], [112, -68], [130, -74]], c, 1); N(k, [[-70, -74], [-112, -90], [-112, -52], [-138, -54]], c, 1);
      for (const [l, a] of [[-44, 62], [-12, 70], [22, 62], [-62, 44], [46, 50], [4, 56]]) { const p = k.q(l, a, 1.12); stroke([[p[0] - 9, p[1] - 3], [p[0], p[1] + 5], [p[0] + 9, p[1] - 3]], 3.4, rgba(mulC(c, 0.45), 0.7), 0.1); }
      N(k, [[-72, -12], [-100, 16], [-88, 52], [-106, 80]], c, 1); } },
});

// ---------- whole other heads. All keep eyes that blink and look, brows and a mouth that talks
const fxEyes = (k, h, e, fn, gap = e.gap, lat = e.y) => { for (const sd of [1, -1]) { const L = gap * sd, p = k.B(L, lat, 0.98), z = Math.cos((L + h.yaw) * D); if (p[2] < 0.12) continue; fn(p, sd, z, { side: sd, blink: h.blink || 0, happy: h.happy || 0, wide: h.wide || 0, look: h.look || [0, 0], pupil: 0.5, c1: e.c[0], c2: e.c[1], c3: e.c[2] }); } };
const fxBrows = (k, h, st, c, o = {}) => { const up = (h.brow || 0) * 8, tl = h.browTilt || 0, b = st.brow, lift = o.lift || 0; for (const sd of o.sides || [-1, 1]) { const L = st.eyes.gap * sd, p = k.B(L, st.eyes.y, 0.98); if (p[2] < 0.12) continue; const bl = b.y + up + lift, d = o.w || b.w; stroke([fxAt(k, L - d * sd, bl - 1 + 6 * tl, o.r || 1.04), fxAt(k, L, bl + 3, (o.r || 1.04) + 0.01), fxAt(k, L + d * sd, bl - 3 - 5 * tl, o.r || 1.04)], o.t || b.t, c, 0.3); } };
const fxSkew = k => curve([HX(0, -1), HX(-0.74, -0.74), HX(-1.02, -0.06), HX(-0.92 + 0.05 * k.s, 0.4), HX(-0.54 + 0.26 * k.s, 0.78), [34 * k.s, 100], HX(0.56 + 0.24 * k.s, 0.8), HX(0.92 + 0.03 * k.s, 0.38), HX(0.98 - 0.05 * k.s, -0.05), HX(0.74, -0.74)]);
const fxBlush = (k, c, a) => { for (const l of [-44, 44]) { const p = k.B(l, -22); if (p[2] < 0.1) continue; const gr = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], 26); gr.addColorStop(0, rgba(c, a)); gr.addColorStop(1, rgba(c, 0)); g.fillStyle = gr; g.fillRect(p[0] - 30, p[1] - 30, 60, 60); } };
const HEADS = {
  skull(k, h, st) {
    const c = st.color || '#f4ebd8', T = fxToned(c, { shade: mixC(c, '#8a5a86', 0.34), shade2: mixC(c, '#a87898', 0.18) }), s = k.s, op = h.open || 0, drop = op * 24, e = st.eyes, glow = typeof e.glow === 'string' ? e.glow : st.glow || '#8ff0ff', mx = 40 * s;
    const jaw = curve([[mx - 58, 62 + drop * 0.4], [mx - 52, 98 + drop], [mx - 26, 116 + drop], [mx + 26, 116 + drop], [mx + 52, 98 + drop], [mx + 58, 62 + drop * 0.4], [mx, 78 + drop * 0.5]]);
    fxForm(k, [jaw], c, { ...T, sh: 10 });
    if (op > 0.05) fxFill('#3a1c3c', curve([[mx - 44, 66], [mx, 62], [mx + 44, 66], [mx + 38, 84 + drop], [mx, 90 + drop], [mx - 38, 84 + drop]]));
    fxForm(k, [curve([HX(0, -1.12), HX(-0.76, -0.86), HX(-1.08, -0.2), HX(-0.98, 0.3), [(-0.7 + 0.3 * s) * 100, 46], [mx - 54, 62], [mx - 46, 78], [mx, 80], [mx + 46, 78], [mx + 54, 62], [(0.78 + 0.22 * s) * 100, 46], HX(1.02 - 0.03 * s, 0.14), HX(1.04 - 0.02 * s, -0.3), HX(0.76, -0.86)])], c, { ...T, sh: 24, rw: 4.4 });
    const teeth = (y, hh, dy) => { const sm = (h.smile || 0) * 7; for (let i = -2; i <= 2; i++) { const x = mx + i * 17, yy = y - sm * (i * i) / 4 + dy; fxShape(k, [[x - 7.6, yy, 1], [x + 7.6, yy, 1], [x + 7, yy + hh], [x, yy + hh + 3], [x - 7, yy + hh]], '#fffaf0', 0.45); } };
    teeth(66, 13, 0); teeth(96, -13, drop * 0.92 - 2);
    const n = k.B(0, -19, 1.04); fxFill('#3a2448', curve([[n[0], n[1] - 7], [n[0] + 6, n[1] - 12], [n[0] + 13, n[1] - 3], [n[0], n[1] + 14, 1], [n[0] - 13, n[1] - 3], [n[0] - 6, n[1] - 12]]));
    fxEyes(k, h, e, (p, sd, z, o) => { const w = 31 * z ** 0.7, H = 34 * (1 + 0.1 * o.wide), x = p[0], y = p[1], E = ell(x, y, w, H, sd * -0.08); fxFill('#2a1a3e', E); fxLine(E, k.h.lw * 1.1, INK);
      g.save(); g.clip(E);
      const ix = x + o.look[0] * w * 0.4, iy = y + o.look[1] * H * 0.3 + 3;
      if (o.happy > 0.3) stroke([[ix - w * 0.6, iy + 6], [ix, iy - 10], [ix + w * 0.6, iy + 6]], 9, glow, 0.3);
      else { g.globalAlpha = 0.34; fxDot(glow, ix, iy, w * 0.62, H * 0.56); g.globalAlpha = 1; fxDot(glow, ix, iy, w * 0.37, H * 0.34); fxDot('#ffffff', ix + w * 0.12, iy - H * 0.11, w * 0.13, H * 0.11); }
      if (o.blink > 0.04) { const yy = y - H - 4 + o.blink * H * 1.45; fxFill(c, curve([[x - w - 8, y - H - 12, 1], [x + w + 8, y - H - 12, 1], [x + w + 8, yy - 6], [x, yy + 6], [x - w - 8, yy - 6]])); stroke([[x - w - 4, yy - 6], [x, yy + 6], [x + w + 4, yy - 6]], 6, INK, 0.5); }
      g.restore(); });
    fxBrows(k, h, st, mixC(c, '#3a1c4a', 0.62), { t: 7.5, lift: 6, w: 14 });
    stroke([fxAt(k, -20, 66, 1.08), fxAt(k, -12, 54, 1.08), fxAt(k, -18, 48, 1.08), fxAt(k, -11, 38, 1.08)], 3.6, rgba('#6a4a6a', 0.7), 0.1);
    for (const sd of [-1, 1]) { const p = k.B(sd * 56, -26, 1.02); if (p[2] > 0.1) stroke([[p[0] - 9 * sd, p[1] + 7], [p[0] + 2 * sd, p[1] + 3], [p[0] + 9 * sd, p[1] - 6]], 3.6, rgba('#7a5a7a', 0.6), 0.1); }
  },
  pumpkin(k, h, st) {
    const c = st.color || '#f08a2a', T = fxToned(c, { shade: mixC(mulC(c, 0.8), '#a02a50', 0.3), shade2: mixC(mulC(c, 0.92), '#c04a40', 0.2), rim: mixC(c, '#ffe27a', 0.75) }), s = k.s, lit = st.glow || '#ffe27a', op = h.open || 0, mx = 46 * s, dark = '#8a3418';
    fxForm(k, [curve([[-14, -100], [-20, -136], [-6 + k.sway * 0.2, -158], [14 + k.sway * 0.2, -152], [8, -132], [16, -100]])], st.stem || '#6f8f3a', { sh: 7 });
    fxForm(k, [curve([[10, -110], [40, -134], [74, -126], [60, -112], [72, -98], [40, -100]])], '#5fa04a', { sh: 6 });
    fxForm(k, [curve([[0, -100], [-48, -113], [-96, -86], [-120, -22], [-112, 50], [-72, 96], [-28, 104], [0, 97], [28, 104], [72, 96], [112, 50], [120, -22], [96, -86], [48, -113]])], c, { ...T, sh: 26, rw: 4.6 });
    for (const [a, b] of [[-48, -88], [48, -88], [-4, -22], [-2, 24]]) { const x = a + 14 * s; stroke(Math.abs(a) > 20 ? [[x * 0.8, -103], [x * 1.6, -46], [x * 1.75, 24], [x, 92]] : [[b * 0.5 + 10 * s, -98], [b * 0.8 + 12 * s, -74], [b * 0.7 + 14 * s, -56]], 4.6, rgba(dark, 0.45), 0.05); }
    for (const a of [-1, 1]) stroke([[a * 4 + mx * 0.5, 82], [a * 8 + mx * 0.4, 96]], 4, rgba(dark, 0.45), 0.1);
    const carve = (pts, fill) => { const P = curve(pts); fxLine(P, 12, dark); fxLine(P, 3.4, INK); fxFill(fill, P); return P; };
    fxEyes(k, h, st.eyes, (p, sd, z, o) => { const w = 27 * z ** 0.7, x = p[0], y = p[1] + 2, open = 1 - o.blink, H = 30 * (1 + 0.12 * o.wide) * Math.max(0.08, open);
      if (open < 0.18 || o.happy > 0.3) { const P = [[x - w, y + 8], [x, y + (o.happy > 0.3 ? -10 : 14)], [x + w, y + 8]]; stroke(P, 15, dark, 0.5); stroke(P, 7, lit, 0.4); return; }
      const P = carve([[x - w, y + H * 0.66, 1], [x - w * 0.62, y - H * 0.38], [x, y - H, 1], [x + w * 0.62, y - H * 0.38], [x + w, y + H * 0.66, 1], [x, y + H * 0.86]], lit);
      g.save(); g.clip(P); const ix = x + o.look[0] * w * 0.45, iy = y + o.look[1] * H * 0.3 + H * 0.14; fxDot('#fff6c0', ix, iy, w * 0.66, H * 0.62); fxDot('#4a1c28', ix, iy, w * 0.34, H * 0.4); fxDot('#ffffff', ix + w * 0.14, iy - H * 0.14, w * 0.12, H * 0.12); g.restore(); });
    const n = k.B(0, -17, 1.08); carve([[n[0], n[1] - 10, 1], [n[0] + 11, n[1] + 9, 1], [n[0] - 11, n[1] + 9, 1]], lit);
    const sm = (h.smile || 0) * 14, mw = 56 * Math.cos(h.yaw * D * 0.8), y = 56, o2 = op * 30, M = carve([[mx - mw - 8, y - sm, 1], [mx - mw * 0.5, y + 2 - sm * 0.2], [mx - mw * 0.3, y + 4, 1], [mx - mw * 0.18, y + 13, 1], [mx - mw * 0.02, y + 5, 1], [mx + mw * 0.4, y + 2 - sm * 0.2], [mx + mw + 8, y - sm, 1], [mx + mw * 0.62, y + 17 + o2 * 0.7], [mx + mw * 0.3, y + 22 + o2, 1], [mx + mw * 0.18, y + 13 + o2, 1], [mx + mw * 0.02, y + 24 + o2, 1], [mx - mw * 0.62, y + 17 + o2 * 0.7]], lit);
    g.save(); g.clip(M); fxDot('#fff6c0', mx, y + 20 + o2 * 0.6, mw * 0.7, 10 + o2 * 0.4); g.restore();
    fxBrows(k, h, st, dark, { t: 9, lift: 4, r: 1.08 });
    fxDot('rgba(255,250,210,.55)', 58 + 14 * s, -76, 16, 8, 0.6);
  },
  robot(k, h, st) {
    const c = st.color || '#a8bcd0', scr = st.screen || '#20264a', lit = st.glow || (typeof st.eyes.glow === 'string' ? st.eyes.glow : '#6ff5e0'), dome = st.shape === 'dome', s = k.s, T = { shade: mixC(mulC(c, 0.68), '#3a2a72', 0.3), shade2: mixC(mulC(c, 0.84), '#4a3a82', 0.2), rim: mixC(c, '#fff0c8', 0.7) };
    const ant = [[0, -100], [-2 + k.sway * 0.35, -128], [-6 + k.sway * 0.8, -150]]; stroke(ant, 13, INK, 0.9); stroke(ant, 6.5, mixC(c, '#3a2a62', 0.3), 0.9); fxForm(k, [ell(ant[2][0], ant[2][1] - 6, 15, 15)], st.antenna || '#ff6a5a', { sh: 6 }); fxDot('rgba(255,255,255,.85)', ant[2][0] + 5 * LX, ant[2][1] - 11, 4, 3);
    const ear = sd => { const v = k.B(sd * 98, -4, 1.07), x = clamp(v[0], -112, 112); return ell(x, v[1], 17, 29); };
    for (const sd of [-1, 1]) { const v = k.B(sd * 98, -4, 1); if (v[2] < -0.05 || VW > 0.5) fxForm(k, [ear(sd)], mixC(c, '#3a2a62', 0.18), { ...{}, sh: 7 }); }
    const shell = dome ? [[-100, 62, 1], [-105, -2], [-90, -68], [-52, -104], [0, -116], [52, -104], [90, -68], [105, -2], [100, 62, 1], [60, 88], [0, 94], [-60, 88]] : [[-104, -60], [-90, -96], [-50, -108], [0, -110], [50, -108], [90, -96], [104, -60], [106, 20], [100, 68], [78, 92], [0, 96], [-78, 92], [-100, 68], [-106, 20]];
    const S = curve(shell); form([S], { fill: c, ...T, sh: 22, rw: 4.6, lw: k.h.lw });
    for (const sd of [-1, 1]) { const v = k.B(sd * 98, -4, 1); if (v[2] >= -0.05 && VW <= 0.5 && sd < 0) { fxForm(k, [ear(sd)], mixC(c, '#3a2a62', 0.18), { sh: 7 }); const x = clamp(k.B(sd * 98, -4, 1.07)[0], -112, 112); fxDot(rgba(lit, 0.9), x, k.B(sd * 98, -4, 1.07)[1], 6, 9); } }
    stroke([[-64, -92], [-20, -100], [28, -99]], 6, 'rgba(255,252,236,.65)', 0.05);
    const F = curve(fxQ(k, [[-62, 30], [-30, 37], [0, 38], [30, 37], [62, 30], [66, 2], [62, -34], [34, -45], [0, -47], [-34, -45], [-62, -34], [-66, 2]], 1.06));
    fxLine(F, 16, INK); fxLine(F, 8, mixC(c, '#3a2a62', 0.35)); fxFill(scr, F);
    g.save(); g.clip(F); fxFill('rgba(255,255,255,.08)', curve(fxQ(k, [[10, 44], [44, 40], [-14, -52], [-40, -50]], 1.07)));
    fxEyes(k, h, st.eyes, (p, sd, z, o) => { const w = 16 * z ** 0.6, open = 1 - o.blink, H = 23 * (1 + 0.16 * o.wide) * open, x = p[0] + o.look[0] * 11, y = p[1] + o.look[1] * 8;
      if (open < 0.18 || o.happy > 0.3) { const P = [[x - w - 3, y + 4], [x, y + (o.happy > 0.3 ? -13 : 7)], [x + w + 3, y + 4]]; stroke(P, 9, lit, 0.45); return; }
      g.save(); g.globalAlpha = 0.28; fxDot(lit, x, y, w * 1.5, H * 1.35 + 2); g.restore(); const E = curve([[x - w, y - H * 0.5], [x, y - H], [x + w, y - H * 0.5], [x + w, y + H * 0.5], [x, y + H], [x - w, y + H * 0.5]]); fxFill(lit, E); fxDot('#ffffff', x + w * 0.32, y - H * 0.44, w * 0.28, H * 0.2); }, st.eyes.gap, 0);
    const m = fxAt(k, 0, -28, 1.08), mw = 25 * Math.cos(h.yaw * D), sm = (h.smile || 0) * 9, op = h.open || 0;
    if (op > 0.05) { const M = curve([[m[0] - mw, m[1] - sm * 0.5, 1], [m[0], m[1] - 2], [m[0] + mw, m[1] - sm * 0.5, 1], [m[0] + mw * 0.6, m[1] + 4 + op * 17], [m[0], m[1] + 6 + op * 22], [m[0] - mw * 0.6, m[1] + 4 + op * 17]]); g.globalAlpha = 0.35; fxFill(lit, M); g.globalAlpha = 1; fxLine(M, 6, lit); }
    else stroke([[m[0] - mw, m[1] - sm * 0.5], [m[0] - mw * 0.4, m[1] + sm * 0.3], [m[0] + mw * 0.4, m[1] + sm * 0.3], [m[0] + mw, m[1] - sm * 0.5]], 7.5, lit, 0.45);
    for (const sd of [-1, 1]) { const tl = h.browTilt || 0, up = (h.brow || 0) * 5, L = st.eyes.gap * sd; stroke([fxAt(k, L - 11 * sd, 20 + up + 7 * tl, 1.09), fxAt(k, L, 22 + up, 1.1), fxAt(k, L + 11 * sd, 20 + up - 5 * tl, 1.09)], 6.5, lit, 0.45); }
    g.restore();
    for (const sd of [-1, 1]) { const p = k.B(sd * 40, -55, 1.04); if (p[2] > 0.15) { fxDot(INK, p[0], p[1], 7.6 * p[2], 7.6); fxDot(sd < 0 ? '#ffcf4a' : '#ff6a5a', p[0], p[1], 4.8 * p[2], 4.8); } }
  },
  sack(k, h, st) {
    const c = st.color || '#d3a868', s = k.s, rope = st.rope || '#8a5a34', dk = mixC(mulC(c, 0.45), '#3a1c3c', 0.4);
    const P = curve([HX(-0.1, -1.04), [-70, -100], [-96, -118, 1], [-96, -68], HX(-1.06, -0.1), HX(-0.94, 0.46), [-64 + 20 * s, 86], [-34 + 26 * s, 94], [34 + 26 * s, 94], [64 + 20 * s, 86], HX(0.98, 0.42), HX(1.02 - 0.05 * s, -0.12), [94, -66], [100, -116, 1], [68, -98]]);
    fxForm(k, [P], c, { sh: 24, rw: 4.4 });
    g.save(); g.clip(P); const r = rnd(9); for (let i = 0; i < 46; i++) { const x = -105 + r() * 210, y = -105 + r() * 195; stroke(i & 1 ? [[x - 7, y], [x + 7, y + 1]] : [[x, y - 7], [x + 1, y + 7]], 2.6, rgba(dk, 0.34), 0.3); }
    const q = k.q, pc = [q(-30, 70, 1.05), q(8, 66, 1.05), q(4, 40, 1.05), q(-34, 44, 1.05)].map(p => [p[0], p[1], 1]); fxFill(mixC(c, '#8a5a34', 0.38), curve(pc)); for (let i = 0; i < 4; i++) { const a = pc[i], b = pc[(i + 1) % 4]; for (const u of [0.25, 0.7]) { const x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u), nx = i & 1 ? 8 : 0, ny = i & 1 ? 0 : 8; stroke([[x - nx, y - ny], [x + nx, y + ny]], 3.6, dk, 0.3); } } g.restore();
    fxBlush(k, '#e8603c', 0.5);
    fxEyes(k, h, st.eyes, (p, sd, z, o) => { const ring = ell(p[0], p[1] - 1, 100 * st.eyes.w * z ** 0.85 * 1.26, 100 * st.eyes.h * 1.16); fxFill(mixC(c, '#fff0c8', 0.45), ring); fxEye(st.eyes, [p[0], p[1]], 100 * st.eyes.w * z ** 0.85, 100 * st.eyes.h, o); });
    fxBrows(k, h, st, dk, { t: 6.5, lift: 3 });
    const n = k.B(0, -17, 1.1); fxShape(k, [[n[0] - 12, n[1] - 7, 1], [n[0] + 12, n[1] - 7, 1], [n[0] + 1, n[1] + 12, 1]], '#e8732f', 0.6);
    const m = fxAt(k, 0, -40, 1.02); if ((h.open || 0) > 0.05) mouthOn(m, h, { ...st, lips: null }, h.lw);
    else { const mw = 32 * Math.cos(h.yaw * D * 0.9), sm = (h.smile || 0) * 13, pts = [[m[0] - mw, m[1] - sm * 0.6], [m[0] - mw * 0.4, m[1] + sm * 0.2], [m[0] + mw * 0.4, m[1] + sm * 0.2], [m[0] + mw, m[1] - sm * 0.6]]; stroke(pts, 5.4, INK, 0.5); for (const q2 of sample(pts, 5)) stroke([[q2[0] - 1.5, q2[1] - 8], [q2[0] + 1.5, q2[1] + 8]], 3.6, INK, 0.4); }
    const rp = [[-62 + 22 * s, 84], [-20 + 30 * s, 98], [30 + 30 * s, 98], [66 + 20 * s, 83]]; stroke(rp, 21, INK, 0.85); stroke(rp, 13, rope, 0.85);
    for (const d of [-1, 1]) { const x = 28 * s - 8, t = [[x, 98], [x + d * 16 + k.sway * 0.3, 118], [x + d * 20 + k.sway * 0.5, 136]]; stroke(t, 14, INK, 0.7); stroke(t, 7.5, rope, 0.7); } fxForm(k, [ell(28 * s - 8, 98, 11, 9)], rope, { sh: 4 });
  },
  alien(k, h, st) {
    const c = st.color || '#8fd86a', s = k.s, e = st.eyes, dk = mixC(mulC(c, 0.45), '#104050', 0.3), sk = curve([HX(0, -1.3), HX(-0.84, -1.08), HX(-1.19, -0.45), HX(-1.02, 0.14), [(-0.62 + 0.22 * s) * 100, 58], [(-0.24 + 0.34 * s) * 100, 94], [34 * s, 102], [(0.24 + 0.34 * s) * 100, 94], [(0.66 + 0.22 * s) * 100, 58], HX(1.05 - 0.04 * s, 0.1), HX(1.18 - 0.06 * s, -0.46), HX(0.84, -1.08)]);
    fxForm(k, [sk], c, { sh: 26, rw: 4.6, shade: mixC(mulC(c, 0.72), '#205a6a', 0.3), shade2: mixC(mulC(c, 0.86), '#2a6a70', 0.2), rim: mixC(c, '#ffffd0', 0.7) });
    fxDot('rgba(255,255,240,.5)', 36 + 20 * s, -96, 22, 11, 0.45);
    for (const [x, y, r] of [[-58, -92, 9], [-78, -66, 6], [-38, -108, 5]]) fxDot(rgba(dk, 0.3), x, y, r);
    fxBlush(k, '#e87a8a', 0.4);
    fxEyes(k, h, e, (p, sd, z, o) => { const w = 35 * z ** 0.8, H = 33 * (1 + 0.1 * o.wide), x = p[0], y = p[1] + 3, a = -sd * 0.3, rot = (u, v) => [x + u * Math.cos(a) - v * Math.sin(a), y + u * Math.sin(a) + v * Math.cos(a)];
      const E = curve([rot(-w, -2), rot(-w * 0.55, -H * 0.86), rot(w * 0.55, -H * 0.86), rot(w, -2), rot(w * 0.5, H * 0.8), rot(-w * 0.5, H * 0.8)]);
      if (o.blink > 0.85 || o.happy > 0.3) { const P = [rot(-w, 2), rot(0, o.happy > 0.3 ? -12 : 13), rot(w, 2)]; stroke(P, 8, INK, 0.4); return; }
      fxFill(e.white || '#1c1838', E); g.save(); g.clip(E); const ix = x + o.look[0] * w * 0.4, iy = y + o.look[1] * H * 0.3;
      fxDot(e.c[1], ix, iy + H * 0.14, w * 0.62, H * 0.62); fxDot('#14102a', ix, iy + H * 0.06, w * 0.44, H * 0.46); fxDot('#ffffff', ix + w * 0.28, iy - H * 0.32, w * 0.25, H * 0.2, -0.4); fxDot('rgba(255,255,255,.8)', ix - w * 0.3, iy + H * 0.34, w * 0.11, H * 0.09);
      if (o.blink > 0.04) { const yy = -H - 2 + o.blink * H * 1.7; fxFill(c, curve([rot(-w - 8, -H - 14), rot(w + 8, -H - 14), rot(w + 8, yy - 6), rot(0, yy + 5), rot(-w - 8, yy - 6)])); stroke([rot(-w - 4, yy - 6), rot(0, yy + 5), rot(w + 4, yy - 6)], 5, INK, 0.5); }
      g.restore(); fxLine(E, k.h.lw * 1.4, INK); }, 30, e.y - 3);
    fxBrows(k, h, st, dk, { t: 5.5, lift: 9, w: 11 });
    for (const sd of [-1, 1]) { const n = fxAt(k, sd * 4, -25, 1.1); fxDot(dk, n[0], n[1], 2.6, 3.4); }
    mouthOn(fxAt(k, 0, -45, 1.01), h, { ...st, lips: null, mouth: 0.62 }, h.lw);
  },
  mummy(k, h, st) {
    const c = st.color || '#ece2c6', s = k.s, e = st.eyes, G = e.gap, Y = e.y, ln = mixC(mulC(c, 0.62), '#5a2a5a', 0.3), P = fxSkew(k), q = (l, a) => k.q(l, a, 1.1);
    const tail = [[-86, -20], [-132 + k.sway * 0.5, 6], [-146 + k.sway, 56], [-168 + k.sway * 1.3, 72]].map(p => fxHang(k, p, [-86, -20])); stroke(tail, 30, INK, 0.95); stroke(tail, 21, mulC(c, 0.9), 0.95);
    fxForm(k, [P], c, { sh: 22, rw: 4.4, shade: mixC(mulC(c, 0.72), '#6a3a72', 0.25), shade2: mixC(mulC(c, 0.86), '#7a5a82', 0.18) });
    g.save(); g.clip(P);
    [[[-100, 66], [-30, 56], [40, 60], [100, 74]], [[-100, 34], [-30, 40], [40, 40], [100, 44]], [[-100, -24], [-40, -16], [30, -18], [100, -6]], [[-100, -30], [-30, -48], [40, -50], [100, -34]], [[-100, -52], [-20, -66], [50, -60], [100, -54]]].forEach((L, i) => { const pts = L.map(([l, a]) => q(l, a)); stroke(pts.map(p => [p[0], p[1] + 5]), 9, rgba(ln, 0.45), 0.55); stroke(pts, 4.6, ln, 0.4); });
    stroke([q(-60, 78), q(-10, 56), q(50, 46)], 4.4, ln, 0.3); stroke([q(-86, 10), q(-60, -34), q(-30, -74)], 4.4, ln, 0.3);
    const slot = curve(fxQ(k, [[-100, Y + 18], [-G - 14, Y + 21], [-G + 12, Y + 16], [-2, Y + 2], [-G + 14, Y - 17], [-G - 14, Y - 18], [-100, Y - 10]], 1.06)); fxFill('#3a2448', slot); fxLine(slot, 5, ln);
    g.restore();
    fxEyes(k, h, e, (p, sd, z, o) => { if (sd < 0) { const gl = e.glow || '#ffd24a'; const o2 = { ...o, c1: '#7a3a10', c2: '#e0921c', c3: '#ffe27a' }; fxEye(e.glow ? e : { ...e, white: e.white || '#fff6c8' }, [p[0], p[1]], 100 * e.w * z ** 0.85 * 1.04, 100 * e.h * 0.98, o2); if (o.blink > 0.85) stroke([[p[0] - 100 * e.w * z, p[1] + 6], [p[0], p[1] + 13], [p[0] + 100 * e.w * z, p[1] + 6]], 6, '#ffd24a', 0.3); }
      else { const x = p[0], y = p[1] + 2, w = 16 * z ** 0.5, open = 1 - o.blink; if (open < 0.3 || o.happy > 0.3) stroke([[x - w, y + 3], [x, y + (o.happy > 0.3 ? -7 : 8)], [x + w, y + 3]], 6, INK, 0.4); else { const E = ell(x, y, w, 9 * open + 2); fxFill('#3a2448', E); fxDot('#ffd24a', x + o.look[0] * 5, y + o.look[1] * 3, 5.6, 5.6 * open); fxDot('#fffdf0', x + o.look[0] * 5 + 2, y - 2, 1.8, 1.8 * open); fxLine(E, 3.6, ln); } } });
    fxBrows(k, h, st, mixC(c, '#3a1c4a', 0.7), { t: 7, lift: 2 });
    const m = fxAt(k, 0, -40, 1.02), mw = 33 * Math.cos(h.yaw * D); if ((h.open || 0) > 0.05) mouthOn(m, h, { ...st, lips: null }, h.lw); else { fxFill('#3a2448', curve([[m[0] - mw, m[1] - 3 - (h.smile || 0) * 5, 1], [m[0], m[1] - 1], [m[0] + mw, m[1] - 3 - (h.smile || 0) * 5, 1], [m[0], m[1] + 6 + (h.smile || 0) * 7]])); }
    g.save(); g.clip(P); const over = [q(-104, 46), q(-44, 52), q(20, 57), q(100, 56)]; stroke(over, 20, ln, 0.8); stroke(over, 15, mixC(c, '#fff8e0', 0.35), 0.8); g.restore();
  },
  ghost(k, h, st) {
    const c = st.color || '#eaf2ff', s = k.s, S = k.sway, x = 22 * s;
    const P = curve([HX(0, -1.14), HX(-0.78, -0.92), HX(-1.1, -0.24), HX(-1.07, 0.4), [-112 + S * 0.3, 96], [-146 + S, 146], [-108 + S * 0.8, 150], [-90 + S * 0.7, 172, 1], [-54 + S * 0.4, 146], [x - 20 + S * 0.4, 176, 1], [x + 14, 144], [70 + S * 0.3, 164, 1], [92, 138], [132 + S * 0.4, 134], [106, 90], HX(1.05 - 0.04 * s, 0.36), HX(1.07 - 0.03 * s, -0.26), HX(0.78, -0.92)]);
    fxForm(k, [P], c, { sh: 30, rw: 5, shade: mixC(c, '#7a7ad8', 0.34), shade2: mixC(c, '#8a9ae0', 0.18), rim: '#fff6dc' });
    fxDot('rgba(255,255,255,.8)', 50 + 14 * s, -82, 18, 9, 0.6);
    fxBlush(k, st.blushColor || '#f0749a', 0.6 * (st.blush === undefined ? 1 : st.blush));
    fxEyes(k, h, st.eyes, (p, sd, z, o) => fxEye(st.eyes, [p[0], p[1]], 100 * st.eyes.w * z ** 0.85, 100 * st.eyes.h, { ...o, c1: '#1c1a40', c2: '#3a4a9a', c3: '#8fc0ff' }));
    fxBrows(k, h, st, mixC(c, '#2a2a6a', 0.66), { t: 6, lift: 3 });
    mouthOn(fxAt(k, 0, -38, 1.03), h, { ...st, lips: null }, h.lw);
  },
};
// an animal's head on a person, drawn by the animals' own head code (8-beast.js)
function fxBeast(k, h, st) { if (st.beast && AM_BEASTS[st.beast.type]) return AM_BEASTS[st.beast.type](k, h, st); if (st.beast && (st.beast.trunk || (st.beast.ears || {}).type === 'fan')) return dvElephant(k, h, st);
  const V = st.beast || {}, pal = Object.assign({ coat: C.skin, inner: '#f0b9a6', mark: '#3a2430' }, V.palette), E = Object.assign({}, V.eyes), br = Object.assign({ up: 24, color: pal.mark }, E.brow), z = V.size || 1.07;
  E.brow = Object.assign(br, { up: br.up + ((h.brow || 0) - 0.25) * 7 });
  const HP = Object.assign({}, V, { pal, eyes: Object.assign(E, { c: E.c || st.eyes.c }) }), blink = h.blink || 0;
  // animals are never seen head-on, so facing the camera the muzzle drops and narrows and the eyes move apart, to keep both clear
  if (VW) { const m = Object.assign({ w0: 0.46, w1: 0.34, u0: -0.28, u1: -0.30 }, HP.muzzle); HP.muzzle = Object.assign(m, { w0: m.w0 * (1 - 0.16 * VW), w1: m.w1 * (1 - 0.1 * VW), u0: m.u0 - 0.12 * VW, u1: m.u1 - 0.12 * VW }); Object.assign(E, { lat: (E.lat === undefined ? 8 : E.lat) + 9 * VW, lon: (E.lon === undefined ? 31 : E.lon) + 5 * VW }); br.up -= 3 * VW; }
  const yaw = h.yaw + (V.yaw === undefined ? 10 : V.yaw) * (1 - VW), pitch = h.pitch || 0;
  g.save(); g.scale(z, z);
  beastHead(HP, { yaw, pitch, lw: h.lw / z, blink, squint: (h.happy || 0) * 0.8, jaw: clamp((h.open || 0) * 0.85), tongue: 0, ear: 0, earFar: 0, wide: h.wide || 0, brow: -(h.browTilt || 0), look: h.look || [0.15, 0], sway: (h.sway || 0) * 0.05, happy: 0, t: 0, smile: h.smile, floor: 1e9 });
  if (blink > 0.85 && lum(pal.coat) < 0.34) { const H = headFrame(yaw, pitch), lon = E.lon === undefined ? 31 : E.lon, lat = E.lat === undefined ? 8 : E.lat, w = E.w || 21; for (const sd of [1, -1]) { const d = H.dep(lon * sd, lat); if (d < 0.35) continue; const p = H.q(H.surf(lon * sd, lat, 0.99)), x = w * Math.min(1, d * 1.1) ** 0.8; stroke([[p[0] - x, p[1] + 4], [p[0], p[1] + 12], [p[0] + x, p[1] + 4]], 6, mixC(pal.coat, '#ffe6b4', 0.7), 0.2); } }   // closed eyes still show on a dark coat
  g.restore();
}
// drawHead hands a special head over to this
function fxOther(k, h, st, hat, hatY, part) {
  if (part === 'back') { fxBack(k, h, { ...st, mask: null }); return; }
  if (st.beast || st.kind === 'beast') fxBeast(k, h, st); else (HEADS[st.kind] || HEADS.skull)(k, h, st);
  fxUnderHair(k, st);
  fxTop(k, h, { ...st, mask: st.mask && st.mask.type === 'visorband' ? st.mask : null });
  if (hat && HATS[hat.type]) { g.save(); g.translate(0, hatY); HATS[hat.type](k, hat); g.restore(); }
  fxLast(k, h, st, hat);
}


/* src-human/6-head.js */
// Faces and hair. Drawn round 0,0 with radius 100; every feature sits on a ball, so the head can turn.
const HAIRC = c => ({ fill: c, shade: mixC(mulC(c, 0.55), '#20123a', 0.35), shade2: mixC(mulC(c, 0.62), '#2a1840', 0.30), rim: mixC(c, '#ffb877', lum(c) > 0.7 ? 0.35 : 0.75), line: mixC(mulC(c, 0.5), '#1a1030', 0.4), glint: rgba(mixC(c, '#bfe0f0', 0.5), 0.5) });
const HX = (x, y) => [x * 100, y * 100];
function hairKit(h, st) {
  const B = ball(h.yaw, h.pitch || 0, 100), s = Math.sin(h.yaw * D), sway = h.sway || 0, H = HAIRC(st.color || '#4a2c22'), cl = l => clamp(l, -88 - h.yaw, 88 - h.yaw), q = (l, a, r = 1.08) => { const p = B(cl(l), a, r); return [p[0], p[1]]; };
  const lock = (r, tip, lat, w, k = 0.45, rr = 1.08) => { const S = sway * k, t = q(tip, lat, rr); return curve([q(r - w, 64, 1.1), q(lerp(r - w, tip - w * 0.55, 0.62), lerp(62, lat, 0.62), rr + 0.03), [t[0] + S * 0.5, t[1], 1], q(lerp(r + w, tip + w * 0.75, 0.6), lerp(62, lat, 0.6), rr + 0.03), q(r + w, 64, 1.1)]); };
  const cap = (lat = 40, side = -0.02) => curve([HX(-1.10, side), HX(-1.06, -0.52), HX(-0.66, -1.02), HX(0.02, -1.19), HX(0.68, -1.0), HX(1.05 - 0.03 * s, -0.5), HX(1.05 - 0.07 * s, -0.12), ...[70, 46, 20, -8, -36, -62].map(l => q(l, lat, 1.05))]);
  const side = (l, d, w, len = 93) => { const a = B(cl(l), 34, 1.09), b = B(cl(l + d), -8, 1.11), x = b[0] + sway * 0.35, S = sway * 0.8; len = Math.max(len, b[1] + w * 0.9); return curve([[a[0] - w, a[1]], [x - w * 0.95, b[1]], [x - w * 0.6 + S * 0.6, len * 0.67], [x + w * 0.15 + S, len, 1], [x + w * 0.62 + S * 0.5, len * 0.54], [x + w * 0.7, b[1]], [a[0] + w, a[1] - 4]]); };
  const put = (P, o = {}) => form(P, { fill: H.fill, shade: H.shade, shade2: H.shade2, sh: 18, rim: H.rim, rw: 4.4, lw: h.lw, ...o });
  const glints = P => { g.save(); clipTo(P); for (let i = -5; i <= 5; i++) { const l = i * 13 + 4, a = B(cl(l), 63, 1.12), b = B(cl(l + 2), 50 - (i & 1) * 7, 1.12); stroke([[a[0], a[1]], [(a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2], [b[0], b[1]]], 11, H.glint, 0.05); } g.restore(); };
  const part = list => { for (const [r, t, la] of list) stroke([q(r, 56, 1.1), q((r + t) / 2, 38, 1.11), q(t, la, 1.09)], 3, H.line, 0.05); };
  const curls = (list, seed, n, box4) => { const r = rnd(seed); for (let i = 0; i < n; i++) { const x = lerp(box4[0], box4[1], r()), y = lerp(box4[2], box4[3], r()), k = 5 + r() * 5; stroke([[x - k, y], [x - k * 0.3, y - k], [x + k * 0.8, y - k * 0.4], [x + k * 0.5, y + k * 0.6]], 3.2, x * LX > 10 && y < -40 ? rgba(H.rim, 0.55) : rgba(mixC(H.fill, '#c08a90', 0.4), 0.5), 0.1); } };
  const backMass = (len, wide = 1.17) => { const e = len; return curve([HX(-0.4 - 0.1 * s, -1.15), HX(-1.0, -0.72), HX(-wide - 0.05 * s, 0), HX(-wide - 0.1 * s + sway * 0.004, e * 0.58), [(-1.12 - 0.1 * s) * 100 + sway * 0.95, e * 100, 1], [(-0.72 - 0.1 * s) * 100 + sway * 0.7, e * 88], [-42 + sway * 0.6, e * 102, 1], [10 + sway * 0.4, e * 86], [(0.62 - 0.12 * s) * 100 + sway * 0.6, e * 102, 1], [(0.82 - 0.1 * s) * 100 + sway * 0.7, e * 88], [(1.1 - 0.14 * s) * 100 + sway * 0.95, e * 97, 1], HX(1.13 - 0.12 * s, 0.4), HX(1.13 - 0.05 * s, -0.2), HX(0.92, -0.8), HX(0.35, -1.15)]); };
  return { B, s, H, q, cl, lock, cap, side, put, glints, part, curls, backMass, sway, h, st };
}
const fringeOf = (k, f) => f === 'none' ? [] : f === 'side' ? [k.lock(30, 58, 16, 16), k.lock(16, 40, 22, 17), k.lock(4, 18, 28, 15), k.lock(-14, -38, 20, 16), k.lock(-30, -58, 10, 14)] : f === 'short' ? [k.lock(44, 52, 30, 10), k.lock(26, 34, 26, 11), k.lock(8, 14, 30, 11), k.lock(-10, -8, 26, 11), k.lock(-28, -30, 28, 11), k.lock(-46, -50, 26, 11)] : [k.lock(52, 62, 2, 12), k.lock(34, 47, 13, 13), k.lock(12, 27, 8, 18), k.lock(-10, 2, 18, 11), k.lock(-30, -17, 5, 19), k.lock(-54, -46, 12, 13)];
const PARTL = [[42, 52, 22], [20, 32, 20], [-2, 10, 24], [-22, -9, 20], [-42, -33, 20]];
const cowlick = k => curve([HX(-0.02, -1.12), [-4 + k.sway * 0.5, -140], [18 + k.sway * 1.5, -156, 1], [16 + k.sway * 0.6, -134], HX(0.2, -1.12)]);
const HAIR = {
  bald: {},
  balding: { back(k) { puff([[-92, -34, 22], [-103, -8, 24], [-98, 20, 22], [-80, 40, 18]].map(([x, y, r]) => [x + k.sway * 0.1, y, r]), { fill: k.H.shade, shade: k.H.line, sh: 12, rim: k.H.rim, rw: 4, lw: k.h.lw }); }, front(k) { puff([[-88, -46, 15], [-92, -24, 19], [-94, 0, 18]].map(([x, y, r]) => [x + k.sway * 0.05, y, r]), { fill: k.H.fill, shade: k.H.shade, sh: 10, rim: k.H.rim, rw: 4, lw: k.h.lw }); puff([[97, -34, 9], [99, -20, 10]], { fill: k.H.fill, shade: k.H.shade, sh: 6, rim: k.H.rim, rw: 3, lw: k.h.lw }); } },
  bob: { back(k) { k.put([k.backMass(1.08)], { fill: k.H.shade, shade: k.H.line, shade2: null }); }, front(k) { const P = [k.cap(), k.side(-72, -6, 22), k.side(74, 4, 15), ...fringeOf(k, k.st.fringe)]; if (k.st.cowlick) P.push(cowlick(k)); k.put(P); k.glints(P); k.part(PARTL); } },
  long: { back(k) { k.put([k.backMass(k.st.length || 1.9, 1.2)], { fill: k.H.shade, shade: k.H.line, shade2: null }); }, front(k) { const P = [k.cap(), k.side(-72, -6, 22, 150), k.side(74, 4, 14, 140), ...fringeOf(k, k.st.fringe || 'side')]; k.put(P); k.glints(P); k.part(PARTL); } },
  ponytail: { back(k) { const S = k.sway; g.save(); g.translate(118 * VW, -58 * VW); const P = curve([[-78, -78], [-128, -92], [-168 + S * 0.4, -40], [-172 + S, 30], [-146 + S * 1.6, 92, 1], [-132 + S, 40], [-118 + S * 0.4, -10], [-84, -44]]); k.put([P]); k.put([curve([[-92, -84], [-74, -88], [-70, -52], [-90, -46]])], { fill: k.st.tie || '#e8623f', shade: '#8a2f4a', sh: 7 }); g.restore(); k.put([curve([HX(-0.2, -1.12), HX(-0.98, -0.8), HX(-1.1, -0.1), HX(-0.92, 0.34), HX(-0.3, 0.2)])], { fill: k.H.shade }); }, front(k) { const P = [k.cap(44), k.side(-76, -4, 13, 34), ...fringeOf(k, k.st.fringe || 'side')]; k.put(P); k.glints(P); k.part(PARTL); } },
  bun: { back(k) { g.save(); g.translate(50 * VW, -10 * VW); k.put([[-52, -112, 46], [-74, -98, 34], [-34, -132, 30]].map(([x, y, r]) => { const e = ell(x, y, r, r); e.bb = [x - r, y - r, x + r, y + r]; return e; })); stroke([[-84, -112], [-58, -128], [-30, -112], [-46, -92]], 4, rgba(k.H.line, 0.5), 0.1); g.restore(); k.put([curve([[-100, 24], [-116, -28], [-88, -88], [-10, -112], [70, -92], [104, -30], [92, 20], [0, 30]])], { fill: k.H.shade2, rim: null }); },
    front(k) { const q = k.q; k.put([curve([[-102, 6], [-112, -50], [-70, -104], [2, -120], [72, -100], [104, -46], q(68, 6, 1.04), q(58, 30, 1.04), q(34, 50, 1.06), q(6, 60, 1.06), q(-22, 52, 1.06), q(-50, 32, 1.05), q(-66, 8, 1.04)])]); for (const [a, b] of [[-10, -52], [-2, -34], [6, 14], [14, 40], [20, 58]]) stroke([q(a, 80, 1.14), q(lerp(a, b, 0.5), 70, 1.15), q(b, 60, 1.1)], 4, rgba(k.H.line, 0.5), 0.05); } },
  short: { back(k) { k.put([curve([HX(-0.2, -1.12), HX(-0.95, -0.82), HX(-1.12, -0.2), [-104, 30, 1], [-88, 22], [-80, 50, 1], HX(-0.5, 0.40), HX(0.2, -0.4)])], { fill: k.H.shade, shade2: null }); }, front(k) { const S = k.sway, tuft = (x, y, d, w = 22) => curve([[x - w, y + 22], [x - w * 0.5 + d * 0.3, y - 4], [x + d + S * 0.5, y - 24, 1], [x + w * 0.5, y + 2], [x + w, y + 22]]), P = [k.cap(46, -0.05), ...fringeOf(k, k.st.fringe || 'short'), ...(k.st.cowlick ? [tuft(-60, -96, -30, 30), tuft(-24, -114, -34, 36), tuft(20, -116, 20, 38), tuft(58, -100, 30, 30), curve([[-30, -108], [-26, -140], [-2 + S * 0.5, -160], [34 + S, -158, 1], [16 + S * 0.5, -142], [18, -112]])] : [tuft(-46, -104, -24), tuft(-10, -120, -14), tuft(30, -116, 14), tuft(64, -98, 26)]), k.side(-78, 0, 11, 14)]; k.put(P); k.glints(P); k.part(PARTL.slice(1)); } },
  spiky: { back(k) { HAIR.short.back(k); }, front(k) { const S = k.sway, sp = (a, l, w) => { const c = Math.cos(a * D), n = -Math.sin(a * D); return curve([[c * 92 - n * w, n * 92 + c * w], [c * (96 + l) + S, n * (96 + l), 1], [c * 92 + n * w, n * 92 - c * w]]); }, P = [k.cap(46, -0.05), ...fringeOf(k, k.st.fringe || 'short'), sp(160, 34, 20), sp(138, 44, 22), sp(114, 48, 22), sp(90, 52, 22), sp(66, 48, 22), sp(42, 38, 20)]; k.put(P); k.glints(P); } },
  curly: { back(k) { const P = []; for (let i = 0; i < 9; i++) P.push([-104 + Math.sin(i * 1.7) * 12 + k.sway * i * 0.06, -70 + i * 17, 26 + 4 * Math.sin(i * 2.3)], [92 + Math.sin(i * 2.1) * 8 + k.sway * i * 0.06, -70 + i * 16, 22 + 3 * Math.sin(i * 2.9)]); P.push([0, 0, 96]); puff(P, { fill: k.H.shade, shade: k.H.line, sh: 16, rim: k.H.rim, rw: 4, lw: k.h.lw }); }, front(k) { const P = [[-88, -62, 30], [-62, -96, 32], [-22, -112, 32], [22, -114, 32], [60, -98, 30], [90, -66, 27], [-104, -24, 24], [102, -30, 21], ...[-46, -20, 6, 32, 56].map((l, i) => { const p = k.q(l, 44 + (i & 1) * 5, 1.04); return [p[0], p[1] - 6, 23]; }), [0, -72, 60]]; puff(P, { fill: k.H.fill, shade: k.H.shade, sh: 16, rim: k.H.rim, rw: 5, lw: k.h.lw }); k.curls(0, 7, 24, [-90, 90, -118, -60]); } },
  afro: { back(k) { const P = []; for (let i = 0; i < 17; i++) { const a = (150 + i * 15) * D; P.push([Math.cos(a) * 104 - 6 + k.sway * 0.3, -58 + Math.sin(a) * 96, 44 + 7 * Math.sin(i * 2.4)]); } P.push([-6, -58, 112]); puff(P, { fill: k.H.fill, shade: k.H.shade, shade2: k.H.shade2, sh: 40, rim: k.H.rim, rw: 6, lw: k.h.lw }); const r = rnd(11); for (let i = 0; i < 60; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 128, X = -6 + Math.cos(a) * d, Y = -62 + Math.sin(a) * d * 0.92, n = 5 + r() * 5; stroke([[X - n, Y], [X - n * 0.3, Y - n], [X + n * 0.8, Y - n * 0.4], [X + n * 0.5, Y + n * 0.6]], 3.2, X * LX > 10 && Y < -40 ? rgba(k.H.rim, 0.5) : rgba(mixC(k.H.fill, '#c08a90', 0.4), 0.5), 0.1); } },
    front(k) { const q = k.q; k.put([curve([[-103, 2], [-112, -60], [-70, -112], [0, -128], [72, -110], [104, -50], ...[62, 40, 16, -10, -36, -60].map((l, i) => q(l, 46 + (i % 2) * 4, 1.04)), [-88, -26]])], { rim: null }); } },
};
const HATS = {
  headband(k, w) { const c = fabric(w.color || '#f2b63c'), sm = k.st.style !== 'afro' && k.st.style !== 'curly'; if (sm) { g.save(); g.translate(0, 8); g.scale(0.94, 0.98); } form([curve([[-110, -62], [-106, -84], [-50, -112], [8, -121], [64, -110], [106, -80], [110, -58], [64, -84], [8, -95], [-50, -87]])], { fill: c[0], shade: c[1], sh: 9, rim: c[3], rw: 3, lw: k.h.lw }); if (w.bow !== false) form([curve([[-74, -88], [-100, -110], [-110, -92], [-88, -84], [-108, -68], [-90, -62]].map(p => [LX < 0 && VW > 0.5 ? -p[0] : p[0], p[1]]))], { fill: c[0], shade: c[1], sh: 6, lw: k.h.lw }); if (sm) g.restore(); if (k.st.style === 'afro') puff([[108, -66, 21], [117, -38, 19], [98, -88, 17]], { fill: k.H.fill, shade: k.H.shade, sh: 12, rim: k.H.rim, rw: 5, lw: k.h.lw }); },
  beanie(k, w) { const c = fabric(w.color || '#e86a3a'), b = fabric(w.band || mixC(c[0], '#ffb060', 0.25)); g.save(); g.translate(0, -9); form([curve([[-108, -34], [-110, -84], [-74, -134], [-6, -156], [64, -138], [106, -86], [106, -34], [0, -46]])], { fill: c[0], shade: c[1], shade2: c[2], sh: 24, rim: c[3], rw: 5, lw: k.h.lw }); for (const x of [-66, -36, -4, 30, 62]) stroke([[x * 0.55 - 4, -146 + Math.abs(x) * 0.16], [x * 0.95, -110], [x * 1.08, -68]], 4.4, rgba(c[2], 0.55), 0.1); form([curve([[-114, -26], [-116, -56], [-60, -78], [0, -84], [62, -78], [114, -54], [112, -26], [58, -46], [0, -52], [-58, -46]])], { fill: b[0], shade: b[1], sh: 11, rim: b[3], rw: 4, lw: k.h.lw }); for (let i = -5; i <= 5; i++) stroke([[i * 20, -78 + i * i * 0.9], [i * 20.6, -52 + i * i * 0.85]], 3.4, rgba(b[2], 0.55), 0.2); g.restore(); },
  cap(k, w) { const c = fabric(w.color || '#3f6ea8'), p = fabric(w.peak || w.color || '#3f6ea8'), a = k.q(-46, 36, 1.12), b = k.q(52, 36, 1.12), m = k.q(6, 22, 1.5); form([curve([[-108, -36], [-110, -84], [-72, -128], [-4, -142], [66, -126], [106, -82], [108, -38], [0, -52]])], { fill: c[0], shade: c[1], shade2: c[2], sh: 24, rim: c[3], rw: 5, lw: k.h.lw }); stroke([[-4, -142], [m[0] * 0.5, -100], [m[0] * 0.7, -56]], 4, rgba(c[2], 0.6), 0.2); form([curve([[a[0], a[1] - 8, 1], [(a[0] + b[0]) / 2, a[1] - 24], [b[0], b[1] - 8, 1], [m[0] + 34, m[1] + 6], [m[0], m[1] + 14], [m[0] - 44, m[1] + 4]])], { fill: p[0], shade: p[1], sh: 9, rim: p[3], rw: 4, lw: k.h.lw }); },
  sunhat(k, w) { const c = fabric(w.color || '#e8c27a'), b = fabric(w.band || '#d8433f'); form([curve([[-196, -40], [-120, -84], [0, -98], [120, -86], [190, -44], [120, -34], [0, -46], [-120, -30]])], { fill: c[0], shade: c[1], sh: 14, rim: c[3], rw: 4, lw: k.h.lw }); const d = curve([[-92, -62], [-86, -126], [-40, -156], [30, -158], [80, -128], [92, -66], [0, -84]]); form([d], { fill: c[0], shade: c[1], shade2: c[2], sh: 20, rim: c[3], rw: 4, lw: k.h.lw }); form([curve([[-94, -58], [-92, -84], [0, -104], [90, -88], [94, -62], [0, -80]])], { fill: b[0], shade: b[1], sh: 8, lw: k.h.lw }); },
};
const BEARDS = {
  full(k, H, h) { const s = k.s, a = -100 - 18, q = (l, t, r) => { const p = k.B(clamp(l, a, 92 - h.yaw), t, r); return [p[0], p[1]]; }, sx = 34 * s, o = (h.open || 0) * 12; form([curve([q(-86, 12, 1.03), q(-84, -14, 1.10), [-100, 58], [-106, 84, 1], [-80, 92], [-66, 122, 1], [-40, 120 + o], [sx - 14, 150 + o, 1], [sx + 14, 132 + o], [sx + 40, 146 + o, 1], [68, 116], [92, 112, 1], [96, 78], [108 - 14 * s, 62, 1], q(76, -12, 1.06), q(72, 12, 1.0), q(58, -18, 1.0), q(32, -28, 1.02), q(0, -26, 1.04), q(-32, -28, 1.02), q(-62, -18, 1.0)])], { fill: H.fill, shade: H.shade, shade2: H.shade2, sh: 22, rim: H.rim, rw: 4.4, lw: h.lw }); for (const [x, y, e] of [[-70, 70, 1], [-46, 92, 1], [-8, 108, 0], [26, 104, 0], [58, 88, -1], [78, 62, -1]]) stroke([[x + e * 6, y - 16], [x, y], [x - e * 2, y + 16]], 4.4, rgba(H.line, 0.55), 0.05); },
  stubble(k, H, h, face) { g.save(); g.clip(face); g.fillStyle = rgba(H.fill, 0.28); const q = (l, t) => { const p = k.B(k.cl(l), t, 1); return [p[0], p[1]]; }; g.fill(curve([q(-80, -8), q(-52, -22), q(-22, -27), q(0, -24), q(22, -27), q(52, -22), q(80, -8), [140, 140], [-140, 140]])); g.restore(); },
};
function moustache(k, H, h, big = 1) { const p = k.B(0, -31, 1.12), n = [p[0], p[1]], W = sd => { const z = big * Math.max(0.55, 1 - Math.max(0, sd * k.s) * 0.55); return curve([[n[0], n[1] - 8], [n[0] + sd * 26 * z, n[1] - 9], [n[0] + sd * 50 * z, n[1] + 6], [n[0] + sd * 66 * z, n[1] - 4, 1], [n[0] + sd * 56 * z, n[1] + 21], [n[0] + sd * 28 * z, n[1] + 24], [n[0] + sd * 2, n[1] + 12]]); }; form([W(-1), W(1)], { fill: mixC(H.fill, '#ffc080', 0.15), shade: H.shade, sh: 9, rim: H.rim, rw: 3, lw: h.lw }); }

function mouthOn(m, h, st, lw) {   // smile -1..1, open 0..1, wide, round, teeth
  const rd = h.round || 0, wd = h.wide2 || 0, op = h.open || 0, sm = (h.smile || 0) * 10 * (1 - 0.7 * rd), mw = 100 * (0.17 + 0.09 * Math.max(0, h.smile || 0)) * Math.cos(h.yaw * D * 0.9) * (st.mouth || 1) * (1 + 0.28 * wd - 0.5 * rd), lc = st.lips, ho = op * (1 + 0.35 * rd);
  if (op > 0.05) { const mo = curve([[m[0] - mw, m[1] - sm * 0.6, rd > 0.4 ? 0 : 1], [m[0], m[1] + 1 - 8 * rd * op], [m[0] + mw, m[1] - sm * 0.6, rd > 0.4 ? 0 : 1], [m[0] + mw * 0.66, m[1] + ho * 20], [m[0], m[1] + ho * 30], [m[0] - mw * 0.66, m[1] + ho * 20]]); g.fillStyle = '#7a2540'; g.fill(mo); g.save(); g.clip(mo); g.fillStyle = '#ee7a78'; g.fill(ell(m[0], m[1] + ho * 32, mw * 0.62, ho * 15)); if (op > 0.25 || h.teeth) { g.fillStyle = '#fff4e6'; g.fill(curve([[m[0] - mw, m[1] - 14], [m[0] + mw, m[1] - 14], [m[0] + mw * 0.7, m[1] + 5 * ho + 2 * (h.teeth || 0)], [m[0], m[1] + 9 * ho + 3 * (h.teeth || 0)], [m[0] - mw * 0.7, m[1] + 5 * ho + 2 * (h.teeth || 0)]])); } g.restore(); g.lineJoin = 'round'; g.lineWidth = lc ? 5.5 : 3; g.strokeStyle = lc || INK; g.stroke(mo); if (lc) { g.lineWidth = 2; g.strokeStyle = INK; g.stroke(mo); } }
  else { if (lc) { g.fillStyle = lc; g.fill(curve([[m[0] - mw * 0.8, m[1] - sm * 0.3], [m[0] - 5, m[1] - 5], [m[0], m[1] - 3], [m[0] + 5, m[1] - 5], [m[0] + mw * 0.8, m[1] - sm * 0.3], [m[0], m[1] + 10]])); } stroke([[m[0] - mw, m[1] - sm * 0.55], [m[0] - mw * 0.4, m[1] + sm * 0.18], [m[0] + mw * 0.4, m[1] + sm * 0.18], [m[0] + mw, m[1] - sm * 0.55]], 4.4, INK, 0.2); }
}
// st = skin.face, hr = skin.hair, hat = skin.hat
function drawHead(h, st, hr, hat, part) {
  if (hat) hr = dvPress(hatHair(hr, hat), hat);   // costume hats (6-costume.js) may cover or press the hair
  if (hat && TUCKED[hat.type] && !hr.fringe && !['bob', 'long', 'wavy', 'braid'].includes(hr.style)) hr = Object.assign({}, hr, { fringe: 'none' }); const k = hairKit(h, hr), Hs = HAIR[hr.style] || HAIR.short, B = k.B, s = k.s, P2 = (l, a, r = 1) => { const v = B(l, a, r); return [v[0], v[1]]; }, line = rgba(mixC(C.skinD, '#40101e', 0.3), 0.8);
  // a hat slides down with a bowed head: hair above its band stays inside it
  const hatY = 80 * (Math.sin(42 * D) - Math.sin((42 + clamp(h.pitch || 0, -40, 20 - 14 * VW)) * D)), tuck = fn => { if (hat && hat.type === 'bubble') return hatClip(hat, k, fn); if (!hat || !TUCKED[hat.type] || hat.type !== 'mukut' && !['short', 'curly', 'spiky', 'quiff', 'bob', 'long', 'wavy', 'buzz', 'locs', 'braid', 'ponytail', 'bun', 'chignon', 'bowl', 'topknot', 'sidecut', 'flame', 'drill', 'heroic', 'twintails', 'odango', 'mohawk', 'snakes'].includes(hr.style)) return fn(); g.save(); g.clip(curve([[-260, -84 + hatY, 1], [260, -84 + hatY, 1], [260, 520, 1], [-260, 520, 1]])); fn(); g.restore(); };
  if (part === 'back' && st.heads) dvHeads(h, st, hr, hat);   // more faces beside this one (6-divine.js)
  if (st.kind || st.beast) return fxOther(k, h, st, hat, hatY, part);
  if (part === 'back') { if (Hs.back && (!fxCowl(st) || FX_BEHIND.includes(hr.style))) tuck(() => Hs.back(k)); dvHairBack(k, hr); fxBack(k, h, st); if (hat && HATBACK[hat.type]) { g.save(); g.translate(0, hatY * hatSlide(hat)); HATBACK[hat.type](k, hat, st); g.restore(); } return; }
  const jw = st.jaw, jy = 0.76, ch = st.chin, cw = st.cheek, drop = (h.open || 0) * 4;
  const face = curve([HX(0, -1), HX(-0.72, -0.72), HX(-0.98, -0.08), HX(-cw + 0.05 * s, 0.34), HX(-jw + 0.26 * s, jy - 0.05 * s), [0.34 * s * 100, ch * 100 + drop], HX(jw + 0.24 * s, jy + 0.05 * s), HX(cw + 0.03 * s, 0.36), HX(0.95 - 0.065 * s, 0.02), HX(0.97 - 0.02 * s, -0.28), HX(0.72, -0.72)]);
  const ears = FX_NOEARS.includes(hr.style) || FX_EARS[st.ears] || fxCowl(st) ? [] : [-1, 1].map(sd => ({ v: B(sd * 92, -6, 1.02), sd })).filter(e => e.v[2] > -0.62).map(({ v, sd }) => { const x = clamp(v[0], -90, 90); return { v: [x, v[1]], sd, p: curve([[x - 4 * sd, v[1] - 22], [x + 12 * sd, v[1] - 24], [x + 17 * sd, v[1] - 6], [x + 9 * sd, v[1] + 14], [x + 1 * sd, v[1] + 23], [x - 8 * sd, v[1] + 8]]) }; });
  form([...ears.map(e => e.p), face], { fill: C.skin, shade: C.skinS, sh: 20 + 10 * (1 - Math.abs(s)), rim: C.rim, rw: 4, lw: h.lw });
  for (const { v, sd } of ears) stroke([[v[0] + 10 * sd, v[1] - 14], [v[0] + 2 * sd, v[1] - 9], [v[0] + 5 * sd, v[1] + 3], [v[0] + 1 * sd, v[1] + 11]], 3.4, line, 0.1);
  g.save(); g.clip(face); if (!['bald', 'balding', 'buzz', 'wisp', 'mohawk'].includes(hr.style) || (hat && !HATLIGHT[hat.type])) { g.fillStyle = 'rgba(120,50,80,.28)'; const y = hat && TUCKED[hat.type] ? 34 : ['bun', 'topknot', 'odango', 'queue'].includes(hr.style) ? 44 : ['afro', 'curly'].includes(hr.style) ? 36 : 20, q = l => { const p = B(l, y); return [p[0] - 5 * LX, p[1] + 8]; }; g.fill(curve([[-140, -140], [150, -140], [130, q(60)[1]], q(40), q(18), q(0), q(-20), q(-42), [-130, q(-60)[1]]])); }
  for (const l of [-41, 41]) { const p = B(l, -24); if (p[2] > 0.1) { const c = st.blushColor || (lum(C.skin) > 0.45 ? '#ec605c' : '#e2543c'), gr = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], 30); gr.addColorStop(0, rgba(c, 0.45 * (st.blush === undefined ? 1 : st.blush))); gr.addColorStop(1, rgba(c, 0)); g.fillStyle = gr; g.fillRect(p[0] - 34, p[1] - 34, 68, 68); if (st.freckles) { g.fillStyle = rgba(C.skinD, 0.6); for (const [x, y] of [[-14, -6], [-4, 2], [6, -5], [15, 3], [0, -12]]) g.fill(ell(p[0] + x, p[1] + y, 2.3, 2.1)); } else if (st.cheekLines) for (const d of [-7, 1, 9]) stroke([[p[0] + d + 3, p[1] - 5], [p[0] + d, p[1] + 5]], 2, rgba('#be3e50', 0.4), 0.3); } }
  if (st.vanara) dvMuzzle(k, st); g.restore();
  if (st.wrinkles) { const c = rgba(C.skinD, 0.5); for (const sd of [-1, 1]) { stroke([P2(sd * 46, -10), P2(sd * 52, -14), P2(sd * 56, -20)], 3, c, 0.05); stroke([P2(sd * 20, -30), P2(sd * 25, -38), P2(sd * 23, -45)], 3.6, c, 0.05); } stroke([P2(-14, 34), P2(0, 36), P2(14, 34)], 3, c, 0.05); }
  const BH = st.beard && HAIRC(st.beardColor || hr.color || '#5a3420'); if (st.beard && BEARDS[st.beard]) hatClip(hat, k, () => BEARDS[st.beard](k, BH, h, face));
  fxUnder(k, h, st, face);
  const e = st.eyes, lat = e.y, up = (h.brow || 0) * 8, tl = h.browTilt || 0;
  for (const sd of [-1, 1]) { const L = e.gap * sd, p = B(L, lat, 0.98), z = Math.cos((L + h.yaw) * D); if (p[2] < 0.12) continue;
    g.save(); g.clip(face); fxEye(e, [p[0], p[1]], 100 * e.w * z ** 0.85, 100 * e.h, { side: sd, blink: h.blink || 0, happy: h.happy || 0, wide: h.wide || 0, look: h.look || [0, 0], pupil: 0.5, c1: e.c[0], c2: e.c[1], c3: e.c[2] }); g.restore();
    if (st.lashes) for (const dy of [-4, -11]) { const x = p[0] + sd * 100 * e.w * z * (1.02 - (dy < -5 ? 0.1 : 0)), y = p[1] - 3 + dy + (h.blink || 0) * 14; stroke([[x - sd * 4, y + 2], [x + sd * 6, y - 3], [x + sd * 11, y - 9]], 4.4, INK, 0.05); }
    const b = st.brow, bl = b.y + up, d = b.w; stroke([P2(L - d * sd, bl - 1 + 6 * tl, 1.03), P2(L, bl + 3, 1.04), P2(L + d * sd, bl - 3 - 5 * tl, 1.03)], b.t, b.c, 0.3); }
  fxMarks(k, h, st);
  const n = st.nose, nr = n.size, np = B(0, n.y, 1.1 + nr * 0.006);
  if (FX_BEARD[st.beard] || st.moustache) { if (FX_BEARD[st.beard]) { const m = P2(0, -49, 1.06); mouthOn(m, { ...h, open: Math.max(h.open || 0, 0.16) }, { ...st, lips: null, mouth: 0.9 }, h.lw); } (typeof st.moustache === 'string' ? fxMoustache : moustache)(k, BH || HAIRC(st.beardColor || hr.color || '#5a3420'), h, typeof st.moustache === 'string' ? st.moustache : FX_BEARD[st.beard] ? 1 : 0.8); }
  if (nr) { const x = np[0], y = np[1], c = n.color || mixC(C.skin, '#e2705c', 0.22); form([curve([[x - nr, y - nr * 0.16], [x - nr * 0.5, y - nr * 0.86], [x + nr * 0.6, y - nr * 0.8], [x + nr * 1.05, y + nr * 0.04], [x + nr * 0.6, y + nr * 0.78], [x - nr * 0.6, y + nr * 0.78]])], { fill: c, shade: C.skinS, sh: nr * 0.4, rim: C.rim, rw: 3, lw: nr > 18 ? h.lw * 0.85 : 0 }); if (nr <= 18) stroke([[x - nr * 0.95, y - nr * 0.25], [x - nr * 1.08, y + nr * 0.35], [x - nr * 0.45, y + nr * 0.88], [x + nr * 0.45, y + nr * 0.88], [x + nr * 1.1, y + nr * 0.3], [x + nr * 0.95, y - nr * 0.3]], 4, line, 0.15); g.fillStyle = 'rgba(255,246,230,.8)'; g.fill(ell(x + nr * 0.32 * LX, y - nr * 0.44, nr * 0.24, nr * 0.16, -0.4 * LX)); }
  else { stroke([[np[0] - 7 + 3 * s, np[1] + 6], [np[0] + 1 + 3 * s, np[1] + 9], [np[0] + 7 + 2 * s, np[1] + 4]], 4.4, line); if (n.bridge) stroke([[np[0] - 5 + 9 * s, np[1] - 26], [np[0] + 2 + 9 * s, np[1] - 14]], 3, line, 0.05); g.fillStyle = 'rgba(255,240,214,.8)'; g.fill(ell(np[0] + 2 * LX, np[1] - 2, 3.4, 2.4, -0.4 * LX)); }
  if (!FX_BEARD[st.beard]) mouthOn(P2(0, st.moustache ? -46 : -39 - nr * 0.2), h, st, h.lw);
  fxAtMouth(k, h, st, FX_BEARD[st.beard] ? P2(0, -49, 1.06) : P2(0, st.moustache ? -46 : -39 - nr * 0.2));
  fxUnderHair(k, st);
  if (Hs.front && !fxCowl(st)) tuck(() => Hs.front(k)); if (hr.moon || hr.stream || hr.feather || hr.flowers) dvHair(k, hr, hat); if (st.earrings) for (const sd of Math.abs(h.yaw) < 9 ? [-92, 92] : [-92]) { const v = B(sd, -20, 1.02), x = clamp(v[0], -88, 88) + (sd > 0 ? 2 : 0); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(ell(x - 1, v[1] + 17, 13, 15)); g.lineWidth = 4.6; g.strokeStyle = typeof st.earrings === 'string' ? st.earrings : '#ffcf6b'; g.stroke(ell(x - 1, v[1] + 17, 13, 15)); }
  if (st.glasses) { const c = st.glasses === true ? '#2fb3a4' : st.glasses, w = 37, zz = sd => Math.max(0.35, Math.cos((e.gap * sd + h.yaw) * D)) ** 0.8, a = B(-e.gap, lat, 1.08), b = B(e.gap, lat, 1.08), ka = w * zz(-1), kb = w * zz(1), two = (p, W) => { stroke(p, W + 4.5, INK, 0.9); stroke(p, W, c, 0.9); };
    for (const [p, x] of [[a, ka], [b, kb]]) { const q = ell(p[0], p[1], x, w); g.fillStyle = 'rgba(210,244,250,.18)'; g.fill(q); g.lineWidth = 10.5; g.strokeStyle = INK; g.stroke(q); g.lineWidth = 6; g.strokeStyle = c; g.stroke(q); stroke([[p[0] - x * 0.55, p[1] - 4], [p[0] - x * 0.4, p[1] - 20], [p[0] - x * 0.05, p[1] - 27]], 5, 'rgba(255,255,255,.85)', 0.1); }
    two([[a[0] + ka, a[1] - 5], [(a[0] + ka + b[0] - kb) / 2, a[1] - 11], [b[0] - kb, b[1] - 5]], 5.5); two([[a[0] - ka, a[1] - 5], [(a[0] - ka - 92) / 2, -7], [-92, -8]], 5); }
  fxTop(k, h, st);
  if (hat && HATS[hat.type]) { g.save(); g.translate(0, hatY * hatSlide(hat)); HATS[hat.type](k, hat, st); g.restore(); }
  fxLast(k, h, st, hat);
}


/* src-human/6-india.js */
// More South Asian dress: matted hair, face jewels, forehead marks, the sari's shoulder cloth, a long scarf (dupatta), bangles, a tea kettle.
Object.assign(HAIR, {
  // matted hair: ropes down the back, more of them swept up into a coiled knot with beads
  jata: { back(k) { HAIR.locs.back(k); },
    front(k) { const q = k.q, S = k.sway * 0.35, x = VW * 14 - 14, st = k.st, lw = { lw: k.h.lw * 0.85 };
      k.put([curve([HX(-1.04, 0.36), HX(-1.13, 0), HX(-1.09, -0.5), HX(-0.7, -1.0), HX(0, -1.16), HX(0.7, -0.98), HX(1.03, -0.46), HX(1.03, -0.10), q(72, 14, 1.05), q(60, 40, 1.05), q(34, 54, 1.05), q(4, 58, 1.05), q(-28, 55, 1.05), q(-52, 42, 1.05), q(-68, 16, 1.04), HX(-0.84, 0.30)])]);
      const ends = [[-70, 14], [-52, 40], [-32, 53], [-10, 58], [14, 58], [36, 53], [56, 41], [70, 16]];
      ends.map(([l, a], i) => [l, a, i]).sort((u, v) => Math.abs(v[0]) - Math.abs(u[0])).forEach(([l, a, i]) => { const p = q(l, a, 1.07), m = q(l * 0.80, Math.max(a + 14, 66), 1.17); rope(k, [p, m, [x + l * 0.30, -118]], 13, 11, i & 1 ? k.H.shade : k.H.fill, lw); });
      const coil = (y, w, h, d) => { const P = ell(x + S * d, y, w, h); k.put([P], { sh: 12, ...lw }); g.save(); g.clip(P); for (let i = -3; i <= 3; i++) stroke([[x + S * d + i * w * 0.34 - 9, y - h], [x + S * d + i * w * 0.34 + 3, y], [x + S * d + i * w * 0.34 + 13, y + h]], 4, rgba(k.H.line, 0.6), 0.1); g.restore(); };
      coil(-132, 60, 25, 0.3); coil(-166, 48, 23, 0.7); coil(-195, 33, 19, 1.1);
      const c = st.tie || '#7a3b22'; for (let i = -5; i <= 5; i++) { const u = i / 5, X0 = x + u * 56, Y0 = -116 + 9 * (1 - u * u); fxDot(INK, X0, Y0, 8.8); fxDot(c, X0, Y0, 6.4); fxDot('rgba(255,235,205,.75)', X0 + 1.8 * LX, Y0 - 2, 1.7); } } },
});
// on the forehead and nose: a bindi, a jewel hung in the parting, a nose ring
function indiaFace(k, h, st) {
  const z = Math.max(0.6, Math.cos(h.yaw * D));
  if (st.bindi) { const [x, y] = fxAt(k, 0, 31, 1.05); fxDot(typeof st.bindi === 'string' ? st.bindi : '#c8242f', x, y, 7.6 * z, 7.8); fxDot('rgba(255,255,255,.55)', x + 2 * LX, y - 2.4, 1.8); }
  if (st.tikka) { const c = typeof st.tikka === 'string' ? st.tikka : '#e0405a', P = [84, 70, 56, 47].map(a => fxAt(k, 0, a, 1.15)), [x, y] = fxAt(k, 0, 42, 1.13); stroke(P, 9, INK, 0.95); stroke(P, 5, '#f2c14e', 0.95); fxShape(k, [[x, y - 17, 1], [x + 14 * z, y - 2], [x, y + 17], [x - 14 * z, y - 2]], '#f2c14e', 0.7); fxDot(c, x, y, 7 * z, 7.4); fxDot('#ffffff', x + 2.4 * LX, y - 3, 2.2); }
  if (st.nosering) { const [x, y] = fxAt(k, 8.5, -18, 1.10); g.lineWidth = 7; g.strokeStyle = INK; const e = ell(x, y + 5, 7.5, 8.5); g.stroke(e); g.lineWidth = 3.6; g.strokeStyle = typeof st.nosering === 'string' ? st.nosering : '#ffcf5a'; g.stroke(e); }
}
// forehead marks: three lines (tilak) with an optional dot, or a tall U with a line in it (naam)
function indiaMark(k, st) {
  const p = st.paint, c = p.color || '#c8352b';
  if (p.type === 'naam') { stroke(fxQ(k, [[-9, 58], [-8.5, 36], [-4, 26], [0, 24], [4, 26], [8.5, 36], [9, 58]], 1.02), 6.6, c, 0.85); stroke(fxQ(k, [[0, 57], [0, 45], [0, 33]], 1.02), 6, p.dot || '#c8242f', 0.7); return; }
  sagePaint(k, st); if (p.dot) { const [x, y] = fxAt(k, 0, 43, 1.02); fxDot(p.dot, x, y, 8.6 * Math.max(0.6, Math.cos(k.h.yaw * D)), 9.4); }
}
function indiaWear(X, wear, d) {
  const { S, T, legs, arms, flow } = X, { q, pt, px, ring, E, inflate, onLeg, onArm, armD, armR, len2, bodyLen } = d, o = v => typeof v === 'string' ? { color: v } : v === true ? {} : v, out = {};
  const sa = o(wear.sari), du = o(wear.dupatta), ba = o(wear.bangles), sc = sa && fabric(sa.color || '#c8324a'), st = sa && fabric(sa.trim || '#f2b63c'), dc = du && fabric(du.color || '#f2b63c'), dt = du && fabric(du.trim || mixC(dc[0], '#fff2dc', 0.6));
  const lim = 152 - 56 * VW, R = (u, a, pad = 0.02) => pt(X.ring(u, Math.min(a, lim) * D, pad) || T(u, 0, S.waist.w + S.waist.r)), w = S.rib.w;
  // cloth over a shoulder that hangs down behind: m = 1 near side, -1 far side
  const tail = (m, c, t, long, z0, z1) => { const b = T(1.04, -0.02, 0), H = S.sh * 0.84 * long, row = (k, z) => pt([b[0] - S.rib.r * (0.35 + 0.8 * Math.sin(Math.min(1, k * 1.6) * Math.PI / 2)) - 0.05 * S.h * k - flow * 0.55 * Math.pow(k, 1.6) + 0.014 * Math.cos(z * 9 + k * 3) * k, Math.max(0.04, b[1] - H * k + 0.10 * Math.abs(flow) * k * k), m * S.shW * lerp(z0, z1, z) * lerp(0.9, 1.12, k)]), K = [0, 0.25, 0.5, 0.75, 1];
    const P = curve([...K.map((k, i) => [...row(k, 1), i % 4 ? 0 : 1]), row(1.012, 0.5), ...K.slice().reverse().map((k, i) => [...row(k, 0), i % 4 ? 0 : 1])]); cloth([P], c, { sh: 0.03 }); g.save(); g.clip(P); for (const z of [0.3, 0.65]) stroke([0.1, 0.4, 0.7, 0.9].map(k => row(k, z)), 3.4 * q, rgba(c[2], 0.65), 0.2); for (const [k, v] of [[0.95, 15], [0.875, 5]]) stroke([row(k, -0.1), row(k + 0.008, 0.5), row(k, 1.1)], v * q, t[0], 1); stroke([row(0.915, -0.1), row(0.922, 0.5), row(0.915, 1.1)], 2.4 * q, rgba(t[2], 0.8), 1); g.restore(); };
  // a zone of cloth lying on the trunk: up and lo are its edges, both left to right along the cloth
  const lay = (up, lo, c, t, folds, pad = 0.008) => { const n = up.length - 1, cor = (P, i) => i === 0 || i === P.length - 1 ? [...P[i], 1] : P[i], zone = curve([...up.map((_, i) => cor(up, i)), ...lo.map((_, i) => cor(lo, i)).reverse()]); g.save(); g.clip(zone); const B = inflate(pad); cloth(B, c, { sh: 0.05, rw: 5 }); clipTo(B);
    for (const v of folds) stroke(up.map((p, i) => [lerp(p[0], lo[i][0], v), lerp(p[1], lo[i][1], v)]), 3.4 * q, rgba(c[2], 0.65), 0.05); for (const e of [up, lo]) stroke(e, 26 * q, t[0], 0.9); for (const [a, b] of [[up, lo], [lo, up]]) stroke(a.map((p, i) => { const l = Math.hypot(b[i][0] - p[0], b[i][1] - p[1]) || 1, v = Math.min(0.4, 17 * q / l); return [lerp(p[0], b[i][0], v), lerp(p[1], b[i][1], v)]; }), 3 * q, rgba(t[2], 0.9), 0.4); g.restore();
    g.save(); clipTo(inflate(pad + 0.002)); stroke(up, LW() * 1.05, INK, 0.8); stroke(lo, LW() * 1.05, INK, 0.8); g.restore(); };
  const sari = () => { const f = S.shW, up = [pt(T(1.20, -0.01, -f * 0.36)), pt(T(1.04, 0.05, -f * 0.30)), E(0.90, -f * 0.02, 0.02), E(0.76, w * 0.60, 0.02), R(0.62, 58), R(0.55, 84), R(0.53, 112), R(0.55, 152)], lo = [pt(T(1.25, 0, -f * 1.45)), pt(T(0.78, 0.02, -f * 1.5)), E(0.50, -w * 1.15, 0.02), E(0.24, -w * 0.45, 0.02), R(0.10, 48), R(0.06, 84), R(0.06, 112), R(0.08, 152)]; lay(up, lo, sc, st, [0.22, 0.40, 0.58, 0.76]); };
  const scarf2 = () => { const f = S.shW, z = [1, 0.96, 0.5, 0, -0.5, -0.96, -1], hi = [1.24, 1.03, 0.84, 0.74, 0.84, 1.03, 1.24], lw = [1.24, 0.92, 0.66, 0.54, 0.66, 0.92, 1.24], up = z.map((m, i) => i % 6 === 0 ? pt(T(hi[i], -0.02, m * f * 0.52)) : i === 1 || i === 5 ? pt(T(hi[i], 0.05, m * f * 0.52)) : E(hi[i], m * f * 0.62, 0.02)), lo = z.map((m, i) => i % 6 === 0 ? pt(T(lw[i], -0.02, m * f * 1.35)) : i === 1 || i === 5 ? E(lw[i], m * f * 0.98, 0.02) : E(lw[i], m * f * 1.05, 0.02)); lay(up, lo, dc, dt, [0.35, 0.65], 0.012); };
  out.back = () => { if (sa) tail(-1, sc, st, 0.62, 0.30, 1.42); if (du) for (const m of [-1, 1]) tail(m, dc, dt, 0.60, 0.42, 1.25); };
  // where the sari goes over the far shoulder it covers the top of the sleeve
  out.shoulder = (i, a) => { if (!sa || i !== 1) return; const c = VW < 0.5 ? fabric(mulC(sc[0], 0.9)) : sc, far = VW < 0.5 ? fabric(mulC(st[0], 0.9)) : st, P = clothShoulder(X, S, T, a, i, sc, 0.40, [0.066 * S.armT, 0.066 * S.armT]), dv = sub(a.el, a.sh), n = nrm(cross(dv, VIEWD)), rim = u => { const e = at3(a.sh, a.el, u); return [pt(add(e, n, 0.1 * S.armT)), pt(add(add(e, VIEWD, 0.06), nrm(dv), 0.016)), pt(add(e, n, -0.1 * S.armT))]; };
    g.save(); clipTo(P); stroke(rim(0.375), 16 * q, far[0], 0.9); stroke(rim(0.315), 2.6 * q, rgba(far[2], 0.9), 0.9); g.restore(); stroke([pt(T(1.07, 0.03, -S.shW * 0.74)), pt(add(at3(a.sh, a.el, 0.05), [0.02, 0, 0])), pt(at3(a.sh, a.el, 0.20))], 3.2 * q, rgba(c[2], 0.7), 0.05); };
  out.wrist = (i, a) => { if (!ba || Math.abs(dot(nrm(armD(a, 1.5)), VIEWD)) > 0.52) return; const C1 = fabric(ba.color || '#f2b63c'), C2 = fabric(ba.trim || '#c8242f'); [1.86, 1.79, 1.72, 1.65].forEach((u, j) => band(onArm(a, u), armD(a, 1.5), 0.0058 * q, armR(u) + 0.007, j & 1 ? C2 : C1, { sh: 0.005, rw: 2 })); };
  // the pleats of a sari, tucked in at the waist
  out.pleats = () => { if (!sa || !wear.legs || wear.legs.type !== 'skirt' || wear.legs.seat) return; const e = Math.min(len2, 1.9) - 0.13, m = at3(onLeg(legs[0], e), onLeg(legs[1], e), 0.5), a = pt(X.front(0.04, 0.01, 0.01)), f = S.rH * 0.95 * (1 - 0.75 * VW), b = pt([m[0] + f - flow * 0.12, m[1], 0]); g.save(); clipTo([d.hull(0, 0.05 * (1 + (wear.legs.wide || 0)) * S.h, Math.min(len2, 1.9) - (wear.legs.hem ? 0.13 : 0))]); for (const v of [-1.5, -0.5, 0.5, 1.5]) stroke([[a[0] + v * 7 * q, a[1] + 8], [lerp(a[0], b[0], 0.5) + v * 15 * q, lerp(a[1], b[1], 0.5)], [b[0] + v * 24 * q, b[1]]], 3.6 * q, rgba(sc[2], 0.75), 0.05); g.restore(); };
  out.over = () => { if (sa) { out.pleats(); sari(); } if (du) scarf2(); };
  if (du) X.ontop = scarf2;
  return out;
}


/* src-human/6-joint.js */
// Shoulders. The arm grows out of the trunk: no outline runs round its top, only a crease comes up from the armpit and fades.
// Two cases: skin on skin or cloth on the same cloth (joined), and an arm that comes out of an armhole of another colour (hole).
// clip to what lies outside a shape, one closed piece at a time (pieces that overlap would open holes in a single even-odd clip)
const outside = P => P.d.split('Z').forEach(s => { if (s) g.clip({ d: HUGE + s + 'Z' }, 'evenodd'); });
const jointHang = a => { const s = pt(a.sh), e = pt(a.el), L = Math.hypot(e[0] - s[0], e[1] - s[1]) || 1; return clamp((e[1] - s[1]) / L * 1.6); };
// the slope from the side of the neck to the round of each shoulder; r = radius there
const shoulderSlope = (S, T, arms, r) => arms.map((a, i) => { const s = i ? -1 : 1, z = clamp(S.h / 1.7, 0.5, 1.15); return sw([R4(T(1.075, -0.012, s * S.shW * 0.18), 0.036 * z), R4(T(1.035, -0.008, s * S.shW * 0.58), lerp(0.036 * z, r, 0.66)), R4(at3(a.sh, T(0.97, 0, s * S.shW), 0.5), r * 0.98)], 12); });
// Draws a sleeve or a bare arm as part of the trunk. all = its shapes, low = the same without the shoulder, r = [radius at shoulder, at mid arm],
// trunk = shapes it joins, paint = { fill, shade(paths), rim }
function joined(a, i, all, low, r, trunk, paint, to = 2) {
  const s0 = pt(a.sh), e0 = pt(a.el), L = Math.hypot(e0[0] - s0[0], e0[1] - s0[1]) || 1, dx = (e0[0] - s0[0]) / L, dy = (e0[1] - s0[1]) / L, R = r[0] * 1.75 * cam.s, hang = jointHang(a), U = Math.min(lerp(0.24, 0.40, hang), to * 0.6), end = [lerp(s0[0], e0[0], U), lerp(s0[1], e0[1], U)];
  const J = poly([[s0[0] - dx * R - dy * R, s0[1] - dy * R + dx * R], [s0[0] - dx * R + dy * R, s0[1] - dy * R - dx * R], [end[0] + dy * R, end[1] - dx * R], [end[0] - dy * R, end[1] + dx * R]]), line = { fill: paint.fill, lw: LW(), sh: 0 };
  g.save(); g.clip({ d: HUGE + J }, 'evenodd'); form(all, line); g.restore();
  g.save(); trunk.forEach(outside); form(all, line); g.restore();
  form(all, { fill: paint.fill, lw: 0, sh: 0 }); if (paint.details) paint.details();
  const inner = (i === 1) !== (LX < 0), rim = () => form(all, { fill: 'rgba(0,0,0,0)', lw: 0, sh: 0, rim: paint.rim, rw: (paint.rw || 3.4) * WEIGHT });   // inner: the side toward the trunk is the shaded one
  const taper = inner || hang < 0.45;   // a raised arm is shaded underneath, where it meets the trunk
  g.save(); if (taper) clipTo(all); else { const o = LX < 0 ? -1 : 1, x0 = s0[0] + o * r[0] * 0.2 * cam.s, x1 = s0[0] + o * R * 1.6; g.clip({ d: HUGE + poly([[x0, s0[1] - R * 1.6], [x1, s0[1] - R * 1.6], [x1, Math.max(end[1], s0[1] + R)], [x0, Math.max(end[1], s0[1] + R)]]) }, 'evenodd'); }
  if (paint.details) { form(all, { fill: paint.fill, lw: 0, sh: 0 }); paint.details(); }   // skin shade multiplies, so it needs the skin inside the same clip
  paint.shade(taper ? low : all); g.restore(); if (inner) rim(); else { g.save(); g.clip({ d: HUGE + J }, 'evenodd'); rim(); g.restore(); }
  const edge = armEdge(a, r);
  if (hang > 0.25) { g.save(); clipTo(trunk); stroke([edge(U + 0.10, 1.0), edge(U, 1.0), edge(0.26, 0.95), edge(0.10, 0.72)], LW() * 1.5, INK, 0); g.restore(); }
}
let JOINT_MID = [0, 0, 0];
// which side of the arm faces the trunk on screen, and a point on that edge (k = share of the radius)
const armEdge = (a, r) => { const s0 = pt(a.sh), e0 = pt(a.el), L = Math.hypot(e0[0] - s0[0], e0[1] - s0[1]) || 1, dx = (e0[0] - s0[0]) / L, dy = (e0[1] - s0[1]) / L, c = pt(JOINT_MID), sd = (c[0] - s0[0]) * -dy + (c[1] - s0[1]) * dx > 0 ? 1 : -1; return (u, k) => { const q = lerp(r[0], r[1], clamp(u / 0.5)) * k * cam.s * sd; return [lerp(s0[0], e0[0], u) - dy * q, lerp(s0[1], e0[1], u) + dx * q]; }; };
// the shaded part of a joined arm starts as a point at the crease and widens down the arm. R(u) = the arm's radius at u
function shadeTop(a, R) { const d = sub(a.el, a.sh), n = nrm(cross(d, VIEWD)), m = pt(JOINT_MID), p = pj(a.sh), q = pj(add(a.sh, n, 0.1)), s = (q[0] - p[0]) * (m[0] - p[0]) + (q[1] - p[1]) * (m[1] - p[1]) > 0 ? 1 : -1;
  return sw([[0.06, 0.04], [0.24, 0.16], [0.42, 0.42], [0.60, 0.80], [0.78, 1], [1, 1]].map(([u, k]) => { const v = u, r = R(v); return R4(add(at3(a.sh, a.el, v), n, s * r * (1 - k)), r * k); }), 22); }
// The armhole seen from the front: whatever fn draws is hidden behind the edge of the garment, and the edge is drawn as a seam.
function armhole(X, S, T, i, a, r, fn) {
  if (VW < 0.5) return fn(); JOINT_MID = T(0.55, 0, 0);
  const s = i ? -1 : 1, w = S.shW, h = jointHang(a), E = armEdge(a, r)(lerp(0.02, 0.40, h), 1.02), IN = pt(T(0.9, 0, 0)), o = p => [lerp(p[0], IN[0], 0.62), p[1]], top = pt(T(1.13, 0, s * w * 0.90));
  const hung = [pt(T(1.02, 0.02, s * w * 0.86)), pt(X.front(0.92, s * w * 0.83, 0.004))]; hung.push([lerp(hung[1][0], E[0], 0.35), lerp(hung[1][1], E[1], 0.6)]);
  const P = [top, ...hung.map((p, j) => { const u = (j + 1) / 4, k = Math.sin(u * Math.PI) * 0.010 * cam.s * Math.sign(IN[0] - top[0]), q = [lerp(top[0], E[0], u) + k, lerp(top[1], E[1], u)]; return [lerp(q[0], p[0], h), lerp(q[1], p[1], h)]; }), E], low = E[1] + 0.05 * cam.s * (1 - h);
  g.save(); g.clip({ d: HUGE + curve([...P.map((p, j) => j === 0 || j === 4 ? [...p, 1] : p), [E[0], low, 1], [o(E)[0], low, 1], [...o(top), 1]]).d }, 'evenodd'); fn(); g.restore();
  const c = pt(a.wr), e = pt(a.el), sx = Math.sign(IN[0] - top[0]); if ((c[0] - E[0]) * sx > -0.10 * S.h * cam.s || (e[0] - E[0]) * sx > 0) { g.save(); clipTo([foreArm(S, a, 0.75, 0.02 * S.h)]); fn(); g.restore(); }   // a forearm or hand in front of the chest
  g.save(); clipTo(X.torso(true)); stroke(P, LW() * 1.3, INK, 0.6); g.restore();
}
// ---------- skin
function bareTorso(X, S, T, arms) { JOINT_MID = T(0.55, 0, 0); return [...X.torso(), ...shoulderSlope(S, T, arms, 0.050 * S.armT)]; }
// collar bones and the lower edge of the chest, in soft lines
function bareChestLines(X, S, T) { const c = rgba(C.skinD, 0.55), w = S.rib.w, q = Math.pow(S.h, 0.8), k = LW() * 0.95; g.save(); clipTo(X.torso());
  for (const s of [1, -1]) { stroke([pt(X.front(1.0, s * 0.022 * q, 0.004)), pt(X.front(0.985, s * S.shW * 0.42, 0.004)), pt(X.front(1.01, s * S.shW * 0.80, 0.004))], k, c, 0.05);
    stroke([pt(X.front(0.70, s * w * 1.55, 0.004)), pt(X.front(0.61, s * w * 1.05, 0.004)), pt(X.front(0.60, s * w * 0.55, 0.004)), pt(X.front(0.635, s * w * 0.12, 0.004))], k * 1.1, c, 0.05); }
  g.restore(); }
function bareArm(a, i, B) {
  const t = B.arm, z = Math.sqrt(t), F = handFrame(a.hel || a.el, a.wr, i, { turn: a.hand.turn + (a.turn || 0), flex: a.hand.flex, dev: a.dev || 0 }), hd = hand3(F, a.hand, B.hand), at = L => sw(L.map(([u, r]) => R4(at3(a.sh, a.el, u), r * t)), 18);
  const fore = sw([R4(a.el, 0.037 * t), R4(at3(a.el, a.wr, 0.26), 0.041 * t), R4(at3(a.el, a.wr, 0.7), 0.030 * z), R4(a.wr, 0.0245 * z)], 16), up = [[0.46, 0.0455], [0.66, 0.0455], [0.88, 0.038], [1, 0.037]];
  joined(a, i, [at([[0, 0.050], [0.24, 0.0535], ...up]), fore, ...hd.all], [shadeTop(a, u => (u < 0.24 ? 0.0535 : u < 0.66 ? 0.0455 : 0.038) * t), fore, ...hd.all], [0.0535 * t, 0.0455 * t], B.bare, { fill: C.skin, details: () => hd.details(), shade: P => tint(P, 0.020), rim: C.rim });
  return F;
}
// ---------- sleeves: r = the sleeve's radii, to = its length, c = its cloth, trunk = the garment it is sewn to
function joinedSleeve(a, i, P, r, to, c, trunk) {
  const low = [shadeTop(a, u => lerp(r[0], r[1], clamp(u * 2)) * (to > 1 ? 1 - Math.max(0, u - 0.5) * 2 * (1 - r[2] / r[1]) : 1.05)), ...(to > 1 ? P.slice(1) : [])];
  joined(a, i, P, low, r, trunk, { fill: c[0], shade: Q => form(Q, { fill: 'rgba(0,0,0,0)', shade: c[1], shade2: c[2], sh: 0.04 * cam.s, lw: 0 }), rim: c[3], rw: 4.6 }, to);
}
// cloth thrown over the far shoulder (a sari, a sage's wrap): it lies on the arm down to `to` and runs into the cloth on the chest without a line
function clothShoulder(X, S, T, a, i, c, to, r0) {
  const r = [r0[0], r0[1], r0[1], r0[1]], z = clamp(S.h / 1.7, 0.5, 1.15), on = sw([R4(T(1.062, -0.008, -S.shW * 0.40), 0.036 * z), R4(T(1.035, -0.008, -S.shW * 0.62), lerp(0.036 * z, r[0], 0.7)), R4(at3(a.sh, T(0.97, 0, -S.shW), 0.5), r[0])], 12), P = [...sleeveP(a, r, to), on];
  if (VW < 0.5) cloth(P, fabric(mulC(c[0], 0.9)), { sh: 0.03 }); else { JOINT_MID = T(0.55, 0, 0); joinedSleeve(a, i, P, r, to, c, [...X.torso(true), ...shoulderSlope(S, T, X.arms, r[0])]); }
  return P;
}
// the arm from u of the upper arm to the finger tips, with m to spare
const foreArm = (S, a, u, m) => { const t = 0.045 * S.armT + m; return sw([R4(at3(a.sh, a.el, u), t), R4(a.el, t), R4(a.wr, t), R4(add(a.wr, nrm(sub(a.wr, a.el)), 0.09 * S.h), 0.06 * S.h)], 14); };
// Things that lie on top of the shoulders (a fur collar, the short cape of a hood) are painted again after the arms, so the arms come out from under them.
// near: only where they cross the top of an arm ('wide': over shoulder armour). A hand or forearm that is held up in front stays in front.
function overShoulders(S, arms, near, fn) {
  g.save(); const m = 0.012 * S.h;
  if (near) { const r = near === 'wide' ? 0.17 * S.h : 0.054 * S.armT + 2 * m; clipTo(arms.map(a => sw([R4(a.sh, r), R4(at3(a.sh, a.el, 0.6), r)], 8))); }
  for (const a of arms) if (a.wr[1] > a.sh[1] - 0.10 * S.h) outside(foreArm(S, a, 0.62, m));
  for (const a of arms) if (a.hel && !a.laid) outside(sw([R4(a.wr, 0.045 * S.h), R4(add(a.wr, [0.01, 0.19 * S.h, 0]), 0.045 * S.h)], 10));   // pressed palms
  fn(); g.restore();
}


/* src-human/6-sage.js */
// South Asian dress: a high bun with loose hair behind, a forehead mark, a cloth over one shoulder, a pleated dhoti, prayer beads.
Object.assign(HAIR, {
  sage: { back(k) { HAIR.wavy.back({ ...k, H: { ...k.H, shade: mixC(k.H.fill, k.H.shade, 0.42), line: k.H.shade } }); },
    front(k) { const q = k.q, S = k.sway * 0.35, x = VW * 20 - 20, P = [curve([HX(-1.04, 0.42), HX(-1.13, 0.02), HX(-1.09, -0.5), HX(-0.7, -1.0), HX(0, -1.16), HX(0.7, -0.98), HX(1.03, -0.46), HX(1.03, -0.12), q(72, 12, 1.05), q(62, 38, 1.05), q(38, 55, 1.05), q(8, 60, 1.05), q(-24, 57, 1.05), q(-50, 44, 1.05), q(-66, 18, 1.04), q(-76, -14, 1.04), HX(-0.84, 0.36)])];
      k.put(P); g.save(); clipTo(P); for (const l of [-62, -40, -18, 6, 28, 50]) stroke([q(l, l < -50 ? 26 : 50, 1.08), q(l * 0.72, 68, 1.12), [x + l * 0.35, -112]], 3.6, rgba(k.H.line, 0.5), 0.05); g.restore();
      const b = curve([[x - 34, -112], [x - 50 + S * 0.4, -142], [x - 38 + S, -176], [x + S, -190], [x + 38 + S, -176], [x + 50 + S * 0.4, -142], [x + 34, -112]]); k.put([b], { sh: 14 });
      g.save(); g.clip(b); for (const [a, c, d] of [[[-40, -136], [-6, -166], [40, -160]], [[-30, -120], [4, -146], [46, -138]], [[-26, -170], [2, -183], [28, -178]]]) stroke([a, c, d].map(([u, v]) => [x + u + S * 0.7, v]), 3.8, rgba(k.H.line, 0.55), 0.05); g.restore();
      const c = k.st.tie || '#7a3b22'; for (let i = -4; i <= 4; i++) { const u = i / 4, X0 = x + u * 41, Y0 = -114 + 9 * (1 - u * u); fxDot(INK, X0, Y0, 8.6); fxDot(c, X0, Y0, 6.2); fxDot('rgba(255,235,205,.75)', X0 + 1.8 * LX, Y0 - 2, 1.7); } } },
});
// three lines across the forehead (a tilak), with a round mark between the brows if asked for
function sagePaint(k, st) { const c = st.paint.color || '#c8352b'; for (const v of [35.5, 43, 50.5]) stroke(fxQ(k, [[-17, v], [-6, v + 0.8], [6, v + 0.8], [17, v]], 1.02), 6.4, c, 0.75); }

// d = what outfit() knows about the body
function sageWear(X, wear, d) {
  const { S, T, legs } = X, { q, pt, px, ring, E, inflate, onLeg, onArm, armD, armR, dot_, flow, trousers } = d, o = v => typeof v === 'string' ? { color: v } : v === true ? {} : v;
  const dr = o(wear.drape), bd = o(wear.beads), dh = wear.legs && wear.legs.type === 'dhoti' ? wear.legs : null, dc = dr && fabric(dr.color || '#e8722a'), hc = dh && fabric(dh.color || '#e8722a');
  const bead = (p, r) => { const c = bd.color || '#7a3b22'; dot_(p, r, c, 2.2); g.fillStyle = 'rgba(255,235,205,.7)'; g.fill(ell(p[0] + 1.6 * LX, p[1] - 1.8, 1.5, 1.5)); };
  const lim = 152 - 56 * VW, R = (u, a, pad = 0.02) => { const v = X.ring(u, Math.min(a, lim) * D, pad); return pt(v || T(u, 0, S.waist.w + S.waist.r)); };
  const out = {};
  // beads round a limb, seen from the front half
  out.limb = (i, a) => { if (!bd) return; const G0 = (u, r, n) => { const p = onArm(a, u), dv = nrm(armD(a, u)), side = nrm(cross(dv, VIEWD)), f = nrm(cross(side, dv)), rr = armR(u) + 0.004; for (let j = 0; j <= n; j++) { const t = lerp(-1.12, 1.12, j / n); bead(pt(add(add(add(p, side, rr * Math.sin(t)), f, rr * Math.cos(t)), dv, 0.012 * Math.cos(t))), r); } };
    if (Math.abs(dot(nrm(armD(a, 0.5)), VIEWD)) < 0.8 && bd.arms !== false && !(i && dr)) G0(0.52, 4.6, 8);
    if (Math.abs(dot(nrm(armD(a, 1.5)), VIEWD)) < 0.8 && bd.wrists !== false) { G0(1.74, 4.2, 6); G0(1.82, 4.2, 6); } };
  out.neck = () => { if (!bd || bd.neck === false) return; g.save(); clipTo(inflate(0.030)); for (const [low, w] of [[0.50, 0.105]]) for (let j = -11; j <= 11; j++) { const t = j / 11; if (VW < 0.5 && t < -0.28) continue; const p = pj(X.front(low + (1.0 - low) * Math.pow(Math.abs(t), 1.9), Math.sin(t * 1.45) * w * q * (1 + 0.5 * S.w) , 0.022)); if (p[2] > -0.03) bead(p, 5.4); } g.restore(); };
  // the shoulder cloth: over the far shoulder, across the chest, knotted at the near hip
  const cloth2 = () => {
    const w = S.rib.w, up = [pt(T(1.17, -0.01, -S.shW * 0.34)), pt(T(1.03, 0.055, -S.shW * 0.30)), E(0.86, -S.shW * 0.10, 0.02), E(0.66, w * 0.55, 0.02), R(0.47, 58), R(0.38, 84), R(0.42, 112), R(0.55, 152)],
      lo = [R(0.24, 152), R(0.14, 112), R(0.12, 84), R(0.17, 54), E(0.30, -w * 0.15, 0.02), E(0.52, -w * 1.05, 0.02), pt(T(0.68, 0.02, -S.shW * 1.6)), pt(T(1.25, 0, -S.shW * 1.45))], zone = curve([...up.map((p, i) => i === 0 || i === 7 ? [...p, 1] : p), ...lo.map((p, i) => i === 0 || i === 7 ? [...p, 1] : p)]);
    g.save(); g.clip(zone); cloth(inflate(0.008), dc, { sh: 0.05, rw: 5 }); clipTo(inflate(0.008)); if (dr.pattern) pelt(inflate(0.008), dr.pattern, dr.trim);
    for (const v of [0.24, 0.46, 0.66, 0.84]) stroke([1, 2, 3, 4, 5].map(i => { const a = up[i], b = lo[7 - i - (i > 4 ? 0 : 0)] || lo[0]; return [lerp(a[0], b[0], v), lerp(a[1], b[1], v)]; }), 3.8 * q, rgba(dc[2], 0.7), 0.05);
    stroke([1, 2, 3, 4].map(i => [lerp(up[i][0], lo[7 - i][0], 0.35), lerp(up[i][1], lo[7 - i][1], 0.35)]), 6 * q, rgba(dc[3], 0.55), 0.05); g.restore();
    g.save(); clipTo(inflate(0.010)); stroke(up, LW() * 1.05, INK, 0.7); stroke(lo.slice(0, 7), LW() * 1.05, INK, 0.7); g.restore();
    const k = R(0.25, 74, 0.03), z = px(0.034 * q); for (const [dx, L] of [[-0.028, 0.15], [0.022, 0.11]]) { const e = [k[0] + px(dx - flow * 0.08), k[1] + px(L * q)]; cloth([curve([[k[0] - z * 0.4, k[1], 1], [k[0] + z * 0.4, k[1], 1], [e[0] + z * 0.75, e[1], 1], [e[0] - z * 0.75, e[1] + 6 * q, 1]])], dc, { sh: 0.012 }); }
    cloth([ell(k[0], k[1], z * 0.95, z * 0.85, -0.2)], dc, { sh: 0.014 }); stroke([[k[0] - z * 0.4, k[1] - z * 0.3], [k[0], k[1]], [k[0] + z * 0.45, k[1] - z * 0.1]], 3 * q, rgba(dc[2], 0.8), 0.1); };
  out.shoulder = (i, a) => { if (!dr || i !== 1) return; const c = VW < 0.5 ? fabric(mulC(dc[0], 0.9)) : dc; const CS = clothShoulder(X, S, T, a, i, dc, 0.34, [0.058 * S.armT, 0.054 * S.armT]); if (dr.pattern) pelt(CS, dr.pattern, dr.trim); for (const u of [0.35, 0.75]) stroke([pt(T(1.08, 0.03, -S.shW * lerp(0.6, 0.95, u))), pt(add(at3(a.sh, a.el, 0.06), [0.03 * u, 0, 0])), pt(at3(a.sh, a.el, 0.14 * u + 0.10))], 3.2 * q, rgba(c[2], 0.7), 0.05); };
  // the dhoti: soft hanging folds, a rolled waist and the pleats that fall between the legs
  const pleats = () => { const c0 = T(0.10, S.rH * 0.95, 0), m = at3(onLeg(legs[0], 1.35), onLeg(legs[1], 1.35), 0.5), f = S.rH * 0.95 * (1 - 0.6 * VW), a = pt(X.front(0.06, 0, 0.02)), b = pt([lerp(m[0], c0[0], 0.35) + f * 0.55 - flow * 0.10, Math.max(m[1], 0.10), 0]), w0 = px(0.045 * q), w1 = px(0.074 * q), mid = [lerp(a[0], b[0], 0.5) + px(0.02), lerp(a[1], b[1], 0.5)];
    const PP = [curve([[a[0] - w0, a[1], 1], [a[0] + w0, a[1], 1], [mid[0] + w1 * 0.9, mid[1]], [b[0] + w1, b[1] - w1 * 0.5], [b[0] + w1 * 0.4, b[1] + w1 * 0.35], [b[0] - w1 * 0.4, b[1] + w1 * 0.30], [b[0] - w1, b[1] - w1 * 0.5], [mid[0] - w1 * 0.9, mid[1]]])]; cloth(PP, hc, { sh: 0.022 }); if (PELT[wear.legs.pattern]) pelt(PP, wear.legs.pattern, wear.legs.trim);
    for (const v of [-0.42, 0.02, 0.45]) stroke([[a[0] + w0 * v, a[1] + 4], [mid[0] + w1 * v * 0.95, mid[1]], [b[0] + w1 * v, b[1] - w1 * 0.1]], 3.4 * q, rgba(hc[2], 0.75), 0.05); };
  out.folds = i => { if (!dh) return; const l = legs[i], s = i ? -1 : 1, col = rgba((i && VW < 0.5 ? fabric(mulC(hc[0], 0.88)) : hc)[2], 0.62), A = trousers(i), v = (x, y) => [x * (1 - VW), y, -s * x * VW]; g.save(); clipTo(A);
    // each fold hangs from the outer side and curves down toward the pleats
    for (const [u, y0, y1, w] of [[0.30, 0.075, -0.06, 0.6], [0.62, 0.070, -0.055, 0.8], [0.92, 0.060, -0.045, 0.9], [1.20, 0.055, -0.030, 0.8], [1.46, 0.045, -0.020, 0.6]]) { const p = onLeg(l, u), r = S.rH * 0.95; stroke([pt(add(p, v(-r * 1.05, y0 * q))), pt(add(p, v(-r * 0.35, (y0 * 0.15 + y1 * 0.6) * q))), pt(add(p, v(r * w * 0.6, y1 * 0.7 * q)))], 3.8 * q, col, 0.04); }
    g.restore(); };
  // everything of the dhoti above its rolled waist is hidden: the body starts there
  // under a long shirt only the part below the shirt's hem shows
  const shirt = dh && wear.top && wear.top.length > 0.2 ? wear.top : null;
  out.body = draw => { if (!dh) return draw(); if (shirt) { draw(); g.save(); { const y = pt(at3(onLeg(legs[0], shirt.length), onLeg(legs[1], shirt.length), 0.5))[1] - 40 * q; g.clip({ d: `M-2000 ${F1(y)}H2000V2000H-2000Z` }); } outside(d.hull(0, 0.035 * (1 + (shirt.flare || 0)) * S.h, shirt.length, 0.012)); out.folds(0); if (VW >= 0.5) out.folds(1); pleats(); g.restore(); return; } const HP = [].concat(X.hips()); g.save(); X.torso().forEach(outside); form(HP, { fill: C.skin, lw: LW(), sh: 0 }); g.restore(); g.fillStyle = C.skin; for (const P of HP) g.fill(P); const W = ring(0.10, 0.03), n = W.length - 1, u0 = pt(T(0.10, 0, 0)), u1 = pt(T(0.80, 0, 0)), U = [u1[0] - u0[0], u1[1] - u0[1]], ul = Math.hypot(...U) || 1, m = W[0][0] < W[n][0] ? 1 : -1, sd = [-U[1] / ul * 50 * m, U[0] / ul * 50 * m]; g.save(); g.clip({ d: HUGE + d.poly([...W, [W[n][0] + sd[0], W[n][1] + sd[1]], [W[n][0] + sd[0] + U[0], W[n][1] + sd[1] + U[1]], [W[0][0] - sd[0] + U[0], W[0][1] - sd[1] + U[1]], [W[0][0] - sd[0], W[0][1] - sd[1]]]) }, 'evenodd'); if (VW < 0.5) pleats(); draw(); g.restore(); };
  out.waist = () => { if (!dh || shirt) return; out.folds(0); if (VW >= 0.5) { out.folds(1); pleats(); } const out2 = P => { const n = P.length - 1, m = P[0][0] < P[n][0] ? 1 : -1; return [[P[0][0] - 60 * m, P[0][1]], ...P, [P[n][0] + 60 * m, P[n][1]]]; }, hi = out2(ring(0.150, 0.012)), lo = out2(ring(0.062, 0.012)); g.save(); g.clip({ d: d.poly([...hi, ...lo.slice().reverse()]) }); const W = inflate(0.016); cloth(W, hc, { sh: 0.05, rw: 5 }); clipTo(W);
    stroke(hi.map((p, i) => [lerp(p[0], lo[i][0], 0.55), lerp(p[1], lo[i][1], 0.55)]), 4 * q, rgba(hc[2], 0.6), 0.9); g.restore(); g.save(); clipTo(inflate(0.020)); for (const P of [hi, lo]) stroke(P, LW() * 1.15, INK, 0.95); g.restore(); };
  out.over = () => { if (dr) cloth2(); out.neck(); };
  return out;
}


/* src-human/6-wardrobe.js */
// More hair and hats. Same drawing space as 6-head.js: head radius 100 round 0,0, the face looks toward +x.
const blobs = (list, o) => puff(list, o), rope = (k, pts, r0, r1, c, o = {}) => k.put([tube(sample(pts, 12).map((p, i) => [p[0], p[1], lerp(r0, r1, i / 12)]), 30)], { fill: c || k.H.fill, sh: r0 * 0.7, ...o });
const plait = (k, pts, r, tie) => { const P = sample(pts, 9), n = P.length; for (let i = n - 1; i >= 0; i--) { const p = P[i], a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)], t = Math.atan2(b[1] - a[1], b[0] - a[0]), z = r * (1 - 0.35 * i / n); k.put([ell(p[0] + Math.cos(t + 1.57) * z * 0.28 * (i & 1 ? 1 : -1), p[1] + Math.sin(t + 1.57) * z * 0.28 * (i & 1 ? 1 : -1), z * 1.05, z * 0.78, t + (i & 1 ? 0.6 : -0.6))].map((e, _, l) => (e.bb = [p[0] - z * 1.4, p[1] - z * 1.4, p[0] + z * 1.4, p[1] + z * 1.4], e)), { sh: 7, rw: 2.6 }); }
  const e = P[n - 1], z = r * 0.62; k.put([curve([[e[0] - z * 0.7, e[1] + 2], [e[0] - z * 1.1, e[1] + z * 1.6], [e[0] + k.sway * 0.1, e[1] + z * 2.6, 1], [e[0] + z * 1.1, e[1] + z * 1.6], [e[0] + z * 0.7, e[1] + 2]])], { sh: 6 }); const c = fabric(tie || '#e8623f'); form([ell(e[0], e[1] + 3, z * 0.95, z * 0.55)], { fill: c[0], shade: c[1], sh: 4, lw: k.h.lw }); };
const headBack = (k, low = 0.34) => k.put([curve([HX(-0.2, -1.12), HX(-0.98, -0.8), HX(-1.1, -0.1), HX(-0.92, low), HX(-0.3, low - 0.14)])], { fill: k.H.shade });
Object.assign(HAIR, {
  pigtails: { tail(k, sd) { const b = k.B(sd * 96, 4, 1.08), x = clamp(b[0], -108, 104), y = b[1] + 14, S = k.sway, o = sd < 0 ? -1 : 1, P = curve([[x, y - 16], [x + o * 34 + S * 0.3, y - 6], [x + o * 48 + S * 0.7, y + 46], [x + o * 30 + S * 1.2, y + 104, 1], [x + o * 4 + S * 0.8, y + 58], [x - o * 8 + S * 0.2, y + 14]]); k.put([P]); const c = fabric(k.st.tie || '#e8623f'); form([ell(x + o * 5, y - 6, 13, 17, o * 0.5)], { fill: c[0], shade: c[1], sh: 5, lw: k.h.lw }); },
    back(k) { headBack(k); HAIR.pigtails.tail(k, 1); if (VW > 0.5) HAIR.pigtails.tail(k, -1); }, front(k) { const P = [k.cap(44), k.side(-76, -4, 11, 22), ...fringeOf(k, k.st.fringe || 'full')]; k.put(P); k.glints(P); k.part(PARTL); if (VW <= 0.5) HAIR.pigtails.tail(k, -1); } },
  highpony: { back(k) { const S = k.sway, side = [[-62, -112], [-88, -164], [-150 + S * 0.3, -172], [-186 + S * 0.7, -112], [-176 + S * 1.1, -34, 1], [-146 + S * 0.8, -66], [-124 + S * 0.4, -104], [-92, -96]], top = [[24, -110], [44, -158], [70 + S * 0.3, -186], [30 + S * 0.4, -208], [-24 + S * 0.4, -214], [-66 + S * 0.3, -188], [-42, -158], [-20, -110]]; k.put([curve(side.map((p, i) => [lerp(p[0], top[i][0], VW), lerp(p[1], top[i][1], VW), VW > 0.5 ? 0 : p[2] || 0]))]); headBack(k); },
    front(k) { const P = [k.cap(44), k.side(-76, -4, 11, 18), ...fringeOf(k, k.st.fringe || 'full')]; k.put(P); k.glints(P); k.part(PARTL); const c = fabric(k.st.tie || '#e8623f'), v = VW * 71; form([ell(-70 + v, lerp(-112, -120, VW), 24, 15, -0.75 + VW * 0.75)], { fill: c[0], shade: c[1], sh: 7, lw: k.h.lw }); } },
  braid: { back(k) { k.put([k.backMass(0.72, 1.12)], { fill: k.H.shade, shade: k.H.line, shade2: null }); }, front(k) { const P = [k.cap(), k.side(-74, -6, 17, 30), k.side(74, 4, 12, 26), ...fringeOf(k, k.st.fringe || 'side')], S = k.sway, v = VW * 6, L = (k.st.length || 1.9) * 100; k.put(P); k.glints(P); k.part(PARTL); plait(k, [[-88 + v, 40], [-100 + v + S * 0.25, 86], [-86 + v + S * 0.6, 86 + (L - 60) * 0.5], [-74 + v + S, L + 20]], 25, k.st.tie); } },
  wavy: { back(k) { const L = (k.st.length || 1.8) * 100, S = k.sway, P = [HX(-0.35, -1.16), HX(-1.02, -0.78)], n = 5; for (let i = 0; i <= n; i++) P.push([-124 - (i & 1 ? 0 : 20) + S * i / n, lerp(-20, L * 0.92, i / n)]); P.push([-92 + S, L + 14, 1], [-58 + S * 0.9, L * 0.9], [-24 + S * 0.8, L + 6, 1], [8 + S * 0.7, L * 0.88], [44 + S * 0.7, L + 2, 1], [78 + S * 0.8, L * 0.86]); for (let i = n - 1; i >= 0; i--) P.push([100 + (i & 1 ? 0 : 15) + S * i / n * 0.9, lerp(-20, L * 0.86, i / n)]); P.push(HX(0.9, -0.8), HX(0.35, -1.16)); k.put([curve(P)], { fill: k.H.shade, shade: k.H.line, shade2: null }); },
    front(k) { const L = Math.min(170, (k.st.length || 1.8) * 88), S = k.sway * 0.7, w = (l, d) => { const a = k.B(k.cl(l), 34, 1.09), x = a[0]; return curve([[x - 20, a[1]], [x - 34 * d, -6], [x - 16 * d + S * 0.4, 44], [x - 38 * d + S * 0.7, 94], [x - 18 * d + S, L, 1], [x + 4 * d + S * 0.8, 92], [x + 14 * d + S * 0.4, 48], [x + 2, 2], [x + 20, a[1] - 4]]); }, P = [k.cap(), w(-70, 1), w(76, -0.6), ...fringeOf(k, k.st.fringe || 'side')]; k.put(P); k.glints(P); k.part(PARTL); } },
  locs: { back(k) { const L = (k.st.length || 1.5) * 100, S = k.sway; k.put([k.backMass(0.5, 1.1)], { fill: k.H.shade2, shade2: null }); for (let i = 0; i < 9; i++) { const x = lerp(-112, 92, i / 8), l = L * (0.92 + 0.10 * Math.sin(i * 2.3)); rope(k, [[x * 0.92, -20], [x * 1.04 + S * 0.3, l * 0.45], [x + S, l]], 12, 9, i & 1 ? k.H.shade : k.H.shade2); if (i % 3 === 0) { const c = fabric(k.st.tie || '#f2b63c'); form([ell(x + S * 0.85, l * 0.86, 12, 7)], { fill: c[0], shade: c[1], sh: 3, lw: k.h.lw * 0.8 }); } } },
    front(k) { const S = k.sway, L = (k.st.length || 1.5) * 92; k.put([k.cap(48)]); for (const [l, e] of [[-34, -70], [-14, -76], [8, 74], [28, 78]]) { const a = k.q(l * 0.3 - 2, 84, 1.12), m = k.q(l * 1.5, 52, 1.14), z = k.B(k.cl(e), 18, 1.10); rope(k, [[a[0], a[1]], [m[0], m[1]], [z[0], z[1]]], 13, 12); } for (const [l, d] of [[-70, 0], [-80, -12]]) { const a = k.B(k.cl(l), 22, 1.09); rope(k, [[a[0], a[1] - 10], [a[0] - 6 + d + S * 0.35, 40], [a[0] - 2 + d + S * 0.9, L - d]], 13, 10); const c = fabric(k.st.tie || '#f2b63c'); form([ell(a[0] - 2 + d + S * 0.75, L * 0.80, 13, 8)], { fill: c[0], shade: c[1], sh: 3, lw: k.h.lw * 0.8 }); } } },
  buzz: { front(k) { const q = k.q; k.put([curve([[-103, 6], [-109, -48], [-70, -102], [0, -115], [70, -100], [102, -48], ...[[68, 14], [58, 36], [36, 46], [8, 50], [-22, 47], [-46, 38], [-60, 14], [-70, -6]].map(([l, a]) => { const p = q(l, a, 1.025); return [p[0], p[1]]; })])], { sh: 14 }); } },
  wisp: { front(k) { const S = k.sway, P = curve([[-104, -30], [-92, -72], [-50, -104], [6, -113], [58, -98], [92, -66], [60, -84], [6, -97], [-48, -88]]); g.save(); g.globalAlpha = 0.75; g.fillStyle = k.H.fill; g.fill(P); g.restore(); k.put([curve([[-12, -106], [-22, -136], [2 + S * 0.6, -164], [36 + S, -156], [38 + S, -132, 1], [20 + S * 0.6, -142], [8 + S * 0.3, -128], [16, -106]])], { sh: 6 }); } },
  quiff: { back(k) { HAIR.short.back(k); }, front(k) { const S = k.sway, q = k.q, P = [k.cap(56, -0.05), k.side(-78, 0, 11, 8), curve([q(-52, 40, 1.05), [-96, -62], [-66, -120], [-8, -150], [58 + S * 0.4, -172], [122 + S, -158], [138 + S * 1.2, -122, 1], [112 + S * 0.5, -104], q(58, 40, 1.08), q(34, 50, 1.10), q(8, 54, 1.10), q(-22, 50, 1.08)])]; k.put(P); for (const u of [0, 1, 2, 3]) stroke([[-52 + u * 22, -84 + u * 2], [-6 + u * 22 + S * 0.3, -122 + u * 6], [62 + u * 16 + S * 0.7, -146 + u * 10]], 4.4, u & 1 ? k.H.glint : rgba(k.H.line, 0.45), 0.05); } },
  chignon: { back(k) { const v = VW * 96; blobs([[-112 + v, 26, 40], [-90 + v, 46, 30], [-116 + v, -4, 28]].map(([x, y, r]) => [x + k.sway * 0.05, y, r]), { fill: k.H.fill, shade: k.H.shade, sh: 14, rim: k.H.rim, rw: 4, lw: k.h.lw }); if (VW < 0.7) stroke([[-138 + v, 24], [-114 + v, 6], [-92 + v, 26], [-108 + v, 42]], 4, rgba(k.H.line, 0.5), 0.1); headBack(k, 0.3); },
    front(k) { HAIR.bun.front(k); const S = k.sway * 0.1; k.put([curve([[-60, -100], [-20, -134], [44 + S, -130], [92, -92], [98, -58, 1], [56, -88], [6, -98], [-44, -88]])], { sh: 12 }); } },
});
// a knitted or cloth cap that hides the hairline; everything here is drawn over the hair
const part2 = (P, c, k, o = {}) => form([curve(P)], { fill: c[0], shade: c[1], shade2: c[2], sh: 18, rim: c[3], rw: 4.4, lw: k.h.lw, ...o });
Object.assign(HATS, {
  chef(k, w) { const c = fabric(w.color || '#fbf6ea'), b = fabric(w.band || c[0]); puff([[-66, -176, 40], [-24, -204, 46], [30, -204, 46], [74, -178, 40], [4, -168, 62], [-46, -146, 34], [56, -146, 34]], { fill: c[0], shade: c[1], shade2: c[2], sh: 26, rim: c[3], rw: 5, lw: k.h.lw }); for (const x of [-40, 2, 44]) stroke([[x * 1.2, -178], [x * 1.05, -150], [x, -126]], 4, rgba(c[2], 0.5), 0.05); part2([[-104, -40, 1], [-98, -84], [-90, -132, 1], [0, -146], [90, -130, 1], [100, -82], [106, -40, 1], [56, -56], [0, -62], [-56, -56]], b, k); },
  peaked(k, w) { const c = fabric(w.color || '#22355c'), b = fabric(w.band || '#f2c14e'), p = fabric(w.peak || '#151a2c'), a = k.q(-48, 34, 1.12), z = k.q(54, 34, 1.12), m = k.q(6, 18, 1.42); m[1] = Math.min(m[1], lerp(-14, -40, VW)); part2([[-112, -84], [-138, -122], [-92, -158], [0, -172], [92, -158], [136, -120], [110, -82], [0, -98]], c, k); part2([[-108, -34, 1], [-112, -88, 1], [0, -106], [112, -86, 1], [108, -34, 1], [0, -56]], c, k); part2([[-108, -44, 1], [-110, -66, 1], [0, -84], [110, -64, 1], [108, -42, 1], [0, -62]], b, k, { sh: 7 }); part2([[a[0], a[1] - 8, 1], [(a[0] + z[0]) / 2, a[1] - 24], [z[0], z[1] - 8, 1], [m[0] + 40, m[1] + 6], [m[0], m[1] + 15], [m[0] - 50, m[1] + 4]], p, k, { sh: 12, rim: '#8fb0d8' }); const e = k.q(4, 62, 1.24); form([ell(e[0], e[1] - 4, 15, 17)], { fill: '#ffcf6b', shade: '#c07a2c', sh: 6, lw: k.h.lw }); },
  beret(k, w) { const c = fabric(w.color || '#7a2f52'), v = LX < 0 && VW > 0.5 ? -1 : 1; g.save(); g.scale(v, 1); part2([[-108, -48], [-152, -92], [-118, -146], [-24, -166], [66, -148], [112, -92], [106, -54], [40, -78], [-40, -80]], c, k, { sh: 24 }); part2([[-110, -36], [-112, -62], [-40, -92], [40, -92], [108, -66], [108, -44], [40, -72], [-40, -72]], fabric(w.band || mulC(c[0], 0.8)), k, { sh: 8 }); stroke([[-24, -164], [-28, -178], [-20, -188]], 9, INK, 0.7); g.restore(); },
  flatcap(k, w) { const c = fabric(w.color || '#8a6a48'), a = k.q(-44, 34, 1.12), z = k.q(50, 34, 1.12), m = k.q(6, 26, 1.38); part2([[-112, -40], [-122, -86], [-76, -130], [10, -138], [88, -112], [122, -66], [104, -52], [40, -74], [-44, -70]], c, k, { sh: 24 }); stroke([[-92, -112], [-20, -106], [60, -92], [108, -66]], 4, rgba(c[2], 0.55), 0.05); part2([[a[0], a[1] - 8, 1], [(a[0] + z[0]) / 2, a[1] - 22], [z[0], z[1] - 8, 1], [m[0] + 34, m[1] + 4], [m[0], m[1] + 10], [m[0] - 44, m[1] + 2]], fabric(mulC(c[0], 0.9)), k, { sh: 10 }); },
  widehat(k, w) { const c = fabric(w.color || '#b99ad6'), b = fabric(w.band || '#5a2a5c'); part2([[-214, -28], [-150, -84], [0, -104], [150, -88], [212, -38], [150, -26], [0, -44], [-150, -16]], c, k, { sh: 16 }); part2([[-88, -66], [-84, -118], [-50, -138], [0, -132], [50, -140], [84, -120], [88, -68], [0, -86]], c, k, { sh: 20 }); part2([[-90, -60], [-88, -88], [0, -108], [88, -90], [90, -62], [0, -82]], b, k, { sh: 8 }); if (w.feather) { const f = fabric(w.feather), S = k.sway * 0.4, v = LX < 0 && VW > 0.5 ? -1 : 1; g.save(); g.scale(v, 1); part2([[-52, -84, 1], [-70, -140], [-110 + S, -186], [-168 + S * 1.6, -196, 1], [-150 + S * 1.4, -158], [-112 + S, -122], [-72, -86]], f, k, { sh: 10 }); stroke([[-56, -86], [-88 + S * 0.5, -136], [-150 + S * 1.4, -184]], 3.6, rgba(f[2], 0.7), 0.1); g.restore(); } },
  headphones(k, w) { const c = fabric(w.color || '#e8623f'), b = fabric(w.band || '#2a2438'), big = k.st.style === 'afro' || k.st.style === 'curly' ? 1.25 : 1, P = [[-88, -20], [-100 * big, -78 * big], [-50, -128 * big], [8, -138 * big], [66, -124 * big], [104 * big, -74 * big], [96, -20]]; stroke(P, 25, INK, 0.96); stroke(P, 17, b[0], 0.96); for (const sd of [1, -1]) { const e = k.B(sd * 94, -4, 1.06); if (sd > 0 && VW < 0.4) continue; const x = clamp(e[0], -96, 96); form([ell(x, e[1], 22, 33)], { fill: c[0], shade: c[1], sh: 9, rim: c[3], rw: 4, lw: k.h.lw }); form([ell(x - 5 * sd * -1, e[1], 11, 21)], { fill: b[0], lw: 0, sh: 0 }); } },
  bow(k, w) { const c = fabric(w.color || '#e8623f'), v = LX < 0 ? -1 : 1; g.save(); g.scale(v, 1); g.translate(-62, -112); g.rotate(-0.45); part2([[-4, 0], [-30, -30], [-56, -22], [-52, 20], [-28, 24]], c, k, { sh: 8 }); part2([[4, 0], [30, -30], [56, -22], [52, 20], [28, 24]], c, k, { sh: 8 }); form([ell(0, 0, 12, 13)], { fill: c[0], shade: c[1], sh: 5, lw: k.h.lw }); g.restore(); },
});
BEARDS.goatee = (k, H, h) => { const o = (h.open || 0) * 12, q = (l, t, r) => { const p = k.B(l, t, r); return [p[0], p[1]]; }, m = q(0, -58, 1.04); form([curve([q(-17, -50, 1.02), [m[0] - 24, 92 + o], [m[0] + 2, 126 + o, 1], [m[0] + 26, 92 + o], q(17, -50, 1.02), q(0, -55, 1.04)])], { fill: H.fill, shade: H.shade, sh: 10, rim: H.rim, rw: 3, lw: h.lw }); };
// hats that sit on the hairline: loose fringes are tucked away unless the skin asks for one
const TUCKED = { beanie: 1, chef: 1, peaked: 1, beret: 1, cap: 1, flatcap: 1, widehat: 1 };
