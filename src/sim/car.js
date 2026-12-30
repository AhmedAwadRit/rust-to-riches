import { MODELS } from './models.js';
import { FAULTS, SYMPTOMS, CHECKS } from './faults.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const LABOR_RATE = 40;

// ---------- generation ----------
const WEAK_ODDS = 34; // against 3 to 9 for an ordinary fault
export const oddsOf = (m, f) => (m.weak.includes(f.id) ? WEAK_ODDS : m.solid.includes(f.id) ? f.odds * 0.15 : f.odds);

// `rough` 0..1: how badly treated the car is. Drives fault count, rust and dirt together.
export function createCar(rng, { model, id, rough = 0.5 }) {
  const m = MODELS[model];
  const year = rng.int(m.years[0], m.years[1]);
  const trueMiles = Math.round((rng.range(55, 150) + rough * 60) * (m.tags.includes('classic') ? 0.5 : 1)) * 1000 + rng.int(0, 999);

  const pool = Object.values(FAULTS).filter((f) => !f.benign);
  const alarms = Object.values(FAULTS).filter((f) => f.benign);
  const count = clamp(Math.round(1 + rough * 4.5 + rng.range(-1, 1)), 1, 6);
  const signs = {};
  const add = (f) => {
    signs[f.id] = Object.entries(f.signs).filter(([, p]) => p >= 1 || rng.chance(p)).map(([s]) => s);
  };
  while (Object.keys(signs).length < count) {
    const f = rng.weighted(pool, (x) => (signs[x.id] ? 0 : oddsOf(m, x)));
    if (!signs[f.id]) add(f);
  }
  // False alarms keep a symptom from ever being a certainty.
  const nAlarms = rng.weighted([0, 1, 2], (n) => [4, 5, 2][n]);
  for (let i = 0; i < nAlarms; i++) {
    const f = rng.weighted(alarms, (x) => (signs[x.id] ? 0 : x.odds));
    if (!signs[f.id]) add(f);
  }

  const rustLevel = clamp((0.15 + rough * 0.75) * m.rustProne * rng.range(0.6, 1.25), 0.04, 1);
  const cover = rng.chance(0.38) ? rng.range(0.35, 0.95) : 0; // share of the rust someone has already hidden
  const crashed = Boolean(signs.bentFrame) || Boolean(signs.respray);
  const mismatch = signs.paintMismatch || Object.values(signs).flat().includes('paintMismatch')
    ? (rng.chance(0.35) ? 'other' : 'shade') : null;
  const dirt = clamp(rough * 0.9 + rng.range(-0.25, 0.35), 0.05, 1);
  const nDents = clamp(Math.round(rough * 4 + rng.range(-1, 1.5) + (crashed ? 1 : 0)), 0, 6);

  const shown = signs.clocked ? Math.round(trueMiles * rng.range(0.42, 0.65)) : trueMiles;
  const car = {
    id, model, year, seed: rng.int(1, 2 ** 31 - 1), color: rng.pick(m.colors),
    miles: shown, trueMiles, signs,
    body: {
      rustLevel, cover, dirt, mismatch, mismatchHex: mismatch === 'other' ? rng.pick(m.colors) : null,
      dents: Array.from({ length: nDents }, () => ({ seed: rng.int(1, 1e9), size: rng.range(0.13, 0.3), out: 0 })),
      metrics: null, map: null, paint: null,
    },
    known: { seen: [], checks: [], proven: [], cleared: [], fitted: {}, magnet: false, miles: false },
    receipts: [], paid: 0, spent: 0, hours: 0,
  };
  car.body.metrics = estimateMetrics(car);
  return car;
}

// Before the 3D surface exists we need a stand-in for its measurements.
export function estimateMetrics(car) {
  const { rustLevel, cover, dirt } = car.body;
  const total = 0.24 * Math.pow(rustLevel, 1.3);
  return { rust: total * (1 - cover), hidden: total * cover, bare: 0, primer: 0, fresh: 0, dirt: dirt * 0.8 };
}

// ---------- reading the car ----------

export const hasFault = (car, id) => Boolean(car.signs[id]);
export const realFaults = (car) => Object.keys(car.signs).filter((id) => !FAULTS[id].benign);
export const activeSymptoms = (car) => new Set(Object.values(car.signs).flat());

export function runCheck(car, checkId) {
  const check = CHECKS[checkId];
  const k = car.known;
  const active = activeSymptoms(car);
  const out = { seen: [], proven: [], cleared: [] };
  const seen = new Set(k.seen), proven = new Set(k.proven), cleared = new Set(k.cleared);
  const prove = (id) => { if (!proven.has(id)) { proven.add(id); cleared.delete(id); out.proven.push(id); } };
  const clear = (id) => { if (!cleared.has(id) && !proven.has(id)) { cleared.add(id); out.cleared.push(id); } };

  for (const s of check.shows) {
    if (active.has(s)) { if (!seen.has(s)) { seen.add(s); out.seen.push(s); } }
    else for (const c of SYMPTOMS[s].causes) if (FAULTS[c].signs[s] >= 1) clear(c); // would always show, and did not
  }
  for (const f of check.settles ?? []) (hasFault(car, f) ? prove : clear)(f);
  if (checkId === 'scanner') k.miles = true;

  // Elimination: if only one cause is left standing, that is your answer.
  for (const s of seen) {
    const left = SYMPTOMS[s].causes.filter((c) => !cleared.has(c));
    if (left.length === 1) prove(left[0]);
  }
  Object.assign(k, { seen: [...seen], proven: [...proven], cleared: [...cleared] });
  if (!k.checks.includes(checkId)) k.checks.push(checkId);
  return out;
}

// Symptoms you have seen but cannot explain yet, with what they might be.
export function suspicions(car) {
  const k = car.known;
  return k.seen
    .filter((s) => !SYMPTOMS[s].causes.some((c) => k.proven.includes(c)))
    .map((s) => ({ symptom: s, causes: SYMPTOMS[s].causes.filter((c) => !k.cleared.includes(c)) }));
}

// ---------- money ----------

export const roundMoney = (v) => {
  const step = v < 1000 ? 10 : v < 10000 ? 50 : v < 40000 ? 100 : 500;
  return Math.max(step, Math.round(v / step) * step);
};

export function cleanValue(car, { miles = car.miles, demand = 1 } = {}) {
  const m = MODELS[car.model];
  const t = (car.year - m.years[0]) / Math.max(1, m.years[1] - m.years[0]);
  const expected = m.tags.includes('classic') ? 60000 : 115000;
  return m.clean * (0.88 + 0.24 * t) * clamp(1.24 - 0.24 * (miles / expected), 0.68, 1.18) * demand;
}
export const scrapValue = (car) => MODELS[car.model].clean * 0.06 + 90;

export function partCost(car, id, source = 'new') {
  const mult = { scrap: 0.4, new: 1, oem: 1.65 }[source];
  return Math.max(2, Math.round(FAULTS[id].cost * MODELS[car.model].parts * mult));
}
export function faultDrop(car, id) {
  const f = FAULTS[id];
  if (f.benign) return 0;
  if (id === 'clocked') return cleanValue(car) - cleanValue(car, { miles: car.trueMiles });
  return (f.cost * MODELS[car.model].parts + f.hours * LABOR_RATE) * f.scare;
}
// What an unproven symptom is worth in an argument: the average of what it might be.
export function suspicionDrop(car, s) {
  const list = SYMPTOMS[s].causes.filter((c) => !car.known.cleared.includes(c));
  return list.reduce((n, c) => n + faultDrop(car, c), 0) / Math.max(1, list.length);
}

// Share of the clean value lost to how the body looks.
export function bodyLines(car, { hidden = false, fuss = 1 } = {}) {
  const b = car.body, m = b.metrics;
  const v = cleanValue(car);
  const curve = (x, max, k) => max * (1 - Math.exp(-x * k));
  const lines = [];
  const push = (id, label, share) => { if (share > 0.004) lines.push({ id, label, amount: -v * share * fuss }); };
  push('rust', 'Visible rust', curve(m.rust, 0.36, 11));
  push('bare', 'Bare metal and primer', curve(m.bare + m.primer, 0.3, 9));
  if (hidden) push('hidden', 'Rust under the paint', curve(m.hidden, 0.36, 11));
  push('patchy', 'Two colors, not on purpose', curve(m.patchy ?? 0, 0.3, 7));
  if ((m.fresh ?? 0) > 0.85 && !(m.patchy > 0.02)) lines.push({ id: 'respray', label: 'Fresh respray', amount: v * (b.booth ? 0.08 : 0.05) });
  push('dirt', 'Filthy', 0.07 * clamp(m.dirt, 0, 1));
  const dents = b.dents.reduce((n, d) => n + (1 - d.out) * (0.6 + d.size * 2), 0);
  push('dents', 'Dents', 0.022 * dents);
  if (b.mismatch) push('mismatch', b.mismatch === 'other' ? 'Odd-colored panel' : 'Mismatched panel', b.mismatch === 'other' ? 0.05 : 0.03);
  return lines;
}

export function appraise(car, { faults = [], symptoms = [], hidden = false, demand = 1, fuss = 1 } = {}) {
  const base = cleanValue(car, { demand });
  const lines = [{ id: 'clean', label: 'Clean example', amount: base }, ...bodyLines(car, { hidden, fuss })];
  for (const f of faults) { const d = faultDrop(car, f); if (d) lines.push({ id: f, label: FAULTS[f].name, amount: -d }); }
  for (const s of symptoms) { const d = suspicionDrop(car, s) * 0.5; if (d) lines.push({ id: s, label: SYMPTOMS[s].short, amount: -d }); }
  const extra = car.receipts.reduce((n, r) => n + r.bonus, 0);
  if (extra) lines.push({ id: 'receipts', label: 'Receipts for new parts', amount: extra });
  const value = Math.max(scrapValue(car), lines.reduce((n, l) => n + l.amount, 0));
  return { value, lines };
}
// What the car is worth given only what you know about it.
export const yourEstimate = (car, demand = 1) => appraise(car, {
  faults: car.known.proven, symptoms: suspicions(car).map((s) => s.symptom), hidden: car.known.magnet, demand,
});
export const trueWorth = (car, demand = 1) => appraise(car, { faults: realFaults(car), hidden: true, demand });
