import test from 'node:test';
import assert from 'node:assert/strict';
import { makeRng } from '../src/sim/rng.js';
import { createCar } from '../src/sim/car.js';
import { buildLayout, Surface, T, W, H } from '../src/surface/surface.js';

// A flat 4 m x 1 m panel stands in for a car door side.
const q = (x, y) => [x, y, 0, 0, 0, 1, (x + 2.1) * 48 / W, y * 48 / H];
const tris = new Float32Array([...q(-2, 0.2), ...q(2, 0.2), ...q(2, 1.2), ...q(-2, 0.2), ...q(2, 1.2), ...q(-2, 1.2)]);
const layout = buildLayout(tris, new Uint8Array([0, 0]), ['doorFL']);
const info = { axF: 1.3, axR: -1.2, r: 0.3, arch: 0.36, sill: 0.2, front: 2, rear: -2, height: 1.4, width: 1.6 };
const make = (over = {}) => { const car = createCar(makeRng(4), { model: 'sedan', id: 'a', rough: 0.8 }); Object.assign(car.body, { rustLevel: 0.7, cover: 0, dirt: 0.5, mismatch: null }, over); const s = new Surface(layout); s.generate(car, info); return { car, s }; };
const sweep = (s, tool, r = 0.14, times = 12) => { let pct = 0; for (let i = 0; i < times; i++) for (let x = -2; x <= 2; x += 0.1) for (let y = 0.2; y <= 1.2; y += 0.1) pct += s.brush(tool, [x, y, 0], [0, 0, 1], r, 0.3).pct; return pct; };

test('texels cover the panel at the right density', () => assert.ok(Math.abs(layout.valid.length - 4 * 48 * 48) < 700, layout.valid.length));
test('rust coverage matches what the car was rolled with', () => { const { s } = make(); assert.ok(Math.abs(s.measure().rust - 0.24 * 0.7 ** 1.3) < 0.01); });
test('grind, prime and paint removes rust for good', () => {
  const { car, s } = make(); sweep(s, 'grinder'); assert.equal(s.measure().rust, 0); sweep(s, 'primer', 0.2, 2); sweep(s, 'paint', 0.2, 3);
  const m = s.measure(car); assert.ok(m.fresh > 0.98); assert.equal(m.hidden, 0);
  for (let d = 0; d < 20; d++) s.bubble(d, makeRng(d)); assert.equal(s.measure().rust, 0);
});
test('painting over rust hides it, then it comes back', () => {
  const { s } = make(); const before = s.measure().rust; sweep(s, 'paint', 0.2, 3);
  const m = s.measure(); assert.equal(m.rust, 0); assert.ok(m.hidden > before * 0.95);
  for (let d = 0; d < 6; d++) s.bubble(d, makeRng(d)); assert.ok(s.measure().rust > 0.01);
});
test('sellers cover rust with filler a magnet can find', () => { const { s } = make({ cover: 0.6 }); const m = s.measure(); assert.ok(m.hidden > 0.03 && m.rust > 0.01); let f = 0; for (const v of layout.valid) f += s.data[v * 4 + 3] > 0; assert.ok(f > 200); });
test('a surface survives saving', () => { const { s } = make({ cover: 0.4 }); const t = new Surface(layout); assert.ok(t.decode(s.encode())); const a = s.measure(), b = t.measure(); for (const k of ['rust', 'hidden', 'bare']) assert.ok(Math.abs(a[k] - b[k]) < 0.02, k); });

// Up to a tenth of a real car's paint sits behind bumpers and trim. Nobody can reach it, so nobody should be charged for it.
const half = Math.floor(layout.valid.length / 2), tucked = () => { const open = new Uint8Array(W * H).fill(1); layout.valid.forEach((v, i) => { if (i < half) open[v] = 0; }); return new Surface({ ...layout, open, openCount: layout.valid.length - half }); };
test('paint nobody can reach does not count against the car', () => {
  const s = tucked(); for (const v of layout.valid) { s.data[v * 4] = 255; s.data[v * 4 + 1] = 0; }
  assert.equal(s.measure().rust, 1);
  layout.valid.forEach((v, i) => { if (i >= half) s.data[v * 4] = 0; });
  assert.equal(s.measure().rust, 0); assert.equal(s.left('grinder'), 0);
});
test('the paid helper charges for paint you can see and does the rest free', () => {
  const s = tucked(); for (const v of layout.valid) { s.data[v * 4] = 0; s.data[v * 4 + 1] = 0; }
  assert.equal(s.finish('paint', 100, true), 100); assert.equal(s.measure().fresh, 1); assert.equal(s.left('paint', true), 0);
});
