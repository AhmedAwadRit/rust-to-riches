// Checks a .glb against the glTF standard and against native/docs/NATIVE_REDEVELOPMENT.md.
//   node native/tools/gltf/check.mjs <file.glb> [--kind car|engine|v8|garage|hero|small] [--json]
// Without --kind the budget comes from the folder: assets/vehicles, assets/engines, assets/garage.
// Exit code: 0 clean or only notes, 1 validator errors, over budget or not importable, 2 could not read the file.
import { readFile } from 'node:fs/promises';
import { basename, dirname, resolve } from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import validator from 'gltf-validator';

// "Budgets" in the contract. tex is the largest side allowed for a texture of its own.
const BUDGET = {
  car: { tris: 120_000, tex: 2048 },
  engine: { tris: 160_000, tex: 2048 },
  v8: { tris: 175_000, tex: 2048 }, // eight of everything; drawn only while the hood is up
  garage: { tris: 900_000, tex: 2048 },
  hero: { tris: 12_000, tex: 1024 },
  small: { tris: 2_000, tex: 1024 },
};
const UV2_SIZE = 2048;
const UV2_GAP = 4;
// Godot changes nodes and materials whose names end like this ("-", "_" or "$" before the word).
const GODOT_NODE = ['col', 'convcol', 'colonly', 'convcolonly', 'rigid', 'navmesh', 'occ', 'occonly', 'vehicle', 'wheel', 'noimp'];
const GODOT_MATERIAL = ['alpha', 'vcol'];

// Tried on Godot 4.8: its importer refuses files that need these.
const GODOT_REFUSES = ['KHR_draco_mesh_compression', 'EXT_meshopt_compression', 'KHR_mesh_quantization'];

const args = process.argv.slice(2);
const asJson = args.includes('--json');
const kindAt = args.indexOf('--kind');
let kind = kindAt >= 0 ? args[kindAt + 1] : null;
const file = args.find((a, i) => !a.startsWith('--') && (kindAt < 0 || i !== kindAt + 1));
if (!file || (kind && !BUDGET[kind])) {
  console.error('usage: node check.mjs <file.glb> [--kind ' + Object.keys(BUDGET).join('|') + '] [--json]');
  process.exit(2);
}
const path = resolve(file);
if (!kind) {
  const p = path.replaceAll('\\', '/');
  if (p.includes('/assets/vehicles/')) kind = 'car';
  else if (p.endsWith('/assets/engines/v8.glb')) kind = 'v8';
  else if (p.includes('/assets/engines/')) kind = 'engine';
  else if (/\/assets\/garage\/garage[^/]*$/.test(p)) kind = 'garage';
}
const budget = kind ? BUDGET[kind] : null;

const bad = [];
const warn = [];
const n = (x) => x.toLocaleString('en-US');

let bytes, report, doc;
try {
  bytes = new Uint8Array(await readFile(path));
  report = await validator.validateBytes(bytes, {
    uri: basename(path),
    maxIssues: 0,
    externalResourceFunction: async (uri) => new Uint8Array(await readFile(resolve(dirname(path), decodeURIComponent(uri)))),
  });
  await MeshoptDecoder.ready;
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
  doc = await io.read(path);
} catch (e) {
  console.error('cannot read ' + path + ': ' + (e?.message ?? e));
  process.exit(2);
}
const root = doc.getRoot();

// Validator, grouped by code so that one mistake made 400 times is one line.
const issues = new Map();
for (const m of report.issues.messages) {
  const key = m.severity + m.code;
  if (!issues.has(key)) issues.set(key, { severity: m.severity, code: m.code, message: m.message, at: m.pointer ?? '', times: 0 });
  issues.get(key).times++;
}

// Nodes
const primTris = (p) => {
  const count = (p.getIndices() ?? p.getAttribute('POSITION'))?.getCount() ?? 0;
  const mode = p.getMode();
  return mode === 4 ? count / 3 : mode === 5 || mode === 6 ? Math.max(0, count - 2) : 0;
};
const endsLike = (name, words) => words.find((w) => new RegExp('[-_$]' + w + '[._]?\\d*$', 'i').test(name));
const nodes = [];
const names = new Map();
const lo = [Infinity, Infinity, Infinity];
const hi = [-Infinity, -Infinity, -Infinity];
const uses = new Map(); // mesh -> how many nodes draw it
for (const node of root.listNodes()) {
  const name = node.getName();
  const mesh = node.getMesh();
  names.set(name, (names.get(name) ?? 0) + 1);
  if (!/^[a-z0-9]+(_[a-z0-9]+)*$/.test(name)) warn.push(`node "${name}" is not snake_case`);
  const hint = endsLike(name, GODOT_NODE);
  if (hint) warn.push(`node "${name}" ends in "${hint}": Godot's importer gives that ending a meaning and changes the node`);
  const s = node.getScale();
  if (s.some((v) => Math.abs(v - 1) > 1e-4)) warn.push(`node "${name}" has scale ${s.map((v) => +v.toFixed(4)).join(', ')}: apply it`);
  const turned = Math.abs(Math.abs(node.getRotation()[3]) - 1) > 1e-5;
  if (turned && mesh && !/^(bolt|mount|light)_/.test(name)) warn.push(`node "${name}" has a rotation: apply it, or leave it if it is how the part is held`);
  if (!mesh) continue;
  uses.set(mesh, (uses.get(mesh) ?? 0) + 1);
  const tris = mesh.listPrimitives().reduce((sum, p) => sum + primTris(p), 0);
  const role = name.startsWith('col_') ? 'collision' : /_lod[1-9]$/.test(name) ? 'lod' : 'drawn';
  nodes.push({ name, tris, role, mats: mesh.listPrimitives().map((p) => p.getMaterial()?.getName() ?? '(none)') });
  const m = node.getWorldMatrix();
  for (const p of mesh.listPrimitives()) {
    const pos = p.getAttribute('POSITION');
    if (!pos) continue;
    if (role === 'collision') convexCheck(name, p);
    const v = [];
    for (let i = 0; i < pos.getCount(); i++) {
      pos.getElement(i, v);
      for (let a = 0; a < 3; a++) {
        const w = m[a] * v[0] + m[4 + a] * v[1] + m[8 + a] * v[2] + m[12 + a];
        lo[a] = Math.min(lo[a], w);
        hi[a] = Math.max(hi[a], w);
      }
    }
  }
}
for (const [name, times] of names) if (times > 1) warn.push(`${times} nodes are called "${name}"`);
const total = (role) => nodes.filter((x) => x.role === role).reduce((s, x) => s + x.tris, 0);
const drawn = total('drawn');
const stored = [...uses.keys()].reduce((s, m) => s + m.listPrimitives().reduce((t, p) => t + primTris(p), 0), 0);

// Every point has to lie on or behind the plane of every face.
function convexCheck(name, prim) {
  const pos = prim.getAttribute('POSITION').getArray();
  const idx = prim.getIndices()?.getArray() ?? Array.from({ length: pos.length / 3 }, (_, i) => i);
  if (idx.length / 3 > 255) warn.push(`collision "${name}" has ${n(idx.length / 3)} triangles: keep it simple`);
  const at = (i) => [pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]];
  for (let t = 0; t < idx.length; t += 3) {
    const [a, b, c] = [at(idx[t]), at(idx[t + 1]), at(idx[t + 2])];
    const u = b.map((x, k) => x - a[k]);
    const w = c.map((x, k) => x - a[k]);
    const nrm = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
    const len = Math.hypot(...nrm);
    if (len < 1e-12) continue;
    for (let i = 0; i < pos.length; i += 3) {
      const d = ((pos[i] - a[0]) * nrm[0] + (pos[i + 1] - a[1]) * nrm[1] + (pos[i + 2] - a[2]) * nrm[2]) / len;
      if (d > 0.002) {
        warn.push(`collision "${name}" is not convex (a point stands ${(d * 1000).toFixed(0)} mm outside one of its faces)`);
        return;
      }
    }
  }
}

// Materials
const materials = root.listMaterials().map((m) => {
  const name = m.getName();
  if (!/^[a-z0-9]+(_[a-z0-9]+)*$/.test(name)) warn.push(`material "${name}" is not snake_case`);
  const hint = endsLike(name, GODOT_MATERIAL);
  if (hint) warn.push(`material "${name}" ends in "${hint}": Godot's importer gives that ending a meaning`);
  return { name, metal: m.getMetallicFactor(), rough: m.getRoughnessFactor(), alpha: m.getAlphaMode(), twoSided: m.getDoubleSided() };
});

// Textures
const textures = root.listTextures().map((t) => {
  const [w, h] = t.getSize() ?? [0, 0];
  const label = t.getName() || t.getURI() || '(unnamed)';
  if (budget && Math.max(w, h) > budget.tex) bad.push(`texture "${label}" is ${w}x${h}, the budget for ${kind} is ${budget.tex}`);
  if (w && (w & (w - 1) || h & (h - 1))) warn.push(`texture "${label}" is ${w}x${h}, not a power of two`);
  if (!['image/png', 'image/jpeg'].includes(t.getMimeType())) warn.push(`texture "${label}" is ${t.getMimeType()}, the contract says .jpg or .png`);
  return { name: label, size: `${w}x${h}`, type: t.getMimeType(), kb: Math.round((t.getImage()?.byteLength ?? 0) / 1024) };
});

// UV sets
const sets = new Map();
const painted = [];
for (const node of root.listNodes()) {
  const mesh = node.getMesh();
  if (!mesh || node.getName().startsWith('col_') || /_lod[1-9]$/.test(node.getName())) continue;
  for (const p of mesh.listPrimitives()) {
    const uv = p.listSemantics().filter((s) => s.startsWith('TEXCOORD_')).sort();
    const key = uv.join('+') || 'none';
    sets.set(key, (sets.get(key) ?? 0) + 1);
    const mat = p.getMaterial();
    if (!p.getAttribute('NORMAL')) warn.push(`"${node.getName()}" has no normals`);
    if (mat?.getBaseColorTexture() && !p.getAttribute('TEXCOORD_0')) warn.push(`"${node.getName()}" has a texture but no UV1`);
    if (!/^paint/.test(mat?.getName() ?? '')) continue;
    if (p.getAttribute('TEXCOORD_1')) painted.push({ name: node.getName(), prim: p, shared: uses.get(mesh) > 1 });
    else warn.push(`"${node.getName()}" is painted (${mat.getName()}) but has no UV2`);
  }
}
const uv2 = painted.length ? checkUv2(painted) : null;

// Draws every painted triangle into one 2048 grid: two triangles on one pixel is an overlap, two islands
// closer than 4 px is bleeding.
function checkUv2(list) {
  const S = UV2_SIZE;
  const owner = new Int32Array(S * S).fill(-1);
  const parent = [];
  const find = (i) => { while (parent[i] !== i) i = parent[i] = parent[parent[i]]; return i; };
  const tris = [];
  let outside = 0;
  for (const { name, prim, shared } of list) {
    if (shared) warn.push(`"${name}" shares its mesh with another node, so both rust in the same places`);
    const uv = prim.getAttribute('TEXCOORD_1');
    const idx = prim.getIndices()?.getArray() ?? Array.from({ length: uv.getCount() }, (_, i) => i);
    const ids = new Map();
    const e = [];
    const point = (i) => {
      uv.getElement(i, e);
      if (e[0] < -1e-4 || e[0] > 1.0001 || e[1] < -1e-4 || e[1] > 1.0001) outside++;
      const key = Math.round(e[0] * 1e5) + ',' + Math.round(e[1] * 1e5);
      if (!ids.has(key)) { ids.set(key, parent.length); parent.push(parent.length); }
      return { id: ids.get(key), x: e[0] * S, y: e[1] * S };
    };
    for (let t = 0; t < idx.length; t += 3) {
      const abc = [point(idx[t]), point(idx[t + 1]), point(idx[t + 2])];
      parent[find(abc[1].id)] = find(abc[0].id);
      parent[find(abc[2].id)] = find(abc[0].id);
      tris.push({ name, abc });
    }
  }
  let covered = 0, overlap = 0, flat = 0;
  const clash = new Map();
  tris.forEach(({ abc: [a, b, c] }, t) => {
    const area = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    if (Math.abs(area) < 1e-6) { flat++; return; }
    const x1 = Math.min(S - 1, Math.floor(Math.max(a.x, b.x, c.x))), y1 = Math.min(S - 1, Math.floor(Math.max(a.y, b.y, c.y)));
    for (let y = Math.max(0, Math.floor(Math.min(a.y, b.y, c.y))); y <= y1; y++) {
      for (let x = Math.max(0, Math.floor(Math.min(a.x, b.x, c.x))); x <= x1; x++) {
        const px = x + 0.5, py = y + 0.5;
        const wa = ((b.x - px) * (c.y - py) - (b.y - py) * (c.x - px)) / area;
        const wb = ((c.x - px) * (a.y - py) - (c.y - py) * (a.x - px)) / area;
        const wc = 1 - wa - wb;
        if (wa < 1e-4 || wb < 1e-4 || wc < 1e-4) continue;
        const at = y * S + x;
        if (owner[at] < 0) { owner[at] = t; covered++; continue; }
        overlap++;
        const pair = [tris[owner[at]].name, tris[t].name].sort().join(' / ');
        clash.set(pair, (clash.get(pair) ?? 0) + 1);
      }
    }
  });
  const island = new Int32Array(S * S);
  for (let i = 0; i < owner.length; i++) island[i] = owner[i] < 0 ? -1 : find(tris[owner[i]].abc[0].id);
  let near = 0;
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const me = island[y * S + x];
      if (me < 0) continue;
      look: for (let dy = 0; dy <= UV2_GAP; dy++) {
        for (let dx = dy ? -UV2_GAP : 1; dx <= UV2_GAP; dx++) {
          const xx = x + dx, yy = y + dy;
          if (xx < 0 || xx >= S || yy >= S) continue;
          const other = island[yy * S + xx];
          if (other >= 0 && other !== me) { near++; break look; }
        }
      }
    }
  }
  const islands = new Set(tris.map((t) => find(t.abc[0].id))).size;
  const worst = [...clash].sort((p, q) => q[1] - p[1])[0];
  if (outside) warn.push(`UV2: ${n(outside)} corners lie outside 0..1`);
  if (overlap) warn.push(`UV2: ${n(overlap)} pixels are used twice at ${S}, most of them by ${worst[0]}`);
  if (near) warn.push(`UV2: ${n(near)} pixels have another island closer than ${UV2_GAP} px at ${S}`);
  if (flat) warn.push(`UV2: ${n(flat)} triangles have no area`);
  return { islands, used: covered / (S * S), overlap, near, outside, flat };
}

for (const x of root.listExtensionsRequired().map((e) => e.extensionName)) {
  if (GODOT_REFUSES.includes(x)) bad.push(`needs ${x}, which Godot 4.8 cannot import`);
  else warn.push(`needs the extension ${x}: check that Godot reads it`);
}
if (kind === 'car' && hi[0] - lo[0] > hi[2] - lo[2]) warn.push('the car is longer from side to side than from front to back: its front has to face -Z (+Y in Blender)');
for (const mesh of root.listMeshes()) for (const p of mesh.listPrimitives()) if (!primTris(p)) bad.push(`mesh "${mesh.getName()}" has an empty piece: Godot refuses the whole file`);
if (report.issues.numErrors) bad.push(`${report.issues.numErrors} validator errors`);
if (budget && drawn > budget.tris) bad.push(`${n(drawn)} triangles, the budget for ${kind} is ${n(budget.tris)}`);

const size = nodes.length ? hi.map((v, i) => +(v - lo[i]).toFixed(3)) : [0, 0, 0];
const result = {
  file: path, kind, bytes: bytes.length, size, triangles: { drawn, lod: total('lod'), collision: total('collision'), stored },
  validator: { errors: report.issues.numErrors, warnings: report.issues.numWarnings, issues: [...issues.values()] },
  nodes, materials, textures, uvSets: Object.fromEntries(sets), uv2, overBudget: bad, warnings: warn,
};
if (asJson) console.log(JSON.stringify(result, null, 1));
else {
  const head = (t) => console.log('\n' + t);
  console.log(`${basename(path)}  ${(bytes.length / 1048576).toFixed(2)} MB  ${size.join(' x ')} m (X right, Y up, Z back)`);
  head(`Validator: ${report.issues.numErrors} errors, ${report.issues.numWarnings} warnings, ${report.issues.numInfos + report.issues.numHints} notes`);
  const level = ['ERROR', 'warning', 'note', 'hint'];
  for (const i of issues.values()) console.log(`  ${level[i.severity]} ${i.code} x${i.times}: ${i.message} ${i.at}`);
  head(`Triangles: ${n(drawn)} drawn` + (budget ? ` of ${n(budget.tris)} (${kind}, ${Math.round((100 * drawn) / budget.tris)}%)` : ' (no budget: pass --kind)')
    + `, ${n(total('lod'))} in _lod nodes, ${n(total('collision'))} in col_ nodes, ${n(stored)} stored`);
  for (const x of [...nodes].sort((a, b) => b.tris - a.tris)) console.log(`  ${n(x.tris).padStart(8)}  ${x.name}  [${[...new Set(x.mats)].join(', ')}]`);
  const surfaces = nodes.filter((x) => x.role === 'drawn').reduce((s, x) => s + x.mats.length, 0);
  head(`Materials: ${materials.length}, ${surfaces} surfaces to draw`);
  for (const m of materials) console.log(`  ${m.name}  metal ${+m.metal.toFixed(2)}, rough ${+m.rough.toFixed(2)}${m.alpha === 'OPAQUE' ? '' : ', ' + m.alpha}${m.twoSided ? ', two-sided' : ''}`);
  head(`Textures: ${textures.length}`);
  for (const t of textures) console.log(`  ${t.name}  ${t.size}  ${t.type}  ${n(t.kb)} KB`);
  head('UV sets: ' + [...sets].map(([k, v]) => `${k} on ${v} surfaces`).join(', '));
  if (uv2) console.log(`  UV2 of painted parts: ${uv2.islands} islands, ${(100 * uv2.used).toFixed(1)}% of the sheet used`);
  head(`Against the contract: ${bad.length} over, ${warn.length} to look at`);
  for (const b of bad) console.log('  OVER  ' + b);
  for (const w of warn) console.log('  look  ' + w);
}
process.exitCode = bad.length ? 1 : 0;
