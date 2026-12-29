import test from 'node:test';
import assert from 'node:assert/strict';
import * as G from '../src/sim/game.js';
import { arrived } from '../src/sim/rival.js';
import { realFaults, suspicions, trueWorth, partCost, cleanValue } from '../src/sim/car.js';
import { FAULTS } from '../src/sim/faults.js';

const seeds = Array.from({ length: 60 }, (_, i) => i * 19 + 1);
test('the first paper has one car made for learning on', () => {
  for (const s of seeds) {
    const g = G.newGame(s), l = g.listings.find((x) => x.starter), c = l?.car; assert.ok(l, 'there is a starter'); assert.equal(g.listings.length, 5);
    assert.ok(l.ask < 1100 && l.reserve < l.ask); assert.equal(realFaults(c).length, 2); assert.equal(Object.keys(c.signs).length, 2, 'no false alarms');
    assert.equal(c.body.metrics.hidden, 0, 'nothing hidden'); assert.ok(c.body.metrics.rust > 0.03, 'but some rust to work on'); assert.equal(c.miles, c.trueMiles);
    const bill = realFaults(c).reduce((n, f) => n + partCost(c, f), 0); assert.ok(cleanValue(c) * 0.8 - bill - l.ask > 500, 'worth doing even at full price'); assert.ok(trueWorth(c).value > l.ask);
  }
});
test('it teaches the difference between a suspicion and proof', () => {
  const g = G.newGame(5), l = g.listings.find((x) => x.starter), c = l.car; g.used = 0; G.startVisit(g, l.id);
  G.checkListing(g, l, 'hood'); const s = suspicions(c); assert.equal(s.length, 1, 'one yellow sticker'); assert.ok(s[0].causes.length >= 2, 'that could be more than one thing');
  G.checkListing(g, l, 'under'); assert.equal(suspicions(c).length, 0, 'a second look settles it'); assert.deepEqual(c.known.proven, ['rockerGasket']);
  G.checkListing(g, l, 'wheels'); assert.ok(c.known.proven.includes('tires')); assert.ok(l.left > 10, 'with patience to spare'); assert.ok(c.known.proven.every((f) => FAULTS[f].fixable));
});
test('the starter waits a few days, then somebody else buys it', () => {
  const g = G.newGame(8); for (let i = 0; i < 3; i++) { G.endDay(g); assert.ok(g.listings.some((l) => l.starter), `day ${g.day}`); } for (let i = 0; i < 5; i++) G.endDay(g); assert.ok(!g.listings.some((l) => l.starter));
});
test('new things arrive one at a time', () => {
  for (const s of seeds.slice(0, 20)) for (const sold of [0, 1]) {
    const g = G.newGame(s); let rico = null, auction = null; g.stats.sold = sold; while (g.day < 15) { g.cash = 4000; G.endDay(g); if (arrived(g)) rico ??= g.day; else { assert.equal(g.rival.eye, null); assert.equal(g.rival.lot.length, 0); assert.equal(g.rival.cash, 3500); } if (g.auction) auction ??= g.day; }
    assert.equal(rico, sold ? 5 : 10); assert.equal(auction, 9);
  }
});
test('the countdown to the auction is always right', () => {
  const g = G.newGame(3); for (let i = 0; i < 25; i++) { g.cash = 4000; const n = G.auctionIn(g), day = g.day; if (g.auction) { assert.equal(n, 0); G.endDay(g); continue; } while (!g.auction) { g.cash = 4000; G.endDay(g); } assert.equal(g.day - day, n); }
});
test('the checklist follows what you have really done', () => {
  const g = G.newGame(4), at = () => G.firstFlip(g)?.now; assert.equal(at(), 0);
  const l = g.listings.find((x) => x.starter); G.startVisit(g, l.id); assert.equal(at(), 1);
  assert.ok(G.buy(g, l, l.ask).ok); assert.equal(at(), 2); const car = g.cars[0]; car.hours = 1; assert.equal(at(), 3);
  G.listForSale(g, car, 2000, []); assert.equal(at(), 4); G.unlist(g, car); assert.equal(at(), 3); G.listForSale(g, car, 2000, []);
  G.scrapCar(g, car); assert.equal(at(), g.listings.some((x) => x.seen) ? 1 : 0, 'scrapping the car starts it over'); g.stats.sold = 1; assert.equal(G.firstFlip(g), null);
});
test('being nearly broke does not leave you with an empty paper', () => {
  let thin = 0; for (const s of seeds) { const g = G.newGame(s); for (let d = 0; d < 6; d++) { g.cash = 300; G.endDay(g); if (g.listings.length < 5) thin++; } } assert.equal(thin, 0, `${thin} thin papers`);
});
test('an old save does not promise a visit from Rico too early', () => {
  const g = G.newGame(6); while (g.day < 4) G.endDay(g); g.rival.eye = g.listings[0].id; G.upgradeSave(g); assert.equal(g.rival.eye, null);
  while (g.day < 11) { g.cash = 4000; G.endDay(g); } const eye = (g.rival.eye = g.listings[0].id); G.upgradeSave(g); assert.equal(g.rival.eye, eye, 'but a real one stays');
});
test('repairing a car never makes it look worth less', () => {
  for (const s of seeds.slice(0, 30)) for (const source of ['scrap', 'new', 'oem']) {
    const g = G.newGame(s), l = g.listings.find((x) => x.starter); g.cash = 9000; G.startVisit(g, l.id); assert.ok(G.buy(g, l, l.ask).ok); const c = g.cars[0];
    for (const f of [...realFaults(c)]) { const was = G.resale(g, c); assert.ok(G.fitPart(g, c, f, source, 0.8).ok); assert.ok(G.resale(g, c) >= was, `${source} ${f}: ${was} to ${G.resale(g, c)}`); g.used = 0; }
  }
});
