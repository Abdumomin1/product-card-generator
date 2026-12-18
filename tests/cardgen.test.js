// node --test tests/cardgen.test.js
// Layout and data rules of card/cardgen.js that can be checked without a browser.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '..', 'card', 'cardgen.js'), 'utf8'), ctx);
const CG = ctx.window.CardGen;
const ICON = 100;

test('icons are spread evenly: the edge margin equals the gap between icons', () => {
  for (let n = 1; n <= 7; n++) {
    const xs = CG.iconCenters(n);
    assert.strictEqual(xs.length, n);
    const left = xs[0] - ICON / 2 - 14, right = (1080 - 14) - (xs[n - 1] + ICON / 2);
    assert.ok(Math.abs(left - right) < 0.01, `n=${n}: left ${left} != right ${right}`);
    for (let i = 1; i < n; i++) {
      const gap = xs[i] - xs[i - 1] - ICON;
      assert.ok(Math.abs(gap - left) < 0.01, `n=${n}: gap ${gap} != edge ${left}`);
    }
  }
  assert.strictEqual(JSON.stringify(CG.iconCenters(7).map(Math.round)), "[108,252,396,540,684,828,972]");
});

const p = { factory: 'Эггер Гагарин', art: 'EPL189', decor: 'Дуб', nom: 'ЛП 8мм 33кл фаска EPL189 Дуб', th: 8, cl: 33, ch: true };
const brand = CG.DEFAULT_BRANDS['Эггер Гагарин'];

test('4th icon is the emission class from the collection, with its source there', () => {
  const d = CG.cardData(p, brand, { lock: 'CLIC it!', emission: 'E1', country: 'Россия' }).data;
  assert.strictEqual(d.extra.extraValue, 'E1');
});

test('no emission in the collection and no brand source: no 4th icon, and it is reported', () => {
  const r = CG.cardData(p, brand, { lock: 'CLIC it!' });
  assert.strictEqual(r.data.extra, null);
  assert.ok(r.miss.includes('класс эмиссии'));
});

test('water hours without what is protected are not drawn', () => {
  const r = CG.cardData(p, brand, { waterHours: '24' });
  assert.strictEqual(r.data.water.length, 0);
});
