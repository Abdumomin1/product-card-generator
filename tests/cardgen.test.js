// node --test tests/cardgen.test.js
const test = require('node:test');
const assert = require('node:assert');
const CardGen = require('../card/cardgen.js');
const COLLS = require('../data/collections.json').collections;
const VERIFIED = require('../data/verified_products.json').items;

test('AGT Marco Polo renders all 7 badges, E0 green, V4 bevel, L2C Lock System, Turkey and header badge', () => {
  const coll = VERIFIED.find((x) => x.factory === 'AGT' && x.collection === 'Marco Polo');
  assert.ok(coll);
  const p = {
    factory: 'AGT',
    coll: 'Marco Polo',
    art: 'PRK916',
    decor: 'MARCO POLO SAMOA-PRK916',
    specs: { th: 8, cl: 32, ch: true },
  };
  const brand = { name: 'AGT', title: 'MARCO POLO SAMOA-PRK916' };
  const cd = CardGen.cardData(p, brand, coll);
  assert.strictEqual(cd.miss.length, 0);
  assert.strictEqual(cd.data.country, 'Турция');
  assert.strictEqual(cd.data.collectionBadge, 'MARCO POLO');
  assert.strictEqual(cd.data.extra.value, 'E0');
  assert.strictEqual(cd.data.extra.green, true);

  const icons = CardGen.iconsFor(cd.data);
  assert.strictEqual(icons.length, 7);
  assert.deepStrictEqual(icons[0].label, ['Толщина', '8 мм']);
  assert.deepStrictEqual(icons[1].label, ['Класс Нагрузки', '32 Класс']);
  assert.deepStrictEqual(icons[2].label, ['Износостойкость', 'AC4 Класс']);
  assert.deepStrictEqual(icons[3].label, ['Класс Эко', 'Безопасности']);
  assert.deepStrictEqual(icons[4].label, ['Влагостойкость', '24 часа']);
  assert.deepStrictEqual(icons[5].label, ['Фаска V4', 'с 4-х сторон']);
  assert.deepStrictEqual(icons[6].label, ['L2C Lock', 'System']);
});

test('4th badge prefers emission, then fireClass KM2, then techBadge, then warranty, respecting extraPreference', () => {
  const baseP = { factory: 'Свисс Кроно', coll: 'Eventum', art: '50167', decor: 'Дуб Янте', specs: { th: 8, cl: 33, ch: true } };
  const coll = {
    factory: 'Свисс Кроно',
    collection: 'Eventum',
    thickClass: '8/33',
    bevel: '+',
    ac: '5',
    emission: 'E1',
    fireClass: 'КМ2',
    techBadge: 'O.R.C.A.',
    warrantyYears: '25',
    lock: 'AquaOut',
    waterHours: '24',
    country: 'Россия',
  };
  const d1 = CardGen.cardData(baseP, {}, coll).data;
  assert.strictEqual(d1.extra.value, 'E1');
  assert.strictEqual(d1.extra.green, true);

  const d2 = CardGen.cardData(baseP, {}, Object.assign({}, coll, { extraPreference: 'fireClass' })).data;
  assert.strictEqual(d2.extra.value, 'КМ2');
  assert.strictEqual(d2.extra.green, false);
  assert.deepStrictEqual(CardGen.iconsFor(d2)[3].label, ['Пожарная', 'Безопасность']);

  const d3 = CardGen.cardData(baseP, {}, Object.assign({}, coll, { emission: '', extraPreference: '' })).data;
  assert.strictEqual(d3.extra.value, 'КМ2');
});

test('EN 13329 mismatch between loadClass and AC omits AC and logs warning', () => {
  const p = { factory: 'AGT', coll: 'Test', art: 'PRK1', decor: 'Test', specs: { th: 8, cl: 32, ch: true } };
  const coll = { thickClass: '8/32', ac: '5', lock: 'L2C', waterHours: '24', country: 'Турция', emission: 'E0' };
  const cd = CardGen.cardData(p, {}, coll);
  assert.strictEqual(cd.data.ac, '');
  assert.ok(cd.miss.some((m) => /AC5 не сходится/.test(m)));
});

test('catalog vs factory thickClass contradiction drops collection specs', () => {
  const p = { factory: 'Эггер Гагарин', coll: 'PRO26+ Large', art: 'EPL999', decor: 'Test', specs: { th: 8, cl: 32, ch: false } };
  const epl265Coll = COLLS.find((c) => c.factory === 'Эггер Гагарин' && c.collection === 'PRO26+ Large 8мм 33кл без фаски');
  assert.ok(epl265Coll);
  const cd = CardGen.cardData(p, {}, epl265Coll);
  assert.strictEqual(cd.data.cl, '');
  assert.strictEqual(cd.data.lock, '');
  assert.ok(cd.miss.some((m) => /класс/.test(m)));
});

test('Egger PRO26+ Large now shows green E1 4th badge from collections.json', () => {
  const p = { factory: 'Эггер Гагарин', coll: 'PRO26+ Large', art: 'EPL265', decor: 'Дуб Уэно Айвори', specs: { th: 8, cl: 33, ch: false } };
  const epl265Coll = COLLS.find((c) => c.factory === 'Эггер Гагарин' && c.collection === 'PRO26+ Large 8мм 33кл без фаски');
  const cd = CardGen.cardData(p, {}, epl265Coll);
  assert.strictEqual(cd.data.extra.value, 'E1');
  assert.strictEqual(cd.data.extra.green, true);
});
