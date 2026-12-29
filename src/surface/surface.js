// The body of a car as pixels. Each texel is about 2 cm of metal and remembers four things:
//   R  rust depth        G  what is on top (see T)      B  dirt      A  filler thickness
// No three.js in here, so it runs in tests and in the save system too.
import { makeRng } from '../sim/rng.js';

export const W = 256, H = 384;
export const T = { BARE: 0, PRIMER: 1, PAINT: 2, ODD: 3, FRESH: 4, FRESH_DIRTY: 5, COVER: 6 };
const STEP = 40; // paint type is stored as type * STEP so it survives any texture filtering
const SHOW = 46; // rust deeper than this is visible
const covers = (t) => t >= T.FRESH;

// ---------- layout: where each texel sits on the car ----------
// tris: Float32Array of x,y,z,nx,ny,nz,u,v per vertex, three per triangle, already in car space. part: Uint8Array per triangle.
export function buildLayout(tris, parts, partNames) {
  const n = W * H, pos = new Float32Array(n * 3), nrm = new Float32Array(n * 3), part = new Uint8Array(n).fill(255), best = new Float32Array(n).fill(1e9);
  const S = 8;
  for (let t = 0; t < parts.length; t++) {
    const o = t * 3 * S, P = [0, 1, 2].map((k) => o + k * S);
    const x = P.map((q) => tris[q + 6] * W), y = P.map((q) => tris[q + 7] * H);
    const area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0]);
    if (Math.abs(area) < 1e-6) continue;
    const x0 = Math.max(0, Math.floor(Math.min(...x) - 1)), x1 = Math.min(W - 1, Math.ceil(Math.max(...x) + 1));
    const y0 = Math.max(0, Math.floor(Math.min(...y) - 1)), y1 = Math.min(H - 1, Math.ceil(Math.max(...y) + 1));
    for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) {
      const px = i + 0.5, py = j + 0.5;
      let a = ((x[1] - px) * (y[2] - py) - (x[2] - px) * (y[1] - py)) / area;
      let b = ((x[2] - px) * (y[0] - py) - (x[0] - px) * (y[2] - py)) / area;
      let c = 1 - a - b;
      const out = Math.max(0, -a, -b, -c);
      // Texels just outside a triangle still get touched by its edge, so claim them loosely.
      if (out > 0) {
        a = Math.max(0, a); b = Math.max(0, b); c = Math.max(0, c); const s = a + b + c; a /= s; b /= s; c /= s;
        const dx = a * x[0] + b * x[1] + c * x[2] - px, dy = a * y[0] + b * y[1] + c * y[2] - py;
        if (dx * dx + dy * dy > 0.9) continue;
      }
      const k = j * W + i;
      if (out >= best[k]) continue;
      best[k] = out; part[k] = parts[t];
      for (let q = 0; q < 3; q++) {
        pos[k * 3 + q] = a * tris[P[0] + q] + b * tris[P[1] + q] + c * tris[P[2] + q];
        nrm[k * 3 + q] = a * tris[P[0] + 3 + q] + b * tris[P[1] + 3 + q] + c * tris[P[2] + 3 + q];
      }
    }
  }
  const valid = [];
  for (let k = 0; k < n; k++) if (part[k] !== 255) valid.push(k);
  return { pos, nrm, part, partNames, valid: Int32Array.from(valid) };
}

// ---------- noise ----------
function hash3(x, y, z, s) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(z | 0, 2147483647) ^ Math.imul(s | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
const fade = (t) => t * t * (3 - 2 * t), mix = (a, b, t) => a + (b - a) * t;
function noise3(x, y, z, s) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), u = fade(x - i), v = fade(y - j), w = fade(z - k);
  const L = (dk) => mix(mix(hash3(i, j, k + dk, s), hash3(i + 1, j, k + dk, s), u), mix(hash3(i, j + 1, k + dk, s), hash3(i + 1, j + 1, k + dk, s), u), v);
  return mix(L(0), L(1), w);
}
const bump = (d, w) => Math.exp(-(d * d) / (w * w));

// ---------- the surface ----------
export class Surface {
  constructor(layout) { this.layout = layout; this.data = new Uint8Array(W * H * 4); this.version = 0; }

  // Rust starts where water sits: arches, sills, seams. Then noise decides which of those lost.
  generate(car, info) {
    const { pos, nrm, part, valid, partNames } = this.layout, d = this.data, s = car.seed, b = car.body, r = makeRng(s);
    d.fill(0);
    const n = valid.length, score = new Float32Array(n), cov = new Float32Array(n);
    const total = 0.24 * Math.pow(b.rustLevel, 1.3), [ax, bx] = [info.axF, info.axR];
    for (let q = 0; q < n; q++) {
      const k = valid[q] * 3, x = pos[k], y = pos[k + 1], z = pos[k + 2];
      const arch = Math.max(bump(Math.hypot(x - ax, y - info.r) - info.arch, 0.1), bump(Math.hypot(x - bx, y - info.r) - info.arch, 0.13) * 1.1);
      const sill = bump(y - info.sill, 0.13), nose = bump(x - info.front, 0.14) * 0.45, tail = bump(x - info.rear, 0.16) * 0.7;
      const roofline = y > info.height - 0.09 ? bump(Math.abs(z) - info.width * 0.36, 0.05) * 0.35 : 0;
      const big = noise3(x * 2.6, y * 2.6, z * 2.6, s), mid = noise3(x * 7, y * 7, z * 7, s + 1), fine = noise3(x * 21, y * 21, z * 21, s + 2);
      score[q] = Math.max(arch, sill, nose, tail, roofline) * 0.75 + big * 0.7 + mid * 0.45 + fine * 0.28;
      cov[q] = noise3(x * 1.3 + 40, y * 1.3, z * 1.3, s + 3) + fine * 0.05;
    }
    const cut = (arr, share, only) => { const a = Array.from(only ? arr.filter((_, i) => only[i]) : arr).sort((p, t) => t - p); return a.length ? a[Math.min(a.length - 1, Math.floor(share * a.length))] : 9; };
    const thr = cut(score, total), rusty = score.map((v) => (v > thr ? 1 : 0)), hide = b.cover > 0 ? cut(cov, b.cover, rusty) : 9;
    const panels = ['doorFL', 'doorFR', 'hood', 'trunk', 'doorRL'].filter((p) => partNames.includes(p));
    const odd = b.mismatch ? partNames.indexOf(r.pick(panels)) : -1;
    for (let q = 0; q < n; q++) {
      const v = valid[q], k = v * 4, p = v * 3, over = score[q] - thr;
      d[k] = over > 0 ? Math.min(255, 60 + over * 620) : over > -0.05 ? (over + 0.05) * 700 : 0;
      let type = part[v] === odd ? T.ODD : T.PAINT;
      if (over > -0.045 && cov[q] > hide) { type = T.COVER; d[k + 3] = 200; }
      d[k + 1] = type * STEP;
      const y = pos[p + 1], up = Math.max(0, nrm[p + 1]);
      const grime = noise3(pos[p] * 4, y * 4, pos[p + 2] * 4, s + 7) * 0.7 + noise3(pos[p] * 15, y * 9, pos[p + 2] * 15, s + 8) * 0.4 + bump(y - info.sill, 0.35) * 0.7 + up * 0.15;
      d[k + 2] = Math.max(0, Math.min(255, (grime * (0.35 + b.dirt) - 0.42) * 260 * (0.4 + b.dirt)));
    }
    b.oddCount = odd >= 0 ? valid.reduce((c, v) => c + (part[v] === odd && this.counts(v) ? 1 : 0), 0) : 0;
    this.version++;
  }

  // Paint tucked behind bumpers and trim still rusts, but only paint someone can reach is counted.
  counts(v) { const o = this.layout.open; return !o || o[v] === 1; }
  get total() { return this.layout.openCount ?? this.layout.valid.length; }

  type(k) { return Math.round(this.data[k * 4 + 1] / STEP); }

  // Work every texel within reach of a point on the car. Returns the share of the body changed, in percent.
  brush(tool, point, normal, radius, power) {
    const { pos, nrm, valid } = this.layout, d = this.data, r2 = radius * radius, [x, y, z] = point;
    let changed = 0, rust = 0, touched = false;
    for (let q = 0; q < valid.length; q++) {
      const v = valid[q], p = v * 3, dx = pos[p] - x, dy = pos[p + 1] - y, dz = pos[p + 2] - z, dist = dx * dx + dy * dy + dz * dz;
      if (dist > r2 || nrm[p] * normal[0] + nrm[p + 1] * normal[1] + nrm[p + 2] * normal[2] < 0.1) continue;
      const k = v * 4, t = Math.round(d[k + 1] / STEP), fall = 1 - dist / r2, was = d[k], before = changed;
      if (tool === 'washer') { const b = d[k + 2]; if (b) { d[k + 2] = Math.max(0, b - power * (0.4 + fall) * 255); changed += (b - d[k + 2]) / 255; } }
      else if (tool === 'grinder') {
        const bite = power * (0.35 + fall);
        if (was > 8) { d[k] = Math.max(0, was - bite * 300); d[k + 2] = 0; if (t !== T.BARE && (covers(t) || fall > 0.25)) { d[k + 1] = T.BARE; d[k + 3] = 0; changed += 0.25; } changed += (was - d[k]) / 255; if (was > SHOW) rust++; if (d[k] <= 8) { d[k] = 0; d[k + 1] = T.BARE; } }
        else if (t !== T.BARE && t !== T.PRIMER && fall > 0.55) { d[k + 1] = T.BARE; d[k + 2] = 0; d[k + 3] = 0; changed += 0.5; }
      } else if (tool === 'primer') { if (t === T.BARE && was <= SHOW && fall > 0.15) { d[k + 1] = T.PRIMER * STEP; d[k] = 0; d[k + 2] = 0; changed++; } }
      else if (tool === 'paint' && !(t === T.FRESH || t === T.FRESH_DIRTY) && (fall > 0.45 || hash3(v, this.version, 0, 5) < fall * 1.6)) {
        d[k + 1] = (was > SHOW || t === T.BARE || t === T.COVER ? T.FRESH_DIRTY : T.FRESH) * STEP; d[k + 2] = 0; changed++;
      }
      if (changed !== before) { touched = true; if (!this.counts(v)) changed = before; }
    }
    if (touched) this.version++;
    return { pct: (changed / this.total) * 100, rust };
  }

  // What is left to do with a tool, as a percentage of the body.
  left(tool, all = false) {
    let n = 0; const d = this.data, { valid } = this.layout;
    for (const v of valid) { if (!this.counts(v)) continue; const k = v * 4, t = Math.round(d[k + 1] / STEP); if (tool === 'washer') n += d[k + 2] / 255; else if (this.needs(tool, d[k], t, all)) n += tool === 'grinder' ? 0.25 + d[k] / 255 : 1; }
    return (n / this.total) * 100;
  }
  needs(tool, rust, t, all) { if (all && tool === 'paint') return t !== T.FRESH && t !== T.FRESH_DIRTY; return tool === 'grinder' ? rust > SHOW && !covers(t) : tool === 'primer' ? t === T.BARE && rust <= SHOW : tool === 'paint' ? (rust > SHOW && !covers(t)) || t === T.BARE || t === T.PRIMER || t === T.ODD : false; }
  // Do the whole job, or as much of it as `pct` allows. Works from the front of the car to the back.
  finish(tool, pct, all = false) {
    const d = this.data, { valid, pos } = this.layout, cap = (pct / 100) * this.total, order = Array.from(valid).sort((a, b) => pos[b * 3] - pos[a * 3]); let n = 0, touched = false;
    for (const v of order) {
      const pay = this.counts(v) ? 1 : 0; if (pct < 100 && n >= cap) break; const k = v * 4, t = Math.round(d[k + 1] / STEP);
      if (tool === 'washer') { n += (pay * d[k + 2]) / 255; touched = true; d[k + 2] = 0; continue; }
      if (!this.needs(tool, d[k], t, all)) continue; touched = true;
      if (tool === 'grinder') { n += pay * (0.25 + d[k] / 255); d[k] = 0; d[k + 1] = T.BARE; d[k + 3] = 0; } else if (tool === 'primer') { n += pay; d[k] = 0; d[k + 1] = T.PRIMER * STEP; } else { n += pay; d[k + 1] = (d[k] > SHOW || t === T.BARE ? T.FRESH_DIRTY : T.FRESH) * STEP; }
      d[k + 2] = 0;
    }
    if (touched) this.version++; return (n / this.total) * 100;
  }

  // Painting in a second color has to start from every painted texel, not just the bad ones.
  repaintable() { for (const v of this.layout.valid) { const k = v * 4 + 1, t = Math.round(this.data[k] / STEP); if (t === T.FRESH) this.data[k] = T.PAINT * STEP; } }

  at(point) {
    const { pos, valid } = this.layout; let best = 1e9, hit = -1;
    for (const v of valid) { const p = v * 3, e = (pos[p] - point[0]) ** 2 + (pos[p + 1] - point[1]) ** 2 + (pos[p + 2] - point[2]) ** 2; if (e < best) { best = e; hit = v; } }
    const k = hit * 4, d = this.data; return { index: hit, rust: d[k], type: Math.round(d[k + 1] / STEP), dirt: d[k + 2], filler: d[k + 3] };
  }

  measure(car) {
    const d = this.data, n = this.total, c = { rust: 0, hidden: 0, bare: 0, primer: 0, fresh: 0, dirt: 0, odd: 0, old: 0 };
    for (const v of this.layout.valid) {
      if (!this.counts(v)) continue; const k = v * 4, t = Math.round(d[k + 1] / STEP);
      if (d[k] > SHOW) c[covers(t) ? 'hidden' : 'rust']++;
      else if (t === T.BARE) c.bare++;
      if (t === T.PRIMER) c.primer++;
      if (t === T.FRESH || t === T.FRESH_DIRTY) c.fresh++; else if (t !== T.BARE && t !== T.PRIMER) c.old++;
      if (t === T.ODD) c.odd++;
      c.dirt += d[k + 2] / 255;
    }
    for (const k in c) c[k] /= n;
    if (car) {
      if (car.body.mismatch && car.body.oddCount && c.odd * n < car.body.oddCount * 0.15) car.body.mismatch = null;
      c.patchy = car.body.paint && car.body.paint !== car.color ? Math.min(c.fresh, c.old) : 0;
    }
    return c;
  }

  // Overnight. Paint over rust fails in clusters, and unprimed metal quietly starts again.
  bubble(day, rng) {
    const { pos, valid } = this.layout, d = this.data, s = rng.int(1, 1e9); let n = 0;
    for (const v of valid) {
      const k = v * 4, t = Math.round(d[k + 1] / STEP), p = v * 3;
      if (t === T.FRESH_DIRTY && d[k] <= SHOW) { d[k] = Math.min(255, d[k] + 5); continue; }
      if (t < T.FRESH_DIRTY || d[k] <= SHOW) continue;
      if (noise3(pos[p] * 9, pos[p + 1] * 9, pos[p + 2] * 9, s) > (t === T.COVER ? 0.86 : 0.74)) { d[k + 1] = T.BARE; d[k + 3] = 0; n++; }
    }
    if (n) this.version++;
    return n;
  }

  // Two bytes per texel, as base64. About 90 KB a car.
  encode() {
    const d = this.data, out = new Uint8Array(this.layout.valid.length * 2); let i = 0;
    for (const v of this.layout.valid) { const k = v * 4; out[i++] = (d[k] & 0xf0) | (Math.round(d[k + 1] / STEP) << 1) | (d[k + 3] > 0 ? 1 : 0); out[i++] = d[k + 2]; }
    let s = ''; for (let j = 0; j < out.length; j += 8192) s += String.fromCharCode(...out.subarray(j, j + 8192)); return btoa(s);
  }
  decode(str) {
    const s = atob(str), d = this.data; if (s.length !== this.layout.valid.length * 2) return false;
    d.fill(0); let i = 0;
    for (const v of this.layout.valid) { const a = s.charCodeAt(i++), k = v * 4; d[k] = a & 0xf0; d[k + 1] = ((a >> 1) & 7) * STEP; d[k + 3] = a & 1 ? 200 : 0; d[k + 2] = s.charCodeAt(i++); }
    this.version++; return true;
  }
}
