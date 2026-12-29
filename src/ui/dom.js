import * as THREE from 'three';
export const $ = (s) => document.querySelector(s);
// h('button.btn.go', { onclick }, 'Buy it')
export function h(spec, props, ...kids) {
  if (props == null || typeof props !== 'object' || props instanceof Node || Array.isArray(props)) { kids.unshift(props); props = {}; }
  const [tag, ...cls] = spec.split('.'), el = document.createElement(tag || 'div'); if (cls.length) el.className = cls.join(' ');
  for (const [k, v] of Object.entries(props)) { if (v == null || v === false) continue; if (k.startsWith('on')) el.addEventListener(k.slice(2), v); else if (k === 'style') el.style.cssText = v; else if (k in el && k !== 'list') el[k] = v; else el.setAttribute(k, v === true ? '' : v); }
  for (const c of kids.flat(9)) if (c != null && c !== false && c !== '') el.append(c instanceof Node ? c : String(c));
  return el;
}
// What you do to a button on this screen.
export const PRESS = matchMedia('(pointer: coarse)').matches ? 'Tap' : 'Click';
export const money = (v) => (v < 0 ? '-$' : '$') + Math.abs(Math.round(v)).toLocaleString('en-US');
export const hrs = (v) => { const r = Math.round(v * 10) / 10; return `${r} ${r === 1 ? 'hour' : 'hours'}`; };
document.documentElement.style.setProperty('--burst', `polygon(${Array.from({ length: 28 }, (_, i) => { const r = i % 2 ? 41 : 50, a = (i / 28) * Math.PI * 2; return `${(50 + r * Math.cos(a)).toFixed(1)}% ${(50 + r * Math.sin(a)).toFixed(1)}%`; }).join(',')})`);
export function toast(text, kind = '', ms = 2600) {
  for (const c of [...$('#toasts').children]) if (c.textContent === text) c.remove();
  const d = h('div', { className: kind }, text); $('#toasts').append(d); while ($('#toasts').children.length > 4) $('#toasts').firstChild.remove(); setTimeout(() => d.remove(), ms); }
// Labels that follow a point in the 3D world.
export class Pins {
  constructor(stage) { this.stage = stage; this.list = []; this.v = new THREE.Vector3(); stage.updaters.add(() => this.update()); }
  clear() { for (const p of this.list) p.el.remove(); this.list = []; }
  add(el, at, { dy = -14, anchor = 1, beside = false } = {}) { el.style.transform = 'translate(-3000px, 0)'; $('#pins').append(el); if (beside) el.classList.add('beside'); const p = { el, at, dy, anchor, beside }; this.list.push(p); return p; }
  remove(p) { p?.el.remove(); this.list = this.list.filter((x) => x !== p); }
  update() {
    const c = this.stage.camera; if (!this.list.length) return; c.updateMatrixWorld();
    const set = [];
    for (const p of this.list) {
      const at = typeof p.at === 'function' ? p.at() : p.at; if (!at) { p.el.style.display = 'none'; continue; } const v = this.v.copy(at).project(c), off = v.z > 1; p.el.style.display = off ? 'none' : ''; if (off) continue;
      const w = (p.w ??= p.el.offsetWidth), hh = (p.h ??= p.el.offsetHeight); let x = (v.x * 0.5 + 0.5) * innerWidth - w / 2, y = (-v.y * 0.5 + 0.5) * innerHeight - hh * p.anchor + p.dy; if (p.beside) { x += w / 2 + innerHeight * 0.085; y += hh * 0.5 + innerHeight * 0.075; } const side = document.body.classList.contains('withside') && innerWidth > 860 ? 348 : 0; x = Math.max(6, Math.min(innerWidth - side - w - 6, x)); y = Math.max(x < 330 ? 108 : 6, Math.min(innerHeight - hh - 6, y)); if (p.el.tagName === 'BUTTON' && !p.beside) { for (let n = 0; n < 4; n++) { const o = set.find((q) => x < q.x + q.w + 4 && q.x < x + w + 4 && y < q.y + q.h + 4 && q.y < y + hh + 4); if (!o) break; y = y < o.y ? o.y - hh - 9 : o.y + o.h + 9; } set.push({ x, y, w, h: hh }); } p.el.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px)`;
    }
  }
}
export function fade(on, title, sub) { const f = $('#fade') ?? document.body.appendChild(h('div', { id: 'fade' })); if (on) f.replaceChildren(...(title ? [h('div', h('h2', title), sub && h('p', sub))] : [])); f.classList.toggle('on', on); return new Promise((r) => setTimeout(r, on ? (title ? 1250 : 290) : 60)); }
export const wait = (ms) => new Promise((r) => setTimeout(r, ms));
