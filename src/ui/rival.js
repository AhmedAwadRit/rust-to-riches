// Rico's side of the road: the ads, the news in the morning, and what to say when a buyer brings Rico up.
// Methods of App, like the auction screens.
import { h, money, toast } from './dom.js';
import * as A from '../audio/audio.js';
import * as G from '../sim/game.js';
import { FAULTS } from '../sim/faults.js';
import { fullName } from '../sim/models.js';
import { photo } from '../render/photo.js';
import { mood, dirtOn, burn, anger } from '../sim/rival.js';

const MOOD = {
  feud: 'Rico wants you gone, and will pay to make it happen.',
  sore: 'Rico is annoyed with you, and watches what you go to see.',
  cool: 'Rico buys from the same paper, paints things and sells them. Fast.',
  friend: 'You two are getting along. Rico passes on a tip now and then.',
};
const tag = (text) => h('p', h('span.tag', text));

export const rivalScreens = {
  adRow(l, notes = []) {
    const g = this.g, img = h('img', { alt: '', width: 164, height: 112 }); photo(this.stage, l.car).then((u) => (img.src = u));
    return h('button.ad', { disabled: l.cold === g.day, onclick: () => this.visit(l) }, img, h('div.txt', h('b', `${l.car.year} ${fullName(l.car)}`, h('i', money(l.ask))), ...notes));
  },
  // Small notes under an ad in the paper that have to do with Rico.
  rivalNotes(l) { const V = this.g.rival; return [V.eye === l.id ? tag('Rico wants this one. Gone tomorrow.') : '', l.tip ? tag(`Rico says: ${FAULTS[l.tip].name.toLowerCase()}`) : '']; },
  rivalAds() {
    const g = this.g, V = g.rival; if (g.day < 3 && !V.lot.length) return [];
    const note = V.shut ? `Closed. Rico is away for ${V.shut - g.day} more ${V.shut - g.day === 1 ? 'day' : 'days'}.` : V.ends ? 'Closing down. Everything must go.' : MOOD[mood(g)];
    const rows = [...V.lot].sort((a, b) => a.ask - b.ask).map((l) => this.adRow(l, [h('p.dim', `${l.car.miles.toLocaleString('en-US')} miles.`), h('p', l.ad.join(' ')), l.cold === g.day ? h('p.dim', 'Rico is not talking to you today.') : l.car.paid > 0 ? tag('You used to own this one') : l.before ? tag('You saw it before the paint') : '']));
    return [h('h3', { style: 'margin-top:26px' }, 'Valdane Motors, across the road'), h('p.dim', note), ...rows, V.shut || rows.length ? '' : h('p.dim', 'Nothing on the lot today.')];
  },
  rivalNews(n) {
    if (!n) return;
    if (n.took) toast(`Rico bought the ${n.took.name}${n.took.seen ? ' you went to see' : ''}.`, 'warn', 5000);
    if (n.sold?.mine) toast(`Rico sold your old ${n.sold.name} for ${money(n.sold.price)}.`, '', 5000);
    if (n.tip) toast(`Rico called. The ${n.tip.name} in the paper: ${FAULTS[n.tip.fault].name.toLowerCase()}.`, 'good', 6500);
    if (n.closing) toast('Rico cannot pay the rent. Valdane Motors is closing down, and everything is cheap.', 'good', 7000);
    if (n.closed) toast('Valdane Motors is closed. The paper is all yours for a while.', 'good', 6000);
    if (n.back) toast('Rico is back, with somebody else\'s money.', 'warn', 6000);
  },
  // A buyer has been across the road. Returns what goes in the haggling box.
  rivalReply(f) {
    const l = this.g.rival.lot.find((x) => x.id === f.rival), dirt = l ? dirtOn(l) : [], papers = this.current.receipts.some((r) => r.source !== 'scrap'), what = dirt[0]?.label.toLowerCase();
    return [h('p', `${f.label}. ${dirt.length ? `You know that car: ${dirt.slice(0, 2).map((d) => d.label.toLowerCase()).join(' and ')}.` : 'You do not know what is wrong with it.'}`), h('div.actions', { style: 'margin-top:12px' },
      dirt.length ? h('button.btn.go', { onclick: () => this.reply('tell') }, `Tell them about the ${what}`, h('small', 'It is true. Rico will hear about it')) : '',
      h('button', { className: dirt.length ? 'btn' : 'btn go', onclick: () => this.reply('own') }, 'Take something off for it', h('small', `Costs you about ${money(f.drop * 0.6)}`)),
      papers ? h('button.btn', { onclick: () => this.reply('papers') }, 'Show them your receipts', h('small', `Costs you about ${money(f.drop * 0.18)}`)) : '',
      dirt.length ? '' : h('button.btn', { onclick: () => this.reply('deny') }, 'Say it is junk', h('small', 'A guess. They may have driven it')))];
  },
  rivalHeard(f, how) { if (how === 'tell') { burn(this.g, f.rival); toast('Rico will hear about that.', 'warn', 3200); } else if (how === 'deny') anger(this.g, 6); },
};
