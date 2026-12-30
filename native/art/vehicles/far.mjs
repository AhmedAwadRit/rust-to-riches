// Makes the light version of a closed car for the distance: one node `far_body` with two surfaces, in a file of its own.
//   node far.mjs full.glb out_far.glb
// Surface 1 is paint_body with the same UV2 atlas as the real car, so the same paint, rust and dirt fit it.
// Surface 2 is far_trim: everything else, colored from a strip of 16 colors.
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { resolve, dirname } from 'node:path';
import { deflateSync } from 'node:zlib';

const need = createRequire(resolve(dirname(fileURLToPath(import.meta.url)), '../../tools/gltf/package.json'));
const { NodeIO, Document } = await import(pathToFileURL(need.resolve('@gltf-transform/core')));
const { MeshoptSimplifier } = await import(pathToFileURL(need.resolve('meshoptimizer')));
const [src, dst, loose = '2'] = process.argv.slice(2);

// sRGB colors of the strip
const PALETTE = { dark: '#0b0b0c', plastic: '#2a2b2c', rubber: '#1d1d1e', glass: '#1c2422', metal: '#a4a6a8', rim: '#a9abad', amber: '#d9730f', red: '#8e1213', lamp: '#b9bfc0', plate: '#dcd9cb', under: '#1b1a1a', mirror: '#7b8286' };
const KEYS = Object.keys(PALETTE);
// what is seen from far away, its color by material, and how many millimeters it may move
const TRIM = [
  [/^glass_(windshield|hatch|rear|door|quarter)/, { '*': 'glass' }, 6], [/^bumper_/, { chrome: 'metal', '*': 'plastic' }, 6], [/^roof_rack$/, { chrome: 'metal', '*': 'plastic' }, 6], [/^grille$/, { '*': 'plastic' }, 9], [/^cowl_grille$/, { plastic_black: 'plastic' }, 9],
  [/^(light_tail|light_brake)_/, { '*': 'red' }, 7], [/^light_indicator_/, { '*': 'amber' }, 7], [/^(glass_head|light_reverse)_/, { '*': 'lamp' }, 7], [/^mirror_[lr]$/, { chrome: 'metal', '*': 'plastic' }, 7], [/^mirror_glass_[lr]$/, { '*': 'mirror' }, 7],
  [/^trim_(side|door)_/, { plastic_black: 'plastic', chrome: 'metal' }, 5], [/^plate_[fr]$/, { plate: 'plate' }, 5], [/^tire_(fl|fr|rl|rr)$/, { '*': 'rubber' }, 10], [/^part_wheel_(fl|fr|rl|rr)$/, { steel_wheel: 'rim' }, 9],
  [/^body_floor$/, { '*': 'under' }, 30], [/^part_seal_windshield$/, { '*': 'dark' }, 6], [/^seal_(hatch_glass|rear_glass|quarter|door_glass)/, { '*': 'dark' }, 6], [/^part_exhaust_rear$/, { exhaust_steel: 'metal' }, 12], [/^body_trunk$/, { paint_under: 'dark' }, 25], [/^body_front$/, { paint_under: 'dark' }, 25],
];
const PAINT = /^(body_side|body_roof|body_ends|body_back|body_bed|fender_|part_tail_panel|hinge_(hood|hatch|trunk|tailgate|engine|door|fuel)|drip_rail)/;

await MeshoptSimplifier.ready;
const doc = await new NodeIO().read(src);
const sets = { paint: { p: [], n: [], a: [], b: [], i: [] }, trim: { p: [], n: [], a: [], b: [], i: [] } };

function add(to, node, prim, mm, color) {
  const pos = prim.getAttribute('POSITION').getArray(), nrm = prim.getAttribute('NORMAL').getArray();
  const uv2 = prim.getAttribute('TEXCOORD_1')?.getArray();
  const m = node.getWorldMatrix(), n = pos.length / 3;
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) for (let r = 0; r < 3; r++) {
    P[i * 3 + r] = m[r] * pos[i * 3] + m[4 + r] * pos[i * 3 + 1] + m[8 + r] * pos[i * 3 + 2] + m[12 + r];
    N[i * 3 + r] = m[r] * nrm[i * 3] + m[4 + r] * nrm[i * 3 + 1] + m[8 + r] * nrm[i * 3 + 2];
  }
  // only what faces away from the car: no hems, no insides
  const ix = prim.getIndices().getArray(), keep = [];
  const wheel = /wheel|tire/.test(node.getName()), under = /^body_(floor|front|trunk)$/.test(node.getName());
  for (let t = 0; t < ix.length; t += 3) {
    let c = [0, 0, 0], d = [0, 0, 0];
    for (const k of [ix[t], ix[t + 1], ix[t + 2]]) for (let r = 0; r < 3; r++) { c[r] += P[k * 3 + r] / 3; d[r] += N[k * 3 + r] / 3; }
    const o = under ? [0, -1, 0] : wheel ? [Math.sign(c[0]) * 0.8, 0, 0] : [c[0], c[1] - 0.55, c[2] - Math.max(-1.3, Math.min(1.3, c[2]))];
    const l = Math.hypot(...o) || 1;
    const dot = (o[0] * d[0] + o[1] * d[1] + o[2] * d[2]) / l;
    if (dot > (under ? 0.3 : wheel ? -0.1 : 0.22)) keep.push(ix[t], ix[t + 1], ix[t + 2]);
  }
  if (!keep.length) return;
  // one point where the normals or colors part would hold the mesh open, so shapes decide alone
  const map = new Map(), first = [], idx = new Uint32Array(keep.length);
  keep.forEach((k, j) => {
    const r = (a, n, q) => { const o = []; for (let i = 0; i < n; i++) o.push(Math.round(a[k * n + i] * q)); return o; };          // painted panels stay apart only where the shade picture or a crease parts them
    const key = uv2 ? [r(P, 3, 5e3), r(N, 3, 50), r(uv2, 2, 4096)].join('|') : `${Math.round(P[k * 3] * 5e3)},${Math.round(P[k * 3 + 1] * 5e3)},${Math.round(P[k * 3 + 2] * 5e3)}`;
    if (!map.has(key)) { map.set(key, first.length); first.push(k); }
    idx[j] = map.get(key);
  });
  const q = new Float32Array(first.length * 3), at = new Float32Array(first.length * 3), nn = new Float32Array(first.length * 3);
  first.forEach((k, j) => { for (let r = 0; r < 3; r++) { q[j * 3 + r] = P[k * 3 + r]; at[j * 3 + r] = N[k * 3 + r]; } });
  keep.forEach((k, j) => { for (let r = 0; r < 3; r++) nn[idx[j] * 3 + r] += N[k * 3 + r]; });
  const [out] = MeshoptSimplifier.simplifyWithAttributes(idx, q, 3, at, 3, (uv2 ? [0.3, 0.3, 0.3] : [0.003, 0.003, 0.003]), null, 3, mm * Number(loose) / 1000, ['ErrorAbsolute']);
  const base = to.p.length / 3, used = new Map();
  for (const k of out) {
    if (!used.has(k)) {
      used.set(k, base + used.size);
      const l = uv2 ? 1 : Math.hypot(nn[k * 3], nn[k * 3 + 1], nn[k * 3 + 2]) || 1, from = uv2 ? at : nn;
      const len = Math.hypot(from[k * 3], from[k * 3 + 1], from[k * 3 + 2]) || l;
      to.p.push(q[k * 3], q[k * 3 + 1], q[k * 3 + 2]); to.n.push(from[k * 3] / len, from[k * 3 + 1] / len, from[k * 3 + 2] / len);
      const j = first[k];
      if (uv2) { to.a.push(0, 0); to.b.push(uv2[j * 2], uv2[j * 2 + 1]); } else { to.a.push((KEYS.indexOf(color) + 0.5) / 16, 0.5); to.b.push(0, 0); }
    }
    to.i.push(used.get(k));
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
    if (color) { const keep = prim.getAttribute('TEXCOORD_1'); if (keep) prim.setAttribute('TEXCOORD_1', null); add(sets.trim, node, prim, rule[2], color); if (keep) prim.setAttribute('TEXCOORD_1', keep); }
  }
}

function png() {
  const crcT = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const chunk = (type, data) => { const b = Buffer.concat([Buffer.from(type), data]); let c = 0xffffffff; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); const l = Buffer.alloc(4), e = Buffer.alloc(4); l.writeUInt32BE(data.length); e.writeUInt32BE((c ^ 0xffffffff) >>> 0); return Buffer.concat([l, b, e]); };
  const h = Buffer.alloc(13); h.writeUInt32BE(16, 0); h.writeUInt32BE(4, 4); h.set([8, 2, 0, 0, 0], 8);
  const row = [0]; for (let i = 0; i < 16; i++) { const c = PALETTE[KEYS[i]] ?? '#000000'; row.push(...[1, 3, 5].map((k) => parseInt(c.slice(k, k + 2), 16))); }
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', h), chunk('IDAT', deflateSync(Buffer.from([...row, ...row, ...row, ...row]))), chunk('IEND', Buffer.alloc(0))]);
}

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
console.log(`far_body: ${sets.paint.i.length / 3} painted + ${sets.trim.i.length / 3} other triangles`);
