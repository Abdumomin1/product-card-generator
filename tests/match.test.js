// node --test tests/
const test = require('node:test');
const assert = require('node:assert');
const M = require('../match.js');

const HEAD = ['Завод', 'Толщина и класс', 'Коллекция', 'Артикул', 'Номенклатура', 'Толщина', 'Класс', 'Фаска', 'Модель'];
const ROWS = [HEAD,
  ['Свисс Кроно', '8/32', 'Coll', '3280', 'ЛП 8мм 32кл 3280 Дуб Джереми', '8', '32', '+', ''],
  ['Свисс Кроно', '8/33', 'Coll2', '3280', 'ЛП 8мм 33кл 3280 Дуб Монталь', '8', '33', '+', ''],
  ['Ultrafloor', '8/32 фаска', 'Variostep', 'К476', 'Variostep C031 Дуб Атлас', '8', '32', '+', ''],
  ['Ultrafloor', '8/32 фаска', 'Variostep', 'K476', 'Variostep K476 Дуб Карпентер Инка', '8', '32', '+', 'Дуб Карпентер Инка'],
  ['Эггер Гагарин', '8/33', 'Large', 'EPL265 R', 'ЛП 8мм 33кл EPL265 (Right) Дуб Уэно Айвори', '8', '33', '-', ''],
  ['Эггер Гагарин', '8/33', 'Large', 'EPL265 L', 'ЛП 8мм 33кл EPL265 (Left) Дуб Уэно Айвори', '8', '33', '-', ''],
  ['Эггер Гагарин', '', 'Large', 'EPL266', 'ЛП 8мм 33кл EPL266 Дуб Другой', '', '', '', ''],
  ['Бамонт', '12/33 ёлка', 'Gusto', '—', 'ЛП 12мм 33кл 0,683х0,123х12 Бисмарк A', '12', '33', '+', 'Бисмарк'],
];
const P = M.productsFromRows(ROWS, 'Ламинат');

test('one article, two decors of one factory: nothing is ticked', () => {
  const r = M.match('3280 swiss.jpg', P);
  assert.strictEqual(r.list.length, 2);
  assert.ok(r.list.every((x) => !x.on));
});

test('a catalog row whose article is not in its name is never ticked', () => {
  const atlas = P.find((p) => p.nom.includes('Атлас'));
  assert.strictEqual(atlas.artInNom, false);
  const r = M.match('K476 Ultrafloor.jpg', P);
  assert.ok(r.warn);
  assert.ok(r.list.every((x) => !x.on || x.p.artInNom));
});

test('empty specs are not borrowed from other rows of the collection', () => {
  const p = P.find((x) => x.art === 'EPL266');
  assert.strictEqual(p.specs.th, undefined);
  assert.strictEqual(p.specs.cl, undefined);
});

test('registry photo is matched by its factory and article, not by file name', () => {
  const r = M.matchRegistered({ factory: 'Эггер Гагарин', art: 'EPL265', decor: 'Дуб Уэно Айвори' }, P);
  assert.deepStrictEqual(r.list.map((x) => x.on), [true, true]);
  assert.ok(r.list.every((x) => x.p.key === 'EPL265'));
  const none = M.matchRegistered({ factory: 'Свисс Кроно', art: 'EPL265', decor: '' }, P);
  assert.strictEqual(none.list.length, 0);
});

test('registry photo taken from one collection page goes only to that collection', () => {
  const r = M.matchRegistered({ factory: 'Свисс Кроно', art: '3280', decor: 'Дуб Монталь', coll: 'coll2' }, P);
  assert.strictEqual(r.list.length, 1);
  assert.strictEqual(r.list[0].p.coll, 'Coll2');
  assert.ok(r.list[0].on);
  const other = M.matchRegistered({ factory: 'Свисс Кроно', art: '3280', decor: 'Дуб Монталь', coll: 'Mediator' }, P);
  assert.strictEqual(other.list.length, 0);
});

test('registry photo whose decor differs from the catalog row is not ticked', () => {
  const r = M.matchRegistered({ factory: 'Свисс Кроно', art: '3280', decor: 'Дуб Монталь', coll: 'Coll' }, P);
  assert.strictEqual(r.list.length, 1);
  assert.strictEqual(r.list[0].on, false);
  assert.ok(r.warn.includes('Дуб Джереми'));
  const swapped = M.matchRegistered({ factory: 'Эггер Гагарин', art: 'EPL265', decor: 'Айвори Дуб Уэно' }, P);
  assert.ok(swapped.list.every((x) => x.on));
});

test('registry photo without article (Joss Beaumont) is matched by decor', () => {
  const r = M.matchRegistered({ factory: 'Бамонт', art: '', decor: 'Бисмарк' }, P);
  assert.strictEqual(r.list.length, 1);
  assert.ok(r.list[0].on);
});

test('collection row is found by exact factory and collection', () => {
  const colls = [{ factory: 'Эггер Гагарин', collection: 'Large', lock: 'CLIC it!' }];
  assert.strictEqual(M.collectionFor(P.find((x) => x.art === 'EPL265'), colls).lock, 'CLIC it!');
  assert.strictEqual(M.collectionFor(P.find((x) => x.factory === 'Бамонт'), colls), null);
});

test('AGT names with the article at the end: the decor is what stands before it', () => {
  const rows = [['Завод', 'Коллекция', 'Артикул', 'Номенклатура'],
    ['AGT', 'MARCO POLO', 'PRK916', 'MARCO POLO V / (8*191*1.200)/SAMOA-PRK916'],
    ['AGT', 'MARCO POLO', 'PRK915', 'MARCO POLO V / 8X191X1200 FLORIDA / PRK915'],
    ['AGT', 'YOGA', 'PRK927', 'YOGA V / 8X191X1200 AC4 /PARKE Mantra-PRK927'],
    ['AGT', 'MOOD', 'PRK1001', 'MOOD V/ (10*325*1195) Marine-PRK1001'],
    ['AGT', 'PRUVA', 'PRK223', 'PRUVA (8*188*1200) ALESTA-PRK223'],
    ['AGT', 'Concept Neo', 'PRK600', 'Concept Neo 10мм PRK600 1,195*0,1545 Casella']];
  assert.deepStrictEqual(M.productsFromRows(rows, 'Ламинат').map((p) => p.decor),
    ['SAMOA', 'FLORIDA', 'Mantra', 'Marine', 'ALESTA', 'Casella']);
});

test('one picture registered for several collections: the file name picks one, otherwise all are offered', () => {
  const E = ['Effect Elegance', 'Effect Premium', 'Effect'].map((coll) => ({ file: 'photos/AGT/PRK903 Everest ' + coll + '.jpg', coll }));
  assert.deepStrictEqual(M.registeredFor(E, 'PRK903 Everest Effect Premium.jpg').map((e) => e.coll), ['Effect Premium']);
  assert.strictEqual(M.registeredFor(E, 'everest.jpg').length, 3);
  assert.deepStrictEqual(M.registeredFor(undefined, 'x.jpg'), []);
});

test('Studio takes the collection named in the query and does not guess silently', () => {
  const E = ['Effect Elegance', 'Effect Premium', 'Effect'].map((coll) => ({ coll }));
  assert.strictEqual(M.pickByCollection('AGT Effect Premium PRK903 Everest', E).p.coll, 'Effect Premium');
  assert.strictEqual(M.pickByCollection('AGT Effect PRK903 Everest', E).p.coll, 'Effect');
  assert.strictEqual(M.pickByCollection('PRK903 Everest', E).unclear.length, 3);
  assert.deepStrictEqual(M.pickByCollection('PRK903', [E[0]]).unclear, []);
});

test('the generator page passes the scale of the photo everywhere a registry photo is opened', () => {
  const html = require('node:fs').readFileSync(require('node:path').join(__dirname, '..', 'index.html'), 'utf8');
  assert.ok(!/\bimg: im\b/.test(html));   // only floorOf(im, reg)
  assert.strictEqual((html.match(/floorOf\(im, /g) || []).length, 4);
});

test('a misspelt decor is corrected for the card, the 1C name stays untouched', () => {
  const nom = 'ЛП 8мм 31кл Fanat 3066 Дуб Серебрянный Aqua Lock';
  const p = M.productsFromRows([HEAD, ['Свисс Кроно', '8/31', 'Fanat', '3066 FN', nom, '8', '31', '-', '']], 'Ламинат');
  assert.equal(p[0].decor, 'Дуб Серебряный');
  assert.equal(p[0].nom, nom);
  const r = M.matchRegistered({ factory: 'Свисс Кроно', art: '3066', decor: 'Дуб Серебряный', coll: 'Fanat' }, p);
  assert.equal(r.list[0].on, true);
});
