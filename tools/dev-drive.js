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
