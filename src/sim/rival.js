// Rico Valdane runs the lot across the road. Rico wants the same cars you do, paints over what is wrong with them,
// and remembers how you behave.
import { MODELS, fullName } from './models.js';
import { FAULTS } from './faults.js';
import { cleanValue, scrapValue, trueWorth, appraise, roundMoney, estimateMetrics, realFaults, hasFault, faultDrop } from './car.js';
import { money } from './haggle.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const RIVAL = 'Rico Valdane';
export const LOT_MAX = 3;       // room for this many before Rico stops buying from the paper
const BUFFER = 300, RENT = 450; // Rico keeps a little back for the rent, unless you make Rico angry at an auction
const AWAY = 7;

// heat   -60 owes you a favor, 0 does not care, 100 wants you gone
// eye    the listing Rico is going to buy tonight
// lot    cars for sale across the road, in the same shape as a listing in the paper
// ends   last day of the closing sale, shut: the day Rico is back
export const newRival = () => ({ heat: 0, cash: 3500, eye: null, lot: [], ends: null, shut: null });
export const mood = (g) => (g.rival.heat >= 50 ? 'feud' : g.rival.heat >= 20 ? 'sore' : g.rival.heat > -15 ? 'cool' : 'friend');
// Nobody opens a lot across the road until there is somebody worth competing with, or until day 10.
export const arrived = (g) => g.rival.lot.length > 0 || g.day >= 10 || (g.day >= 5 && g.stats.sold > 0);
export const trading = (g) => arrived(g) && !g.rival.shut && !g.rival.ends;
export const anger = (g, n) => { g.rival.heat = clamp(g.rival.heat + n, -60, 100); };
// About what you have, a bit ahead of you. Anything over that goes on watches and boat payments.
const means = (g) => Math.max(3500, (g.cash + g.cars.reduce((n, c) => n + (c.paid ?? 0), 0)) * 0.7);
const label = (car) => `${car.year} ${fullName(car)}`;

// ---------- the lot across the road ----------
const PITCH = ['One careful owner. Probably.', 'Fresh paint, priced to move.', 'Looks like new from here.', 'No questions, no problems.'];
// A car arrives. Rust goes under paint, and unless you saw it before that, you would not know.
export function takeIn(g, r, car, cost, seen = false) {
  const V = g.rival, k = car.known, b = car.body; V.cash -= cost;
  if (!b.map) { b.cover = Math.max(b.cover, 0.9); b.dirt = 0.03; b.metrics = estimateMetrics(car); }
  if (seen) k.magnet = true;
  Object.assign(car, { spent: 0, hours: 0, disclosed: [], price: null, slot: null, status: 'rival' });
  const knows = realFaults(car).filter(() => r.chance(0.7)), looks = appraise(car).value, believed = appraise(car, { faults: knows, hidden: true }).value;
  const ask = roundMoney(Math.max(cost * 1.3, looks * r.range(1.0, 1.12)));
  const l = { id: `r${g.nextId++}`, car, seller: 'rico', sellerName: RIVAL, ask, reserve: clamp(Math.max(cost * 1.06, believed), ask * 0.5, ask * 0.92), knows, ad: [r.pick(PITCH)], minutes: 26, left: null, days: 99, place: 'lot', rico: true, day: g.day, before: seen, seen, burned: false, cold: 0, dead: false };
  V.lot.push(l); return l;
}
// What you could truthfully tell somebody about one of Rico's cars.
export function dirtOn(l) {
  const k = l.car.known, out = k.proven.filter((f) => !FAULTS[f].benign && hasFault(l.car, f)).map((f) => ({ id: f, label: FAULTS[f].name, drop: faultDrop(l.car, f) }));
  if (k.magnet && l.car.body.metrics.hidden > 0.012) out.push({ id: 'hidden', label: 'Rust under the paint', drop: cleanValue(l.car) * 0.2 });
  return out.sort((a, b) => b.drop - a.drop);
}
// A car over there that would stop somebody paying your price for this one.
export function rivalOffer(g, car) {
  if (!trading(g) || mood(g) === 'friend') return null; const tags = MODELS[car.model].tags, clean = cleanValue(car);
  return g.rival.lot.filter((l) => !l.burned && l.ask < (car.price ?? Infinity) * 1.12 && (l.car.model === car.model || (MODELS[l.car.model].tags.some((t) => tags.includes(t)) && cleanValue(l.car) > clean * 0.55 && cleanValue(l.car) < clean * 1.8))).sort((a, b) => a.ask - b.ask)[0] ?? null;
}
export function rivalFinding(g, r, car, max) {
  const l = rivalOffer(g, car); if (!l || !r.chance(0.3 + g.rival.heat / 200)) return null;
  return { id: 'rival', fault: 'rival', rival: l.id, label: `Rico has a ${MODELS[l.car.model].name} for ${money(l.ask)}`, line: `Rico across the road has a ${MODELS[l.car.model].name} for ${money(l.ask)}.`, drop: max * clamp(0.05 + (1 - l.ask / max) * 0.3, 0.04, 0.13), benign: false };
}
// You told a buyer the truth about one of Rico's cars. Word travels.
export function burn(g, id) { const l = g.rival.lot.find((x) => x.id === id); if (l) l.burned = true; anger(g, 12); }

// ---------- overnight ----------
export function rivalNight(g, r) {
  const V = g.rival, out = { took: null, sold: null, tip: null, closing: false, closed: false, back: false }; if (!arrived(g)) return out;
  V.heat = V.heat > 0 ? Math.max(0, V.heat - 1.5) : Math.min(0, V.heat + 0.5);
  if (V.shut) {
    if (g.day < V.shut) return out;
    V.shut = null; V.heat *= 0.5; V.cash = Math.round(means(g)); out.back = true;
  }
  if (V.ends && g.day > V.ends) { V.lot = []; V.eye = null; V.ends = null; V.shut = g.day + AWAY; out.closed = true; return out; }
  for (const l of V.lot.slice()) {
    const age = g.day - l.day; if (age < 2 || !r.chance((l.burned ? 0.04 : 0.15) + age * 0.02 + (V.ends ? 0.15 : 0))) continue;
    V.lot = V.lot.filter((x) => x !== l); V.cash += Math.round(l.ask * 0.8); out.sold = { id: l.car.id, name: label(l.car), price: l.ask, mine: l.car.paid > 0 };
  }
  if ((g.day - 1) % 7 === 0) V.cash -= RENT;
  const spare = V.cash - means(g); if (spare > 0) V.cash -= Math.round(spare * 0.3);
  const l = g.listings.find((x) => x.id === V.eye); V.eye = null;
  if (l && !l.dead) { g.listings = g.listings.filter((x) => x !== l); takeIn(g, r, l.car, roundMoney(l.reserve * 1.04), l.seen); out.took = { id: l.car.id, name: label(l.car), seen: l.seen }; }
  if (V.cash < 0 && !V.ends) {
    V.ends = g.day + 2; out.closing = true;
    for (const x of V.lot) { x.ask = roundMoney(Math.min(x.ask, Math.max(scrapValue(x.car), trueWorth(x.car).value * 0.85))); x.reserve = x.ask * 0.82; }
  }
  return out;
}
// Once the new paper is out, Rico picks one. You get the whole day to do something about it.
export function rivalEyes(g, r, out) {
  const V = g.rival; if (!trading(g)) return;
  const reach = (l) => l.ask <= Math.max(700, g.cash) * 1.15, pal = mood(g) === 'friend';
  if (pal && r.chance(0.3)) {
    const bad = g.listings.filter((l) => !l.tip).map((l) => ({ l, f: realFaults(l.car).filter((f) => f !== 'seats' && !l.car.known.proven.includes(f)).sort((a, b) => faultDrop(l.car, b) - faultDrop(l.car, a))[0] })).filter((x) => x.f);
    if (bad.length) { const { l, f } = r.pick(bad); l.car.known.proven.push(f); l.car.known.cleared = l.car.known.cleared.filter((x) => x !== f); l.tip = f; out.tip = { id: l.id, fault: f, name: label(l.car) }; }
  }
  if (V.lot.length >= LOT_MAX || !r.chance(clamp(0.42 + V.heat / 200, 0.2, 0.9))) return;
  const want = g.listings.filter((l) => l.reserve * 1.04 <= V.cash - BUFFER && g.listings.filter((x) => x !== l && reach(x)).length >= 2 && !(pal && l.seen));
  // Rico goes for the margin. An angry Rico goes for whatever you have been to see.
  const score = (l) => (cleanValue(l.car) * 0.8 - l.reserve) * (l.seen && V.heat >= 20 ? 2.5 : 1) * r.range(0.6, 1.4);
  const best = want.map((l) => [score(l), l]).sort((a, b) => b[0] - a[0])[0]; if (best && best[0] > 0) V.eye = best[1].id;
}

// ---------- the auction ----------
// Rico turns up when there is money to spend, and always when there is a score to settle.
export const atAuction = (g, r) => trading(g) && g.rival.cash > 900 && (g.rival.heat >= 20 || r.chance(0.45));
// What Rico brings to a lot: the money left, and how far Rico will go to stop you. No feud, no spite.
export const rivalAt = (g) => ({ purse: g.rival.cash, spite: clamp(1 + g.rival.heat / 200, 1, 1.3) });
export function rivalWins(g, r, lot, price) { return takeIn(g, r, lot.car, price, lot.car.known.checks.length > 0); }
