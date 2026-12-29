// Rebuild every model in Blender and pack them for the web: npm run models [-- --fast]
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
const guess = ['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe', '/Applications/Blender.app/Contents/MacOS/Blender'].find((p) => existsSync(p));
const blender = process.env.BLENDER ?? guess ?? 'blender', extra = process.argv.slice(2);
const run = (cmd, args) => { const r = spawnSync(cmd, args, { stdio: 'inherit' }); if (r.status) { console.error(`${cmd} failed (${r.status ?? r.error?.message})`); process.exit(1); } };
run(blender, ['-b', '--factory-startup', '--python', 'tools/blender/build_cars.py']);
run(blender, ['-b', '--factory-startup', '--python', 'tools/blender/build_world.py', '--', ...extra]);
run('python', ['tools/pack_models.py']);
