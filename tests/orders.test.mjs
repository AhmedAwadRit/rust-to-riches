import test from 'node:test';
import assert from 'node:assert/strict';
import * as G from '../src/sim/game.js';
import { CLIENTS, AREAS, fits, needs, newOrder, taken, offers } from '../src/sim/orders.js';
import { createCar, realFaults, estimateMetrics } from '../src/sim/car.js';
import { FAULTS, CHECKS } from '../src/sim/faults.js';
import { MODELS } from '../src/sim/models.js';
import { makeRng } from '../src/sim/rng.js';

const seeds = Array.from({ length: 40 }, (_, i) => i * 23 + 1);
// A garage with one taken order for a given customer, and a car for it with exactly the given faults.
function setup(seed, client, faults = {}, body = {}) {
  const g = G.newGame(seed); g.day = 10; g.cash = 20000; g.orderNext = 999; const o = G.withRng(g, (r) => newOrder(g, r, client)); g.orders = [o]; assert.ok(G.takeOrder(g, o.id).ok);
  const car = createCar(makeRng(seed), { model: o.model, id: 'x1', rough: 0.3 }); car.signs = structuredClone(faults); if (o.miles) car.miles = car.trueMiles = o.miles - 20000;
  Object.assign(car.body, { rustLevel: 0, cover: 0, dirt: 0, mismatch: null, dents: [] }, body); car.body.metrics = { ...estimateMetrics(car), dirt: 0, ...(body.metrics ?? {}) }; Object.assign(car, { paid: 1000, spent: 0, hours: 0, status: 'bay' }); g.cars = [car]; return { g, o, car };
}
const lookOver = (g, car) => { for (const c of Object.keys(CHECKS)) { g.used = 0; G.checkOwn(g, car, c); } car.known.magnet = true; g.used = 0; };

test('every customer asks for something the game can check', () => {
  for (const c of Object.values(CLIENTS)) { assert.ok(c.needs.length >= 1 && c.needs.every((n) => AREAS[n]), c.id); assert.ok(c.models.every((m) => MODELS[m])); assert.ok(c.says && c.minds && c.look.top); }
  const covered = new Set(Object.values(AREAS).flatMap((a) => a.sys ?? [])); for (const f of Object.values(FAULTS)) if (!f.benign && f.sys !== 'history') assert.ok(covered.has(f.sys), `${f.id} belongs to an area`);
});
test('orders wait until you know the trade, then turn up', () => {
  for (const s of seeds.slice(0, 15)) { const g = G.newGame(s); let first = null; while (g.day < 20) { g.cash = 5000; if (g.day === 4) g.stats.sold = 2; G.endDay(g); if (g.orders.length) first ??= g.day; if (g.day < 7) assert.equal(g.orders.length, 0); assert.ok(offers(g).length <= 1); } assert.equal(first, 7); }
  const g = G.newGame(3); while (g.day < 15) { g.cash = 5000; G.endDay(g); } assert.equal(g.orders.length, 0, 'nobody orders from someone who has sold nothing');
});
test('old saves can take orders', () => { const g = G.newGame(2); delete g.orders; delete g.orderNext; G.upgradeSave(g); assert.deepEqual(g.orders, []); g.stats.sold = 3; while (g.day < 9) { g.cash = 5000; G.endDay(g); } assert.ok(g.orders.length); });
test('taking an order pays a deposit and starts the clock', () => {
  const { g, o } = setup(4, 'instructor'); assert.equal(g.cash, 20000 + o.deposit); assert.ok(o.due >= g.day + 8); assert.ok(o.deposit > 0 && o.deposit < o.pay * 0.2); assert.equal(taken(g).length, 1); assert.equal(G.takeOrder(g, o.id).ok, false, 'not twice');
});
test('asking for more can work, fail, or lose the customer', () => {
  const out = { more: 0, same: 0, gone: 0 }; for (const s of seeds) { const g = G.newGame(s); g.day = 10; const o = G.withRng(g, (r) => newOrder(g, r, 'baker')), was = o.pay; g.orders = [o]; const r = G.askMore(g, o.id); out[r.result]++; if (r.result === 'more') assert.ok(o.pay > was); if (r.result === 'same') assert.equal(o.pay, was); if (r.result === 'gone') assert.equal(g.orders.length, 0); else assert.equal(G.askMore(g, o.id).ok, false, 'only once'); }
  assert.ok(out.more > 5 && out.same > 3 && out.gone > 2, JSON.stringify(out));
});
test('the list only shows what you have found out yourself', () => {
  const { o, car, g } = setup(5, 'instructor', { discs: ['judder'], fuse: ['deadElectrics'] }); const st = () => Object.fromEntries(needs(o, car).map((n) => [n.id, n.state]));
  assert.equal(st().brakes, 'unknown'); assert.ok(needs(o, car).find((n) => n.id === 'brakes').checks.includes('brakeHard'), 'and says where to look');
  G.checkOwn(g, car, 'brakeHard'); assert.equal(st().brakes, 'bad'); G.checkOwn(g, car, 'gears'); g.used = 0; G.checkOwn(g, car, 'floorIt'); assert.equal(st().gears, 'ok');
  assert.ok(!('electric' in st()), 'what they did not ask about is not on it'); G.fitPart(g, car, 'discs', 'oem', 1); assert.notEqual(st().brakes, 'bad'); lookOver(g, car); assert.equal(st().brakes, 'ok');
});
test('a full look round always settles every line, one way or the other', () => {
  for (const s of seeds) for (const id of Object.keys(CLIENTS)) { const r = makeRng(s), { g, o } = setup(s, id), car = createCar(r, { model: o.model, id: 'y', rough: 0.7 }); car.status = 'bay'; lookOver(g, car); for (const n of needs(o, car)) { assert.notEqual(n.state, 'unknown', `${id} ${n.id}`); const real = realFaults(car).some((f) => (AREAS[n.id].sys ?? []).includes(FAULTS[f].sys)); if (n.state === 'ok') assert.ok(!real, `${n.id} said ok with ${realFaults(car)}`); } }
});
test('a car that meets the list sells for the agreed price, whatever else is wrong with it', () => {
  for (const s of seeds) {
    const { g, o, car } = setup(s, 'instructor', { seats: ['tornSeats'], exhaust: ['blowing'] }, { metrics: { rust: 0.15, hidden: 0.05, dirt: 0.4 } }), cash = g.cash, rep = g.rep; const r = G.deliver(g, o, car);
    assert.ok(r.ok && r.done, JSON.stringify(r)); assert.equal(g.cash, cash + o.pay - o.deposit, 'the deposit counts toward the price'); assert.equal(Math.round(r.profit), o.pay - 1000); assert.ok(g.rep > rep); assert.equal(g.comebacks.length, 0, 'they were told and did not mind'); assert.equal(g.orders.length, 0); assert.equal(g.cars.length, 0);
  }
});
test('a car that fails the list usually comes back up the drive, twice at most', () => {
  let caught = 0, over = 0; for (const s of seeds) { const { g, o, car } = setup(s, 'instructor', { discs: ['judder'] }), rep = g.rep, r = G.deliver(g, o, car); if (r.done) continue; caught++; assert.equal(r.refused[0].id, 'brakes'); assert.equal(g.cars.length, 1, 'you keep the car'); assert.ok(g.rep < rep); assert.equal(g.orders.length, 1, 'and get another go'); g.used = 0; const cash = g.cash, q = G.deliver(g, o, car); if (q.done) continue; over++; assert.ok(q.over); assert.equal(g.orders.length, 0); assert.equal(g.cash, cash - o.deposit, 'the deposit goes back'); }
  assert.ok(caught / seeds.length > 0.6 && caught < seeds.length, `caught ${caught}`); assert.ok(over > 10);
});
test('bluffing past the list is a lie, and they know where you live', () => {
  let slipped = 0, back = 0; for (const s of seeds) { const { g, o, car } = setup(s, 'instructor', { discs: ['judder'] }); lookOver(g, car); const r = G.deliver(g, o, car); if (!r.done) continue; slipped++; assert.ok(r.secrets > 0); if (g.comebacks.length) { back++; assert.ok(g.comebacks[0].knew); } } assert.ok(slipped >= 3); assert.ok(back / slipped > 0.5, `${back}/${slipped}`);
});
test('the film crew does not care what is under the paint, the collector does', () => {
  let film = 0, col = 0; for (const s of seeds) { const a = setup(s, 'film', { headGasket: ['whiteSmoke'] }, { metrics: { hidden: 0.15 } }); if (G.deliver(a.g, a.o, a.car).done) film++; const b = setup(s, 'collector', {}, { metrics: { hidden: 0.15 } }); if (G.deliver(b.g, b.o, b.car).done) col++; }
  assert.equal(film, seeds.length); assert.ok(col < seeds.length * 0.3, `${col}`);
  const c = setup(1, 'film', {}, { metrics: { rust: 0.1 } }); assert.equal(G.deliver(c.g, c.o, c.car).done, undefined, 'but rust they can see will not do');
});
test('the wrong car, or no time left, does not cost you anything', () => {
  const { g, o, car } = setup(6, 'instructor'); car.model = 'hauler'; assert.equal(fits(o, car), false); assert.equal(G.deliver(g, o, car).ok, false); car.model = o.model; g.used = 9.8; assert.equal(G.deliver(g, o, car).ok, false); assert.equal(g.orders.length, 1);
  const m = setup(6, 'courier'); m.car.miles = m.o.miles + 1000; assert.equal(fits(m.o, m.car), false, 'too many miles');
});
test('missing the day costs the deposit and your name, and Rico may step in', () => {
  const { g, o } = setup(7, 'baker'); g.stats.sold = 3; const rep = g.rep; let rep1 = null; while (!rep1) { g.cash = 5000; const r = G.endDay(g); if (r.orders?.missed.length) rep1 = r.orders.missed[0]; else assert.ok(g.day <= o.due); } assert.equal(g.day, o.due + 1); assert.equal(g.orders.length, 0); assert.ok(g.rep < rep); assert.equal(rep1.name, o.name); assert.equal(typeof rep1.rico, 'boolean'); assert.ok(g.cash <= 5000 - o.deposit);
  const d = setup(7, 'baker'), c = d.g.cash, q = d.g.rep; G.dropOrder(d.g, d.o.id); assert.equal(d.g.cash, c - d.o.deposit); assert.ok(d.g.rep < q && d.g.rep > q - 5, 'saying so early is cheaper');
});
test('the paper usually comes up with a car for the order in time', () => {
  let found = 0, n = 0; for (const s of seeds) for (const id of ['baker', 'instructor', 'courier']) { const { g, o } = setup(s, id); g.cars = []; g.stats.sold = 3; n++; for (let i = 0; i < 6; i++) { g.cash = 3500; G.endDay(g); if (g.listings.some((l) => fits(o, l.car) && l.ask <= g.cash)) { found++; break; } } } assert.ok(found / n > 0.85, `${found}/${n}`);
});
test('the bodywork line does not give away a repaired panel before you have walked round', () => {
  const [a, b] = [null, 'shade'].map((mismatch) => { const { o, car } = setup(9, 'film', {}, { mismatch }); return needs(o, car)[0].state; }); assert.equal(a, b);
});
test('being caught costs more the more you knew', () => {
  const hit = (prep) => { for (const s of seeds) { const { g, o, car } = setup(s, 'instructor', { discs: ['judder'] }); prep(g, car); g.used = 0; const rep = g.rep, r = G.deliver(g, o, car); if (!r.done) return [rep - g.rep, r.lied, r.hinted]; } };
  const none = hit(() => {}), hint = hit((g, car) => { car.known.seen.push('scoredDisc'); car.signs.discs.push('scoredDisc'); }), knew = hit((g, car) => G.checkOwn(g, car, 'brakeHard')); assert.deepEqual([none[1], none[2], hint[1], hint[2], knew[1]], [false, false, false, true, true]); assert.ok(none[0] < hint[0] && hint[0] < knew[0], `${none[0]} ${hint[0]} ${knew[0]}`);
});
test('when the workshop says no rust is left, the film crew agrees', () => {
  const { o, car } = setup(2, 'film', {}, { metrics: { rust: 0.0049, bare: 0.0049 } }); car.known.checks = ['panels']; assert.equal(needs(o, car)[0].state, 'ok');
});
