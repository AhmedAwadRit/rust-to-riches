// Publish dist/ to the gh-pages branch. `npm run deploy` builds first.
import { execFileSync } from 'node:child_process';
import { existsSync, rmSync, writeFileSync } from 'node:fs';
const git = (args, cwd = '.') => execFileSync('git', args, { cwd, encoding: 'utf8' }).trim();
if (!existsSync('dist/index.html')) { console.error('No build in dist/. Run npm run build.'); process.exit(1); }
const remote = git(['remote', 'get-url', 'origin']), rev = git(['rev-parse', '--short', 'HEAD']), name = git(['config', 'user.name']), email = git(['config', 'user.email']);
rmSync('dist/.git', { recursive: true, force: true }); writeFileSync('dist/.nojekyll', '');
git(['init', '-q', '-b', 'gh-pages'], 'dist'); git(['config', 'user.name', name], 'dist'); git(['config', 'user.email', email], 'dist'); git(['config', 'core.autocrlf', 'false'], 'dist');
git(['add', '-A'], 'dist'); git(['commit', '-q', '-m', `Deploy ${rev}`], 'dist');
// The branch only ever holds the latest build, so it is replaced each time.
git(['push', '-q', '--force', remote, 'gh-pages'], 'dist'); rmSync('dist/.git', { recursive: true, force: true });
console.log(`Deployed ${rev} to gh-pages`);
