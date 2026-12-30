// The notebook on screen: your notes next to a car, and a page for every kind you have looked at.
// Methods of App, like the auction screens.
import { h, money, toast, wait } from './dom.js';
import * as A from '../audio/audio.js';
import { MODELS, MODEL_LIST } from '../sim/models.js';
import { CHECKS, FAULTS } from '../sim/faults.js';
import { createCar } from '../sim/car.js';
import { makeRng } from '../sim/rng.js';
import { photo } from '../render/photo.js';
import { habits, mastered, nextCheck, spots } from '../sim/notebook.js';

const low = (id) => FAULTS[id].name.toLowerCase();
const list = (a) => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a.at(-1)}`);
const HOW = { hood: 'open the hood', under: 'crawl underneath', wheels: 'check the wheels', cabin: 'sit inside', start: 'start it up', panels: 'walk round it',
  compression: 'test the compression', stethoscope: 'use the stethoscope', multimeter: 'probe the electrics', ramps: 'put it on the ramps', scanner: 'plug in the analyser' };
const how = (c) => (CHECKS[c].drive ? 'drive it' : HOW[c]);
// A tidy one of each, for the picture on its page.
const tidy = new Map(); const sample = (m) => { if (!tidy.has(m.id)) { const c = createCar(makeRng(5), { model: m.id, id: `tidy-${m.id}`, rough: 0 }); c.color = m.colors[0]; Object.assign(c.body, { rustLevel: 0, cover: 0, dirt: 0, dents: [], mismatch: null, mismatchHex: null }); tidy.set(m.id, c); } return tidy.get(m.id); };

export const notebookScreens = {
  // What usually goes wrong on this kind of car, until you have settled all of it on this one.
  noteCards(car) {
    const S = spots(this.g, car), yard = this.mode !== 'work' && Boolean(this.l?.lot); if (!S.some((s) => s.state === 'unknown' || s.state === 'doubt')) return [];
    const say = { ok: () => 'fine', bad: () => 'yes', doubt: () => 'could be this', unknown: (s) => { const c = nextCheck(this.g, car, s.id, { drive: !yard }); return c ? how(c) : yard && s.checks.length ? 'you cannot drive it here' : 'you would need a tool'; } };
    return [h('div.order.notes', h('b', `Your notes on the ${MODELS[car.model].name}`), h('ul', S.map((s) => h('li', { className: s.state }, h('i'), h('span', `${s.name}: ${say[s.state](s)}`)))))];
  },
  // Every cause of a yellow sticker, the usual one for this car first.
  causes(car, all) {
    const H = habits(this.g, car.model), out = car.known.cleared, usual = all.filter((f) => H.includes(f) && !out.includes(f)), rest = all.filter((f) => !usual.includes(f)); const names = (a) => a.flatMap((f, j) => [j ? ', ' : '', out.includes(f) ? h('s', low(f)) : low(f)]);
    if (!usual.length) return h('span', 'Could be ', names(rest));
    return h('span', h('strong', `Usually ${list(usual.map(low))} on these. `), rest.length ? 'Could also be ' : '', names(rest));
  },
  async learned(ids, car) {
    if (!ids?.length) return; const m = MODELS[car.model];
    for (const f of ids) { A.sfx('page'); toast(`In your notebook: ${low(f)} is common on a ${m.name}.`, 'good', 5200); await wait(500); }
    if (mastered(this.g, car.model)) { A.sfx('good'); toast(`You know the ${m.name} now. Every check on one takes a minute less.`, 'good', 6000); }
  },
  notebookButton() {
    const g = this.g, n = MODEL_LIST.reduce((k, m) => k + habits(g, m.id).length, 0); if (!n) return '';
    return h('button.btn', { onclick: () => this.notebook() }, 'Notebook', h('small', `${n} weak ${n === 1 ? 'spot' : 'spots'} found`));
  },
  noteTags(l) { const H = habits(this.g, l.car.model); return H.length ? [h('p.known', `Your notes: ${list(H.map(low))}.`)] : []; },
  notebook() {
    const g = this.g; A.sfx('page'); const met = MODEL_LIST.filter((m) => g.notes[m.id]), rest = MODEL_LIST.length - met.length;
    const row = (m) => {
      const p = g.notes[m.id], H = p.habits, img = h('img', { alt: '' }); photo(this.stage, sample(m)).then((src) => (img.src = src));
      return h('div.ad.page', img, h('div.txt', h('b', h('span', `${m.make} ${m.name}`), h('span.ask', money(m.clean))), h('p.dim', `${m.kind}. ${p.sold ? `You have sold ${p.sold}. Best: ${money(p.best)}.` : 'You have not sold one yet.'}`),
        h('div.slots', m.weak.map((_, i) => (H[i] ? h('span.slot.full', FAULTS[H[i]].name) : h('span.slot', 'Not found yet')))), mastered(g, m.id) ? h('p', `Hardly ever: ${list(m.solid.map(low))}.`) : ''));
    };
    this.sheet('left', h('h2', 'Notebook'), h('p', 'Every kind of car has three weak spots. Prove one and it is written down here. The price is for a good one.'), met.sort((a, b) => a.clean - b.clean).map(row), rest ? h('p.dim.small', `There ${rest === 1 ? 'is one more kind' : `are ${rest} more kinds`} of car you have never looked at.`) : '', h('button.btn', { onclick: () => this.closeSheet() }, 'Close the notebook'));
  },
};
