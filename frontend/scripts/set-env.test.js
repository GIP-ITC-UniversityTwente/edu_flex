// Tests for scripts/set-env.js; run with: npm run test:config
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

const {
  normalizeBaseHref,
  buildEnvironment,
  renderEnvironment,
  writeEnvironment,
} = require('./set-env');

test('defaults: not production, API under the root', () => {
  assert.deepEqual(buildEnvironment({}), { production: false, apiUrl: '/api' });
});

test('API_BASE becomes apiUrl and wins over BASE_HREF', () => {
  assert.equal(buildEnvironment({ API_BASE: '/api' }).apiUrl, '/api');
  assert.equal(buildEnvironment({ API_BASE: '/x/api', BASE_HREF: '/y/' }).apiUrl, '/x/api');
});

test('without API_BASE the API sits under BASE_HREF', () => {
  assert.equal(buildEnvironment({ BASE_HREF: '/projects/eduflex/' }).apiUrl, '/projects/eduflex/api');
  assert.equal(buildEnvironment({ BASE_HREF: 'projects/eduflex' }).apiUrl, '/projects/eduflex/api');
  assert.equal(buildEnvironment({ API_BASE: '', BASE_HREF: '/' }).apiUrl, '/api');
});

test('normalizeBaseHref adds the slashes Angular needs', () => {
  assert.equal(normalizeBaseHref(undefined), '/');
  assert.equal(normalizeBaseHref(''), '/');
  assert.equal(normalizeBaseHref(' / '), '/');
  assert.equal(normalizeBaseHref('projects/eduflex'), '/projects/eduflex/');
  assert.equal(normalizeBaseHref('/projects/eduflex'), '/projects/eduflex/');
  assert.equal(normalizeBaseHref('//projects/eduflex//'), '/projects/eduflex/');
});

test('normalizeBaseHref keeps only the path of a full URL', () => {
  assert.equal(normalizeBaseHref('https://gip.itc.utwente.nl/projects/eduflex/'), '/projects/eduflex/');
  assert.equal(normalizeBaseHref('https://gip.itc.utwente.nl/projects/eduflex'), '/projects/eduflex/');
  assert.equal(normalizeBaseHref('http://localhost:8000/'), '/');
  assert.equal(
    buildEnvironment({ BASE_HREF: 'https://gip.itc.utwente.nl/projects/eduflex/' }).apiUrl,
    '/projects/eduflex/api',
  );
});

test('production is a boolean, true for DEBUG=False or PRODUCTION=true', () => {
  assert.equal(buildEnvironment({ DEBUG: 'False' }).production, true);
  assert.equal(buildEnvironment({ PRODUCTION: 'true' }).production, true);
  assert.equal(buildEnvironment({ DEBUG: 'False', PRODUCTION: 'true' }).production, true);
  assert.equal(buildEnvironment({ DEBUG: 'True' }).production, false);
  assert.equal(buildEnvironment({ PRODUCTION: 'false' }).production, false);
});

test('renders an exported TypeScript constant', () => {
  const source = renderEnvironment({ production: true, apiUrl: '/api' });
  assert.match(source, /^export const environment = \{/);
  assert.ok(source.endsWith('};\n'));
  const json = source.replace('export const environment = ', '').replace(/;\n$/, '');
  assert.deepEqual(JSON.parse(json), { production: true, apiUrl: '/api' });
});

test('writes the file, creating its folder', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'set-env-'));
  try {
    const output = path.join(dir, 'environments', 'environment.ts');
    assert.equal(writeEnvironment({ API_BASE: '/api', PRODUCTION: 'true' }, output), output);
    assert.equal(
      fs.readFileSync(output, 'utf8'),
      renderEnvironment({ production: true, apiUrl: '/api' }),
    );
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
