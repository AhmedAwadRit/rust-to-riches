// What you have learned about each kind of car.
//
// Every model has three weak spots and a couple of parts that never give trouble. Nobody tells you which.
// Prove one on a car and it goes in the notebook, and from then on it helps with every car like it.
import { MODELS } from './models.js';
import { FAULTS, SYMPTOMS, CHECKS } from './faults.js';
import { faultDrop, suspicions } from './car.js';

const page = (g, model) => { g.notes ??= {}; return (g.notes[model] ??= { habits: [] }); };
export const habits = (g, model) => g.notes?.[model]?.habits ?? [];
export const mastered = (g, model) => habits(g, model).length >= MODELS[model].weak.length;
export const isWeak = (model, id) => MODELS[model].weak.includes(id);

// Remember having looked at one, so the notebook has a page for it.
export const meet = (g, car) => { page(g, car.model); };
// Write down whatever this car has just proved. Returns only what is new.
export function learn(g, car) {
  const p = page(g, car.model), fresh = car.known.proven.filter((f) => isWeak(car.model, f) && !p.habits.includes(f));
  p.habits.push(...fresh); return fresh;
}
export function sold(g, car, profit) { const p = page(g, car.model); p.sold = (p.sold ?? 0) + 1; p.best = Math.max(p.best ?? -Infinity, Math.round(profit)); }

// Someone who knows all three weak spots goes straight to them.
export const minutes = (g, car, checkId) => Math.max(1, CHECKS[checkId].min - (mastered(g, car.model) ? 1 : 0));

// Which plain checks could show this fault, not counting the ones already done.
const lookFor = (car, id) => [...new Set(Object.keys(FAULTS[id].signs).map((s) => SYMPTOMS[s].check))].filter((c) => !car.known.checks.includes(c));
// The next useful thing to do about it: look, else drive, else a tool you own. Null when nothing here can tell you.
export function nextCheck(g, car, id, { drive = true } = {}) {
  const plain = lookFor(car, id); return plain.find((c) => !CHECKS[c].drive) || (drive && plain[0]) ||
    Object.keys(CHECKS).find((c) => CHECKS[c].tool && g.tools.includes(CHECKS[c].tool) && CHECKS[c].settles.includes(id) && !car.known.checks.includes(c)) || null;
}
// The weak spots you know about, and what you have found out about them on this car.
export function spots(g, car) {
  const k = car.known, sus = suspicions(car);
  return habits(g, car.model).map((id) => ({ id, name: FAULTS[id].name, checks: lookFor(car, id),
    state: k.proven.includes(id) ? 'bad' : k.cleared.includes(id) ? 'ok' : sus.some((s) => s.causes.includes(id)) ? 'doubt' : k.fitted[id] ? 'ok' : 'unknown' }));
}
// "They all go there." Something to say about a weak spot you have not looked at. One per seller.
export const bluffs = (g, car) => spots(g, car).filter((s) => s.state === 'unknown').map((s) => ({ id: `habit-${s.id}`, kind: 'habit', fault: s.id, label: s.name, drop: faultDrop(car, s.id) * 0.2 })).filter((c) => c.drop >= 8);
