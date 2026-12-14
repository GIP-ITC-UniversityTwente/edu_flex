// Writes src/environments/environment.ts from environment variables (and .env,
// when present). Runs before npm start, build, watch and test; the Docker build
// passes API_BASE and PRODUCTION as build arguments.
const fs = require('fs');
const path = require('path');

const OUTPUT = path.join(__dirname, '..', 'src', 'environments', 'environment.ts');

/** The environment object for the given variables. */
function buildEnvironment(env) {
  return {
    production: env.DEBUG === 'False' || env.PRODUCTION === 'true',
    apiUrl: env.API_BASE || '',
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

module.exports = { buildEnvironment, renderEnvironment, writeEnvironment, OUTPUT };

if (require.main === module) {
  // Variables already set (e.g. Docker build arguments) win over .env
  require('dotenv').config({ quiet: true });
  writeEnvironment(process.env);
}
