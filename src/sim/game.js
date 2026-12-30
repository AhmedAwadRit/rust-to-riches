import { makeRng } from './rng.js';
import { MODELS, MODEL_LIST, fullName } from './models.js';
import { FAULTS, SYMPTOMS, CHECKS, TOOLS } from './faults.js';
import { SELLERS, BUYERS } from './people.js';
import {
  createCar, runCheck, suspicions, realFaults, hasFault, activeSymptoms, faultDrop, suspicionDrop, partCost, appraise,
  cleanValue, scrapValue, roundMoney, trueWorth, estimateMetrics, LABOR_RATE,
} from './car.js';
import { money } from './haggle.js';
import { BIDDERS, limitFor, stepFor } from './auction.js';
import { RIVAL, newRival, anger, trading, arrived, mood, takeIn, rivalFinding, rivalNight, rivalEyes, atAuction } from './rival.js';

import { isWeak, learn, meet, minutes, sold } from './notebook.js';
import { ORDER_HOURS, TAKE_MAX, QUIET, taken, fits, inspect, offList, lastTry, ordersNight } from './orders.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const DAY_HOURS = 10;
export const VISIT_HOURS = 2;
export const BUYER_HOURS = 1;
export const RIVAL_HOURS = 1; // it is only across the road
export const RENT_EVERY = 7;
export const BAYS = [
  { bays: 1, rent: 260, name: 'One bay' },
  { bays: 2, rent: 420, price: 2800, name: 'Two bays' },
  { bays: 3, rent: 650, price: 9000, name: 'Three bays' },
  { bays: 4, rent: 1100, price: 26000, name: 'Four bays and a showroom window' },
];
export const LOT_PRICE = 100000; // buying the whole place outright is the ending
export const RANKS = [
  [0, 'Tire kicker'], [2500, 'Driveway dealer'], [9000, 'Known at the auction'], [25000, 'Proper trader'],
  [70000, 'Has people for that'], [150000, 'Rust baron'],
];
export const rankOf = (g) => (RANKS.filter(([n]) => g.stats.profit >= n).at(-1) ?? RANKS[0])[1];

const NEWS = [
  { text: 'Fuel jumps nine cents. Small cars gone by lunchtime.', tags: { small: 1.2, work: 0.92 } },
  { text: 'New estates going up on the east side. Contractors want anything with a bed.', tags: { work: 1.22 } },
  { text: 'School starts Monday. Parents counting seat belts.', tags: { family: 1.2 } },
  { text: 'Street racing film breaks box office record.', tags: { fast: 1.18 } },
  { text: 'Auction house reports a run on old metal.', tags: { classic: 1.2 } },
  { text: 'Insurance goes up for anything quick.', tags: { fast: 0.86, family: 1.05 } },
  { text: 'Nothing much happened. The paper printed a crossword.', tags: {} },
  { text: 'Salt trucks out early. Everybody checking their wheel arches.', tags: { cheap: 0.9, work: 1.08 } },
  { text: 'Tax refunds land this week.', tags: { cheap: 1.15, small: 1.05 } },
];

// ---------- lifecycle ----------
export function newGame(seed = (Math.random() * 2 ** 31) | 0) {
  const g = {
    v: 1, seed, rng: seed, nextId: 1, day: 1, used: 0, cash: 1500, rep: 40,
    tools: ['magnet'], bay: 0, cars: [], listings: [], auction: null, rival: newRival(), orders: [], orderNext: 0, notes: {}, visits: [], comebacks: [], mail: [],
    news: { text: 'Local paper: a new name has taken the lease on the corner garage.', tags: {} },
    stats: { bought: 0, sold: 0, profit: 0, best: null, lies: 0, honest: 0 }, ledger: [], ownsLot: false, over: null, tips: {},
  };
  withRng(g, (r) => { g.listings.push(starterListing(g, r)); refreshListings(g, r, 5); });
  return g;
}
// Saves from before a feature existed get it from here on.
// Old saves may have Rico after a car before Rico is due: let that one go.
export function upgradeSave(g) { g.notes ??= {}; g.orders ??= []; g.orderNext ??= 0; g.rival ??= newRival(); if (!arrived(g)) g.rival.eye = null; return g; }
export function withRng(g, fn) {
  const r = makeRng(0); r.state = g.rng;
  const out = fn(r);
  g.rng = r.state;
  return out;
}
export const demandFor = (g, model) => MODELS[model].tags.reduce((n, t) => n * (g.news.tags[t] ?? 1), 1);
export const hoursLeft = (g) => Math.max(0, DAY_HOURS - g.used);
export const spend = (g, amount, why) => { g.cash -= amount; g.ledger.push({ day: g.day, amount: -Math.round(amount), why }); };
export const earn = (g, amount, why) => { g.cash += amount; g.ledger.push({ day: g.day, amount: Math.round(amount), why }); };
export const bayInfo = (g) => BAYS[g.bay];
export const hasRoom = (g) => g.cars.length < bayInfo(g).bays;
const uid = (g, p) => `${p}${g.nextId++}`;

// ---------- finding cars ----------
function tierWeight(g, m) {
  const worth = g.cash + g.cars.reduce((n, c) => n + c.paid, 0);
  const reach = worth < 3000 ? 0.4 : worth < 9000 ? 1.2 : worth < 22000 ? 2 : worth < 55000 ? 3 : 4;
  const gap = m.tier - reach;
  if (m.tier === 4 && worth < 45000) return 0;
  return Math.exp(-(gap > 0 ? gap * 1.6 : -gap * 0.55));
}
function makeListing(g, r, model) {
  const m = MODELS[model] ?? r.weighted(MODEL_LIST, (x) => tierWeight(g, x));
  const P = r.weighted(Object.values(SELLERS), (s) => s.odds);
  const rough = clamp(r.range(0.2, 1) + (P.id === 'farmer' ? 0.2 : 0) - (P.id === 'commuter' ? 0.12 : 0), 0.12, 1);
  const car = createCar(r, { model: m.id, id: uid(g, 'c'), rough });
  const knows = Object.keys(car.signs).filter(() => r.chance(P.knows));
  const believed = appraise(car, { faults: knows.filter((f) => !FAULTS[f].benign), hidden: P.id === 'trader', demand: demandFor(g, m.id) }).value;
  // Even a wreck has parts in it, so nobody lets one go for less than its scrap and spares.
  const reserve = Math.max(cleanValue(car) * r.range(0.12, 0.18), believed * P.greed * r.range(0.9, 1.06));
  const ask = roundMoney(reserve * P.markup * r.range(0.94, 1.08));
  // Ads admit to what the seller knows and is honest enough to hint at.
  const hints = knows.filter((f) => !FAULTS[f].benign && r.chance(0.35 + P.honest * 0.5)).slice(0, 2).map((f) => FAULTS[f].ad);
  if (hasFault(car, 'clocked') && P.honest < 0.6) hints.unshift(FAULTS.clocked.ad);
  return {
    id: uid(g, 'l'), car, seller: P.id, sellerName: r.pick(P.names), ask, reserve, knows,
    ad: [r.pick(P.ad), ...hints], minutes: P.minutes + r.int(-4, 4), left: null, days: r.int(2, 4), place: P.id === 'farmer' ? 'barn' : P.id === 'trader' ? 'lot' : 'street',
    seen: false, dead: false,
  };
}
// The first car in the first paper. Two honest faults: one you can see outright, and one that takes a second look to pin down.
function starterListing(g, r) {
  const P = SELLERS.heir, car = createCar(r, { model: 'pico', id: uid(g, 'c'), rough: 0.35 }), miles = r.int(88000, 112000);
  Object.assign(car, { miles, trueMiles: miles, signs: { tires: ['baldTires'], rockerGasket: ['oilyBlock'] } });
  Object.assign(car.body, { rustLevel: r.range(0.38, 0.5), cover: 0, dirt: 0.6, mismatch: null, mismatchHex: null, dents: [{ seed: r.int(1, 1e9), size: 0.22, out: 0 }] }); car.body.metrics = estimateMetrics(car);
  const ask = roundMoney(r.range(980, 1070));
  return { id: uid(g, 'l'), car, seller: 'heir', sellerName: r.pick(P.names), ask, reserve: ask * 0.74, knows: [], ad: ['Belonged to my uncle.', 'It runs. I just want it gone by the weekend.'], minutes: 60, left: null, days: 6, place: 'street', seen: false, dead: false, starter: true };
}
// Where somebody is with their first flip, so the game can say what comes next. Null once it is done.
export function firstFlip(g) {
  if (g.stats.sold > 0) return null; const own = g.cars.length > 0, sale = g.cars.some((c) => c.status === 'sale');
  const done = [own || g.listings.some((l) => l.seen), own, sale || g.cars.some((c) => c.hours > 0 || c.spent > 0), sale, false];
  return { done, now: own ? done.indexOf(false) : done[0] ? 1 : 0 };
}
function refreshListings(g, r, n) {
  g.listings = g.listings.filter((l) => !l.dead && --l.days > 0);
  let guard = 0;
  while (g.listings.length < n && guard++ < 400) {
    const l = makeListing(g, r);
    const cheap = g.listings.filter((x) => x.ask <= Math.max(700, g.cash) * 1.15).length;
    // Always keep most of the page within reach. A page of cars you cannot buy is a dead turn.
    if (l.ask > Math.max(700, g.cash) * 1.15 && g.listings.length - cheap >= 2) continue;
    g.listings.push(l);
  }
}

// While somebody is waiting for a car, one of that kind turns up in the paper more often than luck would have it.
function scout(g, r) {
  for (const o of taken(g)) {
    if ([...g.cars, ...g.listings.map((l) => l.car)].some((c) => fits(o, c)) || !r.chance(0.5)) continue;
    for (let i = 0; i < 40; i++) { const l = makeListing(g, r, o.model); if (l.ask <= Math.max(700, g.cash) * 1.1 && fits(o, l.car)) { l.days = Math.max(3, l.days); g.listings.push(l); break; } }
  }
}

// ---------- the auction ----------
export const AUCTION_HOURS = 3;
export const AUCTION_EVERY = 5;
export const AUCTION_FIRST = 9; // once you know what a car is worth
export const AUCTION_MINUTES = 20; // to look at all four cars, however you want to split it
export const auctionIn = (g) => (g.auction ? 0 : Math.max(AUCTION_FIRST - g.day, AUCTION_EVERY - ((g.day + 1) % AUCTION_EVERY)));
function rollAuction(g, r) {
  const crowd = r.shuffle(Object.keys(BIDDERS).filter((id) => id !== 'rival')).slice(0, 3), lots = []; let guard = 0; if (atAuction(g, r)) crowd[2] = 'rival';
  while (lots.length < 4) {
    guard++; const m = r.weighted(MODEL_LIST, (x) => tierWeight(g, x) * 0.12 ** lots.filter((l) => l.car.model === x.id).length), demand = demandFor(g, m.id);
    const car = createCar(r, { model: m.id, id: uid(g, 'c'), rough: r.range(0.45, 1) }), limits = Object.fromEntries(crowd.map((id) => [id, limitFor(BIDDERS[id], car, demand, r)]));
    // The room sets the price, so leave out cars the room would push past what you could ever pay.
    const second = Object.values(limits).sort((a, b) => b - a)[1], dear = second > Math.max(900, g.cash) * 0.95;
    if (dear && lots.some((l) => l.dear) && guard < 60) continue;
    const start = Math.max(stepFor(0) * 2, Math.round((Math.max(...Object.values(limits)) * r.range(0.3, 0.5)) / 50) * 50);
    lots.push({ id: uid(g, 'a'), car, limits, demand, start, dear, done: null, price: null });
  }
  return { day: g.day, crowd, lots, left: AUCTION_MINUTES, entered: false, at: 0 };
}
export function enterAuction(g) {
  const a = g.auction; if (!a) return { ok: false, why: 'There is no auction today.' };
  if (!a.entered) { if (hoursLeft(g) < AUCTION_HOURS) return { ok: false, why: 'Not enough of the day left. It takes three hours.' }; g.used += AUCTION_HOURS; a.entered = true; }
  return { ok: true, auction: a };
}
export function checkLot(g, lot, checkId) {
  const a = g.auction, min = minutes(g, lot.car, checkId); if (a.left < min) return { ok: false, why: 'No time for that. They are about to start.' };
  a.left -= min; return { ok: true, ...look(g, lot.car, checkId) };
}
export function buyLotCar(g, lot, price) {
  const r = buy(g, { car: lot.car, sellerName: 'the auction' }, price); if (!r.ok) return r;
  lot.done = 'you'; lot.price = price; return r;
}

export function startVisit(g, id) {
  const l = g.listings.find((x) => x.id === id) ?? g.rival.lot.find((x) => x.id === id), hours = l?.rico ? RIVAL_HOURS : VISIT_HOURS;
  if (!l) return { ok: false, why: 'That car is gone.' };
  if (l.cold === g.day) return { ok: false, why: 'Rico is not talking to you today.' };
  if (hoursLeft(g) < hours) return { ok: false, why: l.rico ? 'Too late. Rico has locked up.' : 'Not enough of the day left to drive out there.' };
  g.used += hours;
  if (l.left == null) l.left = l.minutes;
  l.seen = true; meet(g, l.car);
  return { ok: true, listing: l };
}
// Look at something, and write down anything it teaches you about this kind of car.
function look(g, car, checkId) { const out = runCheck(car, checkId); meet(g, car); return { ...out, learned: learn(g, car) }; }
export const canCheck = (g, checkId) => !CHECKS[checkId].tool || g.tools.includes(CHECKS[checkId].tool);
export function checkListing(g, l, checkId) {
  const min = minutes(g, l.car, checkId);
  if (l.left < min) return { ok: false, why: `${l.sellerName.split(' ')[0]} is checking the time. No patience left for that.` };
  l.left -= min;
  return { ok: true, ...look(g, l.car, checkId) };
}
export function buy(g, l, price) {
  if (price > g.cash) return { ok: false, why: `You have ${money(g.cash)}.` };
  if (!hasRoom(g)) return { ok: false, why: 'No free bay to put it in.' };
  spend(g, price, `Bought ${fullName(l.car)}`);
  const car = l.car;
  car.paid = price; car.boughtDay = g.day; car.status = 'bay'; car.sellerName = l.sellerName;
  g.cars.push(car);
  g.listings = g.listings.filter((x) => x !== l);
  g.stats.bought++;
  if (l.rico) { g.rival.lot = g.rival.lot.filter((x) => x !== l); g.rival.cash += price; anger(g, -8); }
  const snatched = Boolean(l.id) && g.rival.eye === l.id; if (snatched) { g.rival.eye = null; anger(g, 9); }
  return { ok: true, car, snatched };
}

// ---------- workshop ----------
export const SHOP_CHECK_HOURS = 0.2;
export function checkOwn(g, car, checkId) {
  if (hoursLeft(g) < SHOP_CHECK_HOURS) return { ok: false, why: 'The day is over.' };
  g.used += SHOP_CHECK_HOURS;
  return { ok: true, ...look(g, car, checkId) };
}
// Buyers who know the model ask about its weak spots, and pay for a receipt that says it is done.
export const WEAK_BONUS = 0.35;
export const receiptFor = (car, id, source, cost) => (SOURCES[source].bonus ? Math.round(cost * (SOURCES[source].bonus + (isWeak(car.model, id) ? WEAK_BONUS : 0))) : 0);
export const SOURCES = {
  scrap: { id: 'scrap', name: 'Junkyard', dud: 0.28, extraHours: 1, bonus: 0, note: 'Cheap. One in four is as bad as yours.' },
  new: { id: 'new', name: 'Aftermarket', dud: 0.03, extraHours: 0, bonus: 0.1, note: 'Fine. Nobody will ask.' },
  oem: { id: 'oem', name: 'Factory part', dud: 0, extraHours: 0, bonus: 0.75, note: 'Comes with a receipt buyers will pay for.' },
};
// `care` 0..1 comes from the bolt-torque moment. Careful work is faster, sloppy work costs time.
export function fitHours(id, source, care = 0.6, g = null) {
  return FAULTS[id].hours * (1.2 - 0.4 * care) * (g?.tools.includes('airTools') ? 0.67 : 1) + SOURCES[source].extraHours;
}
export function fitPart(g, car, id, source, care = 0.6) {
  const f = FAULTS[id];
  if (!f.fixable) return { ok: false, why: 'Nothing to fit. That one stays with the car.' };
  const cost = partCost(car, id, source), hours = fitHours(id, source, care, g);
  if (cost > g.cash) return { ok: false, why: `The part is ${money(cost)}. You have ${money(g.cash)}.` };
  if (hoursLeft(g) <= 0) return { ok: false, why: 'The day is over.' };
  // Long jobs run past closing and eat into tomorrow.
  g.used += hours;
  spend(g, cost, `${f.part} for the ${MODELS[car.model].name}`);
  car.spent += cost; car.hours += hours;
  const real = hasFault(car, id);
  const dud = withRng(g, (r) => r.chance(SOURCES[source].dud + (care < 0.25 ? 0.12 : 0)));
  if (real && !dud) delete car.signs[id];
  // Whatever you just changed, you have to look again to know if it worked.
  const k = car.known, touched = Object.keys(f.signs);
  k.proven = k.proven.filter((x) => x !== id);
  k.cleared = k.cleared.filter((x) => x !== id);
  k.seen = k.seen.filter((s) => !touched.includes(s));
  k.checks = k.checks.filter((c) => !CHECKS[c].shows.some((s) => touched.includes(s)));
  k.fitted[id] = { source, day: g.day };
  if (!f.benign) car.receipts.push({ id, part: f.part, source, bonus: receiptFor(car, id, source, cost) });
  return { ok: true, cost, hours, over: Math.max(0, g.used - DAY_HOURS) };
}

export const BODY_TOOLS = {
  washer: { id: 'washer', name: 'Pressure washer', per: 0.012, cost: 0, radius: 0.34, note: 'Dirt hides rust. Start here.' },
  grinder: { id: 'grinder', name: 'Grinder', per: 0.1, cost: 0, radius: 0.13, note: 'Takes rust and paint down to clean metal.' },
  primer: { id: 'primer', name: 'Primer', per: 0.025, cost: 0.5, radius: 0.26, note: 'Seals bare metal. Skip it and rust comes back.' },
  paint: { id: 'paint', name: 'Spray gun', per: 0.03, cost: 1.5, radius: 0.24, note: 'Covers anything. Anything at all.' },
  dent: { id: 'dent', name: 'Dent puller', per: 0, cost: 0, radius: 0, note: 'Hold on a dent until it pops.' },
};
// `pct` is the percentage of the body the stroke actually changed.
export function bodyWork(g, car, tool, pct) {
  const t = BODY_TOOLS[tool];
  const quick = tool === 'grinder' ? g.tools.includes('sander') : tool === 'paint' || tool === 'primer' ? g.tools.includes('booth') : false;
  const hours = pct * t.per * (quick ? 0.5 : 1), cost = pct * t.cost * MODELS[car.model].parts;
  g.used += hours; car.hours += hours;
  if (cost) { g.cash -= cost; car.spent += cost; }
  return { hours, cost };
}
// The kid from the bait shop works slower than you, and wants paying.
export const HELPER_RATE = 14;
export function helperQuote(g, car, tool, pct) {
  const probe = { ...g, used: 0, cash: 0 }, c = bodyWork(probe, { ...car }, tool, pct), hours = c.hours * 0.6;
  return { hours, cost: c.cost + c.hours * HELPER_RATE + 4 };
}
export function buyTool(g, id) {
  const t = TOOLS[id];
  if (g.tools.includes(id)) return { ok: false, why: 'You own one.' };
  if (g.cash < t.cost) return { ok: false, why: `It costs ${money(t.cost)}.` };
  spend(g, t.cost, t.name); g.tools.push(id);
  return { ok: true };
}
export function upgradeBay(g) {
  const next = BAYS[g.bay + 1];
  if (!next) return { ok: false, why: 'There is no more building to rent.' };
  if (g.cash < next.price) return { ok: false, why: `It costs ${money(next.price)}.` };
  spend(g, next.price, `Took on ${next.name.toLowerCase()}`); g.bay++;
  return { ok: true };
}
export function buyLot(g) {
  if (g.ownsLot) return { ok: false, why: 'It is already yours.' };
  if (g.cash < LOT_PRICE) return { ok: false, why: `The owner wants ${money(LOT_PRICE)}.` };
  spend(g, LOT_PRICE, 'Bought the building'); g.ownsLot = true;
  return { ok: true };
}

// ---------- selling ----------
// Everything you know is wrong with it, which is everything you can choose to admit.
export function admissible(car) {
  const out = car.known.proven.filter((f) => !FAULTS[f].benign && hasFault(car, f)).map((f) => ({ id: f, label: FAULTS[f].name, drop: faultDrop(car, f) }));
  for (const s of suspicions(car)) if (activeSymptoms(car).has(s.symptom)) out.push({ id: s.symptom, label: SYMPTOMS[s.symptom].short, drop: suspicionDrop(car, s.symptom) * 0.6, symptom: true });
  if (car.body.metrics.hidden > 0.012 && (car.known.magnet || car.body.covered)) out.push({ id: 'hidden', label: 'Rust painted over', drop: cleanValue(car) * 0.36 * (1 - Math.exp(-car.body.metrics.hidden * 11)) });
  return out;
}
export function listForSale(g, car, price, disclosed = []) {
  car.status = 'sale'; car.price = Math.round(price); car.disclosed = disclosed.slice(); car.listedDay = g.day;
  g.visits = g.visits.filter((v) => v.carId !== car.id);
  return { ok: true };
}
export function unlist(g, car) { car.status = 'bay'; g.visits = g.visits.filter((v) => v.carId !== car.id); }

// Strangers price in the chance that you are lying. Admitting to faults, receipts and a good name all buy it back.
export function trust(g, car) {
  const told = (car.disclosed ?? []).length ? 0.06 : 0;
  const papers = Math.min(0.06, car.receipts.filter((x) => x.source !== 'scrap').length * 0.02);
  return Math.min(1.04, 0.7 + (g.rep / 100) * 0.3 + told + papers);
}
const typical = (g, car) => demandFor(g, car.model) * trust(g, car) * 1.01;
// What it should fetch from an ordinary buyer once everything is put right.
// It counts on one receipt to begin with, so the figure only ever goes up as you do the work.
export const resale = (g, car) => cleanValue(car) * demandFor(g, car.model) * Math.min(1.02, Math.max(trust(g, car), trust(g, { ...car, receipts: [] }) + 0.02));
// What it should fetch as it stands, admitting to the given list.
export const asking = (g, car, told) => {
  const lost = admissible(car).filter((a) => told.includes(a.id)).reduce((n, a) => n + a.drop * 0.78, 0);
  return Math.max(60, (appraise(car).value - lost) * typical(g, { ...car, disclosed: told }));
};
export const scrapQuote = (car) => Math.round(scrapValue(car));
// Fresh paint over rust looks right from ten feet. Up close, a bit less so.
const coverTell = (car) => clamp(0.12 + car.body.metrics.hidden * 6, 0, 0.75);
function buyerView(g, r, car, P) {
  const disclosed = car.disclosed ?? [];
  const lost = admissible(car).filter((a) => disclosed.includes(a.id)).reduce((n, a) => n + a.drop * 0.78, 0);
  const looks = appraise(car, { demand: demandFor(g, car.model), fuss: P.cosmetics }).value;
  const liked = P.likes.some((t) => MODELS[car.model].tags.includes(t));
  const max = Math.min(P.cap, (looks - lost) * P.pays * (liked ? 1.06 : 0.95) * r.range(0.92, 1.08) * trust(g, car));

  // What their own checks turn up. A good name makes people look less hard.
  const skill = clamp(P.skill * (1.18 - g.rep / 230), 0.05, 1);
  const findings = [];
  const active = activeSymptoms(car);
  for (const c of P.checks) for (const s of CHECKS[c].shows) {
    if (!active.has(s)) continue;
    // They have heard what goes wrong with these, so they look twice at that.
    const fault = Object.keys(car.signs).find((f) => car.signs[f].includes(s)); if (!r.chance(isWeak(car.model, fault) ? 1 - (1 - skill) * 0.6 : skill)) continue;
    if (disclosed.includes(fault) || disclosed.includes(s) || findings.some((x) => x.fault === fault)) continue;
    const benign = Boolean(FAULTS[fault].benign);
    const drop = benign ? suspicionDrop(car, s) * 0.4 : faultDrop(car, fault) * 0.85;
    if (drop > 10) findings.push({ id: s, fault, label: SYMPTOMS[s].short, drop, benign, spot: SYMPTOMS[s].spot });
  }
  const hid = car.body.metrics.hidden;
  if (hid > 0.012 && !disclosed.includes('hidden') && r.chance(P.magnet ? Math.max(skill, coverTell(car)) : coverTell(car) * (0.5 + skill))) {
    findings.push({ id: 'hidden', fault: 'hidden', label: 'Rust under the paint', drop: cleanValue(car) * 0.36 * (1 - Math.exp(-hid * 11)), benign: false, spot: 'body' });
  }
  return { max: Math.max(scrapValue(car) * 0.9, max), findings: findings.sort((a, b) => b.drop - a.drop).slice(0, 3) };
}
function rollVisits(g, r) {
  g.visits = [];
  for (const car of g.cars.filter((c) => c.status === 'sale')) {
    const tries = r.weighted([0, 1, 2, 3], (n) => [Math.max(0.3, 3 - g.rep / 18), 3, 0.4 + g.rep / 22, g.rep / 45][n]);
    for (let i = 0; i < tries; i++) {
      let P = r.weighted(Object.values(BUYERS), (b) => {
        const m = MODELS[car.model];
        if (b.cap < car.price * 0.8) return 0;
        return b.odds * (b.likes.some((t) => m.tags.includes(t)) ? 2.6 : b.id === 'flipper' ? 1 : 0.6);
      });
      // One of the flippers who turns up is Rico, unless Rico has stopped speaking to you.
      if (P.id === 'flipper' && trading(g) && mood(g) !== 'feud' && g.rival.lot.length < 4 && g.rival.cash > car.price * 0.8 && r.chance(0.5)) P = BUYERS.rico;
      const view = buyerView(g, r, car, P); if (P.id === 'rico') view.max = Math.min(view.max, g.rival.cash);
      // Nobody drives over for a car priced far above what it looks worth to them.
      if (view.max < car.price * 0.8) continue;
      const shop = P.id === 'rico' ? null : rivalFinding(g, r, car, view.max); if (shop) view.findings = [shop, ...view.findings].slice(0, 3);
      g.visits.push({ id: uid(g, 'v'), carId: car.id, buyer: P.id, name: r.pick(P.names), price: car.price, ...view });
    }
  }
}
export function startBuyer(g, id) {
  const v = g.visits.find((x) => x.id === id);
  if (!v) return { ok: false, why: 'They left.' };
  if (hoursLeft(g) < BUYER_HOURS) return { ok: false, why: 'Too late in the day. They will not wait in the dark.' };
  g.used += BUYER_HOURS;
  // If the car they were comparing yours with has gone, so has the argument.
  v.findings = v.findings.filter((f) => !f.rival || g.rival.lot.some((l) => l.id === f.rival));
  g.visits = g.visits.filter((x) => x !== v);
  return { ok: true, visit: v, car: g.cars.find((c) => c.id === v.carId) };
}
export function sell(g, car, price, h) {
  earn(g, price - (h?.deposit ?? 0), `Sold ${fullName(car)}`);
  const profit = price - car.paid - car.spent;
  g.stats.sold++; g.stats.profit += profit; sold(g, car, profit);
  if (!g.stats.best || profit > g.stats.best.profit) g.stats.best = { profit: Math.round(profit), name: `${car.year} ${fullName(car)}` };
  g.cars = g.cars.filter((c) => c !== car);
  g.visits = g.visits.filter((v) => v.carId !== car.id);
  const told = car.disclosed ?? [];
  const lies = h?.lies ?? [];
  const known = admissible(car).map((a) => a.id);
  let secrets = 0;
  const angry = [];
  withRng(g, (r) => {
    // Nobody drives back over torn seats they sat on.
    const issues = realFaults(car).filter((f) => f !== 'seats' && (f !== 'clocked' || known.includes(f)));
    if (car.body.metrics.hidden > 0.015) issues.push('hidden');
    for (const f of issues) {
      const shown = f === 'hidden' ? ['hidden'] : [f, ...car.signs[f]];
      const discussed = h && h.discussed?.includes(f);
      if (shown.some((s) => told.includes(s)) || (discussed && !lies.includes(f))) continue;
      const knew = shown.some((s) => known.includes(s)) || lies.includes(f);
      if (knew) secrets++;
      if (r.chance(lies.includes(f) ? 0.85 : knew ? 0.6 : 0.42)) {
        const drop = f === 'hidden' ? cleanValue(car) * 0.2 : faultDrop(car, f);
        angry.push({ day: g.day + r.int(3, 8), name: h?.who ?? 'The buyer', car: `${car.year} ${fullName(car)}`, fault: f,
          label: f === 'hidden' ? 'Rust bubbling through the paint' : FAULTS[f].name, knew, refund: roundMoney(Math.min(price * 0.7, drop * 0.9)) });
      }
    }
  });
  // Rico does not ask for refunds. Rico puts it on the lot and thinks about you.
  if (h?.who === RIVAL) { withRng(g, (r) => takeIn(g, r, car, price, true)); anger(g, secrets ? 22 : -12); angry.length = 0; }
  // One visit per buyer, about the worst of it. Finding several things makes them want more of their money back.
  if (angry.length) { const worst = angry.sort((a, b) => b.refund - a.refund)[0]; g.comebacks.push({ ...worst, id: uid(g, 'k'), knew: angry.some((a) => a.knew), refund: roundMoney(Math.min(price * 0.8, angry.reduce((n, a) => n + a.refund, 0) * 0.85)) }); }
  if (secrets) { g.stats.lies += secrets; g.rep = clamp(g.rep - 1.5 * secrets, 0, 100); } else { g.stats.honest++; g.rep = clamp(g.rep + (told.length ? 4 : 2.5), 0, 100); }
  return { profit, secrets };
}
// ---------- car orders ----------
const orderOf = (g, id) => g.orders.find((o) => o.id === id);
export function takeOrder(g, id) {
  const o = orderOf(g, id); if (!o || o.taken) return { ok: false, why: 'That one is settled.' };
  if (taken(g).length >= TAKE_MAX) return { ok: false, why: 'You have two orders already. Finish one first.' };
  o.taken = true; o.due = g.day + o.days; earn(g, o.deposit, `Deposit from ${o.name}`); return { ok: true, order: o };
}
// One go at a better price. A good name helps. Some people just hang up.
export function askMore(g, id) {
  const o = orderOf(g, id); if (!o || o.taken || o.asked) return { ok: false, why: 'You have asked already.' }; o.asked = true;
  return withRng(g, (r) => {
    if (r.chance(clamp(0.25 + g.rep / 250, 0, 0.6))) { o.pay = roundMoney(o.pay * 1.1); o.deposit = roundMoney(o.pay * 0.1); return { ok: true, result: 'more', order: o }; }
    if (r.chance(0.35)) { g.orders = g.orders.filter((x) => x !== o); g.orderNext = Math.max(g.orderNext, g.day + 2); return { ok: true, result: 'gone', order: o }; }
    return { ok: true, result: 'same', order: o };
  });
}
function endOrder(g, o, cost) { g.orders = g.orders.filter((x) => x !== o); if (o.taken) { spend(g, o.deposit, `Gave ${o.name} the deposit back`); g.rep = clamp(g.rep - cost, 0, 100); } g.orderNext = Math.max(g.orderNext, g.day + QUIET); }
export function dropOrder(g, id) { const o = orderOf(g, id); if (o) endOrder(g, o, 3); }
// They go over the car, check what they asked for, and pay what was agreed. Or they do not.
export function deliver(g, o, car) {
  if (!o.taken || !g.orders.includes(o)) return { ok: false, why: 'That order is closed.' };
  if (!fits(o, car)) return { ok: false, why: 'That is not the car they asked for.' };
  if (hoursLeft(g) < ORDER_HOURS) return { ok: false, why: 'Too late in the day. Try them in the morning.' };
  g.used += ORDER_HOURS; const own = admissible(car).map((a) => a.id), knew = (x) => own.includes(x.fault) || (car.signs[x.fault] ?? []).some((s) => own.includes(s)), { found, missed } = withRng(g, (r) => inspect(o, car, r));
  if (found.length) {
    // Knowing is worse than suspecting, and suspecting is worse than not having looked.
    o.tries++; const lied = found.some((x) => own.includes(x.fault)), hinted = !lied && found.some(knew), over = lastTry(o); g.rep = clamp(g.rep - (lied ? 5 : hinted ? 3 : 2), 0, 100); if (over) endOrder(g, o, 3);
    return { ok: true, refused: found, lied, hinted, over };
  }
  g.orders = g.orders.filter((x) => x !== o); g.orderNext = Math.max(g.orderNext, g.day + QUIET); car.disclosed = offList(o, car); g.stats.orders = (g.stats.orders ?? 0) + 1;
  const res = sell(g, car, o.pay, { who: o.name, deposit: o.deposit, lies: missed.filter(knew).map((x) => x.fault), discussed: [] });
  return { ok: true, done: true, ...res };
}
// Somebody was counting on that car. If Rico is open for business, they cross the road.
function ordersOvernight(g, r) {
  const rep = ordersNight(g, r); rep.missed = rep.missed.map((o) => { endOrder(g, o, 7); const rico = trading(g); if (rico) g.rival.cash += o.pay * 0.25; return { name: o.name, model: o.model, deposit: o.deposit, rico }; }); return rep;
}
export function scrapCar(g, car) {
  const v = Math.round(scrapValue(car));
  earn(g, v, `Scrapped ${fullName(car)}`);
  g.stats.profit += v - car.paid - car.spent;
  g.cars = g.cars.filter((c) => c !== car);
  g.visits = g.visits.filter((x) => x.carId !== car.id);
  return v;
}
export function answerComeback(g, id, pay) {
  const c = g.mail.find((x) => x.id === id);
  if (!c) return;
  g.mail = g.mail.filter((x) => x !== c);
  if (pay) { spend(g, c.refund, `Refunded ${c.name}`); g.stats.profit -= c.refund; g.rep = clamp(g.rep + (c.knew ? -4 : 1.5), 0, 100); }
  else {
    g.rep = clamp(g.rep - (c.knew ? 12 : 6), 0, 100);
    // Refuse someone you lied to and some of them go to small claims court.
    if (c.knew && withRng(g, (r) => r.chance(0.25 + (100 - g.rep) / 160))) {
      const award = roundMoney(c.refund * 1.35);
      spend(g, award, `Court awarded ${c.name}`); g.stats.profit -= award;
      return { court: award };
    }
  }
  return {};
}

// ---------- the clock ----------
// `bubble(car)` lets the surface layer push hidden rust back through the paint and returns new metrics.
export function endDay(g, bubble) {
  const report = { day: g.day, rent: 0, bubbled: [], seized: null, over: false, rival: null, orders: null };
  g.day++;
  g.used = clamp(g.used - DAY_HOURS, 0, DAY_HOURS * 2); // overtime on a big job carries over
  if (!g.ownsLot && (g.day - 1) % RENT_EVERY === 0) {
    const rent = bayInfo(g).rent;
    spend(g, rent, 'Rent'); report.rent = rent;
    if (g.cash < 0) {
      const victim = g.cars.slice().sort((a, b) => trueWorth(a).value - trueWorth(b).value)[0];
      if (victim) {
        g.cars = g.cars.filter((c) => c !== victim);
        earn(g, Math.round(trueWorth(victim).value * 0.5), `Landlord took the ${MODELS[victim.model].name}`);
        report.seized = `${victim.year} ${fullName(victim)}`;
      }
      if (g.cash < 0 && !g.cars.length) { g.over = 'broke'; report.over = true; return report; }
    }
  }
  withRng(g, (r) => {
    if ((g.day - 1) % 4 === 0) g.news = r.pick(NEWS.filter((n) => n.text !== g.news.text));
    report.rival = rivalNight(g, r); report.orders = ordersOvernight(g, r);
    refreshListings(g, r, 5 + (g.rep > 65 ? 1 : 0) + (g.bay > 1 ? 1 : 0));
    scout(g, r); rivalEyes(g, r, report.rival);
    g.auction = null; if (g.day >= AUCTION_FIRST && (g.day + 1) % AUCTION_EVERY === 0) g.auction = rollAuction(g, r);
    for (const car of g.cars) {
      const before = car.body.metrics.rust;
      if (bubble) { const m = bubble(car, r); if (m) car.body.metrics = m; }
      else if (car.body.metrics.hidden > 0.004 && car.body.covered && g.day - car.body.covered >= 3) {
        const m = car.body.metrics, back = m.hidden * 0.25; m.hidden -= back; m.rust += back;
      }
      if (car.body.metrics.rust - before > 0.004) report.bubbled.push(car.id);
    }
    rollVisits(g, r);
  });
  for (const c of g.comebacks.filter((x) => x.day <= g.day)) g.mail.push(c);
  g.comebacks = g.comebacks.filter((x) => x.day > g.day);
  g.rep = clamp(g.rep + (g.rep < 40 ? 0.4 : 0), 0, 100);
  return report;
}
export const netWorth = (g) => g.cash + g.cars.reduce((n, c) => n + trueWorth(c).value, 0);
export { LABOR_RATE };
