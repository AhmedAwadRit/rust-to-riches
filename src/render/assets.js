import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const base = import.meta.env?.BASE_URL ?? './';
const gltf = new GLTFLoader(), tex = new THREE.TextureLoader(), cache = new Map();
const once = (k, f) => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); };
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
