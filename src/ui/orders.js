// Car orders on screen: who is asking, what is on their list, and handing the car over.
// Methods of App, like the auction screens.
import { h, money, toast, fade, wait } from './dom.js';
import * as A from '../audio/audio.js';
import * as G from '../sim/game.js';
import { fullName } from '../sim/models.js';
import { lotSpot } from '../render/world.js';
import { AREAS, CLIENTS, ORDER_HOURS, offers, taken, fits, needs, daysLeft } from '../sim/orders.js';

const first = (n) => n.split(' ')[0];
const days = (n) => (n <= 0 ? 'today' : n === 1 ? 'tomorrow' : `in ${n} days`);
const list = (a) => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a.at(-1)}`);
// Where they go to look at each thing, and what it looks like when they do.
const LOOK = {
  engine: ['hood', 'Under the hood'], gears: ['cabin', 'Working the clutch'], brakes: ['wheels', 'Looking at the brakes'], ride: ['wheels', 'Leaning on every corner'], electric: ['cabin', 'Trying every switch'], cabin: ['cabin', 'Feeling the carpet'],
  exhaust: ['start', 'Listening to the exhaust'], frame: ['under', 'Lying on the ground, looking up'], looks: ['panels', 'Standing ten feet back'], paint: ['panels', 'Sliding a magnet along the doors'], miles: ['cabin', 'Reading the service book'],
};
// What would settle a line nobody has looked into yet.
const BY = { hood: 'a look under the hood', under: 'a look underneath', wheels: 'a look at the wheels', cabin: 'a look inside', start: 'the engine running', panels: 'a walk round it' };
const todo = (n) => (n.checks.length ? `, needs ${list([...new Set(n.checks.map((c) => BY[c] ?? 'a test drive'))])}` : n.id === 'paint' ? ', needs the magnet' : '');
const line = (n) => h('li', { className: n.state }, h('i'), h('span', `${n.name}: ${{ ok: 'fine', unknown: 'not checked', bad: n.why.toLowerCase(), doubt: `${n.why.toLowerCase()}, cause unknown` }[n.state]}`, n.state === 'unknown' ? h('em', todo(n)) : ''));
const wanted = (o) => `${fullName(o)}${o.miles ? `, under ${o.miles.toLocaleString('en-US')} miles` : ''}`;

export const orderScreens = {
  ordersButton() {
    const g = this.g, T = taken(g), F = offers(g)[0]; if (!T.length && !F) return ''; const next = [...T].sort((a, b) => a.due - b.due)[0];
    return h('button.btn', { onclick: () => this.orders() }, 'Car orders', h('small', F ? `${first(F.name)} is asking` : `${first(next.name)} needs it ${days(daysLeft(g, next))}`));
  },
  orderTags(l) { return taken(this.g).filter((o) => fits(o, l.car)).map((o) => h('p', h('span.tag', `${first(o.name)} wants one of these`))); },
  orders() {
    const g = this.g; A.sfx('page'); const act = (f) => () => { f(); this.save(); this.hud(); if (g.orders.length) this.orders(); else this.hub(); };
    const card = (o) => { const C = CLIENTS[o.client], up = Math.round(o.pay * 1.1 / 50) * 50; return h('div.wanted', h('h3', `${o.name}, ${C.title.toLowerCase()}`), h('p', `"${C.says}"`), h('p', `"${C.minds}"`),
      h('table.ledger', [['Wants', wanted(o)], ['Has to be right', o.needs.map((n) => AREAS[n].name.toLowerCase()).join(', ')], ['Pays', money(o.pay)], o.taken ? ['Deposit you have', money(o.deposit)] : ['Deposit today', money(o.deposit)], ['Needs it', o.taken ? days(daysLeft(g, o)) : `${o.days} days from when you say yes`]].map(([a, b]) => h('tr', h('td', a), h('td', b)))),
      h('div.actions', o.taken ? h('button.btn', { onclick: act(() => { if (!confirm(`Tell ${first(o.name)} you cannot do it? The ${money(o.deposit)} deposit goes back.`)) return; G.dropOrder(g, o.id); A.sfx('no'); toast(`${first(o.name)} has the deposit back.`, 'warn'); }) }, 'Tell them you cannot do it', h('small', `Give back ${money(o.deposit)}`)) : [
        h('button.btn.go', { onclick: act(() => { const r = G.takeOrder(g, o.id); if (!r.ok) { A.sfx('no'); return toast(r.why, 'warn'); } A.sfx('cash'); toast(`${first(o.name)} is counting on you. Cars that fit are marked in the paper.`, 'good', 5000); }) }, 'Take the order'),
        o.asked ? '' : h('button.btn', { onclick: act(() => { const r = G.askMore(g, o.id); A.sfx(r.result === 'more' ? 'cash' : 'no'); toast({ more: `${first(o.name)} will pay ${money(o.pay)}.`, same: `${first(o.name)} said what it is worth to them, and meant it.`, gone: `${first(o.name)} hung up.` }[r.result], { more: 'good', same: 'warn', gone: 'bad' }[r.result], 4200); }) }, `Ask for ${money(up)}`, h('small', 'They may hang up'))])); };
    this.sheet('left', h('h2', 'Car orders'), h('p', 'They check what is on their list, and nothing else. The rest you can leave broken.'), ...[...offers(g), ...taken(g)].map(card), h('button.btn', { onclick: () => this.closeSheet() }, 'Close'));
  },
  // Their list, next to what you know about the car in front of you.
  orderCards(car) {
    const g = this.g; return taken(g).filter((o) => fits(o, car)).map((o) => h('div.order', h('b', `${first(o.name)}'s list`), h('span', `Pays ${money(o.pay)}, needs it ${days(daysLeft(g, o))}`), h('ul', needs(o, car).map(line)), this.mode === 'work' ? h('button.btn', { onclick: () => this.offerIt(o) }, `Hand it over for ${money(o.pay)}`) : ''));
  },
  offerIt(o) {
    if (this.busy) return; const N = needs(o, this.current), bad = N.filter((n) => n.state === 'bad'), open = N.filter((n) => n.state === 'unknown' || n.state === 'doubt'), names = (a) => a.map((n) => n.name.toLowerCase()).join(', '); if (this.tool) { this.tool = null; this.workUI(); } A.sfx('tap');
    if (G.hoursLeft(this.g) < ORDER_HOURS) { A.sfx('no'); return toast('Too late in the day. Try them in the morning.', 'warn'); }
    if (!bad.length && !open.length) return this.handOver(o);
    this.sheet('mid', h('h2', `Is it ready for ${first(o.name)}?`), h('ul.checks', N.map(line)), h('p', bad.length ? `You know this is not what they asked for: ${names(bad)}. They will probably notice. If they do not, they will later.` : `You have not settled everything on the list: ${names(open)}. If it is wrong, they will probably find it.`), o.tries ? h('p', 'They have sent it back once already. There is no third time.') : '',
      h('div.actions', h('button.btn.go', { onclick: () => this.dismiss() }, 'Not yet'), h('button.btn', { onclick: () => this.handOver(o) }, 'Hand it over anyway')));
  },
  async handOver(o) {
    if (this.busy) return; const g = this.g, car = this.current, v = this.cv, C = CLIENTS[o.client]; this.busy = true; this.closeSheet(); this.tool = null; this.ring.visible = false; v.save(); v.stop(); A.engineOff(); await fade(true); this.owned = false; this.sideShift(false);
    const s = lotSpot(car.slot); v.root.position.set(s.x, 0, s.z); v.root.rotation.set(0, -Math.PI / 2, 0); fade(false); await this.greet(car, o.name, C.look); const r = G.deliver(g, o, car); this.save(); if (!r.ok) { this.busy = false; toast(r.why, 'warn'); return this.goHome(); }
    const lines = [...o.needs, ...(o.miles ? ['miles'] : [])]; await this.walkRound(lines.map((id) => ({ check: LOOK[id][0], text: LOOK[id][1], hit: r.refused?.some((x) => x.id === id) }))); this.hud();
    if (r.done) { this.react('deal'); this.speak(C.thanks, 0); A.sfx('cash'); await wait(1900); await this.driveOff(v, car); this.busy = false; this.soldSheet(car, o.pay, r, r.secrets ? `You kept something from ${first(o.name)}. They have your address.` : 'They got what they asked for, and you told them the rest.', `Includes the ${money(o.deposit)} deposit`); return; }
    this.react('leave'); this.speak(`I told you what I need. ${r.refused[0].label}?`, 0); A.sfx('bad'); await wait(2600); this.speak(null); const at = v.root.position; this.rig.to({ x: at.x, y: 0.9, z: at.z, az: 0.5, el: 0.2, d: 9.5 }); this.person.setMood('angry'); this.person.walkTo(at.x + 6, at.z + 1.5, 2.2); await wait(1500); this.busy = false;
    this.sheet('mid', h('h2', `${first(o.name)} will not take it`), h('p', `They found this: ${list(r.refused.map((x) => x.label.toLowerCase()))}.${r.lied ? ' You knew, and they could tell.' : r.hinted ? ' You had seen the signs and said nothing.' : ''}`), h('p', r.over ? `That was the second time. They took back the ${money(o.deposit)} deposit and will look somewhere else. The car is still yours to sell.` : `Put it right and you can try once more. They need it ${days(daysLeft(g, o))}.`), h('button.btn.go', { onclick: () => this.goHome() }, 'Back to the garage'));
  },
  ordersNews(n) {
    if (!n) return; for (const m of n.missed) toast(`${m.name} never got that ${fullName(m)}, and took back the ${money(m.deposit)} deposit.${m.rico ? ' Rico had one.' : ''}`, 'bad', 7000);
    if (n.fresh) toast(`${n.fresh.name} is looking for a ${fullName(n.fresh)}.`, 'good', 5000); if (n.soon) toast(`${first(n.soon.name)} needs that ${fullName(n.soon)} ${days(daysLeft(this.g, n.soon))}.`, 'warn', 5000);
  },
};
