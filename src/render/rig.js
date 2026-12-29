import * as THREE from 'three';
// One camera on a boom. Everything eases toward a goal; dragging moves the goal.
export class Rig {
  constructor(stage) {
    this.stage = stage; this.cur = { x: 0, y: 1, z: 0, az: 0.5, el: 0.25, d: 12 }; this.goal = { ...this.cur }; this.free = false; this.limits = { el: [0.02, 1.2], d: [2.2, 11] }; this.speed = 3.4; this.shake = 0; this.pan = null; this.tall = 1; this.shift = 0; this.shiftY = 0;
    stage.updaters.add((dt, t) => this.update(dt, t));
  }
  to(o, snap = false) { Object.assign(this.goal, o); if (o.az != null) { const two = Math.PI * 2; this.goal.az = this.cur.az + ((((o.az - this.cur.az) % two) + two * 1.5) % two) - Math.PI; } if (snap) { Object.assign(this.cur, this.goal); } }
  drag(dx, dy) { if (this.pan) { const k = (this.cur.d * this.tall * 1.25 * Math.tan((this.stage.camera.fov * Math.PI) / 360)) / innerHeight * 1.6; this.goal.x = THREE.MathUtils.clamp(this.goal.x - dx * k, ...this.pan); return; } if (!this.free) return; this.goal.az -= dx * 0.006; this.goal.el = THREE.MathUtils.clamp(this.goal.el + dy * 0.005, ...this.limits.el); }
  zoom(k) { if (this.free) this.goal.d = THREE.MathUtils.clamp(this.goal.d * k, ...this.limits.d); }
  // Stop at walls instead of looking through them.
  clear(c, ce, d, dt) {
    const solid = this.solid?.(); if (!solid) return d; this.ray ??= new THREE.Raycaster(); const o = this.ray.ray; o.origin.set(c.x, Math.max(0.5, c.y), c.z); o.direction.set(Math.sin(c.az) * ce, Math.sin(c.el), Math.cos(c.az) * ce); this.ray.far = d;
    const hit = this.ray.intersectObject(solid, true).find((h) => h.object.visible && h.face && Math.abs(h.face.normal.y) < 0.7), want = hit ? Math.max(1.7, hit.distance - 0.35) / d : 1; this.gap = want < (this.gap ?? 1) ? want : (this.gap ?? 1) + (want - (this.gap ?? 1)) * Math.min(1, dt * 3); return d * this.gap;
  }
  update(dt, t) {
    const c = this.cur, g = this.goal, k = 1 - Math.exp(-dt * this.speed); for (const p in c) c[p] += (g[p] - c[p]) * k;
    const cam = this.stage.camera, port = cam.aspect < 1, fov = port ? 56 : 38; if (cam.fov !== fov) { cam.fov = fov; cam.updateProjectionMatrix(); }
    // A tall screen gets a wider lens, and stands back only as far as it must.
    const tall = (this.tall = Math.max(port ? 0.72 : 1, (1.15 * Math.tan(0.3316)) / (Math.max(0.4, cam.aspect) * Math.tan((fov * Math.PI) / 360)))), ce = Math.cos(c.el), d = this.clear(c, ce, c.d * tall, dt);
    cam.position.set(c.x + Math.sin(c.az) * ce * d, Math.max(0.12, c.y + Math.sin(c.el) * d), c.z + Math.cos(c.az) * ce * d);
    if (this.still ??= matchMedia('(prefers-reduced-motion: reduce)').matches) this.shake = 0;
    if (this.shake > 0) { this.shake = Math.max(0, this.shake - dt * 1.5); cam.position.y += Math.sin(t * 70) * this.shake * 0.03; cam.position.x += Math.sin(t * 57) * this.shake * 0.02; }
    cam.lookAt(c.x, c.y, c.z);
    // Slide the picture sideways so panels never sit on top of the car.
    const w = this.stage.rt.width, h = this.stage.rt.height; this.sx = (this.sx ?? 0) + (this.shift - (this.sx ?? 0)) * k; this.sy = (this.sy ?? 0) + (this.shiftY - (this.sy ?? 0)) * k; cam.setViewOffset(w, h, w * this.sx, h * this.sy, w, h);
  }
}
