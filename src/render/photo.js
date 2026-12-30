import * as THREE from 'three';
import { CarView } from './carview.js';
// The photo in the ad: small, a bit flattering, taken by the seller.
const RW = 164, RH = 112; let kit; const shots = new Map();
export async function photo(stage, car) {
  const key = car.id + ':' + car.body.cover.toFixed(2) + (car.body.map ? car.body.map.length + ':' + car.body.metrics.rust.toFixed(3) + (car.body.paint ?? '') : ''); if (shots.has(key)) return shots.get(key);
  if (!kit) { const scene = new THREE.Scene(); scene.background = new THREE.Color('#a9d3dc'); scene.environment = stage.scene.environment; scene.environmentIntensity = 0.5; const sun = new THREE.DirectionalLight('#fff1d8', 2.4); sun.position.set(4, 6, 5); scene.add(new THREE.HemisphereLight('#cfeaf2', '#6f7f80', 1.6), sun); const ground = new THREE.Mesh(new THREE.CircleGeometry(40, 20).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#7b9192' })); scene.add(ground); const shade = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#40565a' })); shade.position.y = 0.01; scene.add(shade); kit = { scene, shade, view: new CarView({ scene, updaters: new Set() }), cam: new THREE.PerspectiveCamera(30, RW / RH, 0.1, 80), rt: new THREE.WebGLRenderTarget(RW, RH, { samples: 4 }), queue: Promise.resolve() }; }
  const job = kit.queue.then(async () => {
    const { scene, view, cam, rt, shade } = kit; await view.set(car); const flip = car.seed % 2 ? 1 : -1, L = view.info.length; view.root.rotation.y = -Math.PI / 2 + flip * (0.75 + (car.seed % 7) * 0.05); shade.scale.set(L * 0.98, 1, view.info.width * 0.95); shade.rotation.y = view.root.rotation.y; cam.position.set(0, 1.45, L * 1.3 + 1.1); cam.lookAt(0, view.info.height * 0.44, 0); scene.updateMatrixWorld(true); view.sync();
    const r = stage.renderer; r.setRenderTarget(rt); r.render(scene, cam); const px = new Uint8Array(RW * RH * 4); r.readRenderTargetPixels(rt, 0, 0, RW, RH, px); r.setRenderTarget(null);
    const c = document.createElement('canvas'); c.width = RW; c.height = RH; const x = c.getContext('2d'), im = x.createImageData(RW, RH); for (let j = 0; j < RH; j++) for (let i = 0; i < RW; i++) { const a = ((RH - 1 - j) * RW + i) * 4, b = (j * RW + i) * 4, d = (((i & 1) ^ (j & 1)) - 0.5) * 7; for (let k = 0; k < 3; k++) im.data[b + k] = Math.round((Math.pow(px[a + k] / 255, 1 / 2.2) * 255 + d) / 10) * 10; im.data[b + 3] = 255; } x.putImageData(im, 0, 0); return c.toDataURL();
  });
  kit.queue = job.catch(() => {}); shots.set(key, job); job.catch(() => shots.delete(key)); return job;
}
