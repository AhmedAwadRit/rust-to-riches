import test from 'node:test';
import assert from 'node:assert/strict';
import { makeRng } from '../src/sim/rng.js';
import { MODELS, MODEL_LIST } from '../src/sim/models.js';
import { FAULTS, CHECKS } from '../src/sim/faults.js';
import { createCar, runCheck, faultDrop } from '../src/sim/car.js';
import * as G from '../src/sim/game.js';
import * as N from '../src/sim/notebook.js';
import { SELLERS } from '../src/sim/people.js';
import { openBuy, playCard } from '../src/sim/haggle.js';
import { openLot, tell } from '../src/sim/auction.js';
import cars from '../src/render/cars.json' with { type: 'json' };
import { existsSync } from 'node:fs';

const make = (model, signs, seed = 4) => { const c = createCar(makeRng(seed), { model, id: 'c', rough: 0.4 }); c.signs = structuredClone(signs); return c; };

test('every car has a body, a picture of its shape, three weak spots and something that lasts', () => {
  for (const m of MODEL_LIST) {
    assert.ok(cars[m.id], `${m.id} has no body data`); assert.ok(existsSync(`public/models/${m.id}.glbz`), `${m.id} has no model`); assert.ok(existsSync(`public/models/${m.id}_ao.webp`), `${m.id} has no shading`);
    assert.equal(m.weak.length, 3, m.id); assert.ok(m.solid.length >= 2, m.id);
    for (const f of [...m.weak, ...m.solid]) assert.ok(FAULTS[f] && !FAULTS[f].benign, `${m.id}: ${f}`);
    assert.ok(!m.weak.some((f) => m.solid.includes(f)), m.id); assert.ok(m.weak.every((f) => FAULTS[f].fixable), `${m.id}: a weak spot nobody can fix`);
  }
});

test('weak spots turn up often, and the solid parts hardly ever', () => {
  for (const m of MODEL_LIST) {
    const n = 500, has = {}; for (let s = 1; s <= n; s++) for (const f of Object.keys(createCar(makeRng(s * 7), { model: m.id, id: 'c', rough: 0.6 }).signs)) has[f] = (has[f] ?? 0) + 1;
    for (const f of m.weak) assert.ok(has[f] / n > 0.25 && has[f] / n < 0.62, `${m.id} ${f}: ${has[f] / n}`);
    for (const f of m.solid) assert.ok((has[f] ?? 0) / n < 0.05, `${m.id} ${f}: ${has[f] / n}`);
  }
});

test('every weak spot can be proven by checks alone', () => {
  for (const m of MODEL_LIST) for (const f of m.weak) {
    const car = make(m.id, { [f]: Object.keys(FAULTS[f].signs) }); for (const c of Object.keys(CHECKS)) runCheck(car, c); assert.ok(car.known.proven.includes(f), `${m.id} ${f}`);
  }
});

test('you learn a weak spot by proving it, once, and only for that kind of car', () => {
  const g = G.newGame(3), [w] = MODELS.nonna.weak, car = make('nonna', { [w]: Object.keys(FAULTS[w].signs), tires: ['baldTires'] });
  assert.deepEqual(N.learn(g, car), []); car.known.proven = ['tires']; assert.deepEqual(N.learn(g, car), []);
  car.known.proven = ['tires', w]; assert.deepEqual(N.learn(g, car), [w]); assert.deepEqual(N.learn(g, car), []);
  assert.deepEqual(N.habits(g, 'nonna'), [w]); assert.deepEqual(N.habits(g, 'pico'), []);
});

test('checks in the workshop and at the seller both write in the notebook', () => {
  const [w] = MODELS.pico.weak; const g = G.newGame(3), l = g.listings.find((x) => x.car.model === 'pico'); l.car.signs = { [w]: Object.keys(FAULTS[w].signs) }; G.startVisit(g, l.id); l.left = 999;
  const got = Object.keys(CHECKS).filter((c) => !CHECKS[c].tool).flatMap((c) => G.checkListing(g, l, c).learned ?? []); assert.deepEqual(got, [w]);
  const g2 = G.newGame(3), own = make('pico', { [w]: Object.keys(FAULTS[w].signs) }); Object.assign(own, { status: 'bay', slot: 0 }); g2.cars = [own]; assert.ok(Object.keys(CHECKS).some((c) => { g2.used = 0; return G.checkOwn(g2, own, c).learned?.includes(w); }));
});

test('knowing all three makes every check on that car a minute quicker', () => {
  const g = G.newGame(3), car = make('pico', {}); assert.equal(N.minutes(g, car, 'under'), CHECKS.under.min);
  g.notes.pico = { habits: MODELS.pico.weak.slice(0, 2) }; assert.equal(N.minutes(g, car, 'under'), CHECKS.under.min); assert.equal(N.mastered(g, 'pico'), false);
  g.notes.pico = { habits: [...MODELS.pico.weak] }; assert.equal(N.minutes(g, car, 'under'), CHECKS.under.min - 1); assert.equal(N.mastered(g, 'pico'), true);
  const l = g.listings.find((x) => x.car.model === 'pico'); G.startVisit(g, l.id); const left = l.left; G.checkListing(g, l, 'under'); assert.equal(left - l.left, CHECKS.under.min - 1);
});

test('the notebook says what you know about this very car, not what is really wrong with it', () => {
  const g = G.newGame(3), w = MODELS.pico.weak; g.notes.pico = { habits: [...w] };
  const sick = make('pico', Object.fromEntries(w.map((f) => [f, Object.keys(FAULTS[f].signs)]))), fine = make('pico', {});
  assert.deepEqual(N.spots(g, sick), N.spots(g, fine)); assert.ok(N.spots(g, sick).every((x) => x.state === 'unknown' && x.checks.length));
  for (const c of Object.keys(CHECKS)) { runCheck(sick, c); runCheck(fine, c); } assert.ok(N.spots(g, sick).every((x) => x.state === 'bad')); assert.ok(N.spots(g, fine).every((x) => x.state === 'ok'));
});

test('you can bluff about a weak spot you have not checked, once', () => {
  const g = G.newGame(3), w = MODELS.pico.weak, car = make('pico', {}); assert.deepEqual(N.bluffs(g, car), []);
  g.notes.pico = { habits: w.slice(0, 2) }; const cards = N.bluffs(g, car); assert.deepEqual(cards.map((c) => c.fault), w.slice(0, 2)); assert.ok(cards.every((c) => c.kind === 'habit' && c.drop < faultDrop(car, c.fault) * 0.3));
  runCheck(car, 'under'); for (const c of Object.keys(CHECKS)) runCheck(car, c); assert.deepEqual(N.bluffs(g, car), [], 'nothing left to bluff about once you have looked');
  const fresh = make('pico', {}), r = makeRng(2), P = SELLERS.commuter, h = openBuy(r, P, { sellerName: 'X', ask: 2000, reserve: 1500, knows: [] }, fresh), [a, b] = N.bluffs(g, fresh);
  assert.notEqual(playCard(h, r, P, a, fresh).effect, 'none'); assert.equal(playCard(h, r, P, b, fresh).effect, 'none');
});

test('a bluff can cost patience, and never tells you the car is fine', () => {
  const g = G.newGame(3); g.notes.pico = { habits: [...MODELS.pico.weak] }; const seen = { cut: 0, shrug: 0, confess: 0 };
  for (let s = 1; s < 200; s++) { const has = s % 2, car = make('pico', has ? { [MODELS.pico.weak[0]]: Object.keys(FAULTS[MODELS.pico.weak[0]].signs) } : {}), r = makeRng(s), P = SELLERS.commuter, h = openBuy(r, P, { sellerName: 'X', ask: 2000, reserve: 1500, knows: has ? [MODELS.pico.weak[0]] : [] }, car), t = h.temper, was = h.theirs;
    const x = playCard(h, r, P, N.bluffs(g, car)[0], car); seen[x.effect]++; if (x.effect === 'shrug') { assert.ok(h.temper < t); assert.equal(h.theirs, was); assert.equal(x.reveal, undefined); } if (x.effect === 'confess') assert.ok(has); }
  assert.ok(seen.cut > 15 && seen.shrug > 15 && seen.confess > 15, JSON.stringify(seen));
});

test('buyers pay extra for a weak spot that has been done, but only with a receipt', () => {
  const fit = (model, id, source) => { const g = G.newGame(3); g.cash = 1e6; const car = make(model, { [id]: Object.keys(FAULTS[id].signs) }); Object.assign(car, { status: 'bay', spent: 0, hours: 0 }); g.cars = [car]; const r = G.fitPart(g, car, id, source); return car.receipts[0].bonus / r.cost; };
  const id = MODELS.pico.weak[0], other = MODEL_LIST.find((m) => !m.weak.includes(id)).id;
  assert.ok(fit('pico', id, 'new') > fit(other, id, 'new') + 0.2); assert.equal(fit('pico', id, 'scrap'), 0);
});

test('buyers look harder at the usual trouble', () => {
  const caught = (weak) => { const was = MODELS.pico.weak; MODELS.pico.weak = weak; let n = 0; for (let s = 1; s <= 400; s++) { const g = G.newGame(s), id = 'clutchCable', car = make('pico', { [id]: Object.keys(FAULTS[id].signs) }, s); Object.assign(car, { status: 'bay', paid: 1, spent: 0, hours: 0 }); g.cars = [car]; g.rep = 60; G.listForSale(g, car, 500, []); G.endDay(g); for (const v of g.visits) if (v.findings.some((f) => f.fault === id)) n++; } MODELS.pico.weak = was; return n; };
  const usual = caught(['clutchCable', 'belt', 'plugs']), odd = caught(['plugs', 'belt', 'tires']); assert.ok(odd > 20 && usual > odd * 1.1, `${usual} against ${odd}`);
});

test('a garage saved before the notebook existed still opens', () => { const g = G.newGame(3); delete g.notes; G.upgradeSave(g); assert.deepEqual(g.notes, {}); assert.deepEqual(N.habits(g, 'pico'), []); });

test('a room full of bidders does not fall for a bluff', () => {
  const g = G.newGame(3); g.notes.wagon = { habits: [...MODELS.wagon.weak] }; const car = make('wagon', {}), A = openLot({ car, limits: { trader: 5000, heart: 5000 }, start: 500 }, { purse: 9000 }), was = { ...A.limits };
  const card = N.bluffs(g, car)[0]; assert.ok(card); assert.equal(tell(A, card).ok, false); assert.deepEqual(A.limits, was); assert.deepEqual(A.told, []);
});

test('the notes only suggest a check you can do where you are', () => {
  const g = G.newGame(3), car = make('quarry', {}); g.tools = ['magnet'];
  assert.equal(CHECKS[N.nextCheck(g, car, 'synchro')].drive, true, 'on the street you can drive it');
  assert.equal(N.nextCheck(g, car, 'synchro', { drive: false }), null, 'nobody drives a car at an auction');
  g.tools.push('ramps'); assert.equal(N.nextCheck(g, car, 'synchro', { drive: false }), 'ramps');
  car.known.checks.push('gears'); assert.equal(N.nextCheck(g, car, 'synchro'), 'ramps', 'the drive is done, so use the tool');
});
