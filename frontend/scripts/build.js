// npm run build: ng build with the base href from BASE_HREF (environment or .env).
// npm scripts cannot read .env, and on Windows they run in cmd, which does not
// expand $BASE_HREF, hence this wrapper. Extra arguments go to ng build:
//   npm run build -- --configuration development
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const { normalizeBaseHref } = require('./set-env');

const INDEX = path.join(__dirname, '..', 'dist', 'frontend', 'browser', 'index.html');

// Variables already set (e.g. Docker build arguments) win over .env
require('dotenv').config({ quiet: true });

const baseHref = normalizeBaseHref(process.env.BASE_HREF);
console.log(`ng build with base href ${baseHref}`);
fs.rmSync(path.dirname(INDEX), { recursive: true, force: true }); // no stale files
const result = spawnSync('npx', ['ng', 'build', `--base-href=${baseHref}`, ...process.argv.slice(2)], {
  stdio: 'inherit',
  shell: process.platform === 'win32',
});
if (result.status !== 0) process.exit(result.status ?? 1);
// The prerendered home page is the app's entry; without it nginx would serve
// its own default page, so fail the build instead.
if (!fs.existsSync(INDEX)) {
  console.error(`Build wrote no ${path.relative(process.cwd(), INDEX)} (base href ${baseHref}).`);
  process.exit(1);
}
