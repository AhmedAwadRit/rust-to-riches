// Bots that play whole campaigns. Used to balance the economy, and by bots.test.mjs to keep it balanced.
import { makeRng } from '../src/sim/rng.js';
import * as G from '../src/sim/game.js';
import { SELLERS, BUYERS } from '../src/sim/people.js';
import { dirtOn, burn } from '../src/sim/rival.js';
import { bluffs } from '../src/sim/notebook.js';
import { offers, taken, fits, needs, AREAS } from '../src/sim/orders.js';
import { FAULTS, TOOLS, CHECKS } from '../src/sim/faults.js';
import { yourEstimate, appraise, cleanValue, partCost, suspicions, roundMoney } from '../src/sim/car.js';
import { openBuy, playCard, makeOffer, evidenceCards, openSell, raiseNext, answer } from '../src/sim/haggle.js';

const fakeBody = (g, car, honest) => {
  const m = car.body.metrics;
  G.bodyWork(g, car, 'washer', m.dirt * 60); m.dirt = 0;
  const pct = m.rust * 100 * 1.4;
  if (honest) { G.bodyWork(g, car, 'grinder', pct); G.bodyWork(g, car, 'primer', pct); m.rust = 0.002; }
  else { m.hidden += m.rust; m.rust = 0; car.body.covered = g.day; }
  G.bodyWork(g, car, 'paint', pct); m.bare = 0;
};

// `setup` can change the garage before the first day, for example to leave the rival out of it.
export function play(seed, style, days = 40, setup) {
  const g = G.newGame(seed); setup?.(g); const r = makeRng(seed ^ 0x55aa);
  const log = { flips: [], trail: [] };
  for (let d = 0; d < days && !g.over; d++) {
    // sell first
    for (const v of g.visits.slice()) {
      if (G.hoursLeft(g) < 1) break;
      const s = G.startBuyer(g, v.id); if (!s.ok || !s.car) continue;
      const P = BUYERS[v.buyer], h = openSell(r, P, s.visit); h.discussed = [];
      let ask = s.car.price, n = 0;
      while (!h.over && n++ < 12) {
        const f = raiseNext(h, r, P);
        if (f?.rival) { const l = g.rival.lot.find((x) => x.id === f.rival), told = style === 'careful' && l && dirtOn(l).length; h.discussed.push('rival'); answer(h, r, P, told ? 'tell' : style === 'careful' && s.car.receipts.length ? 'papers' : style === 'liar' ? 'deny' : 'own', { rep: g.rep }); if (told) burn(g, f.rival); continue; }
        if (f) { h.discussed.push(f.fault); answer(h, r, P, style === 'liar' && P.skill < 0.7 ? 'deny' : f.benign ? 'explain' : 'own', { rep: g.rep }); continue; }
        ask = Math.max(h.theirs, ask * 0.94);
        makeOffer(h, r, P, h.temper <= 1 ? h.theirs : ask);
      }
      if (h.over === 'deal') { const c = s.car; const res = G.sell(g, c, h.price, h); log.flips.push({ model: c.model, paid: c.paid, spent: Math.round(c.spent), hours: +c.hours.toFixed(1), sold: h.price, profit: Math.round(res.profit), days: g.day - c.boughtDay }); }
    }
    // work
    if (style !== 'blind') for (const o of offers(g).slice()) if (g.cash > o.pay * 0.4 && taken(g).length < 1) { if (style === 'liar' || g.rep > 60) G.askMore(g, o.id); if (g.orders.includes(o) && G.takeOrder(g, o.id).ok) log.taken = (log.taken ?? 0) + 1; }
    for (const car of g.cars.filter((c) => c.status === 'bay')) {
      const order = taken(g).find((o) => fits(o, car));
      if (order && style === 'liar') { if (order.needs.includes('looks')) fakeBody(g, car, false); const x = G.deliver(g, order, car); if (x.done) { log.flips.push({ profit: x.profit, model: car.model, hours: car.hours, days: g.day - car.boughtDay, order: true }); continue; } }
      if (style === 'careful') for (const c of Object.keys(CHECKS)) if (G.canCheck(g, c) && !car.known.checks.includes(c)) G.checkOwn(g, car, c);
      car.known.magnet = style === 'careful';
      const jobs = style === 'careful' ? car.known.proven.filter((f) => FAULTS[f].fixable && !FAULTS[f].benign) : [];
      if (style === 'careful') for (const s of suspicions(car)) jobs.push(s.causes.filter((c) => FAULTS[c].fixable && !(car.known.fitted[c])).sort((a, b) => partCost(car, a) - partCost(car, b))[0]);
      const wanted = (f) => !order || order.needs.some((n) => AREAS[n].sys?.includes(FAULTS[f].sys));
      const can = jobs.filter((f) => f && wanted(f) && partCost(car, f) < g.cash - 60);
      for (const f of can) if (G.hoursLeft(g) > 0) G.fitPart(g, car, f, 'new', 0.7);
      if (order && style === 'careful' && can.length === 0 && G.hoursLeft(g) > 1) {
        if (order.needs.includes('looks')) fakeBody(g, car, order.needs.includes('paint')); car.body.dents = order.needs.includes('looks') ? [] : car.body.dents; if (order.needs.includes('looks')) car.body.mismatch = null;
        if (needs(order, car).every((n) => n.state === 'ok')) { const x = G.deliver(g, order, car); if (x.done) { log.flips.push({ profit: x.profit, model: car.model, hours: car.hours, days: g.day - car.boughtDay, order: true }); continue; } }
        if (g.orders.includes(order) && g.day < order.due - 1) continue;
      }
      if (G.hoursLeft(g) > 0 && can.length === 0) {
        fakeBody(g, car, style === 'careful');
        const est = style === 'blind' ? cleanValue(car) * 0.8 : yourEstimate(car, G.demandFor(g, car.model)).value;
        const told = style === 'careful' ? G.admissible(car).map((a) => a.id) : [];
        G.listForSale(g, car, roundMoney((style === 'liar' ? appraise(car).value * 0.88 : est) * 1.04), told);
      }
    }
    for (const car of g.cars.filter((c) => c.status === 'sale')) if (g.day - car.listedDay >= 3) G.listForSale(g, car, roundMoney(car.price * 0.93), car.disclosed);
    // tools and space
    if (style === 'careful') for (const t of ['compression', 'multimeter', 'stethoscope', 'airTools', 'sander', 'ramps', 'scanner', 'booth']) if (!g.tools.includes(t) && g.cash > TOOLS[t].cost + 900) G.buyTool(g, t);
    const next = G.BAYS[g.bay + 1]; if (next && g.cash > next.price * 2) G.upgradeBay(g);
    // buy
    for (const l of g.listings.slice().sort((a, b) => (taken(g).some((o) => fits(o, b.car)) ? 1 : 0) - (taken(g).some((o) => fits(o, a.car)) ? 1 : 0) || (style === 'careful' ? cleanValue(b.car) - cleanValue(a.car) : a.ask - b.ask))) {
      if (!G.hasRoom(g) || G.hoursLeft(g) < 2) break;
      if (l.ask > g.cash * (style === 'blind' ? 0.95 : 1.2)) continue;
      if (!G.startVisit(g, l.id).ok) break;
      if (style === 'blind') { G.buy(g, l, l.ask); continue; }
      for (const c of ['panels', 'start', 'hood', 'compression', 'under', 'floorIt', 'brakeHard', 'multimeter', 'wheels', 'gears', 'potholes', 'cabin']) if (G.canCheck(g, c)) G.checkListing(g, l, c);
      l.car.known.magnet = true;
      const P = SELLERS[l.seller], h = openBuy(r, P, l, l.car);
      for (const c of [...bluffs(g, l.car).slice(0, 1), ...evidenceCards(l.car).slice(0, 5)]) { const x = playCard(h, r, P, c, l.car); if (x.reveal && !l.car.known.proven.includes(x.reveal)) l.car.known.proven.push(x.reveal); }
      const est = yourEstimate(l.car).value, clean = cleanValue(l.car);
      const fix = l.car.known.proven.reduce((n, f) => n + (FAULTS[f].fixable ? partCost(l.car, f) + FAULTS[f].hours * 40 : clean * 0.2), 0) + l.car.body.metrics.rust * 100 * 25 + suspicions(l.car).length * 120;
      const cap = Math.min(g.cash - 150, style === 'liar' ? est * 0.95 : clean * 0.86 - fix);
      let offer = h.theirs * 0.72;
      let n = 0;
      while (!h.over && n++ < 10) {
        offer = Math.min(cap, Math.max(offer * 1.07, h.theirs * 0.8));
        if (offer < 50) break;
        makeOffer(h, r, P, h.temper <= 1 && h.theirs <= cap ? h.theirs : offer);
      }
      if (h.over === 'deal' && h.price <= cap + 1) G.buy(g, l, h.price); else l.dead = true;
    }
    for (const m of g.mail.slice()) G.answerComeback(g, m.id, style !== 'liar');
    G.endDay(g);
    log.trail.push(Math.round(G.netWorth(g)));
  }
  return { g, log };
}
const med = (a) => a.slice().sort((x, y) => x - y)[Math.floor(a.length / 2)];
export function survey(style, n = 60, days = 40, setup) {
  const runs = Array.from({ length: n }, (_, i) => play(i * 13 + 1, style, days, setup));
  const at = (d) => med(runs.map((x) => x.log.trail[Math.min(d, x.log.trail.length) - 1] ?? 0));
  const flips = runs.flatMap((x) => x.log.flips);
  return { style, broke: runs.filter((x) => x.g.over).length / n, worth7: at(7), worth14: at(14), worth28: at(28), end: at(days), rep: Math.round(med(runs.map((x) => x.g.rep))),
    flips: +(flips.length / n).toFixed(1), profit: med(flips.map((f) => f.profit)), hours: med(flips.map((f) => f.hours)), days: med(flips.map((f) => f.days)),
    lossRate: +(flips.filter((f) => f.profit < 0).length / flips.length).toFixed(2), early: med(flips.filter((f) => f.model === 'pico' || f.model === 'loaf').map((f) => f.profit)) };
}
if (process.argv[1]?.endsWith('bots.mjs')) console.table(['careful', 'liar', 'blind'].map((s) => survey(s)));
