import * as THREE from 'three';
import { model } from './assets.js';

const SKIN = ['#e7b594', '#c98d63', '#8f5b3c', '#5f3b28', '#d9a27c', '#f0c9ac'], HAIR = ['#241a18', '#4a2e1f', '#8a5a2e', '#b9b4ab', '#1b1b22', '#6b2f22'], LEGS = ['#33475a', '#2b3338', '#5a5a4c', '#46566a'];
const hash = (s) => [...s].reduce((h, c) => (Math.imul(h, 31) + c.charCodeAt(0)) >>> 0, 7);

// A 16 x 16 face, redrawn when the mood changes.
function face(skin, mood, blink) {
  const c = document.createElement('canvas'); c.width = c.height = 16; const x = c.getContext('2d'), p = (i, j, w = 1, h = 1, f = '#231512') => { x.fillStyle = f; x.fillRect(i, j, w, h); };
  p(0, 0, 16, 16, skin); if (blink) { p(3, 7, 3, 1); p(10, 7, 3, 1); } else { p(3, 5, 3, 3, '#f7f4ec'); p(10, 5, 3, 3, '#f7f4ec'); p(4, 6, 2, 2); p(10, 6, 2, 2); }
  const br = { happy: [3, 3], neutral: [4, 4], annoyed: [3, 4], angry: [2, 5], shocked: [2, 2] }[mood] ?? [4, 4]; p(3, br[0], 2, 1); p(5, br[1], 1, 1); p(11, br[0], 2, 1); p(10, br[1], 1, 1);
  if (mood === 'happy') { p(5, 12, 6, 1); p(4, 11, 1, 1); p(11, 11, 1, 1); } else if (mood === 'annoyed') { p(5, 12, 6, 1); } else if (mood === 'angry') { p(5, 12, 6, 1); p(4, 13, 1, 1); p(11, 13, 1, 1); } else if (mood === 'shocked') { p(6, 11, 4, 3); } else { p(5, 12, 5, 1); }
  const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.colorSpace = THREE.SRGBColorSpace; return t;
}
const POSE = { // [upper arm x, upper arm z, lower arm x] per side, torso lean, head x, head z
  neutral: { L: [0.05, -0.08, -0.15], R: [0.05, 0.08, -0.15], lean: 0, nod: 0, tip: 0 }, crossed: { L: [-0.75, 0.42, -1.45], R: [-0.7, -0.42, -1.5], lean: -0.05, nod: 0.05, tip: 0 },
  open: { L: [-0.55, -0.5, -0.7], R: [-0.55, 0.5, -0.7], lean: 0.05, nod: -0.05, tip: 0.1 }, point: { L: [0.05, -0.08, -0.15], R: [-1.35, 0.1, -0.1], lean: 0.1, nod: 0.08, tip: 0 }, think: { L: [-0.5, 0.3, -1.3], R: [-0.75, -0.25, -2.0], lean: 0, nod: 0.18, tip: 0.14 }, bid: { L: [0.05, -0.08, -0.15], R: [-2.85, 0.14, -0.12], lean: 0, nod: -0.06, tip: 0 }, shake: { L: [0, -0.1, -0.2], R: [-1.25, 0.05, -0.25], lean: 0.08, nod: 0, tip: 0 },
};
export class Person {
  constructor(stage) { this.stage = stage; this.root = new THREE.Group(); stage.scene.add(this.root); this.root.visible = false; this.t = 0; this.talk = 0; this.cur = { ...structuredClone(POSE.neutral) }; this.goal = POSE.neutral; this.mood = 'neutral'; this.walk = null; stage.updaters.add((dt) => this.update(dt)); }
  async set(name, look) {
    const src = await model('person'), g = src.clone(true); this.root.clear(); this.root.add(g); const h = hash(name), skin = SKIN[h % SKIN.length], col = { skin, hair: HAIR[(h >>> 3) % HAIR.length], legs: LEGS[(h >>> 5) % LEGS.length], top: look.top, cap: ['#2f6f86', '#a8413d', '#d8b23a'][h % 3], bag: '#6a4a3a' };
    this.p = {}; g.traverse((o) => { if (!o.isMesh) return; const m = o.material.name.split('.')[0]; o.material = new THREE.MeshStandardMaterial({ color: col[m] ?? '#888', roughness: 0.95, flatShading: true }); o.castShadow = true; }); for (const c of g.children) this.p[c.name] = c;
    for (const k of ['short', 'bun', 'slick', 'cap']) this.p['hair_' + k].visible = k === look.hair; this.p.bag.visible = Boolean(look.bag);
    // hang limbs off each other
    const hang = (c, p) => { this.p[p].updateMatrixWorld(); this.p[p].attach(this.p[c]); }; g.updateMatrixWorld(true); for (const s of 'LR') { hang('armL' + s, 'armU' + s); hang('armU' + s, 'torso'); hang('legL' + s, 'legU' + s); } hang('head', 'torso'); for (const k of ['short', 'bun', 'slick', 'cap']) hang('hair_' + k, 'head'); hang('bag', 'torso');
    this.faces = {}; this.skin = skin; this.plate = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.225), new THREE.MeshStandardMaterial({ roughness: 0.95 })); this.plate.position.set(0, 0.185, 0.1305); this.p.head.add(this.plate); this.setMood('neutral'); this.root.visible = true; return this;
  }
  setMood(m) { this.mood = m; this.drawFace(false); }
  drawFace(blink) { const k = this.mood + blink; this.faces[k] ??= face(this.skin, this.mood, blink); this.plate.material.map = this.faces[k]; this.plate.material.needsUpdate = true; }
  pose(name) { this.goal = POSE[name] ?? POSE.neutral; }
  say(sec = 1.4) { this.talk = sec; }
  hide() { this.root.visible = false; }
  headPoint() { return this.root.localToWorld(new THREE.Vector3(0, 1.95, 0)); }
  update(dt) {
    if (!this.root.visible || !this.p) return; this.t += dt; this.talk = Math.max(0, this.talk - dt); const c = this.cur, g = this.goal, k = Math.min(1, dt * 8), L = (a, b) => a + (b - a) * k; for (const s of 'LR') c[s] = c[s].map((v, i) => L(v, g[s][i])); for (const q of ['lean', 'nod', 'tip']) c[q] = L(c[q], g[q]);
    const b = Math.sin(this.t * 1.7), tk = this.talk > 0 ? Math.sin(this.t * 13) * 0.05 : 0, P = this.p; P.torso.rotation.set(c.lean + b * 0.012, b * 0.02, 0); P.head.rotation.set(c.nod + tk, 0, c.tip); for (const s of 'LR') { P['armU' + s].rotation.set(c[s][0] + tk, 0, c[s][1]); P['armL' + s].rotation.set(c[s][2], 0, 0); }
    const w = this.walk; let sw = 0; if (w) { const d = w.to.clone().sub(this.root.position), l = d.length(); if (l < 0.05) { this.walk = null; w.done?.(); } else { this.root.position.addScaledVector(d, Math.min(1, (dt * w.speed) / l)); this.root.rotation.y = Math.atan2(d.x, d.z); sw = Math.sin(this.t * 9) * 0.55; } } P.legUL.rotation.x = sw; P.legUR.rotation.x = -sw; P.legLL.rotation.x = Math.max(0, -sw) * 0.9; P.legLR.rotation.x = Math.max(0, sw) * 0.9;
    this.blink = (this.blink ?? 2) - dt; if (this.blink < 0) { this.blink = 2 + Math.random() * 3; this.drawFace(true); setTimeout(() => this.plate && this.drawFace(false), 110); }
  }
  walkTo(x, z, speed = 1.5) { return new Promise((r) => { this.walk = { to: new THREE.Vector3(x, 0, z), speed, done: r }; }); }
}
