import * as THREE from 'three';
import INFO from './cars.json';
import { model, texture } from './assets.js';
import { buildLayout, Surface, W, H } from '../surface/surface.js';
import { makeRng } from '../sim/rng.js';

const layouts = new Map();
const V = (a) => new THREE.Vector3(...a);
export const carInfo = (id) => INFO[id];

// The baked shading is almost black exactly where no camera angle can see the paint, so it doubles as a map of what can be reached.
function reach(layout, img) {
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, W, H); const px = x.getImageData(0, 0, W, H).data;
  const open = new Uint8Array(W * H); let n = 0; for (const v of layout.valid) if (px[v * 4] > 140) { open[v] = 1; n++; } layout.open = open; layout.openCount = n;
}
async function prepare(id) {
  if (layouts.has(id)) return layouts.get(id);
  const p = (async () => {
    const [src, ao] = await Promise.all([model(id), texture(id + '_ao', { color: false })]);
    src.updateMatrixWorld(true); const tris = [], parts = [], names = [];
    src.traverse((o) => {
      if (!o.isMesh) return;
      // Rest position in car space, so dents and rust line up on doors that swing.
      const g = o.geometry, n = g.attributes.position.count, rest = new Float32Array(n * 3), v = new THREE.Vector3(); for (let i = 0; i < n; i++) { v.fromBufferAttribute(g.attributes.position, i).applyMatrix4(o.matrixWorld); rest.set([v.x, v.y, v.z], i * 3); } g.setAttribute('aRest', new THREE.BufferAttribute(rest, 3));
      if (!o.material.name.startsWith('paint')) return;
      let top = o; while (top.parent && top.parent !== src) top = top.parent; let k = names.indexOf(top.name); if (k < 0) k = names.push(top.name) - 1;
      const nm = new THREE.Vector3(), idx = g.index, uv = g.attributes.uv; for (let i = 0; i < idx.count; i++) { const j = idx.getX(i); nm.fromBufferAttribute(g.attributes.normal, j).transformDirection(o.matrixWorld); tris.push(rest[j * 3], rest[j * 3 + 1], rest[j * 3 + 2], nm.x, nm.y, nm.z, uv.getX(j), uv.getY(j)); if (i % 3 === 2) parts.push(k); }
    });
    const layout = buildLayout(Float32Array.from(tris), Uint8Array.from(parts), names); reach(layout, ao.image); return { src, ao, layout };
  })();
  layouts.set(id, p); return p;
}
// Surface numbers for a car nobody is looking at yet.
export async function measureCar(car) { const { layout } = await prepare(car.model); const s = new Surface(layout); if (!(car.body.map && s.decode(car.body.map))) s.generate(car, INFO[car.model]); return s; }

const PAINT_GLSL = `
  uniform sampler2D uSurf, uAO; uniform vec3 uOrig, uOdd, uNew; uniform vec4 uDent[6]; uniform float uWet;
  varying vec3 vRest; float gRough, gMetal;
  float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }`;
const PAINT_MAIN = `
  vec2 cell = floor(vMapUv * vec2(${W}.0, ${H}.0)); vec4 s = texture2D(uSurf, vMapUv); float n = h21(cell), n2 = h21(floor(cell / 3.0) + 7.0);
  int type = int(s.g * 255.0 / 40.0 + 0.5); float rust = s.r * 255.0; vec3 c; gRough = 0.32; gMetal = 0.0;
  if (type == 0) { c = mix(vec3(0.36, 0.40, 0.42), vec3(0.55, 0.60, 0.62), n * 0.6 + 0.2 * sin(cell.x * 0.9 + n2 * 3.0)); gRough = 0.38; gMetal = 0.75; }
  else if (type == 1) { c = mix(vec3(0.20, 0.052, 0.035), vec3(0.24, 0.066, 0.045), n); gRough = 0.95; }
  else if (type == 3) { c = uOdd; }
  else if (type == 4 || type == 5) { c = uNew; gRough = 0.24; }
  else if (type == 6) { c = uOrig * (0.93 + 0.05 * n); gRough = 0.55 + 0.2 * n; }
  else { c = uOrig; gRough = 0.34 + 0.1 * n2; }
  bool hidden = type >= 4;
  if (!hidden && rust > 46.0) {
    float d = clamp((rust - 46.0) / 190.0 + (n - 0.5) * 0.42, 0.0, 1.0);
    vec3 r1 = vec3(0.50, 0.17, 0.045), r2 = vec3(0.33, 0.095, 0.03), r3 = vec3(0.155, 0.045, 0.022), r4 = vec3(0.05, 0.020, 0.014);
    c = d < 0.28 ? r1 : d < 0.55 ? r2 : d < 0.84 ? r3 : r4; if (rust < 78.0 && n > 0.62) c = mix(c, uOrig, 0.45); gRough = 1.0; gMetal = 0.0;
  } else if (!hidden && rust > 14.0) { c = mix(c, vec3(0.36, 0.17, 0.08), (rust - 14.0) / 32.0 * 0.5 * step(0.4, n)); gRough = 0.6; }
  else if (hidden && type != 4 && rust > 46.0) { c *= 0.985 + 0.03 * n; gRough += 0.12 * n2; }
  float dirt = s.b; c = mix(c, vec3(0.20, 0.185, 0.15) * (0.8 + 0.4 * n), clamp(dirt * 1.05 - 0.06 + (n - 0.5) * 0.12 * step(0.05, dirt), 0.0, 0.86)); gRough = mix(gRough, 1.0, min(1.0, dirt * 1.6)); gMetal *= 1.0 - dirt;
  float ao = texture2D(uAO, vMapUv).r; diffuseColor.rgb = c * mix(0.18, 1.0, ao); gRough = mix(gRough, 0.12, uWet * 0.6);`;

function paintMaterial(ao) {
  const m = new THREE.MeshStandardMaterial({ color: '#ffffff', map: ao, roughness: 1, metalness: 1 });
  m.uniforms = { uSurf: { value: null }, uAO: { value: ao }, uOrig: { value: new THREE.Color() }, uOdd: { value: new THREE.Color() }, uNew: { value: new THREE.Color() }, uDent: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -9, 0, 0)) }, uWet: { value: 0 } };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, m.uniforms);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aRest; varying vec3 vRest;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = aRest;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + PAINT_GLSL).replace('#include <map_fragment>', PAINT_MAIN)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gRough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = gMetal;')
      .replace('#include <normal_fragment_maps>', `for (int i = 0; i < 6; i++) { if (uDent[i].w <= 0.0) continue; vec3 q = floor(vRest * 48.0 + 0.5) / 48.0 - uDent[i].xyz; float e = length(q) / uDent[i].w; if (e < 1.0) { float k = sin(e * 3.14159) * 1.15; normal = normalize(normal + (viewMatrix * vec4(normalize(q + 1e-4), 0.0)).xyz * -k); diffuseColor.rgb *= 1.0 - 0.32 * (1.0 - e) - 0.10 * step(0.8, e); } }`);
  };
  return m;
}

const PUFF = (() => { const c = document.createElement('canvas'); c.width = c.height = 16; const x = c.getContext('2d'); for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) { const d = Math.hypot(i - 7.5, j - 7.5); if (d < 7.6 - ((i * 7 + j * 13) % 5) * 0.35) { x.fillStyle = `rgba(255,255,255,${d < 5 ? 1 : 0.6})`; x.fillRect(i, j, 1, 1); } } const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; })();
export class Smoke {
  constructor(parent, n = 46) { this.p = Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PUFF, transparent: true, depthWrite: false, opacity: 0 })); s.visible = false; s.life = 0; parent.add(s); return s; }); this.i = 0; }
  puff(at, vel, color, size = 0.18, life = 1.6, alpha = 0.6) { const s = this.p[this.i++ % this.p.length]; s.position.copy(at); s.vel = vel; s.life = s.max = life; s.size = size; s.alpha = alpha; s.material.color.set(color); s.visible = true; }
  update(dt) { for (const s of this.p) { if (!s.visible) continue; s.life -= dt; if (s.life <= 0) { s.visible = false; continue; } const k = 1 - s.life / s.max; s.position.addScaledVector(s.vel, dt); s.vel.multiplyScalar(1 - dt * 0.9); s.vel.y += dt * 0.22; s.scale.setScalar(s.size * (1 + k * 3.4)); s.material.opacity = Math.round((1 - k) * s.alpha * 6) / 6; } }
}

export class CarView {
  constructor(stage) { this.stage = stage; this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); stage.scene.add(this.root); this.smoke = new Smoke(this.root); this.open = {}; this.goal = {}; this.wheels = []; this.running = 0; this.engine = {}; this.t = Math.random() * 9; this.spin = 0; this.tilt = { x: 0, z: 0, y: 0 }; this.tick = (dt) => this.update(dt); stage.updaters.add(this.tick); }
  async set(car) {
    this.car = car; const { src, ao, layout } = await prepare(car.model); if (this.car !== car) return this; this.rest = src; const info = this.info = INFO[car.model];
    this.body.clear(); this.wheels = []; this.parts = {}; const g = src.clone(true); this.body.add(g);
    this.surface = new Surface(layout); if (!(car.body.map && this.surface.decode(car.body.map))) this.surface.generate(car, info);
    this.tex = new THREE.DataTexture(this.surface.data, W, H, THREE.RGBAFormat); this.tex.magFilter = this.tex.minFilter = THREE.NearestFilter; this.tex.needsUpdate = true; this.seen = this.surface.version;
    this.paint = paintMaterial(ao); this.paint.uniforms.uSurf.value = this.tex; this.colors(); this.placeDents();
    const glass = new THREE.MeshStandardMaterial({ color: '#16323a', roughness: 0.08, metalness: 0, transparent: true, opacity: 0.62, envMapIntensity: 1.6 });
    g.traverse((o) => { if (!o.isMesh) return; const n = o.material.name.split('.')[0]; o.castShadow = n !== 'glass'; if (n === 'paint') { o.material = this.paint; o.userData.paint = true; } else if (n === 'glass') { o.material = glass; o.renderOrder = 2; } else { o.material = o.material.clone(); o.material.name = n; if (n === 'lamp' || n === 'tail') { o.material.emissive.set(n === 'lamp' ? '#fff6cf' : '#ff2a1a'); o.material.emissiveIntensity = 0; this[n + 's'] = [...(this[n + 's']?.filter((m) => m.car === car) ?? []), Object.assign(o.material, { car })]; } } });
    for (const c of g.children) { this.parts[c.name] = c; if (c.name.startsWith('wheel')) { this.wheels.push(c); c.rotation.order = 'YXZ'; } }
    this.open = {}; this.goal = {}; this.apply(); return this;
  }
  colors() { const u = this.paint.uniforms, c = this.car; u.uOrig.value.set(c.color); u.uNew.value.set(c.body.paint ?? c.color); const o = new THREE.Color(c.body.mismatchHex ?? c.color); if (!c.body.mismatchHex) { const h = {}; o.getHSL(h); o.setHSL((h.h + 0.018) % 1, h.s * 0.72, Math.min(0.92, h.l * 1.16 + 0.03)); } u.uOdd.value.copy(o); }
  // Dents go where cars actually get hit: outward-facing side metal between the wheels and the belt line.
  // They also have to be where the puller can touch them, not behind a bumper or the grille.
  placeDents() {
    const at = new THREE.Vector3(), out = new THREE.Vector3(), ray = new THREE.Raycaster(); ray.far = 0.7;
    const pull = (v) => {
      if (this.surface.layout.open && !this.surface.layout.open[v]) return false;
      at.fromArray(this.surface.layout.pos, v * 3); out.fromArray(this.surface.layout.nrm, v * 3).normalize(); ray.set(at.clone().addScaledVector(out, 0.6), out.clone().negate());
      const h = ray.intersectObject(this.rest, true)[0]; return Boolean(h) && h.object.material.name.startsWith('paint') && h.point.distanceTo(at) < 0.05;
    };
    const { pos, nrm, valid } = this.surface.layout, i = this.info; this.dents = this.car.body.dents.map((d) => { const r = makeRng(d.seed); let v = valid[0]; for (let k = 0; k < 900; k++) { v = valid[r.int(0, valid.length - 1)]; const y = pos[v * 3 + 1]; if (Math.abs(nrm[v * 3 + 1]) < 0.4 && y > i.sill + 0.2 && y < i.height * 0.62 && Math.hypot(pos[v * 3] - i.axF, y - i.r) > i.arch + 0.1 && Math.hypot(pos[v * 3] - i.axR, y - i.r) > i.arch + 0.1 && pull(v)) break; } return { ref: d, p: new THREE.Vector3(pos[v * 3], pos[v * 3 + 1], pos[v * 3 + 2]), n: new THREE.Vector3(nrm[v * 3], nrm[v * 3 + 1], nrm[v * 3 + 2]) }; }); this.syncDents();
  }
  syncDents() { this.paint.uniforms.uDent.value.forEach((u, k) => { const d = this.dents[k]; if (d) u.set(d.p.x, d.p.y, d.p.z, d.ref.size * (1 - d.ref.out)); else u.set(0, -9, 0, 0); }); }
  sync() { if (this.surface && this.seen !== this.surface.version) { this.tex.needsUpdate = true; this.seen = this.surface.version; } }
  save() { const c = this.car; c.body.metrics = this.surface.measure(c); c.body.map = this.surface.encode(); }
  setOpen(part, on) { this.goal[part] = on ? 1 : 0; }
  openAll(on, parts = ['hood', 'trunk', 'doorFL', 'doorFR', 'doorRL', 'doorRR']) { for (const p of parts) this.goal[p] = on ? 1 : 0; }
  lid(on) { this.setOpen(this.info.engineLid, on); }
  lights(on) { for (const m of this.lamps ?? []) m.emissiveIntensity = on ? 1.4 : 0; for (const m of this.tails ?? []) m.emissiveIntensity = on ? 0.7 : 0; }
  apply() { for (const [n, p] of Object.entries(this.parts ?? {})) { const k = this.open[n] ?? 0; if (n === 'hood') p.rotation.z = k * 1.02; else if (n === 'trunk') p.rotation.z = -k * 1.05; else if (/^door.L/.test(n)) p.rotation.y = -k * 1.05; else if (/^door.R/.test(n)) p.rotation.y = k * 1.05; } }
  spot(name) { const v = V(this.info.spots[name] ?? this.info.spots.body); return this.root.localToWorld(v); }
  // engine: { smoke: 'white'|'blue'|'black'|'none', shake, knock, rev }
  start(e = {}) { this.running = 1; this.engine = { shake: 0.4, rate: 7, ...e }; }
  stop() { this.running = 0; }
  update(dt) {
    if (!this.info || !this.root.visible) return; this.t += dt; const t = this.t; let moved = false;
    for (const k in this.goal) { const a = this.open[k] ?? 0, b = this.goal[k]; if (Math.abs(a - b) > 0.002) { this.open[k] = a + (b - a) * Math.min(1, dt * 7); moved = true; } } if (moved) this.apply();
    const e = this.engine, on = this.running, s = on ? (e.shake ?? 0.4) * 0.006 : 0, rough = e.rough ? (Math.sin(t * 11) + Math.sin(t * 17.3) > 1.1 ? 3.2 : 0.8) : 1;
    this.body.position.set(0, Math.sin(t * 61) * s * rough + (this.tilt.y || 0), Math.sin(t * 47) * s * 0.6 * rough); this.body.rotation.set(this.tilt.x + Math.sin(t * 53) * s * 0.7 * rough, 0, this.tilt.z);
    for (const w of this.wheels) { if (this.spin) w.rotation.z -= this.spin * dt; w.position.y = this.info.r - this.body.position.y; }
    if (on) { this.puffAt = (this.puffAt ?? 0) - dt * (e.rev ?? 1); if (this.puffAt <= 0) { const C = { white: ['#f4fbfb', 0.24, 2.4, 0.85, 0.05], blue: ['#7fa0d8', 0.2, 2.0, 0.8, 0.06], black: ['#22262a', 0.2, 1.8, 0.85, 0.06], none: ['#d5dfe0', 0.08, 0.7, 0.28, 0.16] }[e.smoke ?? 'none']; this.puffAt = C[4]; const p = V(this.info.spots.exhaust); p.x -= 0.05; const q = () => Math.random() - 0.5; this.smoke.puff(p, new THREE.Vector3(-0.9 - Math.random() * 0.5 - (this.wind ?? 0), 0.12 + q() * 0.2, q() * 0.3), C[0], C[1], C[2], C[3]); } }
    this.smoke.update(dt); this.sync();
  }
  dispose() { this.stage.updaters.delete(this.tick); this.root.removeFromParent(); }
}
