// Playtest helpers. Load in the dev server with import("/tools/dev-drive.js").
window.confirm = () => true;
const W = (ms) => new Promise((r) => setTimeout(r, ms));
window.T = {
  click(t, s = 'button') { const e = [...document.querySelectorAll(s)].find((x) => x.textContent.includes(t)); if (!e) throw new Error('no ' + t); e.click(); }, wait: W, idle: async () => { while (game.busy) await W(60); },
  async start(pick = 0) { T.click(document.querySelector('#title') ? 'New garage' : 'x'); await W(900); const l = [...game.g.listings].sort((a, b) => a.ask - b.ask)[pick]; return l; },
  async buy(l, checks = []) { game.visit(l); await W(900); await T.idle(); for (const c of checks) { game.check(c); await W(100); await T.idle(); } T.click('Talk money'); await W(400); game.offer = game.H.theirs; game.move('offer'); await W(400); await T.idle(); T.click('Drive it home'); await W(1200); await T.idle(); await W(500); },
  // Drag a tool over everything the camera can see.
  async sweep(rows = 9, steps = 26, hold = 34) {
    const el = document.querySelector('#view'), v = new (game.ring.position.constructor)(), b = [1e9, 1e9, -1e9, -1e9], i = game.cv.info; el.setPointerCapture = () => {};
    for (const x of [i.rear, i.front]) for (const y of [0, i.height]) for (const z of [-i.width / 2, i.width / 2]) { v.set(x, y, z); game.cv.root.localToWorld(v).project(game.stage.camera); const X = (v.x * .5 + .5) * innerWidth, Y = (-v.y * .5 + .5) * innerHeight; b[0] = Math.min(b[0], X); b[1] = Math.min(b[1], Y); b[2] = Math.max(b[2], X); b[3] = Math.max(b[3], Y); }
    const ev = (t, x, y) => el.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerId: 7, button: 0, bubbles: true, pointerType: 'mouse' }));
    for (let r = 0; r < rows; r++) { const y = b[1] + (b[3] - b[1]) * (r + .5) / rows; let down = false; for (let s = 0; s <= steps; s++) { const x = b[0] + (b[2] - b[0]) * (r % 2 ? 1 - s / steps : s / steps); ev('pointermove', x, y); if (!down && game.hit()) { ev('pointerdown', x, y); down = true; } await W(hold); } ev('pointerup', b[0], y); await W(20); if (game.tool == null) break; }
    return JSON.stringify(Object.fromEntries(Object.entries(game.cv.surface.measure(game.current)).map(([k, x]) => [k, +(+x).toFixed?.(3)])));
  },
};
// A hidden page gets almost no animation frames, so run the game from a timer while testing.
game.stage.renderer.setAnimationLoop(null);
setInterval(() => game.stage.frame(), 30);
// Random play through the real interface at about 6x speed. Reports errors and anything that gets stuck.
T.monkey = async (seconds = 30, seed = 1) => {
  if (!T.fast) { T.fast = true; const st = window.setTimeout.bind(window); T.real = (ms) => new Promise((r) => st(r, ms)); window.setTimeout = (f, ms = 0, ...a) => st(f, ms / 6, ...a); game.stage.clock.getDelta = () => 0.05; setInterval(() => game.stage.frame(), 8); T.errs = []; addEventListener('error', (e) => T.errs.push('ERR ' + e.message + ' ' + (e.error?.stack?.split('\n')[1] ?? ''))); addEventListener('unhandledrejection', (e) => T.errs.push('REJ ' + (e.reason?.stack ?? e.reason).split('\n').slice(0, 3).join(' '))); }
  let s = seed; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647), end = performance.now() + seconds * 1000, log = {}, trail = []; let stuck = 0, last = '';
  const el = document.querySelector('#view'); el.setPointerCapture = () => {};
  while (performance.now() < end) {
    if (game.busy) { stuck += 25; if (stuck > 6000) return JSON.stringify({ STUCK: true, trail: trail.slice(-12), errs: T.errs, mode: game.mode }); await T.real(25); continue; } stuck = 0;
    const sheet = document.querySelector('.sheet'), pool = [...(sheet ?? document).querySelectorAll('button')].filter((b) => !b.disabled && !/Start over|New garage|Sound|Scrap it|Menu/.test(b.textContent));
    if (!pool.length) { trail.push('NOBUTTONS ' + game.mode); await T.real(60); if (++log.none > 60) return JSON.stringify({ DEADEND: true, trail: trail.slice(-12) }); continue; }
    if (game.tool && rnd() < 0.5) { const ev = (t, x, y) => el.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerId: 3, button: 0, bubbles: true, pointerType: 'mouse' })); const x = innerWidth * (0.15 + rnd() * 0.45), y = innerHeight * (0.3 + rnd() * 0.35); ev('pointermove', x, y); ev('pointerdown', x, y); for (let i = 0; i < 14; i++) { ev('pointermove', x + i * 9 * (rnd() - 0.3), y + i * 3 * (rnd() - 0.5)); await T.real(12); } ev('pointerup', x, y); continue; }
    // Lean toward buttons that move the game along.
    const good = pool.filter((b) => b.classList.contains('go') || b.classList.contains('ad') || b.classList.contains('star') || /Meet|End the day|Work on it|Repair|auction|bidding|Next car/.test(b.textContent)), b = rnd() < 0.45 && good.length ? good[Math.floor(rnd() * good.length)] : pool[Math.floor(rnd() * pool.length)];
    const name = `${game.mode}: ${b.textContent.slice(0, 26)}`; trail.push(name); log[game.mode] = (log[game.mode] ?? 0) + 1; b.click(); await T.real(30);
    if (rnd() < 0.05) dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    const g = game.g; if ([g.cash, g.used, g.rep, ...g.cars.flatMap((c) => [c.paid, c.spent, c.hours, ...Object.values(c.body.metrics)])].some((v) => !Number.isFinite(v))) return JSON.stringify({ NAN: true, trail: trail.slice(-8) });
  }
  return JSON.stringify({ day: game.g.day, cash: Math.round(game.g.cash), sold: game.g.stats.sold, bays: game.g.bay, tools: game.g.tools.length, log, errs: [...new Set(T.errs)].slice(0, 6), tail: trail.slice(-4) });
};
// Every dent on every kind of car has to be somewhere the puller can touch.
T.dents = async (perCar = 12) => {
  const { createCar } = await import('/src/sim/car.js'), { makeRng } = await import('/src/sim/rng.js'), { MODELS } = await import('/src/sim/models.js'), { CarView } = await import('/src/render/carview.js'), out = {}, V = game.stage.camera.position.constructor, R = game.ray.constructor;
  for (const id of Object.keys(MODELS)) {
    let n = 0, bad = 0; const view = new CarView(game.stage); view.root.position.y = -50; const t0 = performance.now();
    for (let k = 0; k < perCar; k++) { const car = createCar(makeRng(k * 77 + 5), { model: id, id: `d${k}`, rough: 1 }); await view.set(car); view.root.updateMatrixWorld(true); for (const d of view.dents) { n++; const w = view.root.localToWorld(d.p.clone()), q = d.n.clone().normalize().transformDirection(view.root.matrixWorld), ray = new R(w.clone().addScaledVector(q, 0.6), q.clone().negate(), 0, 0.7), h = ray.intersectObject(view.body, true)[0]; if (!h?.object.userData.paint || h.point.distanceTo(w) > 0.08) bad++; } }
    view.root.removeFromParent(); out[id] = `${n} dents, ${bad} out of reach, ${Math.round((performance.now() - t0) / perCar)} ms a car`;
  }
  return JSON.stringify(out, null, 1);
};
// The test pane counts as a hidden tab, and the auction pauses in those.
Object.defineProperty(document, 'hidden', { get: () => false });
