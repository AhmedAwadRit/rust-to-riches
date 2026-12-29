// How the rival behaves over whole campaigns. Run with: node tools/rival-survey.mjs
import * as G from '../src/sim/game.js';
import { play, survey } from '../tests/bots.mjs';
import * as V from '../src/sim/rival.js';

const med = (a) => a.slice().sort((x, y) => x - y)[Math.floor(a.length / 2)];
const alone = (g) => { g.rival.shut = 9999; };
const cut = ({ style, broke, worth7, worth14, worth28, end, flips, profit }) => ({ style, broke: +broke.toFixed(2), worth7, worth14, worth28, end, flips, profit });
for (const s of ['careful', 'liar', 'blind']) console.table({ 'with Rico': cut(survey(s, 200, 40)), 'without': cut(survey(s, 200, 40, alone)) });
// Watch Rico alone, with a player whose money grows but who never gets in the way.
const rows = []; for (const [name, start, grow] of [['poor player', 1500, 1.01], ['steady player', 1500, 1.06], ['rich player', 30000, 1.03]]) {
  const cash = [[], [], []], took = [], sold = [], shut = [], lot = [], eyed = [];
  for (let s = 1; s <= 80; s++) {
    const g = G.newGame(s * 29); let t = 0, n = 0, c = 0, stock = 0, e = 0, want = start;
    for (let d = 1; d <= 60; d++) { want *= grow; g.cash = want; const r = G.endDay(g).rival; if (r.took) t++; if (r.sold) n++; if (g.rival.shut) c++; if (g.rival.eye) e++; stock += g.rival.lot.length; if (d % 20 === 0) cash[d / 20 - 1].push(g.rival.cash + g.rival.lot.reduce((q, l) => q + l.reserve, 0)); }
    took.push(t); sold.push(n); shut.push(c); lot.push(stock / 60); eyed.push(e);
  }
  rows.push({ name, worth20: Math.round(med(cash[0])), worth40: Math.round(med(cash[1])), worth60: Math.round(med(cash[2])), eyed: med(eyed), took: med(took), sold: med(sold), daysShut: med(shut), everShut: +(shut.filter((x) => x).length / 80).toFixed(2), lot: +med(lot).toFixed(1) });
}
console.table(rows);
// Is it worth crossing the road, if you know what was painted over?
let n = 0, good = 0; for (let s = 1; s <= 120; s++) { const g = G.newGame(s * 41); for (let d = 0; d < 20; d++) { g.cash = 6000; G.endDay(g); } for (const l of g.rival.lot) { n++; if (V.dirtOn(l).length === 0 && l.reserve < l.ask * 0.8) good++; } }
console.log({ carsOnRicosLot: n, roomToHaggle: +(good / n).toFixed(2) });
// Run Rico up at every auction and let go just before Rico does. How often does that shut the place, and what do you get stuck with?
import { openLot, beat, bid } from '../src/sim/auction.js';
let shutBy = 0, stuck = 0, sunk = 0, lots = 0; for (let s = 1; s <= 80; s++) {
  const g = G.newGame(s * 53); let hit = false; for (let d = 1; d <= 40; d++) {
    g.cash = 6000; g.rival.heat = Math.max(g.rival.heat, 30); G.endDay(g); if (g.rival.shut) hit = true;
    if (g.auction?.crowd.includes('rival')) for (const lot of g.auction.lots) { const A = openLot(lot, V.rivalAt(g)), nerve = lot.limits.rival * (1 + (s % 4) * 0.08); lots++; let n = 0;
      while (!A.over && n++ < 300) { if (A.high === 'rival' && A.price < nerve) bid(A, g.cash); G.withRng(g, (r) => beat(A, r)); } if (A.high === 'rival') { sunk++; V.rivalWins(g, { range: (a, b) => (a + b) / 2, chance: () => true, pick: (a) => a[0] }, lot, A.price); } if (A.high === 'you') stuck++; }
  } if (hit) shutBy++;
}
console.log({ lots, ricoWon: +(sunk / lots).toFixed(2), youGotStuck: +(stuck / lots).toFixed(2), putOutOfBusiness: +(shutBy / 80).toFixed(2) });
