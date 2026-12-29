import test from 'node:test';
import assert from 'node:assert/strict';
import { makeRng } from '../src/sim/rng.js';
import { MODELS } from '../src/sim/models.js';
import { FAULTS, SYMPTOMS, CHECKS } from '../src/sim/faults.js';
import { SELLERS, BUYERS } from '../src/sim/people.js';
import { createCar, runCheck, suspicions, realFaults, hasFault, appraise, trueWorth, cleanValue } from '../src/sim/car.js';
import { openBuy, playCard, makeOffer, evidenceCards, walkAway, openSell, raiseNext, answer } from '../src/sim/haggle.js';
import * as G from '../src/sim/game.js';

const everyModel = Object.keys(MODELS);
const cars = (n, fn) => { for (let i = 0; i < n; i++) { const r = makeRng(i * 977 + 3); fn(createCar(r, { model: r.pick(everyModel), id: 'x' + i, rough: r.next() }), r); } };

test('every fault can be found and every symptom has a cause', () => {
  for (const s of Object.values(SYMPTOMS)) { assert.ok(s.causes.length, s.id); assert.ok(CHECKS[s.check], s.id); }
  for (const f of Object.values(FAULTS)) for (const s of Object.keys(f.signs)) assert.ok(SYMPTOMS[s], `${f.id} -> ${s}`);
  const settled = new Set(Object.values(CHECKS).flatMap((c) => c.settles ?? []));
  for (const f of Object.values(FAULTS)) {
    const sure = Object.entries(f.signs).some(([s, p]) => p >= 1 && SYMPTOMS[s].causes.length === 1);
    assert.ok(settled.has(f.id) || sure, `${f.id} can never be proven`);
  }
});
test('diagnosis never proves a fault the car does not have, nor clears one it has', () => {
  cars(600, (car, r) => {
    for (const c of r.shuffle(Object.keys(CHECKS)).slice(0, r.int(1, 14))) runCheck(car, c);
    for (const f of car.known.proven) assert.ok(hasFault(car, f), `false proof of ${f}`);
    for (const f of car.known.cleared) assert.ok(!hasFault(car, f), `wrongly cleared ${f}`);
    for (const s of suspicions(car)) assert.ok(s.causes.length > 1);
  });
});
test('all checks together solve every car', () => {
  cars(300, (car) => {
    for (const c of Object.keys(CHECKS)) runCheck(car, c);
    assert.deepEqual(suspicions(car), []);
    for (const f of realFaults(car)) assert.ok(car.known.proven.includes(f), f);
  });
});
test('money stays sane', () => {
  cars(400, (car) => {
    const t = trueWorth(car).value;
    assert.ok(Number.isFinite(t) && t > 0);
    assert.ok(t <= cleanValue(car) * 1.001);
    assert.ok(appraise(car).value >= t);
  });
});
test('proof moves a seller further than suspicion, and they never go under the floor', () => {
  let proven = 0, suspect = 0, n = 0, m = 0;
  cars(500, (car, r) => {
    const P = SELLERS.commuter;
    const v = cleanValue(car), l = { sellerName: 'T', ask: v * 0.9, reserve: v * 0.7, knows: [] };
    for (const c of ['start', 'hood', 'compression']) runCheck(car, c);
    const h = openBuy(r, P, l, car);
    for (const card of evidenceCards(car)) {
      if (card.body) continue;
      const before = h.limit; playCard(h, r, P, card, car);
      const cut = (before - h.limit) / card.drop;
      if (card.kind === 'proven') { proven += cut; n++; } else { suspect += cut; m++; }
    }
    assert.ok(h.limit >= h.low - 1e-6, `limit ${h.limit} low ${h.low}`); assert.ok(h.theirs >= h.limit * 0.95, `theirs ${h.theirs} limit ${h.limit}`);
  });
  assert.ok(n > 20 && m > 20); assert.ok(proven / n > suspect / m);
});
test('offering the asking price always buys the car, and insults end deals', () => {
  const r = makeRng(5), car = createCar(r, { model: 'pico', id: 'a' });
  const l = { sellerName: 'T', ask: 1000, reserve: 700, knows: [] };
  const a = openBuy(r, SELLERS.trader, l, car);
  assert.equal(makeOffer(a, r, SELLERS.trader, 1000).effect, 'deal'); assert.equal(a.price, 1000);
  const b = openBuy(r, SELLERS.kid, l, car);
  makeOffer(b, r, SELLERS.kid, 100); makeOffer(b, r, SELLERS.kid, 100);
  assert.equal(b.over, 'dead');
  assert.equal(walkAway(openBuy(r, SELLERS.kid, l, car), r, SELLERS.kid).effect, 'left');
});
test('a save survives JSON and replays identically', () => {
  const a = G.newGame(42), b = JSON.parse(JSON.stringify(a));
  G.endDay(a); G.endDay(b); G.endDay(a); G.endDay(b);
  assert.deepEqual(JSON.parse(JSON.stringify(a)), JSON.parse(JSON.stringify(b)));
});
test('a wrong repair costs money and fixes nothing; a right one clears the fault', () => {
  const g = G.newGame(1); g.cash = 5000;
  const r = makeRng(9); let car;
  do { car = createCar(r, { model: 'pico', id: 'z', rough: 0.9 }); } while (!hasFault(car, 'headGasket') || hasFault(car, 'rings'));
  g.cars.push(car);
  runCheck(car, 'start');
  assert.ok(G.fitPart(g, car, 'rings', 'new').ok); assert.ok(hasFault(car, 'headGasket'));
  g.used = 0;
  const before = g.cash; assert.ok(G.fitPart(g, car, 'headGasket', 'oem').ok);
  assert.ok(!hasFault(car, 'headGasket')); assert.ok(g.cash < before);
  assert.ok(!car.known.seen.includes('whiteSmoke'), 'you must look again after a repair');
});
test('lying to a buyer is remembered', () => {
  let came = 0;
  for (let i = 0; i < 60; i++) {
    const g = G.newGame(i), r = makeRng(i), car = createCar(r, { model: 'wagon', id: 'q', rough: 0.9 });
    car.disclosed = []; g.cars.push(car);
    for (const c of Object.keys(CHECKS)) runCheck(car, c);
    G.sell(g, car, 3000, { who: 'T', lies: [], discussed: [] });
    came += g.comebacks.length;
  }
  assert.ok(came > 20);
  for (let i = 0; i < 40; i++) {
    const g = G.newGame(i), r = makeRng(i), car = createCar(r, { model: 'wagon', id: 'q', rough: 0.9 });
    for (const c of Object.keys(CHECKS)) runCheck(car, c);
    car.known.magnet = true; car.disclosed = G.admissible(car).map((a) => a.id); g.cars.push(car);
    const rep = g.rep; G.sell(g, car, 3000, { who: 'T', lies: [], discussed: [] });
    assert.equal(g.comebacks.length, 0, 'full honesty has no comebacks'); assert.ok(g.rep > rep);
  }
});

test('rank works at a loss, and one sale brings back one angry buyer at most', () => {
  const g = G.newGame(5); g.stats.profit = -300; assert.equal(typeof G.rankOf(g), 'string');
  for (let s = 1; s < 60; s++) {
    const x = G.newGame(s), l = x.listings[0]; x.cash = 99999; G.buy(x, l, l.ask); const car = x.cars[0]; G.listForSale(x, car, 2000, []);
    G.sell(x, car, 2000, { who: 'Test Buyer', lies: [], discussed: [] }); assert.ok(x.comebacks.length <= 1); assert.ok(x.comebacks.every((c) => c.refund <= 1700 && c.fault !== 'seats'));
  }
});
