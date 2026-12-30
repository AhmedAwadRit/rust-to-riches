// Car orders. Somebody wants a particular car, says what has to be right, and does not care about the rest.
// So the question changes from "what is wrong with it?" to "what is wrong with it that matters to them?"
// This file is the rules for one order. game.js deals with the money and the calendar.
import { MODELS } from './models.js';
import { FAULTS, SYMPTOMS, CHECKS } from './faults.js';
import { suspicions, realFaults, hasFault, bodyLines, cleanValue, roundMoney } from './car.js';

export const TAKE_MAX = 2;            // orders you can have on the go
export const ORDER_HOURS = 1;         // to hand a car over
const OFFER_DAYS = 3, TRIES = 2;
// Less than a car put fully right would fetch: they are paying for the parts they care about, and you skip the rest of the work.
const PAYS = [0.6, 0.72];
export const QUIET = 5; // days before the next person asks

// What a customer can ask for. `sys` is which faults spoil it.
export const AREAS = {
  engine: { name: 'Engine', sys: ['engine', 'cooling', 'ignition', 'fuel'] },
  gears: { name: 'Clutch and gears', sys: ['drivetrain'] },
  brakes: { name: 'Brakes', sys: ['brakes'] },
  ride: { name: 'Steering and suspension', sys: ['chassis'] },
  electric: { name: 'Electrics', sys: ['electric'] },
  cabin: { name: 'Inside', sys: ['cabin'] },
  exhaust: { name: 'Exhaust', sys: ['exhaust'] },
  frame: { name: 'Chassis', sys: ['structure'] },
  looks: { name: 'Bodywork' },
  paint: { name: 'No hidden rust' },
  miles: { name: 'Honest miles' },
};

// `says` is what they need, `minds` is what they do not care about.
export const CLIENTS = {
  baker: { id: 'baker', name: 'Marguerite Osei', title: 'Bakery', models: ['loaf'], needs: ['electric', 'brakes'], odds: 5, look: { top: '#e6dfcf', hair: 'cap', bag: false },
    says: 'Bread goes out at five in the morning. It has to start, and it has to stop.', minds: 'It is dark at five. Nobody will see the rust.', thanks: 'Doors shut, lights work, it stops. Come by for bread.' },
  instructor: { id: 'instructor', name: 'Desmond Achterberg', title: 'Driving school', models: ['pico'], needs: ['gears', 'brakes'], odds: 6, look: { top: '#3d6b8f', hair: 'slick', bag: true },
    says: 'My students are hard on a clutch, and I like to have brakes.', minds: 'Dents are part of the job. They will add more.', thanks: 'Lovely clutch. Give it a month.' },
  farm: { id: 'farm', name: 'Wren Halloran', title: 'Goat farm', models: ['hauler', 'quarry'], needs: ['frame', 'gears'], odds: 5, look: { top: '#5f7048', hair: 'cap', bag: false },
    says: 'It pulls hay out of a wet field. The chassis has to be solid and the gears have to go in.', minds: 'It will live in a shed with goats. Do not wash it on my account.', thanks: 'Solid. The goats will like it.' },
  film: { id: 'film', name: 'Imre Falk', title: 'Film crew', models: ['pico', 'wagon', 'sedan', 'nonna'], needs: ['looks'], odds: 4, look: { top: '#24272c', hair: 'bun', bag: true },
    says: 'It is parked in the back of a shot for two days. It has to look right from ten feet.', minds: 'If it does not run, we push it. What is under the paint is your business.', thanks: 'From over here it is perfect. Nobody touch it.' },
  courier: { id: 'courier', name: 'Tamsin Reyes', title: 'Courier', models: ['loaf', 'wagon'], needs: ['engine', 'gears'], miles: 150000, odds: 5, look: { top: '#c96a2b', hair: 'short', bag: true },
    says: 'I do three hundred miles a day. Good engine, good clutch, and not worn out already.', minds: 'I will never open the back doors with anyone looking.', thanks: 'Good. I have forty parcels waiting.' },
  band: { id: 'band', name: 'Odd Lindqvist', title: 'Touring band', models: ['loaf', 'wagon'], needs: ['engine', 'electric'], odds: 4, look: { top: '#7b3f8c', hair: 'bun', bag: false },
    says: 'Eleven shows in fourteen days. It has to get there, and the radio has to work.', minds: 'The inside will be ruined by the second night anyway.', thanks: 'It starts! Tell nobody how much we paid.' },
  quiet: { id: 'quiet', name: 'Halina Brandt', title: 'Wants some peace', models: ['pico', 'sedan', 'kanzler'], needs: ['cabin', 'exhaust'], odds: 4, look: { top: '#a9b7a0', hair: 'short', bag: true },
    says: 'I want to sit somewhere dry and quiet. That is all I want.', minds: 'I never go over forty.', thanks: 'Listen to that. Nothing.' },
  rally: { id: 'rally', name: 'Kit Moreno', title: 'Weekend rallying', models: ['sedan', 'sprint'], needs: ['frame', 'engine', 'ride'], odds: 5, look: { top: '#b5302a', hair: 'cap', bag: false },
    says: 'Straight chassis, strong engine, tight suspension. It is going sideways through a forest.', minds: 'I will ruin the paint myself.', thanks: 'Straight as a ruler. Not for long.' },
  wedding: { id: 'wedding', name: 'Solveig Tran', title: 'Getting married', models: ['kanzler', 'nonna', 'magpie'], needs: ['looks', 'electric'], odds: 5, look: { top: '#d9c3cf', hair: 'bun', bag: true },
    says: 'It has to look right in the photos and start first time. There is only one first time.', minds: 'By Monday it can fall apart.', thanks: 'It is perfect. Do not let my mother drive it.' },
  collector: { id: 'collector', name: 'August Delacroix', title: 'Collector', models: ['brute', 'goshawk'], needs: ['looks', 'paint', 'frame'], miles: 90000, odds: 5, look: { top: '#2d3440', hair: 'slick', bag: false },
    says: 'It will stand under a lamp. I bring my own magnet.', minds: 'It never has to go anywhere.', thanks: 'Very good. I will not be driving it.' },
};

export const offers = (g) => g.orders.filter((o) => !o.taken);
export const taken = (g) => g.orders.filter((o) => o.taken);
export const daysLeft = (g, o) => (o.taken ? o.due : o.until) - g.day;
export const fits = (o, car) => car.model === o.model && (!o.miles || (car.known.miles ? car.trueMiles : car.miles) <= o.miles);
// Nobody asks a stranger for a car. You need a couple of sales first.
const known = (g) => (g.stats.sold >= 2 && g.day >= 7) || (g.stats.sold >= 1 && g.day >= 12);

export function newOrder(g, r, client) {
  const purse = Math.max(1800, g.cash + g.cars.reduce((n, c) => n + c.paid, 0)), busy = new Set(g.orders.map((o) => o.client)), reach = (m) => MODELS[m].clean * 0.45 <= purse;
  const C = client ? CLIENTS[client] : r.weighted(Object.values(CLIENTS), (c) => (!busy.has(c.id) && c.models.some(reach) ? c.odds : 0)); if (!C || (!client && busy.has(C.id))) return null;
  const model = r.pick(C.models.filter((m) => client || reach(m))), pay = roundMoney(MODELS[model].clean * r.range(...PAYS)), miles = C.miles ? C.miles + r.int(-2, 3) * 5000 : null;
  return { id: `o${g.nextId++}`, client: C.id, name: C.name, model, miles, needs: C.needs.slice(), pay, deposit: roundMoney(pay * 0.1), until: g.day + OFFER_DAYS, days: r.int(9, 12), due: null, taken: false, asked: false, tries: 0 };
}

const SPOILS = ['rust', 'bare', 'patchy', 'dirt', 'dents', 'mismatch'];
const ofArea = (id) => Object.values(FAULTS).filter((f) => !f.benign && (id === 'miles' ? f.id === 'clocked' : AREAS[id].sys?.includes(f.sys)));
const lowBody = (car) => bodyLines(car).filter((l) => SPOILS.includes(l.id) && -l.amount > cleanValue(car) * 0.02);
const lines = (o) => [...o.needs, ...(o.miles ? ['miles'] : [])];

// Each thing on their list, going only by what you have found out: ok, bad, doubt (something points at it) or unknown.
export function needs(o, car) {
  const k = car.known, done = (c) => k.checks.includes(c), row = (id, state, why = '', checks = []) => ({ id, name: AREAS[id].name, state, why, checks });
  return lines(o).map((id) => {
    if (id === 'looks') { const bad = lowBody(car).filter((l) => l.id !== 'mismatch' || done('panels')); return bad.length ? row(id, 'bad', bad[0].label) : done('panels') ? row(id, 'ok') : row(id, 'unknown', '', ['panels']); }
    if (id === 'paint') return car.body.metrics.hidden <= 0.012 ? row(id, k.magnet ? 'ok' : 'unknown') : k.magnet || car.body.covered ? row(id, 'bad', 'Rust under the paint') : row(id, 'unknown');
    const F = ofArea(id), bad = F.find((f) => k.proven.includes(f.id) && hasFault(car, f.id)); if (bad) return id === 'miles' && car.trueMiles <= o.miles ? row(id, 'ok') : row(id, 'bad', bad.name);
    const hint = suspicions(car).find((s) => s.causes.some((c) => F.some((f) => f.id === c))); if (hint) return row(id, 'doubt', SYMPTOMS[hint.symptom].short);
    // Fine once everything that would give it away has been looked at.
    const todo = new Set(F.filter((f) => !k.cleared.includes(f.id)).flatMap((f) => Object.keys(f.signs).map((s) => SYMPTOMS[s].check)).filter((c) => !done(c)));
    return todo.size ? row(id, 'unknown', '', [...todo]) : row(id, 'ok');
  });
}

// What the customer finds when they go over the car. They check their list and nothing else.
export function inspect(o, car, r) {
  const found = [], missed = [];
  for (const id of lines(o)) {
    const put = (hit, fault, label) => (hit ? found : missed).push({ id, fault, label });
    if (id === 'looks') { const l = lowBody(car)[0]; if (l) put(true, l.id, l.label); } // they have eyes
    else if (id === 'paint') { if (car.body.metrics.hidden > 0.012) put(r.chance(0.85), 'hidden', 'Rust under the paint'); }
    else for (const f of ofArea(id)) if (hasFault(car, f.id) && !(id === 'miles' && car.trueMiles <= o.miles)) put(r.chance(id === 'miles' ? 0.5 : 0.8), f.id, f.name);
  }
  return { found, missed };
}
// Everything wrong with the car that is not on their list. You mention it, and they do not mind.
export const offList = (o, car) => { const on = new Set(lines(o).flatMap((id) => (AREAS[id].sys || id === 'miles' ? ofArea(id).map((f) => f.id) : []))); return [...realFaults(car).filter((f) => !on.has(f)), ...(o.needs.includes('paint') ? [] : ['hidden'])]; };
export const lastTry = (o) => o.tries >= TRIES;

// Overnight: offers lapse, days run out, and now and then somebody new asks.
export function ordersNight(g, r) {
  const out = { missed: [], fresh: null, soon: null };
  for (const o of g.orders) if (!o.taken && g.day > o.until) o.gone = true; else if (o.taken && g.day > o.due) { o.gone = true; out.missed.push(o); }
  if (g.orders.some((o) => o.gone && !o.taken)) g.orderNext = Math.max(g.orderNext, g.day + 2); g.orders = g.orders.filter((o) => !o.gone);
  if (known(g) && g.day >= g.orderNext && !offers(g).length && taken(g).length < TAKE_MAX && (!g.orderNext || r.chance(0.35))) { const o = newOrder(g, r); if (o) { g.orders.push(o); g.orderNext = Math.max(1, g.orderNext); out.fresh = o; } }
  out.soon = taken(g).find((o) => o.due - g.day <= 1) ?? null; return out;
}
