// The auction yard: four cars, one clock, and a crowd that knows things you do not.
// These are methods of App, kept apart because they only share its plumbing.
import * as THREE from 'three';
import { CarView } from '../render/carview.js';
import { Person } from '../render/person.js';
import { h, $, money, toast, fade, wait } from './dom.js';
import * as A from '../audio/audio.js';
import * as G from '../sim/game.js';
import { fullName } from '../sim/models.js';
import { FAULTS } from '../sim/faults.js';
import { realFaults } from '../sim/car.js';
import { anger, mood, rivalAt, rivalWins } from '../sim/rival.js';
import { BIDDERS, openLot, beat, bid, jump, jumpPrice, nextPrice, tell } from '../sim/auction.js';

const ROW = [-5.4, -1.8, 1.8, 5.4], ROW_Z = -3.4, BLOCK = { x: 0.75, z: 0.5, ry: -0.62 };
const CROWD = [[-3.7, 1.0, 1.0], [-2.9, 0.1, 0.75], [-2.4, -1.1, 0.5]];
const CALLER = { name: 'Gus Ferrante', look: { top: '#4b1f19', hair: 'cap', bag: false } };
const first = (n) => n.split(' ')[0];
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const title = (c) => `${c.year} ${fullName(c)}`;

const LINES = {
  engines: { early: ['I listened to it earlier. No.', 'Too much wrong with how it runs.', 'That is a bill, not a car.'], out: ['That is my number.', 'Fair car. Not at that price.'] },
  panels: { early: ['Knock on it. No thanks.', 'I would be welding until spring.', 'That body is worse than it looks.'], out: ['Too rich for me.', 'Straight enough. You have it.'] },
  dealer: { out: ['Over the list price. Out.', 'My sheet says stop.'] },
  rival: { out: ['You want it that badly? Take it.', 'Enjoy it. Really.', 'I hope it rusts on you.'] },
  heart: { out: ['I am going to dream about that one.', 'I cannot. I want to, but I cannot.'] },
};

export const auctionScreens = {
  async auction() {
    if (this.busy) return; const g = this.g, r = G.enterAuction(g); if (!r.ok) { A.sfx('no'); return toast(r.why, 'warn'); }
    this.busy = true; A.sfx('door'); await fade(true); this.pins.clear(); this.showMine(false); await this.world.show('lot'); this.world.sign('CAR AUCTION'); this.shrinkShadow(); this.stage.mood({ at: [0, 0, 0] });
    const a = g.auction; this.yard = await Promise.all(a.lots.map(async (l) => { const v = new CarView(this.stage); await v.set(l.car); l.car.body.metrics = v.surface.measure(l.car); v.stop(); return v; }));
    this.crowd ??= {}; for (const id of a.crowd) { this.crowd[id] ??= new Person(this.stage); await this.crowd[id].set(BIDDERS[id].name, BIDDERS[id].look); }
    // The checks were written for a seller with a watch. Here the watch belongs to everybody.
    this.stalls = a.lots.map((lot) => ({ lot, car: lot.car, sellerName: 'The auctioneer', ask: lot.start, minutes: G.AUCTION_MINUTES, get left() { return a.left; }, set left(v) { a.left = v; } }));
    this.save(); this.yardView(true); await fade(false); this.busy = false;
    this.tip('auction', 'You have 20 minutes to share between four cars. The other bidders have had all morning. Watch who gives up early: they are telling you something.');
  },
  closeYard() { this.lotA = null; this.yard?.forEach((v) => v.dispose()); this.yard = null; this.stalls = null; for (const p of Object.values(this.crowd ?? {})) p.hide(); },
  // Cars waiting in a row, with `out` pulled forward to where people can see it.
  lineUp(out = -1, alone = false) {
    const lots = this.g.auction.lots; this.yard.forEach((v, i) => { const on = i === out; v.root.visible = on || (!alone && !lots[i].done); v.root.position.set(on ? BLOCK.x : ROW[i], 0, on ? BLOCK.z : ROW_Z); v.root.rotation.set(0, on ? BLOCK.ry : -Math.PI / 2, 0); v.openAll(false); v.stop(); v.lights(false); });
  },

  // ---------- before the bidding ----------
  yardView(snap = false) {
    const g = this.g, a = g.auction; this.tool = null; this.ring.visible = false; this.mag.visible = false; this.current = null; this.l = null; this.rig.free = false; this.lineUp(); this.person.hide(); for (const p of Object.values(this.crowd)) p.hide();
    const left = a.lots.filter((l) => !l.done), side = h('div', { id: 'side' });
    this.screen('yard', side, h('div.bar', h('button.btn', { onclick: () => this.goHome() }, 'Go home'), h('div.grow'), left.length ? h('button.btn.go', { onclick: () => this.nextLot() }, left.length < a.lots.length ? 'Next car' : 'Start the bidding', h('small', a.left > 0 && left.length === a.lots.length ? `You still have ${a.left} min to look` : `${left.length} ${left.length === 1 ? 'car' : 'cars'} to go`)) : ''));
    side.append(h('h2', 'Car auction'), left.length < a.lots.length ? h('div.dim', left.length ? 'The bidding is under way' : 'All done for today') : h('div', h('div.dim', `${a.left} minutes until the bidding starts`), h('div.meter', h('i', { style: `width:${(a.left / G.AUCTION_MINUTES) * 100}%` }))), h('h3', 'Who came to bid'), h('div.finds.who', a.crowd.map((id) => { const B = BIDDERS[id]; return h('div.toggle.person', h('div', h('b', B.name), h('div.dim', B.title), h('p', B.tell, id === 'rival' ? `${['sore', 'feud'].includes(mood(g)) ? ' Goes higher if you are the one to beat.' : ''} Brought about ${money(Math.round(g.rival.cash / 100) * 100)}.` : ''))); })), a.lots.some((l) => l.done === 'gone') ? h('p', 'You left while a car was being sold, so somebody else has it.') : '', G.hasRoom(g) ? '' : h('p', { style: 'color:var(--yellow)' }, 'You have no free bay. You can watch, but you cannot bid.'));
    this.sideShift(true); const wide = innerWidth > innerHeight, from = a.lots.findIndex((l) => !l.done); this.rig.to(wide ? { x: 0, y: 0.9, z: ROW_Z, az: 0.12, el: 0.2, d: 15.5 } : { x: from < 0 ? 0 : Math.min(3.6, ROW[from] + 1.8), y: 0.7, z: ROW_Z, az: 0.05, el: 0.2, d: 12 }, snap); if (!wide) this.rig.pan = [-4.6, 4.6];
    a.lots.forEach((l, i) => { if (l.done) return; const v = this.yard[i], seen = l.car.known.checks.length; this.pins.add(h('button.pin', { onclick: () => this.stall(i) }, fullName(l.car), h('small', seen ? `${seen} ${seen === 1 ? 'check' : 'checks'} done` : `Starts at ${money(l.start)}`)), () => v.root.localToWorld(new THREE.Vector3(0, v.info.height + 0.15, 0)), { dy: -4 }); });
  },
  stall(i) {
    if (this.busy) return; A.sfx('tap'); this.l = this.stalls[i]; this.current = this.l.car; this.cv = this.yard[i]; this.owned = false; this.lineUp(i, true); this.frameSeen(this.cv, true, true); this.viewing();
  },

  // ---------- the bidding ----------
  async nextLot() {
    if (this.busy) return; const a = this.g.auction, i = a.lots.findIndex((l) => !l.done); if (i < 0) return this.goHome(); this.busy = true; await fade(true); a.left = 0; const l = a.lots[i];
    // Gone the moment the calling starts, so closing the tab is not a way to bid twice.
    l.done = 'gone'; this.current = l.car; this.cv = this.yard[i]; this.l = this.stalls[i]; this.owned = false; this.lineUp(i); this.cv.lights(true);
    a.crowd.forEach((id, k) => { const p = this.crowd[id], [x, z, ry] = CROWD[k]; p.root.visible = true; p.root.position.set(x, 0, z); p.root.rotation.y = ry; p.pose('neutral'); p.setMood('neutral'); });
    await this.person.set(CALLER.name, CALLER.look); this.person.root.position.set(...(innerWidth > 860 ? [3.45, 0, 0.7] : [-0.5, 0, 2.7])); this.person.root.rotation.y = innerWidth > 860 ? -0.35 : 0.2; this.person.pose('open'); this.save();
    this.lotUI(i); await fade(false); this.busy = false; this.callLot(this.lotA, l, i);
  },
  lotUI(i) {
    const g = this.g, l = g.auction.lots[i], X = (this.lotA = openLot(l, rivalAt(g))), box = h('div.haggle.lot'), room = G.hasRoom(g); this.screen('auction', h('div', { id: 'side' }), box); this.sideShift(true); const wide = innerWidth > 860;
    this.rig.to(wide ? { x: 0, y: 1.15, z: 0.4, az: 0.06, el: 0.12, d: 10.2 } : { x: -0.9, y: 1.2, z: 0.4, az: 0.1, el: 0.12, d: 9 }, true); this.rig.shiftY = wide ? 0.12 : 0.24;
    const U = (this.lotEls = { price: h('div.price'), who: h('span', { role: 'status' }), lamps: h('span.lamps', { role: 'img' }, h('i'), h('i'), h('i')), chips: h('div.chips'), bid: h('button.btn.go', { onclick: () => this.myBid() }), jump: h('button.btn', { onclick: () => this.myBid(true) }), pass: h('button.btn', { onclick: () => { X.pass = true; A.sfx('tap'); this.drawLot(); } }, 'Let it go', h('small', 'See who gets it')), acts: h('div.actions') });
    U.acts.append(U.bid, U.jump, U.pass, h('div.grow'), room ? '' : h('span.small', { style: 'color:var(--yellow);align-self:center;font-weight:650' }, 'No free bay to put it in'));
    box.append(h('div.top', h('div', h('h3', `Car ${i + 1} of ${g.auction.lots.length}`), U.chips), U.lamps), h('div.now', U.price, U.who), U.acts); this.lotBox = box; this.drawLot(); this.evidence({ play: (c) => this.tellRoom(c), used: X.told }); U.bid.focus({ preventScroll: true });
  },
  drawLot() {
    const X = this.lotA, U = this.lotEls, g = this.g; if (!X || X.over) return; const next = nextPrice(X), far = jumpPrice(X), mine = X.high === 'you', shut = X.pass || mine || !G.hasRoom(g);
    U.price.textContent = money(X.price); U.price.style.color = mine ? 'var(--green)' : ''; U.who.textContent = X.high === null ? 'No bids yet' : mine ? 'is yours, for now' : `${first(BIDDERS[X.high].name)} has it`;
    [...U.lamps.children].forEach((n, k) => (n.className = k < X.count ? 'on' : '')); U.lamps.setAttribute('aria-label', ['', 'Going once', 'Going twice', 'Sold'][X.count] || 'Bidding is open');
    U.chips.replaceChildren(...g.auction.crowd.map((id) => h('span', { className: X.out.includes(id) ? 'gone' : X.high === id ? 'high' : '' }, first(BIDDERS[id].name), X.out.includes(id) ? ' is out' : '')));
    U.bid.replaceChildren(mine ? 'You are winning' : `Bid ${money(next)}`); U.bid.disabled = shut || next > g.cash; U.jump.replaceChildren(`Jump to ${money(far)}`, h('small', 'Rattle them')); U.jump.disabled = shut || far > g.cash; U.pass.disabled = Boolean(X.pass) || mine;
  },
  // Wait between calls, starting over whenever somebody does something. Nothing is called while you are in another tab.
  async callLot(X, l, i) {
    this.speak(`Next up, the ${title(l.car)}. Who will give me ${money(l.start)}?`, 0); this.hold = 2300;
    while (!X.over) {
      while (this.hold > 0) { await wait(50); if (!document.hidden) this.hold -= X.pass ? 200 : 50; if (this.lotA !== X) return; }
      const e = G.withRng(this.g, (r) => beat(X, r)); this.heard(X, e); const mine = X.high === 'you' || !G.hasRoom(this.g) || nextPrice(X) > this.g.cash; this.hold = { bid: 1250, out: 1150, once: mine ? 1400 : 2200, twice: mine ? 1600 : 4200 }[e.type] ?? 700; this.drawLot();
    }
    this.hammer(X, l, i);
  },
  shout(id, text, ms = 1700) { const p = this.crowd[id]; this.pins.remove(p.said); clearTimeout(p.sayT); p.say(1); const b = (p.said = this.pins.add(h('div.pin.speech.short', text), () => (p.root.visible ? p.headPoint() : null), { dy: -2 })); p.sayT = setTimeout(() => this.pins.remove(b), ms); },
  heard(X, e) {
    if (e.type === 'bid') { const p = this.crowd[e.who]; A.sfx('tok'); const cross = e.who === 'rival' && e.price > X.limits.rival; p.pose('bid'); p.setMood(cross ? 'angry' : 'neutral'); this.shout(e.who, cross ? `${money(e.price)}! You are not having it.` : money(e.price), cross ? 2200 : 1300); if (e.who === 'rival') X.rico = true; setTimeout(() => !X.out.includes(e.who) && p.pose('neutral'), 900); this.speak(null); this.person.pose('point'); }
    else if (e.type === 'out') { const p = this.crowd[e.who], L = LINES[e.who]; p.pose('crossed'); p.setMood(e.early ? 'annoyed' : 'neutral'); this.shout(e.who, e.who === 'rival' && X.purse < X.limits.rival * X.spite && nextPrice(X) > X.purse ? 'That is all I brought.' : pick(e.early ? L.early : L.out), 3600); A.sfx('murmur'); }
    else if (e.type === 'once' || e.type === 'twice') { this.speak(X.high === null ? `${money(X.price)}, anybody?` : `Going ${e.type}, at ${money(X.price)}.`, 0); this.person.pose(e.type === 'once' ? 'open' : 'bid'); A.sfx('tap'); }
  },
  myBid(far = false) {
    const X = this.lotA, g = this.g; if (!X || X.over || X.pass) return; if (!G.hasRoom(g)) return toast('No free bay to put it in.', 'warn'); const r = far ? G.withRng(g, (q) => jump(X, g.cash, q)) : bid(X, g.cash); if (!r.ok) { A.sfx('no'); return toast(r.why, 'warn'); }
    A.sfx('slap'); this.hold = far ? 1900 : 1300; this.speak(far ? `${money(r.price)}! Somebody came to buy.` : `${money(r.price)}, from the garage.`, 0); this.person.pose('point'); if (far) for (const id of g.auction.crowd) if (!X.out.includes(id)) { const hot = id === 'heart' || id === 'rival'; this.crowd[id].setMood(hot ? 'angry' : 'shocked'); this.crowd[id].pose(hot ? 'point' : 'think'); } this.drawLot();
  },
  tellRoom(c) {
    const X = this.lotA; if (!X || X.over) return; if (c.kind === 'suspect') return toast('A room wants proof. Yellow is still a guess.', 'warn'); const r = tell(X, c); if (!r.ok) { A.sfx('no'); return toast(r.why, 'warn'); }
    A.sfx('slap'); this.hold = Math.max(this.hold, 2000); this.speak('Thank you. Bids only, please.', 2600); for (const id of r.moved) { this.crowd[id].setMood('shocked'); this.crowd[id].pose('think'); } if (r.knew.length) this.shout(r.knew[0], 'We know.', 1800); toast(r.moved.length ? `${r.moved.map((id) => first(BIDDERS[id].name)).join(' and ')} did not know that.` : 'Everybody left already knew.', r.moved.length ? 'good' : '', 3200); this.evidence({ play: (q) => this.tellRoom(q), used: X.told });
  },
  hammer(X, l, i) {
    const g = this.g, a = g.auction, car = l.car, won = X.high === 'you', more = a.lots.filter((x) => !x.done).length; A.sfx('door'); this.person.pose('neutral'); this.cv.lights(false);
    if (won) { const r = G.buyLotCar(g, l, X.price); if (r.ok) { car.slot = null; car.slot = this.slot(); this.cv.save(); A.sfx('cash'); if (X.rico) anger(g, 5); } this.speak(`Sold to the garage, ${money(X.price)}.`, 0); } else { l.done = X.high ?? 'unsold'; l.price = X.price; this.speak(X.high === null ? 'No takers. Push it round the back.' : `Sold to ${first(BIDDERS[X.high].name)}, ${money(X.price)}.`, 0); }
    const rico = X.high === 'rival', over = rico && X.price > X.limits.rival, bad = realFaults(car).map((f) => FAULTS[f].name.toLowerCase()); if (car.body.metrics.hidden > 0.02) bad.push('rust under the paint'); this.evidence(); const left = g.rival.cash - X.price;
    // The paint goes on after you have had your last look at it.
    if (rico) G.withRng(g, (r) => rivalWins(g, r, l, X.price)); this.save(); this.hud();
    // If it went to somebody else, say what was wrong with it. That is how you learn to read the room.
    const list = bad.length > 1 ? `${bad.slice(0, -1).join(', ')} and ${bad.at(-1)}` : bad[0];
    const text = won ? 'It is on the trailer. You find out the rest in your own bay.' : bad.length ? `What it had: ${list}.` : 'There was nothing wrong with it. It happens.', aside = rico ? h('p', over ? `Rico paid more than it is worth, to stop you having it. That leaves about ${money(Math.max(0, Math.round(left / 100) * 100))} to run a business with.` : 'You will see it again across the road, with fresh paint.') : '';
    this.lotBox.replaceChildren(h('div.top', h('h3', won ? `Yours for ${money(X.price)}` : X.high === null ? 'Nobody wanted it' : `${first(BIDDERS[X.high].name)} paid ${money(X.price)}`)), h('p', text), aside, h('div.actions', { style: 'margin-top:12px' }, more ? h('button.btn.go', { onclick: () => this.nextLot() }, 'Next car') : '', h('button', { className: more ? 'btn' : 'btn go', onclick: () => this.goHome() }, won ? 'Take it home' : 'Go home'))); this.lotBox.querySelector('.go')?.focus({ preventScroll: true });
  },
};
