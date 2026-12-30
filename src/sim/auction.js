// The auction. Everyone in the room knows one thing about cars, and shows it by when they stop bidding.
import { FAULTS } from './faults.js';
import { MODELS } from './models.js';
import { cleanValue, scrapValue, realFaults, faultDrop, bodyLines } from './car.js';
import { money } from './haggle.js';

const MECH = ['engine', 'cooling', 'ignition', 'fuel', 'electric', 'drivetrain', 'brakes', 'exhaust', 'chassis'];
const BODY = ['rust', 'hidden', 'bare', 'dents', 'mismatch', 'patchy', 'frameRot', 'bentFrame'];

const PLAIN = ['rust', 'bare', 'dents', 'mismatch', 'patchy', 'dirt'];

// share   what they pay for a healthy one, as a share of its clean value. It already allows for what they cannot see.
// eye     the kind of trouble they spot by themselves
// listens how far a fault read out loud moves them
// nerve   what a big jump in the price does to their limit
export const BIDDERS = {
  engines: { id: 'engines', name: 'Nadia Brandt', title: 'Runs an engine shop', tell: 'Hears trouble in an engine from across the yard. Never looks at the paint.', eye: 'mech', about: 'how it runs', share: 0.64, listens: 0.55, nerve: [0.9, 0.99], look: { top: '#2f5d8a', hair: 'bun', bag: false } },
  panels: { id: 'panels', name: 'Walt Pruitt', title: 'Does bodywork for a living', tell: 'Knocks on every panel and finds the filler. Could not tell you what the engine is doing.', eye: 'body', about: 'the metal', share: 0.62, listens: 0.6, nerve: [0.9, 0.99], look: { top: '#8a6a3a', hair: 'cap', bag: false } },
  dealer: { id: 'dealer', name: 'Cleo Marsh', title: 'Buys for a dealership', tell: 'Works from a price list and stops when it says stop. Has not looked at the car.', eye: null, about: 'the list price', share: 0.46, listens: 0.45, nerve: [0.86, 0.96], look: { top: '#3b3f4a', hair: 'slick', bag: true } },
  heart: { id: 'heart', name: 'Teo Varga', title: 'Falls in love easily', tell: 'Wants anything fast or old, and hates losing. Push the price up and Teo pushes back.', eye: null, about: 'nothing much', share: 0.44, liked: 0.66, listens: 0.2, nerve: [1.03, 1.1], look: { top: '#b0432f', hair: 'short', bag: false } },
};
// Rico looks at who is bidding, not at the car. `spite` is how far past good sense that goes, at worst, when it is you.
BIDDERS.rival = { id: 'rival', name: 'Rico Valdane', title: 'From the lot across the road', tell: 'Looks at you before every bid.', eye: null, about: 'you', share: 0.45, spite: 1.3, listens: 0.5, nerve: [1, 1.05], look: { top: '#6b3f8c', hair: 'slick', bag: false } };
const sees = (B, id) => (B.eye === 'mech' ? MECH.includes(FAULTS[id]?.sys) : B.eye === 'body' ? BODY.includes(id) : false);
// Repairs eat less of an expensive car, so the room bids closer to what those are worth.
const KEEN = [0.93, 1.04, 1.2, 1.24, 1.24];
const healthy = (B, car, demand) => cleanValue(car, { demand }) * KEEN[MODELS[car.model].tier] * (B.liked && MODELS[car.model].tags.some((t) => t === 'fast' || t === 'classic') ? B.liked : B.share);

export function limitFor(B, car, demand, r) {
  let v = healthy(B, car, demand);
  for (const f of realFaults(car)) if (sees(B, f)) v -= faultDrop(car, f) * 0.6;
  if (B.eye === 'body') for (const l of bodyLines(car, { hidden: true })) if (sees(B, l.id)) v += l.amount * 0.75;
  return Math.round(Math.max(scrapValue(car) * 0.8, v) * r.range(0.94, 1.06));
}
export const stepFor = (p) => (p < 1000 ? 50 : p < 3000 ? 100 : p < 10000 ? 250 : p < 40000 ? 500 : 2500);

// `purse` is the money Rico walked in with, less whatever is already spent.
export function openLot(lot, { purse = Infinity, spite = BIDDERS.rival.spite } = {}) {
  return { lot, purse, spite, price: lot.start, high: null, limits: { ...lot.limits }, out: [], count: 0, told: [], over: null, bids: 0 };
}
export const nextPrice = (A) => (A.high === null ? A.price : A.price + stepFor(A.price));
const take = (A, who, price) => { A.price = price; A.high = who; A.count = 0; A.bids++; return { type: 'bid', who, price }; };

// One beat of the auctioneer's rhythm: somebody bids, somebody gives up, or the count moves on.
export function beat(A, r) {
  if (A.over) return { type: A.over };
  const next = nextPrice(A), room = Object.keys(A.limits).filter((id) => id !== A.high && !A.out.includes(id));
  const top = (id) => (id === 'rival' ? Math.min(A.purse, A.limits[id] * (A.high === 'you' ? A.spite : 1)) : A.limits[id]);
  // Rico only gives up on a car once it is you who has it. Until then Rico is waiting for you to bid.
  const done = room.filter((id) => top(id) < next && (id !== 'rival' || A.high === 'you')), keen = room.filter((id) => top(id) >= next);
  if (done.length && (!keen.length || r.chance(0.5))) {
    const who = r.pick(done), B = BIDDERS[who]; A.out.push(who);
    return { type: 'out', who, early: Boolean(B?.eye) && A.limits[who] < healthy(B, A.lot.car, A.lot.demand ?? 1) * 0.78 };
  }
  // Nobody who still wants the car lets the last call go by.
  if (keen.length && (A.count >= 2 || r.chance(0.72))) return take(A, r.pick(keen), next);
  A.count++;
  if (A.count >= 3) { A.over = A.high === null ? 'unsold' : 'sold'; return { type: A.over, who: A.high, price: A.price }; }
  return { type: A.count === 1 ? 'once' : 'twice' };
}

const mayBid = (A, cash, price) => (A.over ? 'The hammer is down.' : A.high === 'you' ? 'You are already the high bidder.' : price > cash ? `That would be ${money(price)}. You have ${money(cash)}.` : null);
export function bid(A, cash) {
  const price = nextPrice(A), why = mayBid(A, cash, price); if (why) return { ok: false, why };
  return { ok: true, ...take(A, 'you', price) };
}
// Skip ahead. Careful people start to wonder what you know, and one of them takes it personally.
export const jumpPrice = (A) => { let p = nextPrice(A); for (let i = 0; i < 3; i++) p += stepFor(p); return p; };
export function jump(A, cash, r) {
  const price = jumpPrice(A), why = mayBid(A, cash, price); if (why) return { ok: false, why };
  for (const id of Object.keys(A.limits)) if (BIDDERS[id] && !A.out.includes(id)) A.limits[id] = Math.round(A.limits[id] * r.range(...BIDDERS[id].nerve));
  return { ok: true, ...take(A, 'you', price) };
}
// Read a proven fault out for the room. Anyone who already knew just shrugs.
export function tell(A, card) {
  if (A.over) return { ok: false, why: 'The hammer is down.' };
  if (card.kind === 'habit' || card.kind === 'suspect') return { ok: false, why: 'A room wants proof. That is still a guess.' };
  if (PLAIN.includes(card.id)) return { ok: false, why: 'They can all see that for themselves.' };
  if (A.told.includes(card.id)) return { ok: false, why: 'Everybody heard you the first time.' };
  if (A.told.length >= 2) return { ok: false, why: 'The auctioneer has asked you to be quiet.' };
  A.told.push(card.id); const moved = [], knew = [];
  for (const id of Object.keys(A.limits)) {
    const B = BIDDERS[id]; if (!B || A.out.includes(id)) continue;
    if (sees(B, card.id)) { knew.push(id); continue; }
    A.limits[id] = Math.round(A.limits[id] - card.drop * B.listens); moved.push(id);
  }
  return { ok: true, moved, knew };
}
