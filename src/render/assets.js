import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const base = import.meta.env?.BASE_URL ?? './';
const gltf = new GLTFLoader(), tex = new THREE.TextureLoader(), cache = new Map();
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
// A phone that loses its signal for a moment should not lose the car: try again before giving up.
const retry = async (f, waits = [400, 1500, 4000]) => { for (const ms of waits) try { return await f(); } catch { await wait(ms); } return f(); };
// Keep what loads, forget what fails, so the next look gets a fresh try.
export const remember = (map, k, f) => { if (!map.has(k)) { const p = f(); map.set(k, p); p.catch(() => map.delete(k)); } return map.get(k); };
const once = (k, f) => remember(cache, k, () => retry(f));
// Models are gzipped at build time (tools/pack_models.py), because static hosts do not compress .glb files.
async function load(url) {
  const res = await fetch(url); if (!res.ok) throw new Error(`${url}: ${res.status}`);
  const buf = await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  return (await gltf.parseAsync(buf, '')).scene;
}
export const model = (name) => once('m' + name, () => load(`${base}models/${name}.glbz`));
export const texture = (name, { color = true, near = true } = {}) => once('t' + name, () => tex.loadAsync(`${base}models/${name}.webp`).then((t) => {
  t.flipY = false; t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = false;
  t.minFilter = THREE.LinearFilter; t.magFilter = near ? THREE.NearestFilter : THREE.LinearFilter; return t;
}));
