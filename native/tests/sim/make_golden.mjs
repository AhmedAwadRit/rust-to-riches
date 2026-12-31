// Plays scripted games through the browser game's own rules and writes down what happened, step by step.
// test_golden.gd plays the same steps through the GDScript rules and compares everything.
//
//   node native/tests/sim/make_golden.mjs        writes golden.json.gz next to this file and prints what it covered
//
// Run it again only when src/ changes, which it should not: the browser game is frozen at the tag web-prototype.
//
// A few rules are different in the native game on purpose. CHANGED puts them into a copy of the browser rules first, so that all the rest
// is still compared word for word.
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { gzipSync } from 'node:zlib';

const CHANGED = [
  // A fault on a dear car took next to nothing off its price. Now it grows with what the car is worth.
  ['sim/car.js', "return (f.cost * MODELS[car.model].parts + f.hours * LABOR_RATE) * f.scare;", "const m = MODELS[car.model]; return (f.cost * m.parts + f.hours * LABOR_RATE) * f.scare * Math.max(1, (m.clean / (4700 * m.parts)) ** 0.7);"],
  // The last repair took the 6 percent for being open about a fault away with the fault. A repair you can show counts as well.
  ['sim/game.js', "const told = (car.disclosed ?? []).length ? 0.06 : 0;", "const told = (car.disclosed ?? []).length || Object.keys(car.known.fitted).length ? 0.06 : 0;"],
  ['sim/game.js', "trust(g, { ...car, receipts: [] }) + 0.02", "trust(g, { ...car, receipts: [], disclosed: ['one'] }) + 0.02"],
];
const dir = mkdtempSync(join(tmpdir(), 'rules-'));
cpSync(fileURLToPath(new URL('../../../src', import.meta.url)), dir, { recursive: true });
writeFileSync(join(dir, 'package.json'), '{"type":"module"}');
for (const [file, from, to] of CHANGED) {
  const at = join(dir, file), text = readFileSync(at, 'utf8');
  if (text.split(from).length !== 2) throw new Error(`${file} no longer says: ${from}`);
  writeFileSync(at, text.replace(from, () => to));
}
const load = (file) => import(pathToFileURL(join(dir, file)).href);
const [{ makeRng }, F, M, C, P, K, G, A, O, V, N, { buildLayout, Surface, W, H }] = await Promise.all(
  ['rng', 'faults', 'models', 'car', 'people', 'haggle', 'game', 'auction', 'orders', 'rival', 'notebook'].map((f) => load(`sim/${f}.js`)).concat(load('surface/surface.js')));
rmSync(dir, { recursive: true, force: true });

const { FAULTS, CHECKS } = F;
const clone = (x) => JSON.parse(JSON.stringify(x));
// Numbers in the results are only compared to 1e-6, so they are written shorter than JavaScript keeps them.
const short = (x) => JSON.parse(JSON.stringify(x), (_, v) => (typeof v === 'number' && !Number.isInteger(v) ? Math.round(v * 1e8) / 1e8 : v));

// ---------- rules that live in src/app.js and src/ui, word for word, without the screen around them ----------
const SCREEN = {
  person: (h) => (h.role === 'buy' ? P.SELLERS : P.BUYERS)[h.person],
  // pickMagnet
  magnetOut(g, l) { if (!(l.car.known.magnet || l.magnetOut)) { const clock = l.limits ? g.auction : l; if (clock.left < 4) return { ok: false, why: l.limits ? 'Not enough time left for that.' : 'They are out of patience for that.' }; clock.left -= 4; l.magnetOut = true; } return { ok: true }; },
  // bill, breakEven
  bill(car) { const p = car.known.proven.filter((f) => FAULTS[f].fixable && !FAULTS[f].benign); let lo = p.reduce((n, f) => n + C.partCost(car, f), 0), hi = lo, hlo = p.reduce((n, f) => n + FAULTS[f].hours, 0), hhi = hlo; for (const s of C.suspicions(car)) { const c = s.causes.map((f) => (FAULTS[f].benign ? 0 : C.partCost(car, f))), t = s.causes.map((f) => (FAULTS[f].benign ? 0 : FAULTS[f].hours)); lo += Math.min(...c); hi += Math.max(...c); hlo += Math.min(...t); hhi += Math.max(...t); } const body = car.body.metrics, rot = (body.rust + (car.known.magnet ? body.hidden : 0)) * 100, b = rot * 1.4 * 2.1 * M.MODELS[car.model].parts, bh = rot * 1.4 * 0.16 + body.dirt * 0.8 + car.body.dents.filter((d) => d.out < 1).length * 0.4; return { lo: lo + b, hi: hi + b, hlo: hlo + bh, hhi: hhi + bh }; },
  breakEven(g, car, b = SCREEN.bill(car)) { return G.resale(g, car) - (b.lo + b.hi) / 2 - ((b.hlo + b.hhi) / 2) * C.LABOR_RATE; },
  cards: (g, car) => [...K.evidenceCards(car), ...N.bluffs(g, car)],
  // haggleBuy, meet
  openBuy(g, l) { const h = G.withRng(g, (r) => K.openBuy(r, P.SELLERS[l.seller], l, l.car)); h.discussed = []; return h; },
  openSell(g, v) { const p = P.BUYERS[v.buyer], h = G.withRng(g, (r) => K.openSell(r, p, v)); h.discussed = []; if (h.findings.length) G.withRng(g, (r) => K.raiseNext(h, r, p)); return h; },
  // playSticker
  play(g, h, c, car) { const r = G.withRng(g, (x) => K.playCard(h, x, SCREEN.person(h), c, car)); r.learned = []; if (r.reveal && !car.known.proven.includes(r.reveal)) { car.known.proven.push(r.reveal); r.learned = N.learn(g, car); } return r; },
  // move. The browser rolls the 0.75 on Math.random(); the native game takes it from the saved dice.
  move(g, h, kind, amount) {
    if (kind === 'offer' && h.role === 'buy' && amount > g.cash) return { effect: 'none', why: `You have ${K.money(g.cash)}.` }; if (kind === 'offer' && h.role === 'buy' && !G.hasRoom(g)) return { effect: 'none', why: 'No free bay to put it in.' };
    const p = SCREEN.person(h); return G.withRng(g, (x) => { const r = kind === 'offer' ? K.makeOffer(h, x, p, amount) : kind === 'silence' ? K.staySilent(h, x, p) : K.walkAway(h, x, p); if (h.role === 'sell' && !h.over && h.findings.length && x.chance(0.75)) K.raiseNext(h, x, p); return r; });
  },
  // the buttons in drawHaggle and rivalReply
  replies(g, h, car) {
    const f = h.raised; if (!f) return []; if (!f.rival) return f.benign && car.known.proven.includes(f.fault) ? ['own', 'explain', 'deny'] : ['own', 'deny'];
    const l = g.rival.lot.find((x) => x.id === f.rival), dirt = l && V.dirtOn(l).length > 0; return [...(dirt ? ['tell'] : []), 'own', ...(car.receipts.some((r) => r.source !== 'scrap') ? ['papers'] : []), ...(dirt ? [] : ['deny'])];
  },
  // reply, rivalHeard
  reply(g, h, how) { const f = h.raised; if (!f) return { effect: 'none' }; h.discussed.push(f.fault); const r = G.withRng(g, (x) => K.answer(h, x, SCREEN.person(h), how, { rep: g.rep })); if (f.rival) { if (how === 'tell') V.burn(g, f.rival); else if (how === 'deny') V.anger(g, 6); } if (r.effect === 'caught') g.rep = Math.max(0, g.rep - 3); return r; },
  slot(g, car) { car.slot = null; const used = g.cars.map((c) => c.slot); let i = 0; while (used.includes(i)) i++; return (car.slot = i); },
  // settle
  settleBuy(g, l, h) { if (h.over === 'deal') { const r = G.buy(g, l, h.price); if (r.ok) SCREEN.slot(g, l.car); return r; } if (l.rico) { l.cold = g.day; l.left = null; } else { l.dead = true; g.listings = g.listings.filter((x) => x !== l); } return { ok: false, why: '' }; },
  // toolTick, painted, helper
  popDent(g, car, i) { car.body.dents[i].out = 1; g.used += 0.4; car.hours += 0.4; },
  painted(g, car) { car.body.covered = g.day; car.body.paint ??= car.color; if (g.tools.includes('booth')) car.body.booth = true; },
  stroke(g, car, tool, pct) { const c = G.bodyWork(g, car, tool, pct); if (tool === 'paint') SCREEN.painted(g, car); c.dry = g.cash < 0 && c.cost > 0; if (c.dry) g.cash = 0; return c; },
  hire(g, car, tool, left) { const q = G.helperQuote(g, car, tool, left); if (q.cost > g.cash) return { ok: false, why: `It costs ${K.money(q.cost)}.` }; if (G.hoursLeft(g) <= 0) return { ok: false, why: 'The day is over.' }; const k = Math.min(1, G.hoursLeft(g) / Math.max(0.01, q.hours)); g.used += q.hours * k; car.hours += q.hours * k; g.cash -= q.cost * k; car.spent += q.cost * k; if (tool === 'paint') SCREEN.painted(g, car); return { ok: true, share: k, hours: q.hours * k, cost: q.cost * k }; },
  // nextLot, heard, myBid, hammer
  startLot(g, l) { g.auction.left = 0; l.done = 'gone'; return A.openLot(l, V.rivalAt(g)); },
  beat(g, X) { const e = G.withRng(g, (r) => A.beat(X, r)); if (e.type === 'bid' && e.who === 'rival') X.rico = true; return e; },
  bid(g, X, far) { if (!G.hasRoom(g)) return { ok: false, why: 'No free bay to put it in.' }; return far ? G.withRng(g, (q) => A.jump(X, g.cash, q)) : A.bid(X, g.cash); },
  hammer(g, X) {
    const l = X.lot, car = l.car, won = X.high === 'you', out = { won, to: X.high, price: X.price, spite: X.high === 'rival' && X.price > X.limits.rival, had: [] };
    if (won) { if (G.buyLotCar(g, l, X.price).ok) { SCREEN.slot(g, car); if (X.rico) V.anger(g, 5); } return out; }
    l.done = X.high ?? 'unsold'; l.price = X.price; out.had = C.realFaults(car).map((f) => FAULTS[f].name); if (car.body.metrics.hidden > 0.02) out.had.push('Rust under the paint');
    if (X.high === 'rival') G.withRng(g, (r) => V.rivalWins(g, r, l, X.price)); return out;
  },
  repWord(g) { const r = g.rep; return r < 12 ? 'Crook' : r < 28 ? 'Dodgy' : r < 48 ? 'Nobody knows you' : r < 68 ? 'Decent' : r < 88 ? 'Trusted' : 'People drive two hours to buy from you'; },
  priceWord(p, fair) { const k = p / fair; return k > 1.22 ? 'Nobody will drive over for that.' : k > 1.1 ? 'Ambitious. Leaves room to come down, if anyone shows up.' : k > 0.94 ? 'About right for what people will see.' : k > 0.8 ? 'Cheap. This will move fast.' : 'You are giving it away.'; },
};

// ---------- the steps ----------
const lists = (g) => [...g.listings, ...g.rival.lot, ...(g.auction?.lots ?? [])];
const listing = (g, id) => lists(g).find((l) => l.id === id);
const carOf = (g, id) => [...g.cars, ...lists(g).map((l) => l.car)].find((c) => c.id === id);
// A stand-in for the surface of a car: some of the hidden rust comes through, by an amount from the dice.
const bubble = (car, r) => { const k = r.int(1, 1e9); if (k % 3 === 0) return null; const m = { ...car.body.metrics }, back = m.hidden * (0.1 + (k % 7) / 50); m.hidden -= back; m.rust += back; return m; };

// Every number the screens show about one car.
function facts(g, car) {
  const all = G.admissible(car).map((a) => a.id), most = C.appraise(car, { demand: G.demandFor(g, car.model), fuss: 1.3, faults: car.known.proven, symptoms: car.known.seen });
  return { your: C.yourEstimate(car, G.demandFor(g, car.model)), real: C.trueWorth(car), most, clean: C.cleanValue(car), scrap: G.scrapQuote(car), trust: G.trust(g, car), resale: G.resale(g, car), ask: [G.asking(g, car, []), G.asking(g, car, all)], admit: G.admissible(car),
    bill: SCREEN.bill(car), even: SCREEN.breakEven(g, car), cards: SCREEN.cards(g, car), sus: C.suspicions(car), active: [...C.activeSymptoms(car)], spots: N.spots(g, car), next: Object.keys(FAULTS).map((f) => [N.nextCheck(g, car, f), N.nextCheck(g, car, f, { drive: false })]), minutes: Object.keys(CHECKS).map((c) => N.minutes(g, car, c)),
    offer: V.rivalOffer(g, car)?.id ?? null, orders: g.orders.filter((o) => o.model === car.model).map((o) => [O.fits(o, car), O.needs(o, car), O.offList(o, car)]), room: Object.values(A.BIDDERS).map((B) => A.limitFor(B, car, 1, makeRng(5))) };
}
const STEPS = {
  new: (c, { seed }) => { c.g = G.newGame(seed); },
  load: (c, { text }) => { c.g = G.upgradeSave(JSON.parse(text)); },
  set: (c, { path, value }) => { let at = c.g; for (const k of path.slice(0, -1)) at = at[k]; at[path.at(-1)] = clone(value); },
  gift: (c, { model, seed, rough, signs, body, more }) => { const car = C.createCar(makeRng(seed), { model, id: `x${c.g.nextId++}`, rough }); if (signs) car.signs = clone(signs); Object.assign(car.body, clone(body ?? {})); if (!body?.metrics) car.body.metrics = C.estimateMetrics(car); Object.assign(car, { status: 'bay' }, clone(more ?? {})); c.g.cars.push(car); },
  metrics: (c, { car, m, map }) => { const b = carOf(c.g, car).body; b.metrics = clone(m); if (map) b.map = map; },
  visit: (c, { id }) => { const r = G.startVisit(c.g, id); if (r.ok) c.l = r.listing; return r; },
  check: (c, { check }) => G.checkListing(c.g, c.l, check),
  magnet: (c, { id }) => SCREEN.magnetOut(c.g, listing(c.g, id)),
  magnet_done: (c, { car }) => { carOf(c.g, car).known.magnet = true; },
  buy: (c, { id, price }) => G.buy(c.g, listing(c.g, id), price),
  talk: (c) => { c.h = SCREEN.openBuy(c.g, c.l); },
  play: (c, { i }) => { const x = SCREEN.cards(c.g, c.l.car)[i]; return { card: x, ...SCREEN.play(c.g, c.h, x, c.l.car) }; },
  move: (c, { kind, amount }) => SCREEN.move(c.g, c.h, kind, amount),
  settle_buy: (c) => { const r = SCREEN.settleBuy(c.g, c.l, c.h); c.h = null; return r; },
  meet: (c, { id }) => { const r = G.startBuyer(c.g, id); if (r.ok) { c.visit = r.visit; c.car = r.car; } return r; },
  open_sell: (c) => { c.h = SCREEN.openSell(c.g, c.visit); return { replies: SCREEN.replies(c.g, c.h, c.car) }; },
  reply: (c, { how }) => { const r = SCREEN.reply(c.g, c.h, how); return { ...r, replies: SCREEN.replies(c.g, c.h, c.car) }; },
  settle_sell: (c) => { const r = c.h.over === 'deal' ? G.sell(c.g, c.car, c.h.price, c.h) : {}; c.h = null; return r; },
  sell: (c, { car, price, h }) => G.sell(c.g, carOf(c.g, car), price, h),
  check_own: (c, { car, check }) => G.checkOwn(c.g, carOf(c.g, car), check),
  fit: (c, { car, fault, source, care }) => G.fitPart(c.g, carOf(c.g, car), fault, source, care),
  stroke: (c, { car, tool, pct }) => SCREEN.stroke(c.g, carOf(c.g, car), tool, pct),
  hire: (c, { car, tool, left }) => SCREEN.hire(c.g, carOf(c.g, car), tool, left),
  dent: (c, { car, i }) => SCREEN.popDent(c.g, carOf(c.g, car), i),
  list: (c, { car, price, told }) => G.listForSale(c.g, carOf(c.g, car), price, told),
  unlist: (c, { car }) => G.unlist(c.g, carOf(c.g, car)),
  scrap: (c, { car }) => ({ got: G.scrapCar(c.g, carOf(c.g, car)) }),
  tool: (c, { id }) => G.buyTool(c.g, id),
  bay: (c) => G.upgradeBay(c.g),
  building: (c) => G.buyLot(c.g),
  comeback: (c, { id, pay }) => G.answerComeback(c.g, id, pay) ?? {},
  new_order: (c, { client }) => { const o = G.withRng(c.g, (r) => O.newOrder(c.g, r, client)); if (o) c.g.orders.push(o); },
  take: (c, { id }) => G.takeOrder(c.g, id),
  ask_more: (c, { id }) => G.askMore(c.g, id),
  drop: (c, { id }) => G.dropOrder(c.g, id),
  deliver: (c, { id, car }) => G.deliver(c.g, c.g.orders.find((o) => o.id === id), carOf(c.g, car)),
  enter: (c) => G.enterAuction(c.g),
  check_lot: (c, { i, check }) => G.checkLot(c.g, c.g.auction.lots[i], check),
  start_lot: (c, { i }) => { c.a = SCREEN.startLot(c.g, c.g.auction.lots[i]); },
  bid: (c, { far }) => SCREEN.bid(c.g, c.a, far),
  tell: (c, { i }) => A.tell(c.a, SCREEN.cards(c.g, c.a.lot.car)[i]),
  beat: (c) => SCREEN.beat(c.g, c.a),
  hammer: (c) => { const r = SCREEN.hammer(c.g, c.a); c.a = null; return r; },
  night: (c, { bubble: b }) => G.endDay(c.g, b ? bubble : undefined),
  facts: (c, { car }) => facts(c.g, carOf(c.g, car)),
  state: (c) => { const g = c.g; return { rank: G.rankOf(g), flip: G.firstFlip(g), auction: G.auctionIn(g), worth: G.netWorth(g), left: G.hoursLeft(g), room: G.hasRoom(g), bay: G.bayInfo(g).name, mood: V.mood(g), arrived: V.arrived(g), trading: V.trading(g), rival: V.rivalAt(g), rep: SCREEN.repWord(g), demand: Object.keys(M.MODELS).map((m) => G.demandFor(g, m)), offers: O.offers(g).length, taken: O.taken(g).map((o) => O.daysLeft(g, o)), dirt: g.rival.lot.map((l) => V.dirtOn(l)), can: Object.keys(CHECKS).map((x) => G.canCheck(g, x)), habits: Object.keys(M.MODELS).map((m) => [N.habits(g, m), N.mastered(g, m)]) }; },
};

// What changed between two states, as few and small edits as possible: set, delete, splice.
function diff(a, b, path, out) {
  if (a === b) return; const obj = (x) => x !== null && typeof x === 'object';
  if (!obj(a) || !obj(b) || Array.isArray(a) !== Array.isArray(b)) return void out.push(['s', path, b]);
  if (Array.isArray(a)) {
    const A2 = a.map((x) => JSON.stringify(x)), B2 = b.map((x) => JSON.stringify(x)); let i = 0, j = 0; while (i < A2.length && i < B2.length && A2[i] === B2[i]) i++; while (j < A2.length - i && j < B2.length - i && A2.at(-1 - j) === B2.at(-1 - j)) j++;
    if (a.length === b.length) { for (let k = i; k < a.length - j; k++) diff(a[k], b[k], [...path, k], out); } else out.push(['x', path, i, a.length - i - j, b.slice(i, b.length - j)]); return;
  }
  const ka = Object.keys(a), kb = Object.keys(b), kept = ka.filter((k) => k in b); if (kept.some((k, i) => kb[i] !== k)) return void out.push(['s', path, b]); // the order of the keys matters too
  for (const k of ka) if (!(k in b)) out.push(['d', [...path, k]]); for (const k of kb) if (k in a) diff(a[k], b[k], [...path, k], out); else out.push(['s', [...path, k], b[k]]);
}

const covered = {}; const count = (k) => (covered[k] = (covered[k] ?? 0) + 1);
// Things in a result that are part of the state already are written as their id.
const brief = (r) => { if (!r) return null; const out = {}; for (const [k, v] of Object.entries(r)) if (v && typeof v === 'object' && ['car', 'listing', 'auction', 'order', 'visit'].includes(k)) out[k] = v.id ?? v.day; else out[k] = v; return out; };
class Tape {
  constructor(name) { this.name = name; this.c = { g: null, h: null, a: null }; this.was = {}; this.steps = []; }
  get g() { return this.c.g; }
  do(op, args = {}) {
    args = clone(args); const r = STEPS[op](this.c, clone(args)), res = brief(r), { g, h, a } = this.c, now = clone({ g, h, a: a && { ...a, lot: a.lot.id } });
    // The browser says "undefined" when a seller admits to something harmless. The native game has a sentence there.
    if (now.h?.line?.includes('undefined')) { now.h.line = '@mended'; count('mended line'); }
    const p = []; for (const k of Object.keys(now)) diff(this.was[k] ?? null, now[k], [k], p); this.was = now;
    const s = [op, args]; if (res || p.length) s.push(short(res)); if (p.length) s.push(short(p)); this.steps.push(s);
    count(op); if (r) { if (r.effect) count(`${op} ${this.c.h?.role ?? ''} ${r.effect}${r.bluff ? ' bluff' : ''}`); if (r.type) count(`${op} ${r.type}${r.early ? ' early' : ''}`); if (r.ok === false) count(`${op} no: ${r.why.replace(/\$[\d,-]+/g, '$').replace(/^\S+ is checking/, 'X is checking').slice(0, 50)}`); if (r.result) count(`${op} ${r.result}`); }
    return r;
  }
}

// ---------- a player with habits, good and bad ----------
// looks: how thoroughly. tells: how often they own up. right: how often they do body work properly. pays: refunds. temper: how hard they push.
const STYLES = {
  careful: { looks: 0.9, tells: 0.9, right: 0.9, pays: 1, push: 0.3 }, liar: { looks: 0.6, tells: 0.05, right: 0.1, pays: 0.1, push: 0.6 }, lazy: { looks: 0.25, tells: 0.5, right: 0.4, pays: 0.5, push: 0.5 }, bully: { looks: 0.5, tells: 0.3, right: 0.5, pays: 0.2, push: 1 },
};
function campaign(name, seed, style, days, { start = {}, daily, skip = () => false } = {}) {
  const t = new Tape(name), S = STYLES[style], d = makeRng(seed * 7919 + 17); t.do('new', { seed }); for (const [k, v] of Object.entries(start)) t.do('set', { path: k.split('.'), value: v });
  for (let n = 0; n < days && !t.g.over; n++) {
    daily?.(t, n); const g = t.g; t.do('state'); const seen = [...g.cars, ...g.listings.map((l) => l.car), ...g.rival.lot.map((l) => l.car)]; if (seen.length) t.do('facts', { car: d.pick(seen).id });
    for (const m of g.mail.slice()) t.do('comeback', { id: m.id, pay: d.chance(S.pays) });
    for (const v of g.visits.slice()) if (G.hoursLeft(g) >= 1 || d.chance(0.2)) sellTo(t, d, S, v);
    for (const o of O.offers(g).slice()) { if (d.chance(0.4)) t.do('ask_more', { id: o.id }); if (g.orders.includes(o) && d.chance(0.8)) t.do('take', { id: o.id }); if (d.chance(0.05)) t.do('ask_more', { id: o.id }); } for (const o of O.taken(g)) if (d.chance(0.03)) t.do('drop', { id: o.id });
    for (const car of g.cars.filter((c) => c.status === 'bay')) work(t, d, S, car);
    for (const car of g.cars.filter((c) => c.status === 'sale')) if (g.day - car.listedDay >= 2 && d.chance(0.6)) { if (d.chance(0.3)) t.do('unlist', { car: car.id }); else t.do('list', { car: car.id, price: C.roundMoney(car.price * 0.88), told: car.disclosed.slice() }); }
    if (g.auction && !skip('auction')) auction(t, d, S);
    for (const id of Object.keys(F.TOOLS)) if (F.TOOLS[id].cost < g.cash * 0.25 && d.chance(0.3)) t.do('tool', { id }); if (G.BAYS[g.bay + 1]?.price < g.cash * 0.4 || d.chance(0.02)) t.do('bay'); if (d.chance(0.02) || g.cash > 140000) t.do('building');
    const want = [...g.listings, ...g.rival.lot].filter((l) => l.ask < Math.max(g.cash * 1.25, 500) && (G.hasRoom(g) || d.chance(0.15))); for (const l of d.shuffle(want).slice(0, d.int(1, 3))) if (G.hoursLeft(g) >= 1) shop(t, d, S, l);
    t.do('night', { bubble: d.chance(0.35) });
  }
  t.do('state'); return t;
}
function sellTo(t, d, S, v) {
  const g = t.g, r = t.do('meet', { id: v.id }); if (!r.ok) return; let { replies } = t.do('open_sell'); const h = t.c.h, car = t.c.car; let ask = h.sticker, n = 0;
  while (!h.over && n++ < 16) {
    if (h.raised) { replies = SCREEN.replies(g, h, car); const how = d.chance(S.tells) ? replies.find((x) => x !== 'own' && x !== 'deny' && d.chance(0.7)) ?? 'own' : replies.includes('deny') && d.chance(0.8) ? 'deny' : d.pick(replies); t.do('reply', { how }); continue; }
    const x = d.next(); if (x < 0.12 * S.push) t.do('move', { kind: 'walk' }); else if (x < 0.25) t.do('move', { kind: 'silence' }); else if (x < 0.3) t.do('move', { kind: 'offer', amount: C.roundMoney(ask * 1.6) }); else { ask = Math.max(h.theirs, ask * d.range(0.86, 0.99)); t.do('move', { kind: 'offer', amount: d.chance(0.2) ? h.theirs : C.roundMoney(ask) }); }
  }
  t.do('settle_sell');
}
function work(t, d, S, car) {
  const g = t.g, id = car.id; for (const c of Object.keys(CHECKS)) if (G.canCheck(g, c) && !car.known.checks.includes(c) && d.chance(S.looks)) t.do('check_own', { car: id, check: c }); if (!car.known.magnet && d.chance(S.looks)) t.do('magnet_done', { car: id });
  const jobs = [...car.known.proven, ...C.suspicions(car).flatMap((s) => s.causes.filter(() => d.chance(0.3)))]; for (const f of jobs) if (d.chance(S.right) && C.partCost(car, f) < g.cash * 0.6) t.do('fit', { car: id, fault: f, source: d.pick(['scrap', 'new', 'new', 'oem']), care: d.chance(0.15) ? 0.1 : d.next() });
  const m = clone(car.body.metrics), set = (x, map) => { Object.assign(m, x); t.do('metrics', { car: id, m, ...(map ? { map: 'browser' } : {}) }); };
  if (m.dirt > 0.05 && d.chance(0.8)) { t.do('stroke', { car: id, tool: 'washer', pct: m.dirt * 60 }); set({ dirt: 0 }, d.chance(0.5)); }
  car.body.dents.forEach((x, i) => { if (x.out < 1 && G.hoursLeft(g) > 0 && d.chance(0.5)) t.do('dent', { car: id, i }); });
  if (m.rust > 0.01 && G.hoursLeft(g) > 0) {
    const pct = m.rust * 140; if (d.chance(S.right)) { if (d.chance(0.7)) t.do('stroke', { car: id, tool: 'grinder', pct }); else t.do('hire', { car: id, tool: 'grinder', left: pct }); set({ bare: m.rust, rust: 0 }); if (d.chance(0.8)) { t.do(d.chance(0.5) ? 'stroke' : 'hire', { car: id, tool: 'primer', pct, left: pct }); set({ primer: m.bare, bare: 0 }); } }
    else set({ hidden: m.hidden + m.rust, rust: 0 }); if (d.chance(0.3)) { t.do('set', { path: ['cars', g.cars.indexOf(car), 'body', 'paint'], value: d.pick(['#c4231f', '#2b5f8c']) }); } t.do(d.chance(0.6) ? 'stroke' : 'hire', { car: id, tool: 'paint', pct, left: pct }); const full = d.chance(0.25); set({ fresh: full ? 0.97 : Math.min(1, m.primer + 0.05), primer: 0, bare: 0, patchy: !full && car.body.paint && car.body.paint !== car.color ? 0.04 : 0 });
  }
  if (d.chance(0.4)) t.do('facts', { car: id });
  const o = O.taken(g).find((x) => O.fits(x, car)); if (o && d.chance(0.7)) { const r = t.do('deliver', { id: o.id, car: id }); if (r.done) return; }
  if (d.chance(0.03)) return void t.do('scrap', { car: id });
  if (G.hoursLeft(g) > 0 && d.chance(0.8)) { const all = G.admissible(car).map((a) => a.id), told = all.filter(() => d.chance(S.tells)), price = C.roundMoney(G.asking(g, car, told) * d.range(0.8, 1.25)); t.do('list', { car: id, price, told }); }
}
function shop(t, d, S, l) {
  const g = t.g, r = t.do('visit', { id: l.id }); if (!r.ok) return; if (d.chance(0.04) && G.hasRoom(g)) return void t.do('buy', { id: l.id, price: l.ask });
  for (const c of d.shuffle(Object.keys(CHECKS)).filter((c) => G.canCheck(g, c))) if (d.chance(S.looks)) t.do('check', { check: c }); if (d.chance(S.looks) && t.do('magnet', { id: l.id }).ok) t.do('magnet_done', { car: l.car.id }); if (d.chance(0.3)) t.do('facts', { car: l.car.id });
  t.do('talk'); const h = t.c.h; let offer = h.theirs * d.range(0.5, 0.8), n = 0; const n1 = SCREEN.cards(g, l.car).length; for (let i = 0; i < n1; i++) if (d.chance(0.7) && i < SCREEN.cards(g, l.car).length) t.do('play', { i });
  while (!h.over && n++ < 14) {
    const x = d.next(); if (x < 0.1 * S.push || n > 11) t.do('move', { kind: 'walk' }); else if (x < 0.22) t.do('move', { kind: 'silence' }); else if (x < 0.22 + 0.06 * S.push) t.do('move', { kind: 'offer', amount: C.roundMoney(h.theirs * 0.3) }); else { offer = Math.min(h.theirs, offer * d.range(0.99, 1.14)); t.do('move', { kind: 'offer', amount: d.chance(0.12) ? h.theirs : C.roundMoney(offer) }); }
  }
  t.do('settle_buy');
}
function auction(t, d, S) {
  const g = t.g; if (!t.do('enter').ok) return; g.auction.lots.forEach((l, i) => { for (const c of Object.keys(CHECKS)) if (!CHECKS[c].drive && G.canCheck(g, c) && d.chance(S.looks * 0.4)) t.do('check_lot', { i, check: c }); if (d.chance(S.looks * 0.4)) { if (t.do('magnet', { id: l.id }).ok) t.do('magnet_done', { car: l.car.id }); } });
  for (let i = 0; i < 4; i++) {
    const l = g.auction.lots[i]; if (d.chance(0.06)) return; t.do('start_lot', { i }); const X = t.c.a, top = C.cleanValue(l.car) * d.range(0.25, 0.8); let n = 0;
    while (!X.over && n++ < 200) { if (d.chance(0.1)) { const k = SCREEN.cards(g, l.car).length; if (k) t.do('tell', { i: d.int(0, k - 1) }); } if ((X.high !== 'you' && A.nextPrice(X) < top && d.chance(0.6)) || d.chance(0.02)) t.do('bid', { far: d.chance(0.12) }); t.do('beat'); }
    t.do('hammer');
  }
}

// ---------- games set up to go where a normal one seldom does ----------
const tapes = []; const keep = (t) => { tapes.push({ name: t.name, steps: t.steps }); return t; }; const nights = (t, n, before = () => {}) => { for (let i = 0; i < n && !t.g.over; i++) { before(t); t.do('night', { bubble: i % 3 === 1 }); t.do('state'); } };
for (const [i, style] of Object.keys(STYLES).entries()) for (let s = 0; s < 4; s++) keep(campaign(`${style} ${s + 1}`, 101 + s * 37 + i * 1009, style, [22, 16, 12, 9][s], { start: [{}, { cash: 32000, bay: 2, 'stats.sold': 2 }, { cash: 90000, bay: 3, rep: 82 }, { cash: 260000, bay: 3, rep: 20, 'stats.sold': 4 }][s] }));
keep(campaign('feud', 9001, 'bully', 16, { start: { cash: 20000, bay: 2, 'stats.sold': 2 }, daily: (t) => { if (t.g.day > 5) t.do('set', { path: ['rival', 'heat'], value: 90 }); } }));
keep(campaign('friend', 9002, 'careful', 16, { start: { cash: 20000, bay: 2, 'stats.sold': 2 }, daily: (t) => { if (t.g.day > 5) t.do('set', { path: ['rival', 'heat'], value: -45 }); } }));
keep(campaign('rich rival', 9003, 'lazy', 15, { start: { cash: 60000, bay: 3, 'stats.sold': 2, rep: 90 }, daily: (t) => { if (t.g.day > 5) t.do('set', { path: ['rival', 'cash'], value: 40000 }); } }));
keep(campaign('knows them all', 9004, 'careful', 9, { start: { cash: 40000, bay: 3, 'stats.sold': 2, rep: 70, tools: Object.keys(F.TOOLS), notes: Object.fromEntries(M.MODEL_LIST.map((m) => [m.id, { habits: m.weak.slice() }])) } }));
keep(campaign('bluffer', 9005, 'bully', 9, { start: { cash: 30000, bay: 3, 'stats.sold': 2, notes: Object.fromEntries(M.MODEL_LIST.map((m) => [m.id, { habits: m.weak.slice(0, 2) }])) } }));
{ // the rent, with nothing in the garage, and with cars to take
  const a = new Tape('broke'); a.do('new', { seed: 5 }); a.do('set', { path: ['cash'], value: 40 }); nights(a, 9); keep(a); if (a.g.over !== 'broke') throw new Error('was not broke');
  const b = new Tape('landlord'); b.do('new', { seed: 6 }); b.do('set', { path: ['bay'], value: 3 }); for (const [i, model] of ['wagon', 'pico', 'nonna'].entries()) b.do('gift', { model, seed: 60 + i, rough: 0.6 }); b.do('set', { path: ['cash'], value: 200 }); nights(b, 8); b.do('set', { path: ['cash'], value: -9000 }); nights(b, 14); keep(b);
}
{ // a room that will not pay the starting price, and one lot after another left alone
  const t = new Tape('nobody bids'); t.do('new', { seed: 14 }); nights(t, 8); t.do('enter'); for (let i = 0; i < 4; i++) { const l = t.g.auction.lots[i]; t.do('set', { path: ['auction', 'lots', i, 'limits'], value: Object.fromEntries(Object.keys(l.limits).map((id) => [id, l.start - 10 + i * 5])) }); t.do('start_lot', { i }); while (!t.c.a.over) t.do('beat'); t.do('hammer'); } nights(t, 1); keep(t);
}
{ // Rico runs out of money, sells up, comes back
  const t = new Tape('Rico closes'); t.do('new', { seed: 4 }); while (!t.g.rival.lot.length) { t.do('set', { path: ['cash'], value: 5000 }); t.do('night'); } t.do('set', { path: ['rival', 'cash'], value: -1400 }); t.do('set', { path: ['rival', 'lot', 0, 'day'], value: t.g.day + 5 }); nights(t, 22, () => t.do('set', { path: ['cash'], value: 9000 })); keep(t);
}
{ // every part, from every source, on a car that has everything
  const t = new Tape('every repair'), all = Object.fromEntries(Object.values(FAULTS).map((f) => [f.id, Object.keys(f.signs)])); t.do('new', { seed: 8 }); t.do('set', { path: ['bay'], value: 3 });
  for (const [i, source] of ['scrap', 'new', 'oem'].entries()) { t.do('set', { path: ['cash'], value: 400000 }); t.do('gift', { model: ['pico', 'kanzler', 'brute'][i], seed: 80 + i, rough: 0.7, signs: all }); const car = t.g.cars.at(-1).id; for (const c of Object.keys(CHECKS)) { t.do('set', { path: ['used'], value: 0 }); t.do('check_own', { car, check: c }); } t.do('facts', { car }); for (const f of Object.keys(FAULTS)) { t.do('set', { path: ['used'], value: 0 }); t.do('fit', { car, fault: f, source, care: (i * 0.37 + FAULTS[f].odds * 0.13) % 1 }); } t.do('facts', { car }); t.do('fit', { car, fault: 'belt', source, care: 1 }); t.do('set', { path: ['used'], value: 10 }); t.do('fit', { car, fault: 'belt', source, care: 1 }); t.do('check_own', { car, check: 'hood' }); }
  t.do('set', { path: ['cash'], value: 1 }); t.do('fit', { car: t.g.cars[0].id, fault: 'rings', source: 'new', care: 1 }); t.do('stroke', { car: t.g.cars[0].id, tool: 'paint', pct: 4 }); t.do('set', { path: ['used'], value: 0 }); t.do('hire', { car: t.g.cars[0].id, tool: 'paint', left: 40 }); for (const id of ['magnet', 'booth']) t.do('tool', { id }); t.do('bay'); t.do('building'); keep(t);
}
{ // one order for every customer: the wrong car, a bad one, a good one
  const t = new Tape('every customer'); t.do('new', { seed: 12 }); t.do('set', { path: ['bay'], value: 3 }); t.do('set', { path: ['day'], value: 10 });
  for (const [i, client] of Object.keys(O.CLIENTS).entries()) for (let k = 0; k < 5; k++) {
    t.do('set', { path: ['cash'], value: 20000 }); t.do('set', { path: ['used'], value: 0 }); t.do('set', { path: ['cars'], value: [] }); t.do('new_order', { client }); const o = t.g.orders.at(-1), done = () => !t.g.orders.includes(o); if (k === 4) t.do('ask_more', { id: o.id }); if (done()) continue; t.do('take', { id: o.id }); t.do('take', { id: o.id });
    t.do('gift', { model: k === 3 ? 'cuneo' : o.model, seed: 500 + i * 10 + k, rough: [0.8, 0.5, 0.2, 0.3, 0.6][k], ...(k === 2 ? { signs: { seats: ['tornSeats'], clocked: ['wornPedals'] } } : {}), body: k === 2 ? { dents: [], mismatch: null, metrics: { rust: 0.001, hidden: 0.001, bare: 0, primer: 0, fresh: 0.2, dirt: 0 } } : {}, more: { paid: 900, ...(o.miles ? { miles: o.miles - 30000, trueMiles: k === 2 ? o.miles + 9000 : o.miles - 30000 } : {}) } });
    const car = t.g.cars.at(-1).id; t.do('facts', { car }); if (k === 0 || k === 4) for (const c of Object.keys(CHECKS)) { t.do('set', { path: ['used'], value: 0 }); t.do('check_own', { car, check: c }); if (k === 0) t.do('facts', { car }); } if (k === 1) for (const c of ['start', 'hood', 'floorIt']) t.do('check_own', { car, check: c }); if (k === 0) t.do('magnet_done', { car }); t.do('facts', { car });
    for (let n = 0; n < 3 && !done() && t.g.cars.length; n++) { t.do('set', { path: ['used'], value: n === 0 && k === 1 ? 9.6 : 0 }); t.do('deliver', { id: o.id, car }); } if (!done()) t.do('drop', { id: o.id });
  }
  t.do('new_order', { client: 'baker' }); t.do('take', { id: t.g.orders.at(-1).id }); t.do('new_order', { client: 'film' }); t.do('take', { id: t.g.orders.at(-1).id }); t.do('new_order', { client: 'rally' }); t.do('take', { id: t.g.orders.at(-1).id }); t.do('set', { path: ['stats', 'sold'], value: 3 }); nights(t, 16, () => t.do('set', { path: ['cash'], value: 5000 })); keep(t);
}
{ // Rico as a customer, and Rico's cars as an argument: yours sold to Rico and by Rico, and the truth told about Rico's
  const t = new Tape('Rico buys'), d = makeRng(31); t.do('new', { seed: 33 }); t.do('set', { path: ['stats', 'sold'], value: 3 }); t.do('set', { path: ['bay'], value: 3 }); let sold = 0;
  for (let n = 0; n < 40 && sold < 4; n++) { t.do('set', { path: ['cash'], value: 9000 }); t.do('set', { path: ['rival', 'cash'], value: 9000 }); t.do('set', { path: ['rival', 'heat'], value: 0 }); if (t.g.cars.length < 3) { t.do('gift', { model: ['pico', 'wagon', 'sedan'][n % 3], seed: 300 + n, rough: 0.5, more: { paid: 400 } }); const car = t.g.cars.at(-1); for (const c of ['start', 'hood']) t.do('check_own', { car: car.id, check: c }); t.do('list', { car: car.id, price: C.roundMoney(G.asking(t.g, car, []) * 0.7), told: n % 2 ? G.admissible(car).map((a) => a.id) : [] }); } t.do('night'); for (const v of t.g.visits.filter((x) => x.buyer === 'rico')) { sellTo(t, d, STYLES[n % 2 ? 'liar' : 'careful'], v); sold++; } }
  if (!sold) throw new Error('Rico never came'); nights(t, 12, () => { t.do('set', { path: ['cash'], value: 9000 }); }); keep(t);
  const u = new Tape('truth about Rico'), e = makeRng(32); u.do('new', { seed: 34 }); u.do('set', { path: ['stats', 'sold'], value: 3 }); u.do('set', { path: ['bay'], value: 3 }); let told = 0;
  for (let n = 0; n < 60 && told < 5; n++) {
    u.do('set', { path: ['cash'], value: 9000 }); u.do('set', { path: ['rival', 'heat'], value: 60 }); u.do('set', { path: ['rep'], value: 70 }); u.do('set', { path: ['used'], value: 0 });
    const l = u.g.rival.lot.find((x) => !x.burned && !x.dead); if (l && u.do('visit', { id: l.id }).ok) for (const c of ['walk', 'start', 'hood', 'under', 'drive']) if (CHECKS[c] && G.canCheck(u.g, c)) u.do('check', { check: c });
    if (l) { if (n % 2) u.do('magnet_done', { car: l.car.id }); for (const old of u.g.cars.slice()) if (old.model !== l.car.model) u.do('scrap', { car: old.id }); if (!u.g.cars.length) { u.do('gift', { model: l.car.model, seed: 700 + n, rough: 0.2, signs: n % 3 ? {} : { seats: ['tornSeats'] }, more: { paid: 400, receipts: [{ id: 'belt', part: 'Belt', source: 'new', bonus: 20 }] } }); } const car = u.g.cars[0]; u.do('list', { car: car.id, price: C.roundMoney(Math.max(l.ask * 1.02, C.cleanValue(car) * 0.8)), told: [] }); }
    u.do('night'); u.do('state'); for (const v of u.g.visits.filter((x) => x.findings.some((f) => f.rival))) { const n0 = u.steps.length; sellTo(u, e, { ...STYLES.careful, tells: n % 4 === 3 ? 0 : 1 }, v); if (u.steps.slice(n0).some((s) => s[1].how === 'tell')) told++; }
  }
  keep(u);
}
{ // Rico pays more than good sense, only so that you do not get the car
  const t = new Tape('spite'); t.do('new', { seed: 15 }); t.do('set', { path: ['stats', 'sold'], value: 2 }); nights(t, 8, () => t.do('set', { path: ['rival', 'heat'], value: 90 })); t.do('enter');
  for (let i = 0; i < 3; i++) {
    const l = t.g.auction.lots[i]; t.do('set', { path: ['cash'], value: 60000 }); t.do('set', { path: ['rival', 'cash'], value: 60000 }); t.do('set', { path: ['auction', 'lots', i, 'limits'], value: { rival: l.start * 1.5 } }); t.do('start_lot', { i });
    while (!t.c.a.over) if (t.c.a.high !== 'you' && t.c.a.price < l.start * 1.6) t.do('bid', {}); else t.do('beat'); t.do('hammer');
  }
  nights(t, 1); keep(t);
}
{ // people who come back, and the ones who sue
  const t = new Tape('court'); t.do('new', { seed: 21 }); t.do('set', { path: ['bay'], value: 3 }); for (let i = 0; i < 24; i++) { t.do('set', { path: ['cash'], value: 9000 }); t.do('set', { path: ['rep'], value: (i * 17) % 100 }); t.do('gift', { model: M.MODEL_LIST[i % 13].id, seed: 900 + i, rough: 0.9 }); const car = t.g.cars.at(-1); if (i % 3) for (const c of Object.keys(CHECKS)) { t.do('set', { path: ['used'], value: 0 }); t.do('check_own', { car: car.id, check: c }); } if (i % 4 === 1) t.do('magnet_done', { car: car.id }); const real = C.realFaults(car); t.do('sell', { car: car.id, price: C.roundMoney(C.cleanValue(car) * 0.6), h: { who: i % 6 === 5 ? V.RIVAL : `Buyer ${i}`, lies: i % 2 ? real.slice(0, 1) : [], discussed: real.slice(0, 2) } }); }
  for (let i = 0; i < 9; i++) { t.do('set', { path: ['cash'], value: 9000 }); t.do('night'); for (const m of t.g.mail.slice()) t.do('comeback', { id: m.id, pay: m.knew ? i === 4 : i % 2 === 0 }); } t.do('comeback', { id: 'nobody', pay: true }); keep(t);
}
{ // a garage saved in the browser, opened in the native game and played on. The first is as new as they come, the others are from before a feature existed.
  const src = campaign('source', 777, 'careful', 13, { start: { cash: 12000, bay: 2, 'stats.sold': 2 } }).g;
  for (const [name, change] of Object.entries({ 'a save': () => {}, 'before the notebook': (g) => { delete g.notes; }, 'before car orders': (g) => { delete g.notes; delete g.orders; delete g.orderNext; }, 'before Rico': (g) => { delete g.notes; delete g.orders; delete g.orderNext; delete g.rival; for (const v of g.visits) v.findings = v.findings.filter((f) => !f.rival); } })) {
    const g = clone(src); change(g); const t = new Tape(name), d = makeRng(3); t.do('load', { text: JSON.stringify(g) }); for (const car of t.g.cars.filter((c) => c.status === 'bay').slice(0, 2)) work(t, d, STYLES.careful, car); for (const v of t.g.visits.slice()) sellTo(t, d, STYLES.liar, v); if (t.g.auction) auction(t, d, STYLES.lazy); nights(t, 12, () => t.do('set', { path: ['cash'], value: 7000 })); keep(t);
  }
  const early = new Tape('marked too early'), e = G.newGame(6); while (e.day < 4) G.endDay(e); e.rival.eye = e.listings[0].id; early.do('load', { text: JSON.stringify(e) }); nights(early, 8, () => early.do('set', { path: ['cash'], value: 4000 })); keep(early);
}

if (process.env.TIME) { console.log('games done', process.uptime()); for (const t of tapes) console.log(t.name, t.steps.length, JSON.stringify(t.steps).length); }
// ---------- single things ----------
const rng = [0, 1, 42, 2147483647, 4294967295, 777123].map((seed) => { const r = makeRng(seed), raw = Array.from({ length: 400 }, () => r.next() * 4294967296); const q = makeRng(seed); return { seed, raw, state: r.state, mixed: [q.int(-5, 5), q.int(1, 1e9), q.range(-2, 3), q.chance(0.5), q.pick(['a', 'b', 'c']), q.shuffle([1, 2, 3, 4, 5, 6, 7]), q.weighted(['x', 'y', 'z'], (k) => ({ x: 0, y: 2, z: 1 })[k])] }; });
const cars = []; for (const m of M.MODEL_LIST) for (let s = 0; s < 14; s++) {
  const r = makeRng(s * 977 + m.clean), rough = s / 13, car = C.createCar(r, { model: m.id, id: `t${s}`, rough }), made = clone(car), order = r.shuffle(Object.keys(CHECKS)), found = order.map((c) => { const x = C.runCheck(car, c); return [c, x.seen, x.proven, x.cleared]; }); cars.push({ seed: s * 977 + m.clean, model: m.id, id: `t${s}`, rough, car: short(made), found, worth: short(C.trueWorth(car)), your: short(C.yourEstimate(car, 1.1)) });
}
const money = [-1234567.5, -2.5, -0.4, 0, 0.5, 2.5, 999.4, 999.5, 1000, 12345.678, 98765432].map((v) => [v, K.money(v).replace('$-0', '$0')]), round = [0, 3, 14.9, 15, 994.9, 995, 999.9, 1024.9, 1025, 9974.9, 9975, 10049, 10050, 39949, 39950, 40249, 40250, 123456].map((v) => [v, C.roundMoney(v)]);
const tables = clone({ FAULTS, SYMPTOMS: F.SYMPTOMS, CHECKS, TOOLS: F.TOOLS, MODELS: M.MODELS, SELLERS: P.SELLERS, BUYERS: P.BUYERS, BIDDERS: A.BIDDERS, AREAS: O.AREAS, CLIENTS: O.CLIENTS, BAYS: G.BAYS, RANKS: G.RANKS, SOURCES: G.SOURCES, BODY_TOOLS: G.BODY_TOOLS,
  numbers: { DAY_HOURS: G.DAY_HOURS, VISIT_HOURS: G.VISIT_HOURS, BUYER_HOURS: G.BUYER_HOURS, RIVAL_HOURS: G.RIVAL_HOURS, RENT_EVERY: G.RENT_EVERY, LOT_PRICE: G.LOT_PRICE, AUCTION_HOURS: G.AUCTION_HOURS, AUCTION_EVERY: G.AUCTION_EVERY, AUCTION_FIRST: G.AUCTION_FIRST, AUCTION_MINUTES: G.AUCTION_MINUTES, SHOP_CHECK_HOURS: G.SHOP_CHECK_HOURS, WEAK_BONUS: G.WEAK_BONUS, HELPER_RATE: G.HELPER_RATE } });

if (process.env.TIME) console.log('before surface', process.uptime());
// ---------- the surface: a flat 4 m x 1 m panel in two parts stands in for a car side ----------
const q = (x, y) => [x, y, 0, 0, 0, 1, ((x + 2.1) * 48) / W, (y * 48) / H], quad = (a, b) => [...q(a, 0.2), ...q(b, 0.2), ...q(b, 1.2), ...q(a, 0.2), ...q(b, 1.2), ...q(a, 1.2)];
const tris = new Float32Array([...quad(-2, 0.3), ...quad(0.3, 2)]), parts = [0, 0, 1, 1], names = ['body', 'doorFL'], layout = buildLayout(tris, new Uint8Array(parts), names), info = { axF: 1.3, axR: -1.2, r: 0.3, arch: 0.36, sill: 0.2, front: 2, rear: -2, height: 1.4, width: 1.6 };
const sum = (d) => { let h = 7; for (const v of d) h = (Math.imul(h, 31) + v) >>> 0; return h; };
const surface = { tris: Array.from(tris), parts, names, info, texels: layout.valid.length, layout: sum(layout.valid), runs: [] };
for (const [i, body] of [{ rustLevel: 0.7, cover: 0, dirt: 0.5, mismatch: null }, { rustLevel: 0.9, cover: 0.6, dirt: 0.9, mismatch: 'shade' }, { rustLevel: 0.3, cover: 0.4, dirt: 0.1, mismatch: 'other' }].entries()) {
  const lay = { ...layout }; if (i === 1) { lay.open = new Uint8Array(W * H).fill(1); layout.valid.forEach((v, n) => { if (n % 9 === 0) lay.open[v] = 0; }); lay.openCount = layout.valid.length - Math.ceil(layout.valid.length / 9); }
  const car = C.createCar(makeRng(40 + i), { model: 'sedan', id: 'a', rough: 0.8 }); Object.assign(car.body, body); const s = new Surface(lay); s.generate(car, info); const run = { seed: 40 + i, body, hide: i === 1, odd: car.body.oddCount, start: { sum: sum(s.data), m: s.measure(car) }, steps: [] }; surface.runs.push(run); const r = makeRng(i);
  const say = (op, args, out) => run.steps.push([op, args, short(out ?? null), sum(s.data), short(s.measure(car)), car.body.mismatch, ['washer', 'grinder', 'primer', 'paint'].map((t) => short(s.left(t)))]);
  const sweep = (tool, rad, power, from, to) => { let pct = 0, rust = 0; for (let x = from; x <= to; x += 0.13) for (let y = 0.2; y <= 1.2; y += 0.12) { const o = s.brush(tool, [x, y, 0], [0, 0, 1], rad, power); pct += o.pct; rust += o.rust; } say('sweep', { tool, rad, power, from, to }, { pct, rust }); };
  sweep('washer', 0.34, 0.2, -2, 1); sweep('grinder', 0.13, 0.25, -2, 0.5); sweep('grinder', 0.13, 0.25, -2, 0.5); sweep('primer', 0.26, 0.1, -2, 0); say('at', { p: [0.4, 0.5, 0] }, s.at([0.4, 0.5, 0])); sweep('paint', 0.24, 0.1, -2, 1.4);
  for (let n = 0; n < 4; n++) { const st = r.state; say('bubble', { state: st }, s.bubble(n, r)); } say('finish', { tool: 'grinder', pct: 3, all: false }, s.finish('grinder', 3)); say('finish', { tool: 'primer', pct: 100, all: false }, s.finish('primer', 100)); car.body.paint = i ? '#123456' : null; say('paint', { color: car.body.paint }); say('repaintable', {}, s.repaintable());
  say('finish', { tool: 'washer', pct: 100, all: false }, s.finish('washer', 100)); say('finish', { tool: 'paint', pct: 20, all: true }, s.finish('paint', 20, true)); say('finish', { tool: 'paint', pct: 100, all: true }, s.finish('paint', 100, true)); run.code = s.encode(); const t = new Surface(lay); t.decode(run.code); run.back = sum(t.data);
}

if (process.env.TIME) console.log('tapes and tables', process.uptime());
const out = JSON.stringify({ rng, cars, money, round, tables, tapes, surface });
writeFileSync(new URL('./golden.json.gz', import.meta.url), gzipSync(out, { level: 9 }));

// ---------- did it go everywhere? ----------
const must = ['mended line', 'move buy deal', 'move buy counter', 'move buy insult', 'move buy leave', 'move buy stare', 'move buy callback', 'move buy left', 'move sell deal', 'move sell counter', 'move sell insult', 'move sell leave', 'move sell stare', 'move sell callback', 'move sell left', 'play buy confess', 'play buy shrug', 'play buy cut', 'play buy none', 'play buy confess', 'play buy shrug bluff', 'play buy cut bluff',
  'reply sell own', 'reply sell explain', 'reply sell believed', 'reply sell caught', 'reply sell leave', 'beat bid', 'beat out', 'beat out early', 'beat once', 'beat twice', 'beat sold', 'beat unsold', 'ask_more more', 'ask_more same', 'ask_more gone'];
const seen = (f) => tapes.reduce((n, t) => n + t.steps.filter((s) => f(s[0], s[1], s[2], s)).length, 0), more = {
  'refused order': seen((o, _, r) => o === 'deliver' && r?.refused), 'refused, lied': seen((o, _, r) => r?.lied), 'refused, hinted': seen((o, _, r) => r?.hinted), 'refused for good': seen((o, _, r) => o === 'deliver' && r?.over), 'order done': seen((o, _, r) => o === 'deliver' && r?.done), 'order done with a secret': seen((o, _, r) => o === 'deliver' && r?.done && r.secrets), 'order missed': seen((o, _, r) => r?.orders?.missed?.length), 'order missed, Rico steps in': seen((o, _, r) => r?.orders?.missed?.some((m) => m.rico)), 'court': seen((o, _, r) => r?.court), 'Rico took one': seen((o, _, r) => r?.rival?.took), 'Rico sold one': seen((o, _, r) => r?.rival?.sold), 'Rico sold yours': seen((o, _, r) => r?.rival?.sold?.mine), 'Rico tip': seen((o, _, r) => r?.rival?.tip), 'Rico closing': seen((o, _, r) => r?.rival?.closing), 'Rico closed': seen((o, _, r) => r?.rival?.closed), 'Rico back': seen((o, _, r) => r?.rival?.back),
  'snatched': seen((o, _, r) => r?.snatched), 'talked to Rico as buyer': seen((o, a, r, s) => o === 'open_sell' && JSON.stringify(s[3] ?? '').includes('"person":"rico"')), 'told on Rico': seen((o, a) => a.how === 'tell'), 'papers': seen((o, a) => a.how === 'papers'), 'spite': seen((o, _, r) => o === 'hammer' && r?.spite), 'Rico won a lot': seen((o, _, r) => o === 'hammer' && r?.to === 'rival'), 'you won a lot': seen((o, _, r) => o === 'hammer' && r?.won), 'seized': seen((o, _, r) => r?.seized), 'broke': seen((o, _, r) => o === 'night' && r?.over), 'rust came back': seen((o, _, r) => r?.bubbled?.length), 'learned something': seen((o, _, r) => r?.learned?.length), 'jumped': seen((o, a, r) => o === 'bid' && a.far && r?.ok), 'moved the room': seen((o, _, r) => o === 'tell' && r?.moved?.length), 'room knew': seen((o, _, r) => o === 'tell' && r?.knew?.length), 'sold with a secret': seen((o, _, r) => o === 'settle_sell' && r?.secrets), 'sold honestly': seen((o, _, r) => o === 'settle_sell' && r?.secrets === 0) };
const missing = [...must.filter((k) => !covered[k]), ...Object.keys(more).filter((k) => !more[k])]; if (process.argv.includes('-v')) { console.log(Object.entries(covered).sort().map(([k, n]) => `${String(n).padStart(6)}  ${k}`).join('\n')); } console.log(Object.entries(more).map(([k, n]) => `${String(n).padStart(6)}  ${k}`).join('\n'));
const n = tapes.reduce((k, t) => k + t.steps.length, 0); console.log(`${tapes.length} games, ${n} steps, ${cars.length} cars, ${(out.length / 1e6).toFixed(1)} MB, ${(gzipSync(out, { level: 9 }).length / 1e6).toFixed(2)} MB packed`); if (missing.length) { console.error('NOT COVERED: ' + missing.join(', ')); process.exit(1); }
