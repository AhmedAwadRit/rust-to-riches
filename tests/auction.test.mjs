import test from 'node:test';
import assert from 'node:assert/strict';
import { makeRng } from '../src/sim/rng.js';
import * as G from '../src/sim/game.js';
import { createCar } from '../src/sim/car.js';
import { BIDDERS, limitFor, openLot, beat, bid, jump, tell, stepFor } from '../src/sim/auction.js';

const lot = (limits, start = 500) => ({ id: 'x', car: createCar(makeRng(3), { model: 'wagon', id: 'c', rough: 0.6 }), start, limits });
const run = (A, r, you = () => {}) => { let n = 0; while (!A.over && n++ < 400) { you(A); beat(A, r); } return A; };

test('left alone, the bidder with the deepest pockets wins, near what the runner-up would pay', () => {
  for (let s = 1; s < 40; s++) {
    const A = run(openLot(lot({ engines: 2000, panels: 1400, dealer: 1100 })), makeRng(s));
    assert.equal(A.over, 'sold'); assert.equal(A.high, 'engines');
    assert.ok(A.price >= 1300 && A.price <= 1650, `seed ${s}: ${A.price}`);
  }
});
test('nobody bids past their limit, and a car nobody wants goes unsold', () => {
  const A = run(openLot(lot({ engines: 300, panels: 200 })), makeRng(5));
  assert.equal(A.over, 'unsold'); assert.equal(A.high, null);
});
test('you can always answer before the hammer falls, and you win if you outlast them', () => {
  const A = run(openLot(lot({ engines: 1500, panels: 1200, dealer: 900 })), makeRng(9), (a) => { if (a.high !== 'you') assert.ok(bid(a, 1e6).ok); });
  assert.equal(A.high, 'you'); assert.ok(A.price <= 1500 + stepFor(1500) * 2, A.price);
});
test('you cannot bid money you do not have, or against yourself', () => {
  const A = openLot(lot({ engines: 5000 }));
  assert.equal(bid(A, 400).ok, false); assert.ok(bid(A, 500).ok); assert.equal(A.price, 500);
  assert.equal(bid(A, 9000).ok, false);
});
test('reading a proven fault out loud only moves people who had not spotted it', () => {
  const A = openLot(lot({ engines: 3000, panels: 3000, heart: 3000 })), before = structuredClone(A.limits);
  assert.ok(tell(A, { id: 'headGasket', label: 'Blown head gasket', drop: 600 }).ok);
  assert.equal(A.limits.engines, before.engines); assert.ok(A.limits.panels < before.panels - 200); assert.ok(A.limits.heart < before.heart && A.limits.heart > A.limits.panels);
  assert.equal(tell(A, { id: 'headGasket', label: 'Blown head gasket', drop: 600 }).ok, false, 'not twice');
});
test('a big jump scares careful bidders and winds up the emotional one', () => {
  const A = openLot(lot({ dealer: 3000, heart: 3000 })); jump(A, 1e6, makeRng(2));
  assert.equal(A.high, 'you'); assert.ok(A.price >= 500 + stepFor(500) * 3); assert.ok(A.limits.dealer < 3000); assert.ok(A.limits.heart > 3000);
});
test('experts see their own kind of trouble', () => {
  const clean = createCar(makeRng(3), { model: 'wagon', id: 'c', rough: 0.3 }); clean.signs = {}; clean.body.metrics = { rust: 0, hidden: 0, bare: 0, primer: 0, fresh: 0, dirt: 0 }; clean.body.dents = []; clean.body.mismatch = null;
  const sick = structuredClone(clean); sick.signs = { headGasket: ['whiteSmoke'] };
  const rotten = structuredClone(clean); rotten.body.metrics.hidden = 0.15;
  const at = (id, c) => limitFor(BIDDERS[id], c, 1, makeRng(1));
  assert.ok(at('engines', sick) < at('engines', clean) * 0.95); assert.equal(at('panels', sick), at('panels', clean));
  assert.ok(at('panels', rotten) < at('panels', clean) * 0.9); assert.equal(at('engines', rotten), at('engines', clean));
});
test('an auction comes round on schedule, costs hours once, and hands over the car you win', () => {
  const g = G.newGame(77); let n = 0; while (!g.auction && n++ < 8) G.endDay(g);
  assert.ok(g.auction, 'no auction in eight days'); assert.equal(g.auction.lots.length, 4); assert.equal(G.auctionIn(g), 0);
  const used = g.used; assert.ok(G.enterAuction(g).ok); assert.equal(g.used, used + G.AUCTION_HOURS); assert.ok(G.enterAuction(g).ok); assert.equal(g.used, used + G.AUCTION_HOURS);
  const l = g.auction.lots[0], left = g.auction.left; assert.ok(G.checkLot(g, l, 'panels').ok); assert.equal(g.auction.left, left - 2); assert.ok(l.car.known.checks.includes('panels'));
  g.cash = 5000; assert.ok(G.buyLotCar(g, l, 900).ok); assert.equal(g.cash, 4100); assert.equal(g.cars[0].paid, 900); assert.equal(l.done, 'you');
  assert.equal(G.buyLotCar(g, g.auction.lots[1], 900).ok, false, 'no free bay');
  G.endDay(g); assert.equal(g.auction, null); assert.ok(G.auctionIn(g) > 0);
});
test('saves from before auctions existed still work', () => { const g = G.newGame(5); delete g.auction; for (let i = 0; i < 6; i++) G.endDay(g); assert.ok(G.auctionIn(g) >= 0); });
test('telling the room something it can already see does nothing', () => { const A = openLot(lot({ dealer: 3000 })); assert.equal(tell(A, { id: 'rust', label: 'Visible rust', drop: 900 }).ok, false); assert.equal(A.limits.dealer, 3000); assert.equal(A.told.length, 0); });
test('there are always four cars, even when you are nearly broke, and some are within reach', () => {
  let short = 0, hopeless = 0; for (const cash of [120, 700, 1500, 6000, 60000]) for (let s = 1; s <= 40; s++) {
    const g = G.newGame(s * 31); while (!g.auction) { g.cash = cash; G.endDay(g); } if (g.auction.lots.length !== 4) short++;
    if (cash >= 1500 && !g.auction.lots.some((l) => Object.values(l.limits).sort((a, b) => b - a)[1] < cash)) hopeless++;
  }
  assert.equal(short, 0, `${short} short auctions`); assert.equal(hopeless, 0, `${hopeless} auctions with nothing you could win`);
});
