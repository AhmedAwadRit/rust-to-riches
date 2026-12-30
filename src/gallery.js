// Developer page: look at any car, person or place without playing the game.
import { MODELS } from './sim/models.js';
import '@fontsource/bowlby-one'; import * as THREE from 'three';
import { Stage } from './render/stage.js'; import { World, bayX, BAY_Z, lotSpot } from './render/world.js'; import { CarView } from './render/carview.js'; import { Person } from './render/person.js'; import { createCar } from './sim/car.js'; import { makeRng } from './sim/rng.js';
const q = new URLSearchParams(location.search), stage = new Stage(document.getElementById('c')), world = new World(stage); window.G = { stage, world, THREE };
await document.fonts.load('46px "Bowlby One"'); const place = q.get('place') ?? 'garage'; await world.show(place); world.setBays(+(q.get('bays') ?? 2));
const mk = async (id, i, rough = 0.7) => { const v = new CarView(stage); await v.set(createCar(makeRng(i * 31 + 5), { model: id, id, rough })); return v; };
if (q.get('all')) { const ids = Object.keys(MODELS); G.cars = await Promise.all(ids.map((m, i) => mk(m, i, 0.3 + (i % 4) * 0.2))); G.cars.forEach((v, i) => { v.root.position.set((i % 4) * 5.6 - 8.4, 0, 3 + Math.floor(i / 4) * 4); v.root.rotation.y = -0.6; }); }
else { const v = (G.car = await mk(q.get('car') ?? 'sedan', +(q.get('seed') ?? 1), +(q.get('rough') ?? 0.7))); if (place === 'garage') { v.root.position.set(bayX(0), 0, BAY_Z); v.root.rotation.y = -Math.PI / 2; } else v.root.rotation.y = 0.5; G.p = await new Person(stage).set('Dana Okafor', { top: '#3c7f8c', hair: 'bun', bag: true }); G.p.root.position.set(2.2, 0, 2.4); }
stage.mood({ at: G.car ? G.car.root.position.toArray() : [0, 0, 4] }); const cam = (q.get('cam') ?? '7,4.6,17,2,1.4,0').split(',').map(Number); stage.camera.position.set(...cam.slice(0, 3)); stage.camera.lookAt(...cam.slice(3)); stage.start(); window.READY = true;
