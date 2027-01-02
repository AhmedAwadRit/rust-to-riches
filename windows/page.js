// Rub the rust off the car. Both pictures come from the game, taken from one spot: as it was found, and with the body done.
// The two prices are what the game's own rules say about this car (1977 Magpie, 80,634 miles, garage number 41).
const FOUND = 2650, DONE = 7500, ENOUGH = 0.9;
const box = document.getElementById('car'), work = document.getElementById('work'), price = document.getElementById('price'), say = document.getElementById('say'), finish = document.getElementById('finish');
const still = matchMedia('(prefers-reduced-motion: reduce)');
const W = 1920, H = 1080, GRID = 96;
const done = new Image(), mask = document.createElement('canvas'), brush = document.createElement('canvas');
let ctx, m, last = null, shown = FOUND, want = FOUND, ended = false, begun = false, dirty = false, ticking = false, todo = null, all = 1;

const load = (img, src) => new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = src; });

// A rag, not a circle: soft in the middle, torn at the rim.
function makeBrush() {
  const s = brush.width = brush.height = 240, b = brush.getContext('2d');
  for (let i = 0; i < 130; i++) {
    const a = i * 2.4, r = Math.sqrt(i / 130) * s * 0.36, x = s / 2 + Math.cos(a) * r, y = s / 2 + Math.sin(a) * r, q = s * (0.06 + 0.07 * ((i * 7919) % 97) / 97);
    const g = b.createRadialGradient(x, y, 0, x, y, q);
    g.addColorStop(0, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    b.fillStyle = g; b.fillRect(x - q, y - q, q * 2, q * 2);
  }
}

// Where the two pictures differ is where there is work to do.
function findWork(found) {
  const gh = Math.round(GRID * H / W), read = (img) => { const c = document.createElement('canvas'); c.width = GRID; c.height = gh; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, GRID, gh); return x.getImageData(0, 0, GRID, gh).data; };
  const a = read(found), b = read(done); todo = new Float32Array(GRID * gh); all = 0;
  for (let i = 0; i < todo.length; i++) {
    const d = Math.abs(a[i * 4] - b[i * 4]) + Math.abs(a[i * 4 + 1] - b[i * 4 + 1]) + Math.abs(a[i * 4 + 2] - b[i * 4 + 2]);
    todo[i] = d > 36 ? d : 0; all += todo[i];
  }
}

function share() {
  const gh = todo.length / GRID, c = share.c ??= Object.assign(document.createElement('canvas'), { width: GRID, height: gh }), x = share.x ??= c.getContext('2d', { willReadFrequently: true });
  x.clearRect(0, 0, GRID, gh); x.drawImage(mask, 0, 0, GRID, gh);
  const d = x.getImageData(0, 0, GRID, gh).data; let sum = 0;
  for (let i = 0; i < todo.length; i++) sum += todo[i] * Math.min(1, d[i * 4 + 3] / 200);
  return sum / all;
}

// The screen shows a part of the picture (object-fit: cover), so ask the browser's own numbers where the pointer is on it.
function onPicture(e) {
  const r = box.getBoundingClientRect(), k = Math.max(r.width / W, r.height / H), p = getComputedStyle(work).objectPosition.split(' ').map((v) => parseFloat(v) / 100);
  return { x: (e.clientX - r.left - (r.width - W * k) * p[0]) / k, y: (e.clientY - r.top - (r.height - H * k) * p[1]) / k, k };
}

function rub(p) {
  if (!begun) { begun = true; say.textContent = 'That is what it would fetch with this much done.'; }
  const from = last ?? p, d = Math.hypot(p.x - from.x, p.y - from.y), size = Math.max(230, 120 / p.k), n = Math.max(1, Math.ceil(d / (size * 0.16)));
  for (let i = 1; i <= n; i++) {
    const x = from.x + (p.x - from.x) * i / n, y = from.y + (p.y - from.y) * i / n;
    m.save(); m.translate(x, y); m.rotate((x + y) * 0.013); m.drawImage(brush, -size / 2, -size / 2, size, size); m.restore();
  }
  last = p; dirty = true; tick();
}

function tick() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }

function frame() {
  ticking = false;
  if (dirty) {
    dirty = false;
    ctx.globalCompositeOperation = 'copy'; ctx.drawImage(mask, 0, 0);
    ctx.globalCompositeOperation = 'source-in'; ctx.drawImage(done, 0, 0, W, H);
    const s = share();
    want = s >= ENOUGH ? DONE : FOUND + (DONE - FOUND) * (s / ENOUGH);
    if (s >= ENOUGH && !ended) end();
  }
  shown += (want - shown) * (still.matches ? 1 : 0.2);
  if (Math.abs(want - shown) < 12) shown = want; else tick();
  price.textContent = '$' + (Math.round(shown / 50) * 50).toLocaleString('en-US');
}

function end() {
  ended = true; finish.hidden = true;
  say.textContent = 'And that is only the outside. The engine still takes $2,500 off, if they find out.';
  m.globalAlpha = still.matches ? 1 : 0.12; m.fillStyle = '#fff';
  const fill = () => { m.fillRect(0, 0, W, H); dirty = true; tick(); if ((fill.n = (fill.n ?? 0) + 1) < 40 && !still.matches) requestAnimationFrame(fill); };
  fill();
}

// For everybody who cannot or does not want to rub: the same thing, from nose to tail.
function finishIt() {
  if (still.matches) return end();
  const since = performance.now(); let t = 0; last = null; finish.hidden = true;
  const at = (t) => ({ x: 480 + 1060 * t, y: 610 + 220 * Math.sin(t * 34), k: 1 });
  const go = () => { const to = Math.min(1, (performance.now() - since) / 2200); while (t < to) { t = Math.min(to, t + 0.012); rub(at(t)); } if (t < 1) requestAnimationFrame(go); else if (!ended) end(); };
  go();
}

(async () => {
  const found = box.querySelector('img');
  await Promise.all([load(done, 'finished.webp'), found.decode()]);
  for (const c of [work, mask]) { c.width = W; c.height = H; }
  ctx = work.getContext('2d'); m = mask.getContext('2d'); makeBrush(); findWork(found); finish.hidden = false; box.classList.add('ready');
  // A mouse rubs as soon as it moves over the car. A finger has to move sideways; up and down still scrolls the page.
  box.addEventListener('pointermove', (e) => { if (!ended) for (const q of e.getCoalescedEvents?.() ?? [e]) rub(onPicture(q)); });
  box.addEventListener('pointerleave', () => { last = null; }); box.addEventListener('pointerup', (e) => { if (e.pointerType !== 'mouse') last = null; }); box.addEventListener('pointercancel', () => { last = null; });
  finish.addEventListener('click', finishIt);
})().catch(() => {});
