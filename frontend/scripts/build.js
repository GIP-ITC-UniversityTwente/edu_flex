// npm run build: ng build with the base href from BASE_HREF (environment or .env).
// npm scripts cannot read .env, and on Windows they run in cmd, which does not
// expand $BASE_HREF, hence this wrapper. Extra arguments go to ng build:
//   npm run build -- --configuration development
const { spawnSync } = require('child_process');
const { normalizeBaseHref } = require('./set-env');

// Variables already set (e.g. Docker build arguments) win over .env
require('dotenv').config({ quiet: true });

const baseHref = normalizeBaseHref(process.env.BASE_HREF);
console.log(`ng build with base href ${baseHref}`);
const result = spawnSync('npx', ['ng', 'build', `--base-href=${baseHref}`, ...process.argv.slice(2)], {
  stdio: 'inherit',
  shell: process.platform === 'win32',
});
process.exit(result.status ?? 1);
