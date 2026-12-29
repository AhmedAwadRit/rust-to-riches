import * as THREE from 'three';
// One camera on a boom. Everything eases toward a goal; dragging moves the goal.
export class Rig {
  constructor(stage) {
    this.stage = stage; this.cur = { x: 0, y: 1, z: 0, az: 0.5, el: 0.25, d: 12 }; this.goal = { ...this.cur }; this.free = false; this.limits = { el: [0.02, 1.2], d: [2.2, 11] }; this.speed = 3.4; this.shake = 0; this.shift = 0; this.shiftY = 0;
    stage.updaters.add((dt, t) => this.update(dt, t));
  }
  to(o, snap = false) { Object.assign(this.goal, o); if (o.az != null) { const two = Math.PI * 2; this.goal.az = this.cur.az + ((((o.az - this.cur.az) % two) + two * 1.5) % two) - Math.PI; } if (snap) { Object.assign(this.cur, this.goal); } }
  drag(dx, dy) { if (!this.free) return; this.goal.az -= dx * 0.006; this.goal.el = THREE.MathUtils.clamp(this.goal.el + dy * 0.005, ...this.limits.el); }
  zoom(k) { if (this.free) this.goal.d = THREE.MathUtils.clamp(this.goal.d * k, ...this.limits.d); }
  update(dt, t) {
    const c = this.cur, g = this.goal, k = 1 - Math.exp(-dt * this.speed); for (const p in c) c[p] += (g[p] - c[p]) * k;
    const cam = this.stage.camera, tall = Math.max(1, 1.15 / Math.max(0.4, cam.aspect)), d = c.d * tall, ce = Math.cos(c.el);
    cam.position.set(c.x + Math.sin(c.az) * ce * d, Math.max(0.12, c.y + Math.sin(c.el) * d), c.z + Math.cos(c.az) * ce * d);
    if (this.shake > 0) { this.shake = Math.max(0, this.shake - dt * 1.5); cam.position.y += Math.sin(t * 70) * this.shake * 0.03; cam.position.x += Math.sin(t * 57) * this.shake * 0.02; }
    cam.lookAt(c.x, c.y, c.z);
    // Slide the picture sideways so panels never sit on top of the car.
    const w = this.stage.rt.width, h = this.stage.rt.height; this.sx = (this.sx ?? 0) + (this.shift - (this.sx ?? 0)) * k; this.sy = (this.sy ?? 0) + (this.shiftY - (this.sy ?? 0)) * k; cam.setViewOffset(w, h, w * this.sx, h * this.sy, w, h);
  }
}
