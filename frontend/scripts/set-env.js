// scripts/set-env.js
require('dotenv').config();

const fs = require('fs');

const environment = {
  production: (process.env.DEBUG === 'False') | (process.env.PRODUCTION === 'true'),
  apiUrl: process.env.API_BASE || '',
};

const content = `export const environment = ${JSON.stringify(environment, null, 2)};\n`;

fs.writeFileSync('./src/environments/environment.ts', content);
