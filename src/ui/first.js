// The first flip: a short list of what comes next, and hints that wait until they mean something.
// Methods of App, like the auction screens.
import { h, $, PRESS } from './dom.js';
import * as G from '../sim/game.js';
import { suspicions } from '../sim/car.js';
import { FAULTS } from '../sim/faults.js';

const STEPS = ['Go and see a car', 'Buy it for less than they ask', 'Fix it, or hide it', 'Put it up for sale', 'Agree on a price with a buyer'];

export const firstScreens = {
  // Which step you are on and how to do it. Null once you have sold a car.
  firstList() {
    const g = this.g, f = G.firstFlip(g); if (!f) return null;
    const how = [
      g.listings.some((l) => l.starter) ? 'Open "Cars for sale". The good first car is marked.' : 'Open "Cars for sale" and pick one you can afford.',
      'Look it over first. Everything you find is a reason to pay less.',
      `${PRESS} your car to work on it.`,
      `${PRESS} your car, then "Sell it".`,
      g.visits.length ? `Somebody is here about it. ${PRESS} the price on your car.` : 'End the day. Buyers turn up in the morning.',
    ][f.now];
    return h('div.first', { role: 'status' }, h('h3', 'Your first flip'), h('ol', STEPS.map((s, i) => h('li', { value: i + 1, className: i === f.now ? 'next' : f.done[i] ? 'done' : '' }, h('span', s), i === f.now ? h('small', how) : ''))));
  },
  // One thing at a time in the yard: news first, then the list, then what to do with your first profit.
  yardHelp() {
    const g = this.g;
    if (g.rival.eye && !g.tips.rival) return this.tip('rival', 'Someone opened a lot across the road. Rico Valdane buys from the same paper as you. The car Rico wants is marked, and it is gone tomorrow unless you buy it today.');
    if (g.orders.length && !g.tips.orders) return this.tip('orders', 'Somebody wants a particular car. Look at "Car orders": they say what has to be right, and they do not mind the rest.');
    const list = this.firstList(); if (list) return this.ui.append(list);
    if (g.stats.sold && !g.tips.notebook && Object.values(g.notes).some((n) => n.habits.length)) return this.tip('notebook', 'Every kind of car has its own usual faults. The ones you have proven are in "Notebook", and you will see them again beside the next car like it.');
    if (g.stats.sold === 1) return this.tip('tools', 'That was your first flip. Look at "Tools and space" next: a tool finds the expensive faults before you have paid for them.');
  },
  // Explain a yellow sticker when there is one to look at, and a pink one the same way.
  checkHelp(car, looking) {
    const g = this.g; $('.tip')?.remove();
    if (looking && !car.known.checks.length) return this.tip('view', `${PRESS} a label to check that part of the car. Every check costs the seller patience.`);
    if (car.known.proven.some((f) => !FAULTS[f].benign) && !g.tips.pink) return this.tip('pink', 'Pink is proof. When you talk money, they cannot wave it away.');
    if (suspicions(car).length) return this.tip('yellow', 'Yellow is a suspicion: one sign with more than one possible cause. Checking somewhere else can settle it.');
  },
};
