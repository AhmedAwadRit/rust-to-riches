import test from 'node:test';
import assert from 'node:assert/strict';
import * as G from '../src/sim/game.js';
import * as V from '../src/sim/rival.js';
import { makeRng } from '../src/sim/rng.js';
import { FAULTS } from '../src/sim/faults.js';
import { BUYERS, SELLERS } from '../src/sim/people.js';
import { createCar, realFaults } from '../src/sim/car.js';
import { openSell, raiseNext, answer, openBuy, playCard, evidenceCards } from '../src/sim/haggle.js';
import { openLot, beat, BIDDERS, nextPrice } from '../src/sim/auction.js';

const until = (g, ok, max = 60) => { let n = 0; while (!ok(g) && n++ < max) { g.cash = Math.max(g.cash, 4000); G.endDay(g); } return ok(g); };
const eyed = (seed) => { const g = G.newGame(seed); assert.ok(until(g, (x) => x.rival.eye)); return g; };
const stocked = (seed) => { const g = G.newGame(seed); assert.ok(until(g, (x) => x.rival.lot.length)); return g; };

test('Rico says which car is next, and has it by morning if you leave it', () => {
  for (let s = 1; s <= 20; s++) {
    const g = eyed(s * 7), l = g.listings.find((x) => x.id === g.rival.eye); assert.ok(l, 'the marked car is in the paper');
    const rep = G.endDay(g); assert.equal(rep.rival.took?.id, l.car.id); assert.ok(!g.listings.includes(l)); assert.ok(g.rival.lot.some((x) => x.car === l.car));
  }
});
test('Rico leaves you alone for the first days and always leaves cars you can afford', () => {
  for (let s = 1; s <= 40; s++) {
    const g = G.newGame(s * 11); for (let d = 0; d < 25 && !g.over; d++) {
      if (g.day < 3) assert.equal(g.rival.eye, null);
      if (g.rival.eye) assert.ok(g.listings.filter((l) => l.id !== g.rival.eye && l.ask <= Math.max(700, g.cash) * 1.15).length >= 2);
      g.cash = Math.max(g.cash, 600); G.endDay(g);
    }
  }
});
test('buying the car Rico wanted is noticed', () => {
  const g = eyed(3), l = g.listings.find((x) => x.id === g.rival.eye), before = g.rival.heat; g.cash = 50000;
  const r = G.buy(g, l, l.ask); assert.ok(r.ok && r.snatched); assert.ok(g.rival.heat > before); assert.equal(g.rival.eye, null);
});
test('Rico paints over rust, and you still know about it if you went to see the car first', () => {
  let seen = 0, blind = 0; for (let s = 1; s <= 30; s++) {
    const g = eyed(s * 5), l = g.listings.find((x) => x.id === g.rival.eye), visit = s % 2 === 0, rust = l.car.body.metrics.rust, hid = l.car.body.metrics.hidden, painted = l.car.body.cover >= 0.9;
    if (visit) { G.startVisit(g, l.id); G.checkListing(g, l, 'hood'); G.checkListing(g, l, 'start'); } const knew = l.car.known.proven.slice(); G.endDay(g);
    const m = l.car.body.metrics; assert.ok(m.rust < rust || rust < 0.002 || painted, 'unless the last owner had already hidden it all'); assert.ok(m.hidden >= hid); assert.deepEqual(l.car.known.proven, knew);
    const can = V.dirtOn(g.rival.lot.find((x) => x.car === l.car)).some((d) => d.id === 'hidden'); if (m.hidden > 0.012) { assert.equal(can, visit); visit ? seen++ : blind++; }
  }
  assert.ok(seen > 5 && blind > 5);
});
test('you can go across the road, haggle and buy from Rico', () => {
  const g = stocked(9), l = g.rival.lot[0], used = g.used, cash = g.rival.cash, heat = g.rival.heat; g.cash = 90000;
  const r = G.startVisit(g, l.id); assert.ok(r.ok); assert.equal(g.used - used, G.RIVAL_HOURS); assert.ok(l.ask > l.reserve);
  l.car.known.proven = realFaults(l.car).slice(0, 1); const h = openBuy(makeRng(1), SELLERS.rico, l, l.car), first = h.theirs; playCard(h, makeRng(1), SELLERS.rico, evidenceCards(l.car)[0], l.car); assert.ok(h.theirs < first, 'proof works on Rico too');
  assert.ok(G.buy(g, l, l.ask).ok); assert.ok(!g.rival.lot.includes(l)); assert.equal(g.rival.cash, cash + l.ask); assert.ok(g.rival.heat < heat); assert.equal(l.car.spent, 0);
});
test('a buyer who has seen a cheaper car across the road can be answered', () => {
  const P = BUYERS.family, mk = () => { const h = openSell(makeRng(4), P, { name: 'A', max: 3000, price: 3000, findings: [{ id: 'rival', fault: 'rival', rival: 'x', label: 'Rico has one', line: 'Rico has a Pico for $2,000.', drop: 400 }] }); raiseNext(h, makeRng(1), P); return h; };
  let h = mk(); assert.match(h.line, /Rico has a Pico/); const limit = h.limit;
  answer(h, makeRng(2), P, 'tell'); assert.ok(h.limit >= limit, 'the truth about it costs you nothing'); assert.equal(h.lies.length, 0);
  h = mk(); answer(h, makeRng(2), P, 'own'); assert.ok(h.limit < limit);
  const cut = limit - h.limit; h = mk(); answer(h, makeRng(2), P, 'papers'); assert.ok(limit - h.limit < cut && h.limit < limit);
  let caught = 0; for (let i = 0; i < 200; i++) { h = mk(); if (answer(h, makeRng(i), P, 'deny').effect === 'caught') caught++; } assert.ok(caught > 30 && caught < 170, `bluffing is a gamble, ${caught}/200`);
});
test('buyers bring up Rico only when there is a comparable car there', () => {
  let n = 0; for (let s = 1; s <= 40; s++) {
    const g = stocked(s * 3), l = g.rival.lot[0], twin = createCar(makeRng(s), { model: l.car.model, id: 'mine', rough: 0.2 }); twin.body.metrics.rust = 0; twin.receipts = []; g.cars = [twin]; g.rep = 80; G.listForSale(g, twin, l.ask * 1.05, []);
    G.endDay(g); for (const v of g.visits) { const f = v.findings.find((x) => x.rival); if (!f) continue; n++; assert.ok(g.rival.lot.some((x) => x.id === f.rival)); assert.ok(f.drop > 0 && f.drop < v.max * 0.2); assert.match(f.line, /Rico/); }
  }
  assert.ok(n > 4, `raised ${n} times`); const g = G.newGame(1); assert.equal(V.rivalOffer(g, createCar(makeRng(1), { model: 'pico', id: 'x' })), null);
});
test('telling buyers the truth about a car makes Rico angry and the car hard to sell', () => {
  const g = stocked(12), l = g.rival.lot[0], heat = g.rival.heat; V.burn(g, l.id); assert.ok(l.burned && g.rival.heat > heat + 5); assert.doesNotThrow(() => V.burn(g, 'gone'));
});
test('Rico remembers how you treat them', () => {
  const deal = (lie) => { const g = stocked(21), car = createCar(makeRng(5), { model: 'pico', id: 'z', rough: 0.6 }); car.paid = 500; g.cars = [car]; car.known.proven = realFaults(car).filter((f) => f !== 'seats' && f !== 'clocked'); car.disclosed = lie ? [] : car.known.proven.concat('hidden'); const h0 = g.rival.heat, n = g.rival.lot.length; const r = G.sell(g, car, 900, { who: V.RIVAL, lies: [], discussed: [] }); assert.equal(g.rival.lot.length, n + 1, 'it goes on the lot across the road'); assert.equal(g.comebacks.length, 0, 'Rico does not ask for refunds'); return { r, d: g.rival.heat - h0 }; };
  assert.ok(deal(true).d > 10); assert.ok(deal(false).d < -5);
});
test('at an auction Rico pays over the odds when it is you bidding, but never more than the money in hand', () => {
  const car = createCar(makeRng(8), { model: 'pico', id: 'a' }), top = (you, purse) => { const A = openLot({ car, limits: { rival: 1000 }, start: 500 }, { purse }); let r = makeRng(3), best = 0, n = 0; while (!A.over && n++ < 200) { if (you && A.high !== 'you') { A.price = nextPrice(A); A.high = 'you'; A.count = 0; } const e = beat(A, r); if (e.type === 'bid') best = e.price; if (you && A.out.includes('rival')) break; } return best; };
  assert.ok(top(false, 9000) <= 1000); assert.ok(top(true, 9000) > 1000 && top(true, 9000) <= 1000 * BIDDERS.rival.spite); assert.ok(top(true, 900) <= 900);
});
test('a rival who overspends has to close for a while, sells cheap first, and comes back', () => {
  const g = stocked(4); g.rival.cash = -400; g.rival.lot[0].day = g.day + 5; G.endDay(g); assert.ok(g.rival.ends); const ask = g.rival.lot[0]?.ask; if (ask) assert.ok(g.rival.lot[0].reserve <= ask); assert.equal(g.rival.eye, null);
  let closed = false, back = false; for (let i = 0; i < 20; i++) { g.cash = 9000; const r = G.endDay(g).rival; closed ||= r.closed; if (g.rival.shut) { assert.equal(g.rival.lot.length, 0); assert.equal(g.rival.eye, null); } back ||= r.back; } assert.ok(closed && back); assert.ok(g.rival.cash > 0);
});
test('a friendly Rico tells you about faults, and only real ones', () => {
  let tips = 0; for (let s = 1; s <= 20; s++) { const g = G.newGame(s * 17); for (let d = 0; d < 20; d++) { g.rival.heat = -40; g.cash = 5000; const t = G.endDay(g).rival.tip; if (!t) continue; tips++; const l = g.listings.find((x) => x.id === t.id); assert.ok(l && realFaults(l.car).includes(t.fault) && l.car.known.proven.includes(t.fault) && FAULTS[t.fault]); } } assert.ok(tips > 15, `${tips} tips`);
});
test('old saves without a rival still load', () => { const g = G.newGame(2); delete g.rival; const u = G.upgradeSave(JSON.parse(JSON.stringify(g))); for (let i = 0; i < 12; i++) { u.cash = 5000; G.endDay(u); } assert.ok(u.rival); });
test('Rico only bids out of spite once there is a feud', () => { const g = G.newGame(1); assert.equal(V.rivalAt(g).spite, 1); g.rival.heat = 40; assert.ok(V.rivalAt(g).spite > 1.1); g.rival.heat = 100; assert.equal(V.rivalAt(g).spite, BIDDERS.rival.spite); g.rival.heat = -50; assert.equal(V.rivalAt(g).spite, 1); });
