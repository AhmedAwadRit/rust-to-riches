// Runs beside far.py and takes triangles away until at most so many are left. Each line it reads is a job:
// {"dir": folder, "tri": name, "out": name, "most": triangles, "weights": [per attribute], "loose": how far points may move, "lock": name}
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { resolve, dirname } from 'node:path';
import { readFileSync, writeFileSync } from 'node:fs';
import { createInterface } from 'node:readline';

const need = createRequire(resolve(dirname(fileURLToPath(import.meta.url)), '../../tools/gltf/package.json'));
const { MeshoptSimplifier: M } = await import(pathToFileURL(need.resolve('meshoptimizer')));
await M.ready;
for await (const line of createInterface({ input: process.stdin })) {
  const job = JSON.parse(line);
  const load = (n, T) => { const b = readFileSync(`${job.dir}/${n}`); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
  const pos = load(job.pos, Float32Array), att = load(job.att, Float32Array), lock = job.lock ? load(job.lock, Uint8Array) : null;
  let r = load(job.tri, Uint32Array);
  // First with every seam kept; only if that is not enough may seams give way.
  for (const flags of [['Prune'], ['Prune', 'Permissive']]) {
    if (r.length > job.most * 3) [r] = M.simplifyWithAttributes(r, pos, 3, att, job.weights.length, job.weights, lock, job.most * 3, job.loose, flags);
  }
  writeFileSync(`${job.dir}/${job.out}`, Buffer.from(r.buffer, r.byteOffset, r.byteLength));
  console.log(r.length / 3);
}
