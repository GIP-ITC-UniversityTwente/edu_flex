// Writes src/environments/environment.ts from environment variables (and .env,
// when present). Runs before npm start, build, watch and test; the Docker build
// passes API_BASE, BASE_HREF and PRODUCTION as build arguments.
const fs = require('fs');
const path = require('path');

const OUTPUT = path.join(__dirname, '..', 'src', 'environments', 'environment.ts');

/**
 * BASE_HREF as Angular needs it: a path with a leading and a trailing slash,
 * '/' when unset. A full URL (https://host/projects/eduflex/) is reduced to its
 * path: the build prerenders pages under the base href, and with a URL it
 * writes no index.html at the top of the output.
 */
function normalizeBaseHref(value) {
  let text = (value || '').trim();
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(text)) text = new URL(text).pathname;
  const trimmed = text.replace(/^\/+|\/+$/g, '');
  return trimmed ? `/${trimmed}/` : '/';
}

/**
 * The environment object for the given variables. API_BASE wins when set;
 * otherwise the API sits under the app's base href (BASE_HREF + 'api'), so
 * one setting moves both.
 */
function buildEnvironment(env) {
  return {
    production: env.DEBUG === 'False' || env.PRODUCTION === 'true',
    apiUrl: env.API_BASE || `${normalizeBaseHref(env.BASE_HREF)}api`,
  };
}

/** The TypeScript source of environment.ts for an environment object. */
function renderEnvironment(environment) {
  return `export const environment = ${JSON.stringify(environment, null, 2)};\n`;
}

/** Write environment.ts for the given variables; answers the path written. */
function writeEnvironment(env, output = OUTPUT) {
  fs.mkdirSync(path.dirname(output), { recursive: true });
  fs.writeFileSync(output, renderEnvironment(buildEnvironment(env)));
  return output;
}

module.exports = { normalizeBaseHref, buildEnvironment, renderEnvironment, writeEnvironment, OUTPUT };

if (require.main === module) {
  // Variables already set (e.g. Docker build arguments) win over .env
  require('dotenv').config({ quiet: true });
  writeEnvironment(process.env);
}
