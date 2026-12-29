import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const base = import.meta.env?.BASE_URL ?? './';
const gltf = new GLTFLoader(), tex = new THREE.TextureLoader(), cache = new Map();
const once = (k, f) => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); };
export const model = (name) => once('m' + name, () => gltf.loadAsync(`${base}models/${name}.glb`).then((g) => g.scene));
export const texture = (name, { color = true, near = true } = {}) => once('t' + name, () => tex.loadAsync(`${base}models/${name}.png`).then((t) => {
  t.flipY = false; t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = false;
  t.minFilter = THREE.LinearFilter; t.magFilter = near ? THREE.NearestFilter : THREE.LinearFilter; return t;
}));
