// One negotiation engine for both directions.
//
// `theirs` is the number they are currently saying. `limit` is the secret number they will not cross.
// Buying: theirs falls toward limit. Selling: theirs climbs toward limit.
import { FAULTS, SYMPTOMS } from './faults.js';
import { roundMoney, faultDrop, suspicionDrop, suspicions, scrapValue, bodyLines } from './car.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const money = (v) => '$' + Math.round(v).toLocaleString('en-US');

function base(role, person, who, theirs, limit, extra) {
  return {
    role, person: person.id, who, theirs: roundMoney(theirs), limit, start: roundMoney(theirs),
    temper: person.temper, maxTemper: person.temper, stubborn: person.stubborn,
    offers: [], played: [], pushed: false, silences: 0, walked: false, over: null, price: null, ...extra,
  };
}

const say = (h, rng, P, key, vars = {}) => {
  let line = rng.pick(P[key] ?? ['...']);
  for (const [k, v] of Object.entries(vars)) line = line.replaceAll(`{${k}}`, v);
  h.line = line;
  return line;
};

// ---------- the stickers you can play when buying ----------
export function evidenceCards(car) {
  const k = car.known;
  const cards = [];
  for (const f of k.proven) {
    if (FAULTS[f].benign) continue;
    cards.push({ id: f, kind: 'proven', label: FAULTS[f].name, drop: faultDrop(car, f) });
  }
  for (const s of suspicions(car)) cards.push({ id: s.symptom, kind: 'suspect', label: SYMPTOMS[s.symptom].short, drop: suspicionDrop(car, s.symptom) * 0.5, causes: s.causes });
  for (const l of bodyLines(car, { hidden: k.magnet })) {
    if (l.id === 'dirt') continue;
    if (l.id === 'mismatch' && !k.checks.includes('panels')) continue;
    cards.push({ id: l.id, kind: 'proven', label: l.label, drop: -l.amount, body: true });
  }
  return cards.filter((c) => c.drop >= 8).sort((a, b) => b.drop - a.drop);
}

export function openBuy(rng, P, listing, car) {
  const h = base('buy', P, listing.sellerName, listing.ask, listing.reserve, { knows: listing.knows, low: Math.min(listing.reserve, Math.max(scrapValue(car) * 0.9, listing.reserve * 0.52)) });
  say(h, rng, P, 'hello');
  return h;
}

export function playCard(h, rng, P, card, car) {
  if (h.over || h.played.includes(card.id) || (card.kind === 'habit' && h.bluffed)) return { effect: 'none' };
  h.played.push(card.id);
  if (card.kind === 'habit') return bluff(h, rng, P, card, car);
  const truth = card.body ? card.id : card.kind === 'proven' ? card.id
    : SYMPTOMS[card.id].causes.find((c) => car.signs[c] && car.signs[c].includes(card.id));
  const knew = h.knows.includes(truth);
  if (card.kind === 'suspect') {
    if (knew && rng.chance(P.honest)) {
      const real = faultDrop(car, truth);
      shift(h, real * 0.42);
      h.line = `You got me. ${FAULTS[truth].ad} It is the ${FAULTS[truth].part ? FAULTS[truth].part.toLowerCase() : 'mileage'}.`;
      return { effect: 'confess', reveal: truth };
    }
    // An unproven claim can simply be waved away.
    if (rng.chance(h.stubborn)) { if (h.temper > 1) h.temper--; say(h, rng, P, 'shrug'); return { effect: 'shrug' }; }
    shift(h, card.drop * 0.85);
    say(h, rng, P, 'cave');
    return { effect: 'cut' };
  }
  // Body damage is visible to both of you, so most of it is already in the price.
  const priced = card.body && card.id !== 'hidden' ? 0.2 : knew ? 0.35 : 0.8;
  shift(h, card.drop * priced * (1.08 - h.stubborn * 0.3));
  say(h, rng, P, 'cave');
  return { effect: 'cut', knew };
}

// "They all go there." You have not looked, and they may well say so.
function bluff(h, rng, P, card, car) {
  h.bluffed = true; const f = FAULTS[card.fault], has = Boolean(car.signs[card.fault]), knew = h.knows.includes(card.fault);
  if (has && knew && rng.chance(P.honest)) { shift(h, faultDrop(car, card.fault) * 0.42); h.line = `So you know these. ${f.ad} It is the ${f.part.toLowerCase()}.`; return { effect: 'confess', reveal: card.fault }; }
  if (rng.chance(has ? h.stubborn : Math.max(h.stubborn, P.knows))) { if (h.temper > 1) h.temper--; h.line = rng.pick(['Not on this one. Did you look?', 'You read that somewhere. This one is fine.', 'They all say that about these. Show me.']); return { effect: 'shrug', bluff: true }; }
  shift(h, card.drop); say(h, rng, P, 'cave'); return { effect: 'cut', bluff: true };
}

function shift(h, amount) {
  h.limit = Math.max(h.low, h.limit - amount);
  h.theirs = Math.max(roundMoney(h.limit), roundMoney(h.theirs - amount * 1.05));
}

// How acceptable your number is to them. 1 or more is a yes.
const fit = (h, amount) => (h.role === 'buy' ? amount / h.limit : h.limit / amount);
const better = (h, a, b) => (h.role === 'buy' ? a >= b : a <= b);
const close = (h, price) => { h.over = 'deal'; h.price = price; };

export function makeOffer(h, rng, P, amount) {
  if (h.over) return { effect: 'none' };
  amount = Math.round(amount);
  if (better(h, amount, h.theirs)) { close(h, h.role === 'buy' ? Math.min(amount, h.theirs) : Math.max(amount, h.theirs)); say(h, rng, P, 'accept'); return { effect: 'deal' }; }
  const c = fit(h, amount);
  const last = h.offers.at(-1);
  h.offers.push(amount);
  if (c >= 1) {
    const gap = Math.abs(h.theirs - amount) / h.theirs;
    if (!h.pushed && gap > 0.04 && rng.chance(0.25 + h.stubborn * 0.6)) {
      h.pushed = true;
      h.theirs = roundMoney(amount + (h.theirs - amount) * 0.5);
      say(h, rng, P, 'counter', { ask: money(h.theirs) });
      return { effect: 'counter', close: true };
    }
    close(h, amount); say(h, rng, P, 'accept');
    return { effect: 'deal' };
  }
  const repeat = last != null && !(h.role === 'buy' ? amount > last : amount < last);
  if (c < 0.62) {
    h.temper -= 2; say(h, rng, P, 'insult');
    return finish(h, rng, P, { effect: 'insult' });
  }
  h.temper -= repeat ? 2 : 1;
  const k = 0.2 + 0.45 * clamp((c - 0.62) / 0.38, 0, 1);
  h.theirs = roundMoney(h.theirs + (h.limit - h.theirs) * k);
  const near = Math.abs(h.theirs - h.limit) / h.limit < 0.05;
  if (near && P.floor) say(h, rng, P, 'floor'); else say(h, rng, P, 'counter', { ask: money(h.theirs) });
  return finish(h, rng, P, { effect: 'counter', near });
}

export function staySilent(h, rng, P) {
  if (h.over) return { effect: 'none' };
  h.silences++;
  if (rng.chance((1 - h.stubborn) / h.silences)) {
    h.theirs = roundMoney(h.theirs + (h.limit - h.theirs) * 0.4);
    say(h, rng, P, 'counter', { ask: money(h.theirs) });
    return { effect: 'counter' };
  }
  h.temper -= 1;
  h.line = '...';
  return finish(h, rng, P, { effect: 'stare' });
}

export function walkAway(h, rng, P) {
  if (h.over) return { effect: 'none' };
  const best = h.offers.length ? fit(h, h.offers.at(-1)) : 0;
  if (!h.walked && best >= 0.8 && rng.chance(0.85 - h.stubborn * 0.35)) {
    h.walked = true;
    h.theirs = roundMoney(h.limit * (h.role === 'buy' ? 1.015 : 0.985));
    h.line = `Wait. ${money(h.theirs)}. Final.`;
    return { effect: 'callback' };
  }
  h.over = 'dead'; h.line = null;
  return { effect: 'left' };
}

function finish(h, rng, P, res) {
  if (h.temper <= 0) { h.over = 'dead'; say(h, rng, P, 'leave'); return { effect: 'leave' }; }
  return res;
}

// ---------- selling ----------
const TOLD = ['Nobody over there mentioned that.', 'Rico said it was perfect. Twice.', 'I nearly put money down on it. Thank you.'], PAPERS = ['Fair. There was no paperwork over there.', 'All right, yours has been looked after.'];
// Buyers arrive with findings: things their own checks turned up. They raise them one at a time.
export function openSell(rng, P, visit) {
  const limit = Math.min(visit.max, visit.price);
  const h = base('sell', P, visit.name, Math.min(limit * 0.97, visit.price * rng.range(0.74, 0.86)), limit, {
    sticker: visit.price, findings: visit.findings.slice(), raised: null, lies: [], low: 0,
  });
  say(h, rng, P, 'hello');
  return h;
}
export function raiseNext(h, rng, P) {
  if (h.over || h.raised || !h.findings.length) return null;
  h.raised = h.findings.shift();
  if (h.raised.line) h.line = h.raised.line; else say(h, rng, P, 'found', { thing: h.raised.label.toLowerCase() });
  return h.raised;
}
// how: 'own' take something off for it. 'deny' say it is nothing. 'explain' you have proof it is harmless.
// When they have seen a car across the road: 'tell' them what is wrong with it, or show the 'papers' for yours.
export function answer(h, rng, P, how, { rep = 40 } = {}) {
  const f = h.raised;
  if (!f) return { effect: 'none' };
  h.raised = null;
  const cut = (share) => {
    h.limit = Math.max(1, h.limit - f.drop * share);
    h.theirs = roundMoney(Math.min(h.limit, h.theirs - f.drop * share * 0.8));
  };
  if (f.rival && how === 'tell') { h.temper = Math.min(h.maxTemper, h.temper + 1); h.theirs = roundMoney(Math.min(h.limit, h.theirs * 1.03)); h.line = rng.pick(TOLD); return { effect: 'explain' }; }
  if (f.rival && how === 'papers') { cut(0.2); h.line = rng.pick(PAPERS); return { effect: 'own' }; }
  if (f.rival && how === 'own') { cut(0.7); h.line = 'That is more like it.'; return { effect: 'own' }; }
  if (how === 'own') { cut(0.7); h.temper = Math.min(h.maxTemper, h.temper + 1); say(h, rng, P, 'explained'); return { effect: 'own' }; }
  if (how === 'explain' && f.benign) { say(h, rng, P, 'explained'); return { effect: 'explain' }; }
  const p = clamp(0.95 - P.skill * 0.75 + (rep - 40) / 220 - h.lies.length * 0.15, 0.08, 0.9);
  if (!f.benign) h.lies.push(f.fault ?? f.id);
  if (rng.chance(p)) { if (f.rival) h.line = 'I did have a feeling about that place.'; else say(h, rng, P, 'denied'); return { effect: 'believed' }; }
  cut(1.15); h.temper -= 2; if (f.rival) h.line = 'I just drove it. It was fine. Why would you say that?'; else say(h, rng, P, 'caught');
  return finish(h, rng, P, { effect: 'caught' });
}
