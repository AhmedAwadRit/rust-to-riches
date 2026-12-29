// How good a deal is the auction? Compares true profit there against buying privately at a well-argued price.
import * as G from '../src/sim/game.js';
import { makeRng } from '../src/sim/rng.js';
import { FAULTS } from '../src/sim/faults.js';
import { MODELS } from '../src/sim/models.js';
import { realFaults, partCost, faultDrop, LABOR_RATE } from '../src/sim/car.js';
import { openLot, beat, bid, nextPrice } from '../src/sim/auction.js';
import { rivalAt } from '../src/sim/rival.js';

// What the car earns if you repair everything honestly, before you pay for the car.
const net = (g, car) => { let n = G.resale(g, car); for (const f of realFaults(car)) n -= FAULTS[f].fixable ? partCost(car, f) + FAULTS[f].hours * LABOR_RATE : faultDrop(car, f); const m = car.body.metrics, rot = (m.rust + m.hidden) * 140; return n - rot * 2.1 * MODELS[car.model].parts - (rot * 0.16 + m.dirt * 0.8 + car.body.dents.length * 0.4) * LABOR_RATE; };
const q = (a, p) => a.length ? Math.round(a.slice().sort((x, y) => x - y)[Math.floor(p * (a.length - 1))]) : null;
const rows = [];
for (const [stage, cash, day] of [['early', 2000, G.AUCTION_FIRST], ['middle', 9000, 14], ['late', 40000, 19]]) {
  const out = [], priv = [], blind = [], early = [], fine = []; let lots = 0, won = 0, afford = 0;
  for (let s = 1; s <= 150; s++) {
    const g = G.newGame(s * 7); g.cash = cash; while (g.day < day) { G.endDay(g); g.cash = cash; g.over = null; } const r = makeRng(s);
    for (const l of g.listings) if (l.reserve < cash) priv.push(net(g, l.car) - l.reserve);
    for (const l of g.auction.lots) {
      lots++; const N = net(g, l.car), A = openLot(l, rivalAt(g)); if (Math.max(...Object.values(l.limits)) < cash) afford++;
      let outEarly = 0; for (let i = 0; i < 300 && !A.over; i++) { if (A.high !== 'you' && nextPrice(A) <= Math.min(cash, N - 150)) bid(A, cash); const e = beat(A, r); if (e.type === 'out' && e.early) outEarly++; }
      if (A.high === 'you') { won++; out.push(N - A.price); }
      const B = openLot(l, rivalAt(g)), seen = G.resale(g, l.car) * 0.62; let oe = 0; for (let i = 0; i < 300 && !B.over; i++) { if (B.high !== 'you' && nextPrice(B) <= Math.min(cash, seen)) bid(B, cash); const e = beat(B, r); if (e.type === 'out' && e.early) oe++; } if (B.high === 'you') { blind.push(N - B.price); (oe ? early : fine).push(N - B.price); }
    }
  }
  rows.push({ stage, affordable: +(afford / lots).toFixed(2), 'knows all, wins': +(won / lots).toFixed(2), profit25: q(out, 0.25), profit50: q(out, 0.5), profit75: q(out, 0.75), 'guesses 50': q(blind, 0.5), 'guesses loses': +(blind.filter((x) => x < 0).length / blind.length).toFixed(2), 'expert quit early': q(early, 0.5), 'nobody quit early': q(fine, 0.5), private50: q(priv, 0.5) });
}
console.table(rows);
