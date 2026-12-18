// node --test tests/sources.test.js
// Every site add_photo.py may take photos from (data/sites.json) must be listed in SOURCES.md,
// so the list people and AIs read stays the full list.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const root = path.join(__dirname, '..');
const sites = JSON.parse(fs.readFileSync(path.join(root, 'data', 'sites.json'), 'utf8')).sites;
const text = fs.readFileSync(path.join(root, 'SOURCES.md'), 'utf8');

test('every photo site from data/sites.json is in SOURCES.md', () => {
  const missing = [];
  Object.entries(sites).forEach(([factory, hosts]) => hosts.forEach((h) => {
    if (!text.includes(h.replace(/^www\./, ''))) missing.push(factory + ': ' + h);
  }));
  assert.deepStrictEqual(missing, []);
});
