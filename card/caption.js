/* Текст к карточке для рассылки дилерам через Telegram-бот @maff_uz_bot.
 *
 * Формат Maff, эталон EPL265 (утверждён 12.12.2026) — тот же, что у maff-dealer-promo/promo/card_text.py.
 * Если меняется формат там, менять и здесь: тест tests/caption.test.js держит эталон.
 *
 * Откуда что берётся — как на самой карточке:
 *   толщина, класс, фаска, номенклатура — таблица «Каталог»;
 *   производитель, коллекция, гарантия, замок, влагостойкость, AC, страна — data/collections.json (сайт завода).
 * Чего нет в источнике — строки нет (попадает в todo). Цен и сумм нет: у дилеров разные цены.
 */
(function (root) {
  'use strict';

  var LIMIT = 1024;                      // лимит подписи к фото в Telegram
  var FORMATS = {
    in_stock: { head: '✅ В наличии на складе Maff', dir: '3_в_наличии', label: 'В наличии' },
    new_arrival: { head: 'Новый Декор 🆕', dir: '1_новинки', label: 'Новый декор' },
    hit: { head: '🔥 Хит недели', dir: '2_хиты', label: 'Хит недели' },
    special_price: { head: '💰 Спеццена до {until}', dir: '4_спеццена', label: 'Спеццена до даты', need: 'until' },
    low_stock: { head: '⏳ Осталось {left}', dir: '5_осталось', label: 'Осталось (остаток из 1С)', need: 'left' },
  };
  var FLAGS = { 'Россия': ' 🇷🇺', 'Беларусь': ' 🇧🇾', 'Китай': ' 🇨🇳', 'Германия': ' 🇩🇪', 'Турция': ' 🇹🇷',
    'Узбекистан': ' 🇺🇿', 'Казахстан': ' 🇰🇿', 'Бельгия': ' 🇧🇪', 'Польша': ' 🇵🇱' };
  var AC_CLASS = { '3': '31', '4': '32', '5': '33', '6': '34' };   // EN 13329: AC ↔ класс нагрузки
  var SIDE_RE = /\s*\((Left|Right|Лев\S*|Прав\S*)\)/ig;

  /** 8 → 8️⃣, 33 → 3️⃣3️⃣ (так принято в Maff). */
  function keycaps(v) {
    return String(v).replace(/\d/g, function (d) { return d + '️⃣'; });
  }

  /** Название декора для строки «Декор:» — как в 1С, без (Left)/(Right): дилер ищет позицию в боте по нему. */
  function decorName(p) {
    return String(p.nom || '').replace(SIDE_RE, '').replace(/\s+/g, ' ').trim();
  }

  /**
   * p — товар из Match.productsFromRows, coll — строка data/collections.json (или null),
   * fmt — ключ FORMATS, opts.until / opts.left — дата спеццены и остаток, их вводит человек.
   * → { text, todo: [...], ok } ; ok = false — текст отправлять нельзя (нет обязательного значения).
   */
  function build(p, coll, fmt, opts) {
    opts = opts || {};
    var f = FORMATS[fmt] || FORMATS.in_stock, todo = [];
    var need = f.need && String(opts[f.need] || '').trim();
    if (f.need && !need) todo.push(f.need === 'until' ? 'не указана дата спеццены' : 'не указан остаток из 1С');
    var s = p.specs || {};
    var th = s.th ? String(s.th) : '', cl = s.cl ? String(s.cl) : '', ch = s.ch;
    var c = coll || null;
    if (!c) todo.push('нет строки коллекции в data/collections.json — производитель, гарантия, замок, влагостойкость, страна');

    // Завод — главный источник: значение каталога, которое он опровергает, не пишем,
    // и характеристики коллекции тоже (правило 4 CLAUDE.md, как на карточке).
    if (c && c.thickClass) {
      var src = c.thickClass.split('/'), clash = false;
      if (src[0] && th && th !== src[0]) { todo.push('толщина: каталог ' + th + ', завод ' + src[0]); th = ''; clash = true; }
      if (src[1] && cl && cl !== src[1]) { todo.push('класс: каталог ' + cl + ', завод ' + src[1]); cl = ''; clash = true; }
      if (clash) { c = null; todo.push('характеристики коллекции не пишу, пока каталог спорит с заводом'); }
    }
    var v = function (k) { return c && c[k] ? String(c[k]) : ''; };

    var bevel = ch === true ? '+' : ch === false ? '-' : '';
    if (v('bevel') === '+' || v('bevel') === '-') {
      if (bevel && bevel !== v('bevel')) todo.push('фаска: в каталоге «' + bevel + '», у завода «' + v('bevel') + '» — пишу по заводу, каталог поправить');
      bevel = v('bevel');
    }
    var nom = String(p.nom || '').toLowerCase();
    var inName = /без\s*фаск/.test(nom) ? '-' : /фаск/.test(nom) ? '+' : '';
    if (bevel && inName && inName !== bevel) {
      todo.push('фаска: в названии 1С «' + (inName === '-' ? 'без фаски' : 'фаска') + '», а по данным — наоборот; не пишу');
      bevel = '';
    }

    var ac = v('ac');
    if (ac && AC_CLASS[ac] !== cl) { todo.push('AC' + ac + ' не сходится с классом ' + (cl || '?') + ' — AC не пишу'); ac = ''; }
    var hours = v('waterHours'), note = v('waterNote');
    // Часы без указания, что защищено (замок или вся доска), ничего не говорят — не пишем (card_text.py, 15.12.2026).
    if (hours && !note) { todo.push('влагостойкость ' + hours + ' ч: в источнике не сказано, что защищено — не пишу'); hours = ''; }
    var water = hours ? keycaps(hours) + ' ч' + (note ? ' (' + note + ')' : '') : note;
    var war = v('warrantyYears');
    var warText = war ? keycaps(war) + ' лет' + (v('warrantyNote') ? ' (' + v('warrantyNote') + ')' : '') : '';
    var country = v('country');

    var absent = [];
    var lines = [f.head.replace('{until}', need).replace('{left}', need)];
    if (v('maker')) lines.push('От производителя ' + v('maker') + '.');
    if (v('name')) lines.push('Коллекция ' + v('name') + ':');
    [
      ['Толщина', th && keycaps(th) + ' мм'],
      ['Класс нагрузки', cl && keycaps(cl) + ' класс'],
      ['Класс износостойкости', ac && 'AC' + keycaps(ac)],
      ['Гарантия от производителя', warText],
      ['Отделка', bevel === '+' ? 'С фаской' : bevel === '-' ? 'Без фаски' : ''],
      ['Тип соединения замка', v('lock')],
      ['Влагостойкость', water],
      ['Производство', country && country + (FLAGS[country] || '')],
    ].forEach(function (x) {
      if (x[1]) lines.push('• ' + x[0] + ': ' + x[1]);
      else if (c || x[0] === 'Толщина' || x[0] === 'Класс нагрузки' || x[0] === 'Отделка') absent.push(x[0].toLowerCase());
    });
    if (absent.length) todo.push('нет в источнике (строки нет): ' + absent.join(', '));
    lines.push('Декор: ' + decorName(p));

    var text = lines.join('\n');
    if (text.length > LIMIT) todo.push('текст ' + text.length + ' символов — больше лимита Telegram ' + LIMIT);
    return { text: text, todo: todo, ok: !(f.need && !need) && text.length <= LIMIT };
  }

  /**
   * Ключ «одна карточка на декор»: Left/Right в 1С и пары Joss Beaumont «А»/«Б» — одна карточка
   * (решение 12.12.2026, как в promo_pack.py).
   */
  function decorKey(p) {
    return decorName(p).toLowerCase().replace(/(\d)(F2C)[LR]\b/ig, '$1$2').replace(/\s+[аaбb]$/i, '');
  }

  var api = { build: build, FORMATS: FORMATS, LIMIT: LIMIT, keycaps: keycaps, decorName: decorName, decorKey: decorKey };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Caption = api;
})(typeof window !== 'undefined' ? window : this);
