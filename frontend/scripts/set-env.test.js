// Tests for scripts/set-env.js; run with: npm run test:config
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

const { buildEnvironment, renderEnvironment, writeEnvironment } = require('./set-env');

test('defaults: not production, empty API address', () => {
  assert.deepEqual(buildEnvironment({}), { production: false, apiUrl: '' });
});

test('API_BASE becomes apiUrl', () => {
  assert.equal(buildEnvironment({ API_BASE: '/api' }).apiUrl, '/api');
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
