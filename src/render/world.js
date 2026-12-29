import * as THREE from 'three';
import { model, texture } from './assets.js';

export const BAY_W = 3.7;
export const bayX = (i) => -BAY_W * 2 + BAY_W * (i + 0.5);
export const BAY_Z = -3.7;
export const lotSpot = (i) => ({ x: 10.9 + i * 2.95, z: 3.4, ry: Math.PI / 2 });

const GLO = ['#f2ff2e', '#ff4fa0', '#5dff8f', '#ff8a1f'];

export class World {
  constructor(stage) { this.stage = stage; this.places = {}; this.root = new THREE.Group(); stage.scene.add(this.root); }
  async load(name) {
    if (this.places[name]) return this.places[name];
    const [src, map, doors] = await Promise.all([model(name), texture(name), name === 'garage' ? texture('doors') : null]);
    const g = new THREE.Group(); g.add(src);
    src.traverse((o) => { if (o.isMesh) { const door = o.name.startsWith('door'); o.material = new THREE.MeshBasicMaterial({ map: door ? doors : map, side: door ? THREE.DoubleSide : THREE.FrontSide }); } });
    g.visible = false; this.root.add(g); this.places[name] = g;
    if (name === 'garage') { g.doors = [0, 1, 2, 3].map((i) => src.getObjectByName(`door${i}`)); this.dress(g); }
    if (name === 'lot') this.bunting(g, [[-8, 4.5, 6], [-2.5, 4.3, 6], [3, 4.4, 6], [8, 4.5, 6]]);
    return g;
  }
  // Day-glo pennants and the painted sign: the only loud things in a cold place.
  dress(g) {
    this.bunting(g, [[8.6, 4.3, 7.4], [15, 4.3, 7.4], [21.4, 4.3, 7.4]]); this.bunting(g, [[21.4, 4.3, 7.4], [21.4, 4.3, -1.2]]); this.bunting(g, [[8.6, 4.3, 7.4], [7.6, 4.5, 0]]);
    const c = document.createElement('canvas'); c.width = 512; c.height = 64; const x = c.getContext('2d');
    x.fillStyle = '#5b2a22'; x.fillRect(0, 0, 512, 64); x.fillStyle = '#7a3a2e'; for (let i = 0; i < 260; i++) x.fillRect(Math.random() * 512, Math.random() * 64, 3, 2);
    x.fillStyle = '#f2ff2e'; x.font = '46px "Bowlby One"'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('RUST TO RICHES', 256, 34);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(9.6, 1.2), new THREE.MeshBasicMaterial({ map: t })); sign.position.set(0, 3.87, 0.145); g.add(sign);
  }
  // Whose lot it is today. The board on the office roof is blank in the model.
  sign(text) {
    const g = this.places.lot; if (!g) return; let s = g.board;
    if (!s) { const c = document.createElement('canvas'); c.width = 320; c.height = 62; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; const m = new THREE.Mesh(new THREE.PlaneGeometry(3.72, 0.72), new THREE.MeshBasicMaterial({ map: t })); m.position.set(3.6, 3.44, -5.625); g.add(m); s = g.board = { c, t }; }
    const x = s.c.getContext('2d'), rico = text === 'VALDANE MOTORS'; x.fillStyle = rico ? '#4b2a66' : '#2a6f6d'; x.fillRect(0, 0, 320, 62); x.fillStyle = rico ? '#ff8a1f' : '#e6efec'; let px = 40; do { x.font = `${px--}px "Bowlby One"`; } while (x.measureText(text).width > 296); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 160, 34); s.t.needsUpdate = true;
  }
  bunting(g, pts) {
    const pos = [], col = [], cl = new THREE.Color(), cord = []; let k = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const a = new THREE.Vector3(...pts[i]), b = new THREE.Vector3(...pts[i + 1]), n = Math.round(a.distanceTo(b) / 0.42), at = (t) => a.clone().lerp(b, t).add(new THREE.Vector3(0, -Math.sin(t * Math.PI) * 0.55, 0));
      for (let j = 0; j < n; j++) { const p = at((j + 0.12) / n), q = at((j + 0.88) / n), m = p.clone().lerp(q, 0.5).add(new THREE.Vector3(0, -0.36, 0)); pos.push(...p, ...m, ...q); cl.set(GLO[k++ % 4]); for (let v = 0; v < 3; v++) col.push(cl.r, cl.g, cl.b); }
      for (let j = 0; j <= 16; j++) { cord.push(...at(j / 16)); if (j && j < 16) cord.push(...at(j / 16)); }
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide })), rest = Float32Array.from(pos); g.add(mesh);
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(cord, 3)); g.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: '#dbe6e4' })));
    this.stage.updaters.add((dt, t) => { if (!g.visible) return; const p = geo.attributes.position; for (let i = 1; i < p.count; i += 3) { const f = Math.sin(t * 3.2 + i * 0.9) * 0.09 + Math.sin(t * 5.1 + i * 0.37) * 0.04; p.setZ(i, rest[i * 3 + 2] + f); p.setX(i, rest[i * 3] + f * 0.4); } p.needsUpdate = true; });
  }
  async show(name) { const g = await this.load(name); for (const [k, p] of Object.entries(this.places)) p.visible = k === name; this.name = name; return g; }
  setBays(n) { this.places.garage?.doors.forEach((d, i) => { if (d) d.visible = i >= n; }); }
}
