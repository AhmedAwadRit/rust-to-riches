// Takes triangles out of an exported car where nobody can see the difference.
//   node slim.mjs in.glb out.glb [scale of all tolerances, 1]
// Edges are only collapsed onto vertices that are already there, so exact normals, UV1 and the UV2 atlas stay valid.
// The .blend keeps the full mesh. Packages come from native/tools/gltf.
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readFileSync } from 'node:fs';

const here = dirname(fileURLToPath(import.meta.url));
const tools = resolve(here, '../../tools/gltf/package.json');
const need = createRequire(tools);
const { NodeIO } = await import(pathToFileURL(need.resolve('@gltf-transform/core')));
const { weld, prune, dedup } = await import(pathToFileURL(need.resolve('@gltf-transform/functions')));
const { MeshoptSimplifier } = await import(pathToFileURL(need.resolve('meshoptimizer')));

const [src, dst, scale = '1'] = process.argv.slice(2);
if (!src || !dst) { console.error('usage: node slim.mjs in.glb out.glb [scale]'); process.exit(2); }

// Tolerance in millimeters by name, first match wins. `n` is what a change of normal of 1 (57 degrees) counts for, in millimeters:
// high on glossy skins, low on rubber and on things in the dark.
const RULES = [
  [/^(col_|needle_|light_warn)/, null],
  [/^bolt_/, { mm: 0.12, n: 0.5, open: 1 }],
  [/^(body_side|body_roof|body_ends|body_back|body_bed|fender_|part_tail_panel|hinge_(hood|hatch|trunk|tailgate|engine|door|fuel))/, { mm: 0.25, n: 4, fixed: 1 }],
  [/^glass_(windshield|hatch|rear|door|quarter)/, { mm: 0.25, n: 3, fixed: 1 }],
  [/^(part_wheel_spare|part_shoes|body_strikers|door_latch|part_pads)/, { mm: 1.0, n: 1.2, open: 1 }],
  [/^(tire_)/, { mm: 0.75, n: 1.5, open: 1 }],
  [/^part_wheel_/, { mm: 0.45, n: 1.8, open: 1 }],
  [/^(body_floor|body_trunk|body_lines|part_rail|part_propshaft|part_differential|part_axle|part_crossmember|part_panhard|gearbox_tail|part_tank|part_beam|part_subframe|part_exhaust|part_antiroll|part_arm|part_hub|part_strut|part_shock|part_spring|part_driveshaft|part_rack|part_tie|part_disc|part_drum|part_caliper)/, { mm: 0.8, n: 1.7, open: 1 }],
  [/^(seal_|part_seal|drip_|belts|part_loom|part_hose|carpet|mats|headliner|visors|trim_|parcel|trunk|cabin_fit|pedal)/, { mm: 0.7, n: 1.6, open: 1 }],
  [/^(part_seat|part_bench|door_card)/, { mm: 1.1, n: 2.2, open: 1 }],
  [/^(body_front|body_shuts|hood_inner|hatch_inner|trunk_inner|tailgate_inner|engine_inner|door_inner)/, { mm: 0.6, n: 1.7 }],
  [/^(cowl|bumper|grille|lamp_|light_|glass_head|wiper|mirror)/, { mm: 0.4, n: 2.0, open: 1 }],
  [/./, { mm: 0.5, n: 1.8, open: 1 }],
];

await MeshoptSimplifier.ready;
const io = new NodeIO();
const doc = await io.read(src);
const names = new Map();
for (const n of doc.getRoot().listNodes()) if (n.getMesh() && !names.has(n.getMesh())) names.set(n.getMesh(), n.getName());
await doc.transform(weld());

/** When a small step closes, both of its sides can end as the same triangle. Two of them lie in one place, flicker, and share texels in the atlas. Keep one; on paint drop both when they face opposite ways (elsewhere that can be a thin sheet made on purpose, seen from both sides). */
function single(ix, pos, paint) {
  const key = (k) => `${pos[k * 3].toFixed(6)},${pos[k * 3 + 1].toFixed(6)},${pos[k * 3 + 2].toFixed(6)}`;
  const seen = new Map(), dead = new Set();
  for (let t = 0; t < ix.length; t += 3) {
    const k = [key(ix[t]), key(ix[t + 1]), key(ix[t + 2])];
    if (k[0] === k[1] || k[1] === k[2] || k[0] === k[2]) { dead.add(t); continue; }
    const low = k.indexOf([...k].sort()[0]), a = k[low], b = k[(low + 1) % 3], c = k[(low + 2) % 3];
    if (seen.has(`${a}|${b}|${c}`)) dead.add(t);
    else if (paint && seen.has(`${a}|${c}|${b}`)) { dead.add(t); dead.add(seen.get(`${a}|${c}|${b}`)); seen.delete(`${a}|${c}|${b}`); }
    else seen.set(`${a}|${b}|${c}`, t);
  }
  return dead.size ? new Uint32Array([...Array(ix.length / 3).keys()].filter((t) => !dead.has(t * 3)).flatMap((t) => [ix[t * 3], ix[t * 3 + 1], ix[t * 3 + 2]])) : ix;
}

let before = 0, after = 0;
const rows = [];
for (const [mesh, name] of names) {
  const rule = RULES.find(([re]) => re.test(name))[1];
  let a = 0, b = 0;
  for (const p of mesh.listPrimitives()) {
    const idx = new Uint32Array(p.getIndices().getArray());
    a += idx.length / 3;
    if (!rule || idx.length < 60) { b += idx.length / 3; continue; }
    const pos = new Float32Array(p.getAttribute('POSITION').getArray());
    const nrm = p.getAttribute('NORMAL').getArray();
    const uv2 = p.getAttribute('TEXCOORD_1')?.getArray();
    const uv1 = p.getAttribute('TEXCOORD_0')?.getArray();
    const n = pos.length / 3, k = 5;
    const at = new Float32Array(n * k);
    const painted = p.getMaterial()?.getName().startsWith('paint_') && uv2;
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < 3; j++) at[i * k + j] = nrm[i * 3 + j];
      const t = painted ? uv2 : uv1;
      if (t) { at[i * k + 3] = t[i * 2]; at[i * k + 4] = t[i * 2 + 1]; }
    }
    const w = rule.n / 1000, m = (rule.mm * (rule.fixed ? 1 : Number(scale))) / 1000;
    // A texture may slide by about the same distance as the surface; on the atlas 1.0 is roughly 4.6 m.
    const u = painted ? 1.2 : 0.12;
    const [out] = MeshoptSimplifier.simplifyWithAttributes(idx, pos, 3, at, k, [w, w, w, u * 0.25, u * 0.25], null, 3, m, painted || !rule.open ? ['ErrorAbsolute'] : ['ErrorAbsolute', 'Permissive', 'PreserveFolds']);
    let kept = out.length ? single(out, pos, painted) : idx;
    if (!kept.length) { kept = idx; console.log(`${name}: ${p.getMaterial()?.getName()} would vanish, left as it is`); } // a tiny piece that would vanish stays as it was: Godot refuses a whole car for one empty mesh
    p.getIndices().setArray(kept);
    b += kept.length / 3;
  }
  const times = doc.getRoot().listNodes().filter((x) => x.getMesh() === mesh).length;
  before += a * times; after += b * times;
  rows.push([name, a, b, times]);
}
await doc.transform(prune({ keepLeaves: true, keepAttributes: true, keepIndices: true }), dedup());
await io.write(dst, doc);
rows.sort((x, y) => y[2] * y[3] - x[2] * x[3]);
for (const [name, a, b, t] of rows.slice(0, 110)) console.log(String(Math.round(b * t)).padStart(7), String(Math.round(a * t)).padStart(7), name + (t > 1 ? ` x${t}` : ''));
console.log(`${Math.round(before)} -> ${Math.round(after)} triangles`);

// What is drawn with hood and hatch shut: without the lists of the data file, and without what hangs below them.
const lists = JSON.parse(readFileSync(resolve(here, `../../vehicles/data/${process.env.CAR ?? 'pico'}.json`), 'utf8')).hide_when;
const LIDS = ['hood_shut', 'hatch_shut', 'trunk_shut', 'engine_shut'];
const count = (...keys) => {
  const res = keys.flatMap((k) => lists[k] ?? []).map((g) => new RegExp('^' + g.replaceAll('*', '.*') + '$'));
  let tris = 0, draws = 0;
  const walk = (n) => {
    if (n.getName().startsWith('col_') || res.some((r) => r.test(n.getName()))) return;
    for (const p of n.getMesh()?.listPrimitives() ?? []) { tris += p.getIndices().getCount() / 3; draws++; }
    n.listChildren().forEach(walk);
  };
  doc.getRoot().listScenes()[0].listChildren().forEach(walk);
  return `${tris} triangles, ${draws} surfaces`;
};
console.log('drawn, all: ' + count() + '\n  hood and hatch shut: ' + count(...LIDS) + '\n  and wheels on: ' + count(...LIDS, 'wheels_on') + '\n  and from more than 9 m: ' + count(...LIDS, 'far'));
