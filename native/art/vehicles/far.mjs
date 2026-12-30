// Makes the light version of a closed car for the distance: one node `far_body` with two surfaces, in a file of its own.
//   node far.mjs full.glb out_far.glb
// Surface 1 is paint_body with the same UV2 atlas as the real car, so the same paint, rust and dirt fit it.
// Surface 2 is far_trim: everything else, colored from a strip of 16 colors.
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { resolve, dirname } from 'node:path';
import { deflateSync } from 'node:zlib';
import { writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const need = createRequire(resolve(dirname(fileURLToPath(import.meta.url)), '../../tools/gltf/package.json'));
const { NodeIO, Document, getBounds } = await import(pathToFileURL(need.resolve('@gltf-transform/core')));
const { MeshoptSimplifier } = await import(pathToFileURL(need.resolve('meshoptimizer')));
const [src, dst, loose = process.env.FAR_LOOSE || '2'] = process.argv.slice(2);          // looseness: how far things may move, times the millimeters below. It goes up by itself until the car fits 6,000 triangles.

// sRGB colors of the strip
const PALETTE = { dark: '#0b0b0c', plastic: '#2a2b2c', rubber: '#1d1d1e', glass: '#1c2422', metal: '#a4a6a8', rim: '#97999b', amber: '#d9730f', red: '#8e1213', lamp: '#b9bfc0', plate: '#dcd9cb', under: '#1b1a1a', mirror: '#7b8286' };
const KEYS = Object.keys(PALETTE);
// what is seen from far away, its color by material, and how many millimeters it may move
const TRIM = [
  [/^glass_(windshield|hatch|rear|door|quarter)/, { '*': 'glass' }, 6], [/^bumper_/, { chrome: 'metal', '*': 'plastic' }, 6], [/^roof_rack$/, { chrome: 'metal', '*': 'plastic' }, 6], [/^grille$/, { '*': 'plastic' }, 9], [/^cowl_grille$/, { plastic_black: 'plastic' }, 9],
  [/^top_up$/, { '*': 'dark' }, 6], [/^glass_top$/, { '*': 'glass' }, 6], [/^frame_windshield$/, { chrome: 'metal', '*': 'dark' }, 6],          // a soft top, raised
  [/^(light_tail|light_brake)_/, { '*': 'red' }, 7], [/^light_indicator_/, { '*': 'amber' }, 7], [/^(glass_head|light_reverse)_/, { '*': 'lamp' }, 7], [/^mirror_[lr]$/, { chrome: 'metal', '*': 'plastic' }, 3], [/^mirror_glass_[lr]$/, { '*': 'mirror' }, 7],
  [/^trim_(side|door)_/, { plastic_black: 'plastic', chrome: 'metal' }, 5], [/^plate_[fr]$/, { plate: 'plate' }, 5], 
  [/^body_floor$/, { '*': 'under' }, 30], [/^part_seal_windshield$/, { '*': 'dark' }, 6], [/^seal_(hatch_glass|rear_glass|quarter|door_glass)/, { '*': 'dark' }, 6], [/^part_exhaust_rear$/, { exhaust_steel: 'metal' }, 12], [/^body_trunk$/, { paint_under: 'dark' }, 25], [/^body_front$/, { paint_under: 'dark' }, 25],
];
const PAINT = /^(body_side|body_roof|body_ends|body_back|body_bed|fender_|part_tail_panel|hinge_(hood|hatch|trunk|tailgate|engine|door|fuel)|drip_rail)/;

await MeshoptSimplifier.ready;
const doc = await new NodeIO().read(src);
const sets = { paint: { p: [], n: [], a: [], b: [], i: [] }, trim: { p: [], n: [], a: [], b: [], i: [] } };

function add(to, node, prim, mm, color, lift = 0) {
  const pos = prim.getAttribute('POSITION').getArray(), nrm = prim.getAttribute('NORMAL').getArray();
  const uv2 = prim.getAttribute('TEXCOORD_1')?.getArray();
  const m = node.getWorldMatrix(), n = pos.length / 3;
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) for (let r = 0; r < 3; r++) {
    P[i * 3 + r] = m[r] * pos[i * 3] + m[4 + r] * pos[i * 3 + 1] + m[8 + r] * pos[i * 3 + 2] + m[12 + r];
    N[i * 3 + r] = m[r] * nrm[i * 3] + m[4 + r] * nrm[i * 3 + 1] + m[8 + r] * nrm[i * 3 + 2];
    P[i * 3 + r] += lift * N[i * 3 + r];
  }
  // only what faces away from the car: no hems, no insides
  const ix = prim.getIndices().getArray(), keep = [];
  const BACK = /^(body_ends|body_bed|glass_rear|seal_rear_glass)$/;          // the back of a cab stands in the middle of the car
  const wheel = /wheel|tire/.test(node.getName()), under = /^body_(floor|front|trunk)$/.test(node.getName());
  for (let t = 0; t < ix.length; t += 3) {
    let c = [0, 0, 0], d = [0, 0, 0];
    for (const k of [ix[t], ix[t + 1], ix[t + 2]]) for (let r = 0; r < 3; r++) { c[r] += P[k * 3 + r] / 3; d[r] += N[k * 3 + r] / 3; }
    const o = under ? [0, -1, 0] : wheel ? [Math.sign(c[0]) * 0.8, 0, 0] : [c[0], c[1] - 0.55, c[2] - Math.max(-1.3, Math.min(1.3, c[2]))];
    const l = Math.hypot(...o) || 1;
    const dot = (o[0] * d[0] + o[1] * d[1] + o[2] * d[2]) / l;
    if (dot > (under ? 0.3 : wheel ? -0.1 : /^(fender_|body_ends|body_side)/.test(node.getName()) ? 0.12 : /^mirror_[lr]$/.test(node.getName()) ? -0.5 : 0.22) || (BACK.test(node.getName()) && d[2] > 0.6) || (node.getName() === 'body_bed' && d[1] > -0.5)) keep.push(ix[t], ix[t + 1], ix[t + 2]);
  }
  if (!keep.length) return;
  if ((PAINT.test(node.getName()) && node.getName() !== 'body_bed') || color === 'glass') { const O = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const o = [P[i * 3], P[i * 3 + 1] - 0.55, P[i * 3 + 2] - Math.max(-1.3, Math.min(1.3, P[i * 3 + 2]))], l = Math.hypot(...o) || 1; O.set(BACK.test(node.getName()) && N[i * 3 + 2] > 0.6 ? [0, 0, 1] : o.map((v) => v / l), i * 3); } under_skin(P, O, keep); }
  // one point where the normals or colors part would hold the mesh open, so shapes decide alone
  const map = new Map(), first = [], idx = new Uint32Array(keep.length);
  keep.forEach((k, j) => {
    const r = (a, n, q) => { const o = []; for (let i = 0; i < n; i++) o.push(Math.round(a[k * n + i] * q)); return o; };          // painted panels stay apart only where the shade picture or a crease parts them
    const key = uv2 ? [r(P, 3, 5e3), r(N, 3, 50), r(uv2, 2, 4096)].join('|') : `${Math.round(P[k * 3] * 5e3)},${Math.round(P[k * 3 + 1] * 5e3)},${Math.round(P[k * 3 + 2] * 5e3)}`;
    if (!map.has(key)) { map.set(key, first.length); first.push(k); }
    idx[j] = map.get(key);
  });
  const q = new Float32Array(first.length * 3), at = new Float32Array(first.length * 3);
  first.forEach((k, j) => { for (let r = 0; r < 3; r++) { q[j * 3 + r] = P[k * 3 + r]; at[j * 3 + r] = N[k * 3 + r]; } });
  const [out] = MeshoptSimplifier.simplifyWithAttributes(idx, q, 3, at, 3, (uv2 ? [0.3, 0.3, 0.3] : [0.003, 0.003, 0.003]), null, 3, mm * Number(loose) / 1000, ['ErrorAbsolute']);
  if (!uv2) return put(to, out, q, color);
  const base = to.p.length / 3, used = new Map();
  for (const k of out) {
    if (!used.has(k)) {
      used.set(k, base + used.size);
      const len = Math.hypot(at[k * 3], at[k * 3 + 1], at[k * 3 + 2]) || 1, j = first[k];
      to.p.push(q[k * 3], q[k * 3 + 1], q[k * 3 + 2]); to.n.push(at[k * 3] / len, at[k * 3 + 1] / len, at[k * 3 + 2] / len);
      to.a.push(0, 0); to.b.push(uv2[j * 2], uv2[j * 2 + 1]);
    }
    to.i.push(used.get(k));
  }
}

/** Adds triangles with normals of their own: what is left after thinning is flatter than it was, and the old normals would show dents. Edges over 45 degrees stay sharp. */
function put(to, ix, q, color) {
  const n = ix.length / 3, F = [], round = new Map(), done = new Map();
  for (let t = 0; t < n; t++) {
    const [a, b, c] = [0, 1, 2].map((k) => [0, 1, 2].map((r) => q[ix[t * 3 + k] * 3 + r])), u = a.map((v, r) => b[r] - v), w = a.map((v, r) => c[r] - v);
    F.push([u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]);
    for (let k = 0; k < 3; k++) { const v = ix[t * 3 + k]; if (!round.has(v)) round.set(v, []); round.get(v).push(t); }
  }
  const len = F.map((f) => Math.hypot(...f) || 1e-12);
  for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) {
    const v = ix[t * 3 + k], s = [0, 0, 0];
    for (const o of round.get(v)) if ((F[o][0] * F[t][0] + F[o][1] * F[t][1] + F[o][2] * F[t][2]) / len[o] / len[t] > 0.7) for (let r = 0; r < 3; r++) s[r] += F[o][r];
    const l = Math.hypot(...s) || 1, m = s.map((x) => x / l), key = v + '|' + m.map((x) => Math.round(x * 200)).join();
    if (!done.has(key)) { done.set(key, to.p.length / 3); to.p.push(q[v * 3], q[v * 3 + 1], q[v * 3 + 2]); to.n.push(...m); to.a.push((KEYS.indexOf(color) + 0.5) / 16, 0.5); to.b.push(0, 0); }
    to.i.push(done.get(key));
  }
}

/** A wheel from its measures: tire and rim are round, so nothing has to be thinned. */
function wheel(to, c, R, r, w, side, house = true) {
  const S = 16, ring = (rows, color) => { // rows: [distance outward, radius]
    for (let j = 0; j + 1 < rows.length; j++) {
      const groups = {};
      for (let s = 0; s < S; s++) { const name = color(j, s); (groups[name] ??= []).push(s); }
      for (const [name, list] of Object.entries(groups)) {
        const q = [], ix = []; for (const row of [rows[j], rows[j + 1]]) for (let s = 0; s < S; s++) { const t = (s / S) * 2 * Math.PI; q.push(c[0] + side * row[0], c[1] + row[1] * Math.sin(t), c[2] + row[1] * Math.cos(t)); }
        for (const s of list) { const a = s, b = (s + 1) % S, d = S + s, e = S + (s + 1) % S; for (const f of [[a, d, b], [b, d, e]]) ix.push(...(side > 0 ? f : [f[0], f[2], f[1]])); }
        put(to, ix.filter((_, i) => { const t = i - (i % 3), p = [0, 1, 2].map((k) => ix[t + k] * 3).map((k) => q.slice(k, k + 3).map((x) => x.toFixed(5)).join()); return new Set(p).size === 3; }), q, name);
      }
    }
  };
  ring([[-w * 0.40, 0.0001], [-w * 0.42, r * 0.98], [-w * 0.42, R * 0.98], [w * 0.40, R], [w * 0.5, (R + r) * 0.52], [w * 0.44, r]], (j) => (j ? 'rubber' : 'dark'));
  ring([[w * 0.44, r], [w * 0.30, r * 0.90], [w * 0.29, r * 0.78], [w * 0.29, r * 0.60], [w * 0.37, r * 0.30], [w * 0.38, 0.0001]], (j, s) => (j === 2 && s % 2 ? 'plastic' : j === 4 ? 'metal' : 'rim'));
  if (!house) return;
  // the housing round it, dark, open toward the wheel
  const q = [], ix = [], n = 12, Q = R * 1.2, x0 = c[0] - side * w * 0.75, x1 = c[0] + side * w * 0.36;
  for (let k = 0; k <= n; k++) { const t = -0.15 + (k / n) * (Math.PI + 0.3), y = c[1] + Q * Math.sin(t), z = c[2] + Q * Math.cos(t); q.push(x0, y, z, x1, y, z); }
  q.push(x0, c[1], c[2]);
  for (let k = 0; k < n; k++) { const a = k * 2; for (const f of [[a, a + 1, a + 2], [a + 2, a + 1, a + 3], [a, a + 2, n * 2 + 2]]) ix.push(...(side < 0 ? f : [f[0], f[2], f[1]])); }
  put(to, ix, q, 'under');
}

/** A dark skin 3.5 cm under the outside, closed over every gap: without it daylight shines through the seams of the thinned panels. */
const hull = { p: [], i: [] };
function under_skin(P, o3, tri) { const b = hull.p.length / 3; for (let i = 0; i < P.length; i++) hull.p.push(P[i] - o3[i] * 0.035); for (const k of tri) hull.i.push(b + k); }
function core(to) {
  const C = 0.009, n = hull.p.length / 3, grid = new Map(), up = Array.from({ length: n }, (_, i) => i), root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  const cell = (i) => [0, 1, 2].map((r) => Math.floor(hull.p[i * 3 + r] / C)), used = new Set(hull.i);
  for (const i of used) { const k = cell(i).join(); if (!grid.has(k)) grid.set(k, []); grid.get(k).push(i); }
  for (const i of used) { const [x, y, z] = cell(i); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let c = -1; c < 2; c++) for (const j of grid.get([x + a, y + b, z + c].join()) ?? []) if (j < i && Math.hypot(hull.p[i * 3] - hull.p[j * 3], hull.p[i * 3 + 1] - hull.p[j * 3 + 1], hull.p[i * 3 + 2] - hull.p[j * 3 + 2]) < C) up[root(i)] = root(j); }
  const id = new Map(), q = [], ix = [], seen = new Set(); const at = (i) => { const r = root(i); if (!id.has(r)) { id.set(r, id.size); q.push(hull.p[r * 3], hull.p[r * 3 + 1], hull.p[r * 3 + 2]); } return id.get(r); };
  for (let t = 0; t < hull.i.length; t += 3) { const f = [at(hull.i[t]), at(hull.i[t + 1]), at(hull.i[t + 2])], k = [...f].sort().join(); if (new Set(f).size === 3 && !seen.has(k)) { seen.add(k); ix.push(...f); } }
  const pts = new Float32Array(q), [out] = MeshoptSimplifier.simplify(new Uint32Array(ix), pts, 3, 0, 0.018, ['ErrorAbsolute']); put(to, out, pts, 'dark');          // it lies 35 mm under the paint; paint and skin together may move that far
}

const box = {};          // where the wheels are and how big
for (const node of doc.getRoot().listNodes()) {
  const k = node.getName().match(/^(tire|part_wheel)_(fl|fr|rl|rr)$/); if (!k || !node.getMesh()) continue;
  const b = getBounds(node); (box[k[2]] ??= {})[k[1]] = b;
}
for (const b of Object.values(box)) {
  const t = b.tire ?? b.part_wheel, c = [0, 1, 2].map((r) => (t.min[r] + t.max[r]) / 2), h = (x) => (x.max[1] - x.min[1]) / 2;
  wheel(sets.trim, c, h(t), b.part_wheel && b.tire ? Math.min(h(b.part_wheel), h(t) * 0.80) : h(t) * 0.65, t.max[0] - t.min[0], Math.sign(c[0]));
}

{ // a spare wheel that hangs on the outside of the tail
  const find = (n) => doc.getRoot().listNodes().find((x) => x.getName() === n && x.getMesh()), tire = find('tire_spare'), body = find('body_ends');
  if (tire && body) {
    const t = getBounds(tire), c = [0, 1, 2].map((r) => (t.min[r] + t.max[r]) / 2), R = (t.max[1] - t.min[1]) / 2;
    if (t.max[2] > getBounds(body).max[2] + 0.03) {
      const s = { p: [], n: [], a: [], b: [], i: [] }, base = sets.trim.p.length / 3; wheel(s, [0, 0, 0], R, R * 0.6, t.max[2] - t.min[2], 1, false);
      for (let i = 0; i < s.p.length; i += 3) { sets.trim.p.push(c[0] - s.p[i + 2], c[1] + s.p[i + 1], c[2] + s.p[i]); sets.trim.n.push(-s.n[i + 2], s.n[i + 1], s.n[i]); }
      sets.trim.a.push(...s.a); sets.trim.b.push(...s.b); for (const k of s.i) sets.trim.i.push(base + k);
    }
  }
}
for (const node of doc.getRoot().listNodes()) {
  const mesh = node.getMesh(), name = node.getName();
  if (!mesh) continue;
  for (const prim of mesh.listPrimitives()) {
    const mat = prim.getMaterial()?.getName() ?? '';
    if (PAINT.test(name) && mat === 'paint_body') { add(sets.paint, node, prim, 5, null); continue; }
    const rule = TRIM.find(([re]) => re.test(name));
    const color = rule && (rule[1][mat] ?? rule[1]['*']);
    if (color) { const keep = prim.getAttribute('TEXCOORD_1'); if (keep) prim.setAttribute('TEXCOORD_1', null); const strip = /^bumper_/.test(name) && color === 'plastic' && mesh.listPrimitives().some((p) => p.getMaterial()?.getName() === 'chrome'); add(sets.trim, node, prim, color === 'metal' || strip ? Math.min(rule[2], 2.5) : rule[2], color, strip ? 0.014 : /^plate_/.test(name) ? 0.018 : 0); if (keep)          // the rubber strip of a chrome bumper must not sink into the thinned chrome
      prim.setAttribute('TEXCOORD_1', keep); }
  }
}

function png() {
  const crcT = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const chunk = (type, data) => { const b = Buffer.concat([Buffer.from(type), data]); let c = 0xffffffff; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); const l = Buffer.alloc(4), e = Buffer.alloc(4); l.writeUInt32BE(data.length); e.writeUInt32BE((c ^ 0xffffffff) >>> 0); return Buffer.concat([l, b, e]); };
  const h = Buffer.alloc(13); h.writeUInt32BE(64, 0);          // four pixels a color: the graphics card packs pictures in blocks of four by four
  h.writeUInt32BE(4, 4); h.set([8, 2, 0, 0, 0], 8);
  const row = [0]; for (let i = 0; i < 16; i++) { const c = PALETTE[KEYS[i]] ?? '#000000'; for (let j = 0; j < 4; j++) row.push(...[1, 3, 5].map((k) => parseInt(c.slice(k, k + 2), 16))); }
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', h), chunk('IDAT', deflateSync(Buffer.from([...row, ...row, ...row, ...row]))), chunk('IEND', Buffer.alloc(0))]);
}

core(sets.trim);
for (const node of doc.getRoot().listNodes()) if (node.getName() === 'grille' && node.getMesh()) { const b = getBounds(node), z = b.max[2], q = [b.min[0], b.min[1], z, b.max[0], b.min[1], z, b.min[0], b.max[1], z, b.max[0], b.max[1], z]; put(sets.trim, [0, 2, 1, 1, 2, 3], q, 'dark'); }          // no view through the grille
const total = (sets.paint.i.length + sets.trim.i.length) / 3;
if (total > 6000 && Number(loose) < 4) { console.log(`${total} triangles with looseness ${loose}, once more`); process.exit(spawnSync(process.execPath, [fileURLToPath(import.meta.url), src, dst, (Number(loose) + 0.2).toFixed(1)], { stdio: 'inherit' }).status); }
const far = new Document(), buf = far.createBuffer(), mesh = far.createMesh('far_body');
const paint = far.createMaterial('paint_body').setBaseColorFactor([0.5, 0.058, 0.042, 1]).setMetallicFactor(0).setRoughnessFactor(0.3);
const trim = far.createMaterial('far_trim').setMetallicFactor(0).setRoughnessFactor(0.45).setBaseColorTexture(far.createTexture('far_trim').setImage(png()).setMimeType('image/png'));
for (const [s, mat] of [[sets.paint, paint], [sets.trim, trim]]) {
  const acc = (t, a) => far.createAccessor().setType(t).setArray(a).setBuffer(buf);
  const p = far.createPrimitive().setMaterial(mat).setAttribute('POSITION', acc('VEC3', new Float32Array(s.p))).setAttribute('NORMAL', acc('VEC3', new Float32Array(s.n))).setAttribute('TEXCOORD_0', acc('VEC2', new Float32Array(s.a))).setIndices(acc('SCALAR', new Uint16Array(s.i)));
  if (mat === paint) p.setAttribute('TEXCOORD_1', acc('VEC2', new Float32Array(s.b)));
  mesh.addPrimitive(p);
}
far.createScene('far').addChild(far.createNode('far_body').setMesh(mesh));
await new NodeIO().write(dst, far);
writeFileSync(dst.replace(/\.glb$/, '_far_trim.png'), png());          // Godot wants the picture next to the model
console.log(`far_body: ${sets.paint.i.length / 3} painted + ${sets.trim.i.length / 3} other triangles, looseness ${loose}`);
