// node --test tests/
const test = require('node:test');
const assert = require('node:assert');
const M = require('../match.js');
const C = require('../card/caption.js');
const COLLS = require('../data/collections.json').collections;

const HEAD = ['Завод', 'Толщина и класс', 'Коллекция', 'Артикул', 'Номенклатура', 'Толщина', 'Класс', 'Фаска', 'Модель'];
const P = M.productsFromRows([HEAD,
  ['Эггер Гагарин', '8/33', 'PRO26+ Large 8мм 33кл без фаски', 'EPL265 R', 'ЛП PRO26+ 8мм 33кл EPL265 (Right) Дуб Уэно Айвори', '8', '33', '-', ''],
  ['Эггер Гагарин', '8/33', 'PRO26+ Large 8мм 33кл без фаски', 'EPL265 L', 'ЛП PRO26+ 8мм 33кл EPL265 (Left) Дуб Уэно Айвори', '8', '33', '-', ''],
  ['Эггер Гагарин', '8/32', 'PRO26+ Large 8мм 33кл без фаски', 'EPL999', 'ЛП PRO26+ 8мм 32кл EPL999 Дуб Спорный', '8', '32', '-', ''],
  ['Бамонт', '12/33 ёлка', 'Gusto', '—', 'ЛП 12мм 33кл 0,683х0,123х12 Бисмарк А', '12', '33', '+', 'Бисмарк'],
  ['Бамонт', '12/33 ёлка', 'Gusto', '—', 'ЛП 12мм 33кл 0,683х0,123х12 Бисмарк Б', '12', '33', '+', 'Бисмарк'],
], 'Ламинат');
const coll = (p) => M.collectionFor(p, COLLS);

// Эталон формата Maff, утверждён 12.12.2026 (maff-dealer-promo/.claude/skills/promo-card/SKILL.md)
const EPL265 = [
  'Новый Декор 🆕',
  'От производителя Egger.',
  'Коллекция Pro 26+ Large:',
  '• Толщина: 8️⃣ мм',
  '• Класс нагрузки: 3️⃣3️⃣ класс',
  '• Гарантия от производителя: 2️⃣5️⃣ лет',
  '• Отделка: Без фаски',
  '• Тип соединения замка: CLIC it!',
  '• Влагостойкость: 2️⃣4️⃣ ч (замок и поверхность)',
  '• Производство: Россия 🇷🇺',
  'Декор: ЛП PRO26+ 8мм 33кл EPL265 Дуб Уэно Айвори',
].join('\n');

test('caption matches the approved Maff reference for EPL265', () => {
  const r = C.build(P[0], coll(P[0]), 'new_arrival');
  assert.strictEqual(r.text, EPL265);
  assert.ok(r.ok);
});

test('special price needs a date a person approved', () => {
  const r = C.build(P[0], coll(P[0]), 'special_price');
  assert.strictEqual(r.ok, false);
  assert.match(C.build(P[0], coll(P[0]), 'special_price', { until: '31.12' }).text, /^💰 Спеццена до 31\.12\n/);
});

test('default format makes no "new" or "hit" claim', () => {
  assert.match(C.build(P[0], coll(P[0])).text, /^✅ В наличии на складе Maff\n/);
});

test('catalog value the factory contradicts is not written, nor the collection specs', () => {
  const r = C.build(P[2], coll(P[2]), 'in_stock');
  assert.doesNotMatch(r.text, /Класс нагрузки|Гарантия|Egger|CLIC/);
  assert.ok(r.todo.some((s) => /класс: каталог 32, завод 33/.test(s)));
});

test('left/right boards and Joss Beaumont A/B pairs are one card', () => {
  assert.strictEqual(C.decorKey(P[0]), C.decorKey(P[1]));
  assert.strictEqual(C.decorKey(P[3]), C.decorKey(P[4]));
  assert.notStrictEqual(C.decorKey(P[0]), C.decorKey(P[3]));
});

test('every caption fits the Telegram limit', () => {
  P.forEach((p) => assert.ok(C.build(p, coll(p), 'new_arrival').text.length <= C.LIMIT));
});

test('water hours without what is protected are not written', () => {
  const r = C.build(P[0], Object.assign({}, coll(P[0]), { waterNote: '' }), 'in_stock');
  assert.doesNotMatch(r.text, /Влагостойкость/);
  assert.ok(r.todo.some((s) => /не сказано, что защищено/.test(s)));
});
