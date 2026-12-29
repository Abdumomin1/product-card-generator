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
  assert.strictEqual(cd.data.collectionLogo, '');   // no logo file in the brand: no text instead of it
  assert.strictEqual(cd.data.extra.value, 'E0');
  assert.strictEqual(cd.data.extra.green, true);

  const icons = CardGen.iconsFor(cd.data);
  assert.strictEqual(icons.length, 7);
  assert.deepStrictEqual(icons[0].label, ['Толщина']);
  assert.deepStrictEqual(icons[1].label, ['Класс', 'нагрузки']);
  assert.deepStrictEqual(icons[2].label, ['Износо-', 'стойкость']);
  assert.deepStrictEqual(icons[3].label.filter(Boolean), ['Экокласс']);
  assert.deepStrictEqual(icons[4].label, ['Водостойкий']);   // owner, 2026-12-28: no hours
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
  assert.deepStrictEqual(CardGen.iconsFor(d2)[3].label, ['Пожарная', 'безопасность']);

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

const ICON = 100;

test('icons are spread evenly: the edge margin equals the gap between icons', () => {
  for (let n = 1; n <= 7; n++) {
    const xs = CardGen.iconCenters(n);
    assert.strictEqual(xs.length, n);
    const left = xs[0] - ICON / 2 - 14, right = (1080 - 14) - (xs[n - 1] + ICON / 2);
    assert.ok(Math.abs(left - right) < 0.01, `n=${n}: left ${left} != right ${right}`);
    for (let i = 1; i < n; i++) {
      const gap = xs[i] - xs[i - 1] - ICON;
      assert.ok(Math.abs(gap - left) < 0.01, `n=${n}: gap ${gap} != edge ${left}`);
    }
  }
  assert.strictEqual(JSON.stringify(CardGen.iconCenters(7).map(Math.round)), "[108,252,396,540,684,828,972]");
});

const egP = { factory: 'Эггер Гагарин', art: 'EPL189', decor: 'Дуб', nom: 'ЛП 8мм 33кл фаска EPL189 Дуб', th: 8, cl: 33, ch: true };
const egBrand = CardGen.DEFAULT_BRANDS['Эггер Гагарин'];

test('4th icon is the emission class from the collection, with its source there', () => {
  const d = CardGen.cardData(egP, egBrand, { lock: 'CLIC it!', emission: 'E1', country: 'Россия' }).data;
  assert.strictEqual(d.extra.value, 'E1');
});

test('no 4th-icon data in the collection and no brand source: no 4th icon, and it is reported', () => {
  const r = CardGen.cardData(egP, egBrand, { lock: 'CLIC it!' });
  assert.strictEqual(r.data.extra, null);
  assert.ok(r.miss.includes('эко/доп. значок'));
});

test('water hours without what is protected are not drawn', () => {
  const r = CardGen.cardData(egP, egBrand, { waterHours: '24' });
  assert.strictEqual(r.data.water.length, 0);
});

test('Swiss Krono «Aqua Lock» in the 1C name gives the AquaOut lock and 25 h at the joint (swisskrono.ru/polezno.html)', () => {
  const coll = COLLS.find((x) => x.factory === 'Свисс Кроно' && x.collection === 'Dovod');
  const base = { factory: 'Свисс Кроно', coll: 'Dovod', art: '50427', decor: 'Граньяно', specs: { th: 8, cl: 33, ch: true } };
  const yes = CardGen.cardData(Object.assign({ nom: 'ЛП 8мм 33кл фаска Dovod 50427 Граньяно Aqua Lock' }, base), {}, coll);
  assert.strictEqual(yes.data.lock, 'AquaOut');
  assert.deepStrictEqual(yes.data.water, ['Влагостойкий', 'замок 25 ч']);
  const no = CardGen.cardData(Object.assign({ nom: 'ЛП 8мм 33кл фаска Dovod 50427 Граньяно' }, base), {}, coll);
  assert.strictEqual(no.data.lock, '');
  assert.deepStrictEqual(no.data.water, []);
  const other = CardGen.cardData(Object.assign({}, base, { factory: 'Эггер Гагарин', nom: 'X Aqua Lock' }), {}, coll);
  assert.strictEqual(other.data.lock, '');
});

test('Swiss Krono title: article, decor, collection and «Aqua Lock» from the 1C name (also for plain «Lock»)', () => {
  const coll = COLLS.find((x) => x.factory === 'Свисс Кроно' && x.collection === 'Mediator');
  const brand = { title: '{art} {decor} {coll}' };
  const p = { factory: 'Свисс Кроно', coll: 'Mediator', art: '1876', decor: 'Дуб Маллинс', nom: 'ЛП 8мм 32кл фаска Mediator 1876 Дуб Маллинс Aqua Lock', specs: { th: 8, cl: 32, ch: true } };
  assert.strictEqual(CardGen.cardData(p, brand, coll).data.title, '1876 Дуб Маллинс Mediator Aqua Lock');
  const plain = Object.assign({}, p, { nom: 'ЛП 8мм 32кл 59967 Caspian Дуб Литакия Lock', coll: 'Caspian', art: '59967', decor: 'Дуб Литакия' });
  const cdPlain = CardGen.cardData(plain, brand, coll);
  assert.strictEqual(cdPlain.data.title, '59967 Дуб Литакия Caspian Aqua Lock');
  assert.strictEqual(cdPlain.data.lock, 'AquaOut');
});

test('Kronopol: Aqua Block 24h and Aqua Zero 72h from the 1C name, only for Kronopol', () => {
  const base = { factory: 'Кронопол', art: 'D80194', decor: 'Дуб Хуберто', specs: { th: 8, cl: 33, ch: true } };
  const block = CardGen.cardData(Object.assign({ nom: 'Paloma Aqua block 8мм 80194 1,380*0,242 Дуб Хуберто' }, base), {}, null).data;
  assert.deepStrictEqual(block.water, ['Влагостойкий', 'Aqua Block 24 ч']);
  assert.strictEqual(block.lock, '');
  const zero = CardGen.cardData(Object.assign({ nom: 'Aurum Fiori Aqua Zero 10/33 фаска' }, base), {}, null).data;
  assert.deepStrictEqual(zero.water, ['Влагостойкий', 'Aqua Zero 72 ч']);
  assert.strictEqual(zero.lock, 'Aqua Pearl');
  // Infinity is not in the factory's list of Aqua Zero 72h collections: lock yes, hours no
  const inf = CardGen.cardData(Object.assign({ nom: 'Aurum Infinity Aqua Zero 10/33 фаска' }, base), {}, null).data;
  assert.deepStrictEqual(inf.water, []);
  assert.strictEqual(inf.lock, 'Aqua Pearl');
  const other = CardGen.cardData(Object.assign({}, base, { factory: 'Эггер Гагарин', nom: 'Something Aqua Block' }), {}, null).data;
  assert.deepStrictEqual(other.water, []);
});

test('Egger Home: water drops come only from the collection row', () => {
  const p = { factory: 'Эггер Гагарин', art: 'EHL120', decor: 'Дуб Патока', specs: { th: 8, cl: 33, ch: true } };
  const two = CardGen.cardData(p, {}, { waterNote: 'влагостойкая поверхность', waterDrops: '2', lock: 'CLIC it!' }).data;
  assert.strictEqual(two.waterDrops, 2);
  assert.deepStrictEqual(two.water, ['Влагостойкая', 'поверхность']);
  const none = CardGen.cardData(p, {}, { waterNote: 'влагостойкая поверхность', lock: 'CLIC it!' }).data;
  assert.strictEqual(none.waterDrops, null);
});

test('Uzbekistan has its own country badge, switched off by the owner; the country stays in the data', () => {
  assert.deepStrictEqual(CardGen.COUNTRY_OFF, { 'Узбекистан': true });
  assert.strictEqual(CardGen.COUNTRY_META['Узбекистан'].bottom, 'Uzbekistan');
  const d = CardGen.cardData(egP, egBrand, { country: 'Узбекистан' }).data;
  assert.strictEqual(d.country, 'Узбекистан');
  assert.strictEqual(d.madeInRussia, false);
});

test('AGT collection logo: official file for every collection of the catalog, none for an unknown one', () => {
  global.window = {};
  require('../brands.js');
  const agt = global.window.BRANDS.AGT;
  delete global.window;
  const fs = require('node:fs'), path = require('node:path');
  CardGen.logosOf(agt).forEach((f) => assert.ok(fs.existsSync(path.join(__dirname, '../card', f)), f));
  const logo = (coll, row) => CardGen.cardData({ factory: 'AGT', coll, decor: 'x', specs: {} }, agt, row || null).data.collectionLogo;
  assert.strictEqual(logo('MARCO POLO'), 'agt/marco-polo.png');
  assert.strictEqual(logo('Effect Premium'), 'agt/effect-premium.png');
  assert.strictEqual(logo('Effect', { showCollectionInHeader: false }), '');
  assert.strictEqual(logo('Bella'), '');
});

test('AGT batch data: verified factory catalog completes collections.json, Spark keeps the bevel of the Catalog', () => {
  const M = require('../match.js');
  const row = (coll) => M.mergedCollection({ factory: 'AGT', coll }, COLLS, VERIFIED);
  ['Effect', 'Effect Premium', 'Effect Elegance', 'Natura Line', 'PRUVA', 'MOOD', 'Concept Neo', 'YOGA', 'Spark', 'MARCO POLO'].forEach((c) => {
    assert.strictEqual(row(c).emission, 'E0', c);
    assert.strictEqual(row(c).country, 'Турция', c);   // owner's decision, 2026-12-26
    assert.ok(row(c).ac && row(c).lock && row(c).warrantyYears && row(c).source, c);
  });
  // board seams: only for bevelled floors, at the real board width
  const board = (c, ch) => CardGen.cardData({ factory: 'AGT', coll: c, decor: 'x', specs: { th: 8, cl: 32, ch } }, {}, Object.assign({}, row(c), { thickClass: '' })).data.boardMm;
  assert.strictEqual(board('Effect', true), 191); assert.strictEqual(board('Concept Neo', true), 154.5);
  assert.strictEqual(board('Effect', false), 0); assert.strictEqual(board('PRUVA', false), 0);
  assert.strictEqual(board('MARCO POLO', true), 191); assert.strictEqual(board('MOOD', true), 325);
  assert.strictEqual(board('MOOD', false), 0); assert.strictEqual(board('MOOD', undefined), 0);
  // floor seen from above: boards of the real size cover the whole 1.9 m, joints of neighbours do not meet
  [[191, 1200], [189, 697], [154.5, 935], [325, 895], [191, 890, 143]].forEach(([w, print, seam]) => {
    const all = CardGen.floorBoards(w, print, seam), cols = all.reduce((m, b) => { (m[b.col] = m[b.col] || []).push(b); return m; }, []);
    assert.ok(cols[0][0].x <= 0 && cols[cols.length - 1][0].x + w >= 1900);
    cols.forEach((c, i) => {
      assert.ok(c[0].y <= 0 && c[c.length - 1].y + 1200 >= 1900);
      c.forEach((b, j) => { if (j) assert.ok(Math.abs(b.y - c[j - 1].y - 1200) < 1e-6); });
      if (i) assert.ok(Math.abs(c[0].x - cols[i - 1][0].x - w) < 1e-6 && Math.abs(c[0].y - cols[i - 1][0].y) > 100);
    });
    all.forEach((b) => assert.ok(b.srcX >= 0 && b.srcX + w <= print + 1e-6 && b.srcY >= 0 && b.srcY < print));
    // boards already visible on the photo are cut exactly where they meet
    if (seam) all.forEach((b) => assert.ok(Math.abs(((b.srcX - seam) % w + w) % w) < 1e-6));
  });
  // floor built from the boards of an Egger / Swiss Krono photo: no gaps, real width, every visible part is a real piece of a board
  [['egger-a', 78, 193, 1.0124], ['egger-b', 84, 193, 1.0124], ['swiss', 0, 191, 1.1588], ['swiss', 0, 157, 1.1588],
    ['egger-c', 87, 193, 1.0124], ['egger-d', 85, 193, 1.0124], ['swiss', 0, 191, 1.2461, { width: 1428, height: 1600 }],
    ['swiss-wide', 0, 242, 1.1019, { width: 1600, height: 1538 }]].forEach(([name, x0, w, pxmm, size]) => {
    const plan = CardGen.floorPlan(name, x0, w, size), cols = plan.reduce((m, b) => { (m[b.col] = m[b.col] || []).push(b); return m; }, []);
    assert.ok(cols[0][0].x <= 0 && cols[cols.length - 1][0].x + w >= 1900);
    cols.forEach((c, i) => {
      assert.strictEqual(c[0].y, 0); c.forEach((b, j) => { if (j) assert.ok(Math.abs(b.y - c[j - 1].y - c[j - 1].h) < 1e-6); });
      assert.ok(Math.abs(c[c.length - 1].y + c[c.length - 1].h - 1900) < 1e-6);
      if (i) assert.ok(Math.abs(c[1].y - cols[i - 1][1].y) > 190 && c[0].piece !== cols[i - 1][0].piece);
    });
    plan.forEach((b) => assert.ok(b.sh + 12 >= b.need && Math.abs(b.sw / pxmm - w) < 8 && b.sx >= 0 && b.sy >= 0 && b.sy + b.sh <= 1600, name));
  });
  // props are drawn only when the scale of the floor is known
  const kind = (photo, d) => CardGen.floorKind(photo, d || {});
  assert.deepStrictEqual([kind(null), kind({}), kind({ printMm: 935 }), kind({ printMm: 935 }, { boardMm: 191 }), kind({ layout: 'swiss' }, { plankMm: 157 }),
    kind({ layout: 'swiss' }, { plankMm: 242 }), kind({ viewMm: 1900 })], ['', '', '', 'print', 'boards', '', 'ready']);
  CardGen.PROPS.forEach((p) => assert.ok(require('fs').existsSync(require('path').join(__dirname, '..', 'card', 'props', p.id + '.webp')), p.id));
  // the factory does not say what is protected for 24 h, so the owner chose a badge without hours
  ['Effect', 'Effect Premium', 'Effect Elegance', 'Natura Line', 'YOGA', 'Concept Neo'].forEach((c) => {
    assert.deepStrictEqual(CardGen.cardData({ factory: 'AGT', coll: c, decor: 'x', specs: {} }, {}, Object.assign({}, row(c), { thickClass: '' })).data.water, ['Водостойкий'], c);
  });
  const p = { factory: 'AGT', coll: 'Spark', decor: 'x', specs: { th: 12, cl: 32, ch: false } };
  assert.strictEqual(CardGen.cardData(p, {}, row('Spark')).data.bevel, false);
  assert.strictEqual(row('Spark').country, 'Турция');
  // an entry saved by hand in the Studio does not override the reference row
  const manual = [{ factory: 'AGT', collection: 'Effect', lock: 'X', verifiedBy: 'platform_saved' }];
  assert.strictEqual(M.mergedCollection({ factory: 'AGT', coll: 'Effect' }, COLLS, manual).lock, 'L2C');
  return CardGen.loadProps('').then((res) => assert.deepStrictEqual(res, []));
});

test('wall panels: own facts become icons after the standard ones', () => {
  const p = { factory: 'AGT', art: '239', decor: 'Light Walnut', specs: { th: 18 } };
  const d = CardGen.cardData(p, {}, { emission: 'E0' }).data;
  assert.strictEqual(CardGen.iconsFor(d).length, 2);
  d.facts = [{ top: 'Ширина', bottom: 'панели', value: '121 мм' }];
  const icons = CardGen.iconsFor(d);
  assert.strictEqual(icons.length, 3);
  assert.strictEqual(icons[2].extra.value, '121 мм');
  assert.deepStrictEqual(icons[2].label, ['Ширина', 'панели']);
});

test('AGT profiles: outlines match the factory size', () => {
  const { profiles } = require('../data/agt_profiles.json');
  const size = { 'LB-3771': [121, 18], 'LB-2050': [144, 18], 'LB-2200': [100, 18], 'LB-3783': [158, 12], 'LB-3821': [128, 18] };
  assert.deepStrictEqual(Object.keys(profiles).sort(), Object.keys(size).sort());
  for (const [m, [w, h]] of Object.entries(size)) {
    const xs = profiles[m].map((p) => p[0]), ys = profiles[m].map((p) => p[1]);
    assert.ok(Math.abs(Math.max(...xs) - Math.min(...xs) - w) <= 0.6, m + ' width');
    assert.ok(Math.abs(Math.max(...ys) - Math.min(...ys) - h) <= 0.6, m + ' height');
  }
});

test('AGT wall panels: the decor on the card is named as in 1C', () => {
  const { items } = require('../incoming/agt-panels/list.json');
  const norm = (t) => t.toLowerCase().replace(/\s+/g, ' ');
  for (const it of items.filter((x) => x.confirmed)) for (const nom of it.nomenclature) {
    const name = norm(nom).replace(/^.*\d\*0,\d+ /, '');      // after the size: "Matt Teak"
    assert.strictEqual(norm(it.decor), name, nom);
  }
});

test('the bottom block is raised on every card, whatever the factory (the owner, 2026-12-29)', () => {
  assert.strictEqual(CardGen.BOTTOM_LIFT, 24);
  const src = require('fs').readFileSync(require('path').join(__dirname, '../card/cardgen.js'), 'utf8');
  assert.match(src, /g\.translate\(0, -BOTTOM_LIFT\);\s+smoothRect\(g, 3, 862,/);
});
