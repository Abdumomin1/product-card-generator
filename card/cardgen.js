/**
 * Карточка товара 1080×1080 по шаблону Maff: фото декора, плашка бренда, «Сделано в России»,
 * нижняя панель с названием и значками характеристик.
 *
 * Весь текст рисуется из данных товара и настроек бренда и всегда вписывается в отведённое место:
 * если строка не помещается — уменьшается шрифт, а не вылезает за рамку.
 * Из картинок берутся только логотип и три значка без текста (вода, фаска, замок).
 *
 * Откуда значения: толщина, класс, фаска — строка таблицы «Каталог»; AC, замок, влагостойкость,
 * «Сделано в России» — строка коллекции из data/collections.json (с официального сайта завода,
 * источник записан там же). Настройки завода (brands.js) — только оформление: логотип, заголовок, подписи.
 */
(function (root) {
  'use strict';

  var W = 1080, H = 1080;
  var CREAM = '#F5F6EC', GOLD = '#F7D058', NAVY = '#112C47', TITLE = '#354D67', GREEN = '#0B7A0B';
  var DIR = root.CARD_DIR || './card/';

  /** Оформление по умолчанию. Характеристик здесь нет — они только из data/collections.json. */
  var DEFAULT_BRANDS = {
    'Эггер Гагарин': { logo: 'logo-egger-official.png', logoSource: 'https://www.egger-russia.ru/', name: 'ЭГГЕР', title: '{art} {decor}', bevelYes: 'С фаской', bevelNo: 'Без фаски' },
  };

  var AC_BY_CLASS = { 31: 'AC3', 32: 'AC4', 33: 'AC5', 34: 'AC6' };

  // ───────── загрузка шрифтов и картинок ─────────
  var images = {}, ready = null;
  function loadImage(src) {
    return new Promise(function (res) {
      var im = new Image();
      im.onload = function () { res(im); };
      im.onerror = function () { res(null); };
      im.src = src;
    });
  }
  function asset(name) {
    if (!name) return Promise.resolve(null);
    if (images[name] !== undefined) return Promise.resolve(images[name]);
    return loadImage(DIR + name).then(function (im) { images[name] = im; return im; });
  }
  function init() {
    if (ready) return ready;
    var fonts = [
      ['lato-black-italic.woff2', { weight: '900', style: 'italic' }],
      ['lato-bold-italic.woff2', { weight: '700', style: 'italic' }],
      ['lato-bold.woff2', { weight: '700', style: 'normal' }],
    ].map(function (f) {
      var face = new FontFace('MaffLato', 'url(' + DIR + f[0] + ')', f[1]);
      return face.load().then(function (x) { document.fonts.add(x); }, function () {});
    }).concat((COUNTRY_OFF['Узбекистан'] ? [] : [['MaffScript', 'kaushan-script.woff2'], ['MaffSans', 'montserrat-semibold.woff2']]).map(function (f) {
      // шрифты плашки «Made in Uzbekistan» (лицензия OFL — card/*.OFL.txt)
      return new FontFace(f[0], 'url(' + DIR + f[1] + ')').load().then(function (x) { document.fonts.add(x); }, function () {});
    }));
    var pics = ['icon-water.png', 'icon-bevel.png', 'icon-nobevel.png', 'made-in-russia.png', 'made-in-turkiye.png'].map(asset);
    ready = Promise.all(fonts.concat(pics));
    return ready;
  }

  // ───────── текст, который не выходит за рамку ─────────
  function font(style, weight, size) { return style + ' ' + weight + ' ' + size + 'px MaffLato, Arial, sans-serif'; }

  /** Рисует строку по центру (cx, cy); шрифт уменьшается, пока строка не поместится в maxW. */
  function fitText(g, text, cx, cy, maxW, style, weight, size, minSize, color) {
    text = String(text == null ? '' : text).trim();
    if (!text) return size;
    var s = size;
    g.font = font(style, weight, s);
    while (s > minSize && g.measureText(text).width > maxW) { s -= 0.5; g.font = font(style, weight, s); }
    g.fillStyle = color; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text, cx, cy, maxW);          // maxW — последняя страховка: браузер сожмёт строку, но не выпустит
    return s;
  }

  /** Подпись значка: одна или две строки по центру (cx, cy). */
  function fitLines(g, lines, cx, cy, maxW, size, lineH) {
    lines = lines.filter(Boolean);
    var y0 = cy - (lines.length - 1) * lineH / 2;
    lines.forEach(function (t, i) { fitText(g, t, cx, y0 + i * lineH, maxW, 'italic', '900', size, 12, NAVY); });
  }

  var CAPTION_SIZE = 22;
  /** Один размер подписей на всю карточку: самый крупный, при котором помещается каждая. labels — [{ lines, room }]. */
  function captionSize(g, labels) {
    var s = CAPTION_SIZE;
    labels.forEach(function (l) {
      l.lines.filter(Boolean).forEach(function (t) {
        g.font = font('italic', '900', s);
        while (s > 12 && g.measureText(t).width > l.room) { s -= 0.5; g.font = font('italic', '900', s); }
      });
    });
    return s;
  }

  // ───────── фигуры шаблона ─────────
  function roundRect(g, x, y, w, h, tl, tr, br, bl) {
    g.beginPath();
    g.moveTo(x + tl, y);
    g.lineTo(x + w - tr, y); g.arcTo(x + w, y, x + w, y + tr, tr);
    g.lineTo(x + w, y + h - br); g.arcTo(x + w, y + h, x + w - br, y + h, br);
    g.lineTo(x + bl, y + h); g.arcTo(x, y + h, x, y + h - bl, bl);
    g.lineTo(x, y + tl); g.arcTo(x, y, x + tl, y, tl);
    g.closePath();
  }
  /**
   * Прямоугольник с плавными углами, как у иконок iPhone: угол — четверть суперэллипса, а не дуга круга,
   * поэтому прямая переходит в скругление без излома. Размер угла — сколько он занимает по каждой стороне.
   */
  var SMOOTH = 3;
  function smoothRect(g, x, y, w, h, tl, tr, br, bl, smooth) {
    var N = 24, e = 2 / (smooth || SMOOTH);
    function corner(cx, cy, r, sx, sy, fromSide) {      // cx, cy — центр угла; sx, sy — куда он смотрит
      for (var i = 0; i <= N; i++) {
        var a = (fromSide ? i : N - i) / N * Math.PI / 2;
        g.lineTo(cx + sx * r * Math.pow(Math.max(0, Math.cos(a)), e), cy + sy * r * Math.pow(Math.max(0, Math.sin(a)), e));
      }
    }
    g.beginPath();
    g.moveTo(x + tl, y);
    corner(x + w - tr, y + tr, tr, 1, -1, false);
    corner(x + w - br, y + h - br, br, 1, 1, true);
    corner(x + bl, y + h - bl, bl, -1, 1, false);
    corner(x + tl, y + tl, tl, -1, -1, true);
    g.closePath();
  }
  /** Рамка-«капля»: плавные углы-суперэллипсы, правый верхний острее, как в шаблоне. */
  var LOGO_PAD = 34;   // отступ логотипа от краёв плашки (владелец, 26.12.2026: без лишнего воздуха)
  // середина подписи: над значком — между названием (905) и рамкой (974), под значком — между рамкой (1026) и краем карточки (1080)
  var CAPTION_HIGH = 942, CAPTION_LOW = 1054;
  var ICON_SMOOTH = 2.2;   // рамка значка: 2 — чистый эллипс, больше — ближе к квадрату (владелец, 26.12.2026: круглее, чем 3)
  var ICON_W = 100;    // рамки и PNG-значки — один размер 100×98 (калибровка Antigravity, 18.12.2026)
  function dropFrame(g, cx, cy) {
    var w = ICON_W - 6, h = 92, x = cx - w / 2, y = cy - h / 2;   // с обводкой 6 px снаружи выходит 100×98
    smoothRect(g, x, y, w, h, 46, 18, 46, 46, ICON_SMOOTH);
    g.lineWidth = 6; g.strokeStyle = NAVY; g.stroke();
  }
  /** Рисунок из PNG без его круглой рамки (вырезается по внутреннему краю) в общей рамке значков. */
  function pngIcon(g, im, cx, cy) {
    g.save();
    g.translate(cx, cy); g.scale(1.05, 1.05);
    roundRect(g, -43, -42, 86, 84, 42, 5, 42, 42);
    g.clip();
    g.drawImage(im, -50, -49, 100, 98);
    g.restore();
    dropFrame(g, cx, cy);
  }
  // Замок: две доски перед защёлкиванием, координаты от центра значка. Линия тоньше рамки (6) в 1,7 раза, как у значка фаски.
  var LOCK_LINE = 3.6;
  var LOCK_TOP = [[50, -31], [0, -10], [4, -1], [-5, 3], [-1, 12], [17, 4], [17, -3], [26, -7], [31, 1], [50, -7]];
  var LOCK_BOTTOM = [[-50, 7], [-13, 7], [-13, 16], [-23, 16], [-23, 26], [-4, 26], [1, 19], [13, 19], [13, 35], [-50, 35]];
  function lockIcon(g, cx, cy) {
    g.save();
    smoothRect(g, cx - 47, cy - 46, 94, 92, 46, 18, 46, 46, ICON_SMOOTH);
    g.clip();
    g.translate(cx, cy - 3);
    g.strokeStyle = NAVY; g.lineWidth = LOCK_LINE; g.lineCap = 'round'; g.lineJoin = 'round';
    [LOCK_TOP, LOCK_BOTTOM].forEach(function (p) {
      g.beginPath(); g.moveTo(p[0][0], p[0][1]);
      for (var i = 1; i < p.length - 1; i++) g.arcTo(p[i][0], p[i][1], p[i + 1][0], p[i + 1][1], 2.4);
      g.lineTo(p[p.length - 1][0], p[p.length - 1][1]); g.stroke();
    });
    g.restore();
    dropFrame(g, cx, cy);
  }
  /**
   * Доски на карточке — вертикально. Горизонтальное фото (шире, чем выше: у Эггера доски лежат
   * поперёк) поворачивается на 90°. Файл реестра не меняется — поворот только при рисовании.
   */
  function upright(img) {
    if (!img || img.width <= img.height || (LAYOUTS[img.layout] || {}).asIs) return img;
    var c = document.createElement('canvas');
    c.width = img.height; c.height = img.width;
    var g = c.getContext('2d');
    g.translate(c.width, 0); g.rotate(Math.PI / 2); g.drawImage(img, 0, 0);
    return c;
  }
  function drawCover(g, img, x, y, w, h) {
    var k = Math.max(w / img.width, h / img.height);
    var sw = w / k, sh = h / k;
    g.drawImage(img, (img.width - sw) / 2, (img.height - sh) / 2, sw, sh, x, y, w, h);
  }

  /**
   * Пол сверху. Фото завода «Декор» — сплошной рисунок без стыков (photo.printMm — сколько мм пола на нём),
   * и товар с фаской выглядит как без неё. Собираем из него пол, как при взгляде сверху: VIEW_MM пола на карточке,
   * доски настоящей ширины и длины, каждая — из своего места рисунка, между ними канавка фаски. Цвет и рисунок не меняются.
   */
  var VIEW_MM = 1900, BOARD_LEN = 1200, FADE_MM = 90;
  var GROOVE_DARK = 0.5;   // насколько фаска темнее доски
  var STAGGER = [0.36, 0.71, 0.17, 0.54, 0.86, 0.28, 0.63, 0.45];
  /** Доски на карточке, мм: x, y — левый верхний угол; srcX, srcY — откуда рисунок; flip — доска развёрнута на 180°.
   *  seamMm — если доски уже видны на фото: расстояние от левого края до любой границы, доску берём ровно от границы до границы. */
  function floorBoards(boardMm, printMm, seamMm) {
    var n = Math.ceil(VIEW_MM / boardMm), x0 = (VIEW_MM - n * boardMm) / 2, free = Math.max(0, printMm - boardMm), out = [], k = 0;
    var first = seamMm ? seamMm % boardMm : 0, whole = Math.max(1, Math.floor((printMm - first) / boardMm + 0.02));
    for (var i = 0; i < n; i++) {
      for (var y = (STAGGER[i % STAGGER.length] - 1) * BOARD_LEN; y < VIEW_MM; y += BOARD_LEN, k++) {
        out.push({
          col: i, x: x0 + i * boardMm, y: y, flip: k % 2 === 1,
          srcX: seamMm ? Math.min(free, first + (k * 2 + i) % whole * boardMm) : free * ((k * 0.618034) % 1),
          srcY: (printMm - FADE_MM) * ((k * 0.381966 + 0.1) % 1),
        });
      }
    }
    return out;
  }
  function drawBoards(g, photo, boardMm) {
    var P = photo.printMm, k = W / VIEW_MM, size = Math.round(P * k), step = Math.round((P - FADE_MM) * k), len = BOARD_LEN * k;
    var canvas = function (w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').imageSmoothingQuality = 'high'; return c; };
    var one = canvas(size, size), s = one.getContext('2d');
    drawCover(s, photo, 0, 0, size, size);
    // Рисунок на фото короче доски: продолжаем его вдоль волокон, верх следующей копии плавно проступает поверх предыдущей.
    var long = canvas(size, Math.ceil(step + len) + size), l = long.getContext('2d');
    l.drawImage(one, 0, 0);
    // Где доски уже видны на фото (Marco Polo), верх темнее низа: там продолжаем зеркально, иначе на доске видно пятно.
    if (photo.seamMm) for (var m = 1; m * size < long.height; m++) {
      l.save(); l.translate(0, (m + m % 2) * size); l.scale(1, m % 2 ? -1 : 1); l.drawImage(one, 0, 0); l.restore();
    } else {
      var soft = canvas(size, size), f = soft.getContext('2d'), fade = f.createLinearGradient(0, 0, 0, size - step);
      fade.addColorStop(0, 'rgba(0,0,0,0)'); fade.addColorStop(1, '#000');
      f.drawImage(one, 0, 0); f.globalCompositeOperation = 'destination-in'; f.fillStyle = fade; f.fillRect(0, 0, size, size);
      for (var y = step; y < long.height; y += step) l.drawImage(soft, 0, y);
    }

    var boards = floorBoards(boardMm, P, photo.seamMm);
    boards.forEach(function (b) {
      var x = Math.round(b.x * k), w = Math.round((b.x + boardMm) * k) - x, top = Math.round(b.y * k), h = Math.round((b.y + BOARD_LEN) * k) - top;
      var sx = Math.min(size - w, Math.round(b.srcX * k)), sy = Math.round(b.srcY * k);
      g.save(); g.translate(x + w / 2, top + h / 2); if (b.flip) g.rotate(Math.PI);
      g.drawImage(long, Math.max(0, sx), sy, w, h, -w / 2, -h / 2, w, h);
      g.restore();
    });
    drawGrooves(g, one, 1, boards.map(function (b) { return { col: b.col, x: b.x, y: b.y, w: boardMm, h: BOARD_LEN }; }));
  }
  /** Канавки между досками. alpha 1 — фаска; меньше — тонкий стык товара без фаски. boards — мм: col, x, y, w, h. */
  function drawGrooves(g, one, alpha, boards) {
    var k = W / VIEW_MM, thick = alpha < 1 ? 1 : 2;
    var canvas = function (w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    // Фаска — средний цвет самого декора, затемнённый вдвое (замер по съёмкам настоящих досок, docs/card-design.md).
    // Цвет берём ужатием фото до точки, без чтения пикселей: у картинки с диска оно запрещено браузером.
    var tone = [32, 1].reduce(function (src, n) { var t = canvas(n, n); t.getContext('2d').drawImage(src, 0, 0, n, n); return t; }, one);
    var q = tone.getContext('2d'); q.fillStyle = 'rgba(0,0,0,' + GROOVE_DARK + ')'; q.fillRect(0, 0, 1, 1);
    var groove = function (x, y, w, h) {
      var v = h > w;
      if (alpha === 1) { g.globalAlpha = 0.35; g.drawImage(tone, v ? x - 1 : x, v ? y : y - 1, v ? 4 : w, v ? h : 4); }
      g.globalAlpha = alpha; g.drawImage(tone, x, y, w, h); g.globalAlpha = 1;
    };
    boards.forEach(function (b) {
      var x = Math.round(b.x * k), w = Math.round((b.x + b.w) * k) - x;
      if (b.y > 0) groove(x, Math.round(b.y * k) - 1, w, thick);
      if (b.col) groove(x - 1, Math.round(b.y * k), thick, Math.round(b.h * k));
    });
  }

  /**
   * Фото, где пол уже собран из досок (Эггер, Свисс Кроно): вырезаем доски и укладываем VIEW_MM пола.
   * step — ширина доски на фото, px; joints — поперечные стыки в каждой колонке, px (замер, вертикальное фото);
   * range — где на карточке стык: так видимой части доски всегда хватает настоящей доски с фото.
   */
  var LAYOUTS = {
    'egger-a': { step: 195.4, board: [193, 1292], height: 1600, joints: [[560], [230, 1540], [1210]], range: [500, 1150] },
    'egger-b': { step: 195.4, board: [193, 1292], height: 1600, joints: [[380], [60, 1370], [1040]], range: [500, 1150] },
    'egger-c': { step: 195.4, board: [193, 1292], height: 1600, joints: [[60, 1370], [1040], [710]], range: [503, 1110] },
    'egger-d': { step: 195.4, board: [193, 1292], height: 1600, joints: [[880], [560], [230, 1540]], range: [503, 1110] },
    // Свисс Кроно: на фото ровно шесть досок, у каждой второй стык посередине; размер кадра разный — шаг считаем по фото.
    // Доски на фото уже стоят вертикально, даже если оно шире, чем выше, — не поворачиваем.
    'swiss': { cols: 6, step: 221.33, board: [191, 1380], height: 1600, joints: [[], [800], [], [800], [], [800]], range: [300, 1230], asIs: true },
    'swiss-wide': { cols: 6, step: 266.67, board: [242, 1380], height: 1538, joints: [[769], [], [769], [], [769], []], range: [220, 1330], asIs: true },
  };
  var PLAN_STAGGER = [0.36, 0.71, 0.17, 0.54, 0.86, 0.28, 0.63, 0.02];   // стыки соседних досок — не ближе 190 мм
  var SEEN_MM = 1530;        // ниже — панель характеристик
  /** Раскладка под размер кадра: size — { width, height } вертикального фото. */
  function layoutOf(name, size) {
    var L = LAYOUTS[name];
    if (!L || !L.cols || !size) return L;
    return { step: size.width / L.cols, board: L.board, height: size.height, range: L.range, asIs: L.asIs,
      joints: L.joints.map(function (j) { return j.map(function () { return size.height / 2; }); }) };
  }
  /** План пола, мм (plankMm — ширина доски из «Каталога», если она уже доски на фото: лишнее срезаем с двух сторон): доска (col, x, y, w, h) и откуда она на фото, px (sx, sy, sw, sh), flip — развёрнута на 180°. */
  function floorPlan(name, x0, plankMm, size) {
    var L = layoutOf(name, size), bw = plankMm || L.board[0], cut = (1 - bw / L.board[0]) * L.step / 2, len = L.board[1], pxmm = L.step / L.board[0], pieces = [], out = [];
    L.joints.forEach(function (j, i) {
      [0].concat(j).forEach(function (a, n) {
        var b = n < j.length ? j[n] : L.height;
        pieces.push({ strip: i, sx: x0 + i * L.step + Math.max(3, cut), sw: L.step - 2 * Math.max(3, cut), sy: a + 4, sh: b - a - 8, used: 0 });
      });
    });
    var n = Math.ceil(VIEW_MM / bw), left = (VIEW_MM - n * bw) / 2, prev = [];
    for (var c = 0; c < n; c++) {
      var joint = L.range[0] + (L.range[1] - L.range[0]) * PLAN_STAGGER[c % PLAN_STAGGER.length], now = [];
      for (var y = joint - len; y < VIEW_MM; y += len) {
        var top = Math.max(0, y), h = Math.min(VIEW_MM, y + len) - top, need = Math.max(0, Math.min(SEEN_MM, y + len) - top) * pxmm;
        var best = null, score = Infinity;
        pieces.forEach(function (p) {
          var s = (p.sh + 12 < need ? 1000 + need - p.sh : 0) + p.used * 10 + (prev.indexOf(p) >= 0 ? 60 : 0) + (now.indexOf(p) >= 0 ? 15 : 0) + p.sh / 400;
          if (s < score) { score = s; best = p; }
        });
        out.push({ col: c, x: left + c * bw, y: top, w: bw, h: h, need: need, piece: best,
          sx: best.sx, sy: best.sy, sw: best.sw, sh: best.sh, flip: best.used % 2 === 1, fromEnd: best.used % 4 > 1 });
        best.used++; now.push(best);
      }
      prev = now;
    }
    return out;
  }
  function drawFloor(g, photo, bevel, plankMm) {
    var img = upright(photo), k = W / VIEW_MM, plan = floorPlan(photo.layout, photo.layoutX || 0, plankMm, img);
    var L = layoutOf(photo.layout, img), pxmm = L.step / L.board[0];
    plan.forEach(function (b) {
      var x = Math.round(b.x * k), w = Math.round((b.x + b.w) * k) - x, y = Math.round(b.y * k), h = Math.round((b.y + b.h) * k) - y;
      var ph = Math.round(b.sh / pxmm * k), c = document.createElement('canvas'); c.width = w; c.height = ph;
      var q = c.getContext('2d'); q.imageSmoothingQuality = 'high';
      if (b.flip) { q.translate(w, ph); q.rotate(Math.PI); }
      q.drawImage(img, b.sx, b.sy, b.sw, b.sh, 0, 0, w, ph);
      var off = b.fromEnd ? Math.max(0, ph - h) : 0, part = Math.min(h, ph - off);
      // Доска длиннее куска на фото — только под панелью: там продолжаем зеркально.
      for (var done = part, m = 1; done < h; done += ph, m++) {
        g.save(); g.beginPath(); g.rect(x, y + done, w, h - done); g.clip(); g.translate(x, y + done + (m % 2 ? ph : 0)); g.scale(1, m % 2 ? -1 : 1); g.drawImage(c, 0, 0); g.restore();
      }
      g.drawImage(c, 0, off, w, part, x, y, w, part);
    });
    drawGrooves(g, img, bevel ? 1 : 0.35, plan);
  }

  // ───────── данные карточки ─────────
  function titleOf(tpl, p) {
    var th = p.specs && p.specs.th, cl = p.specs && p.specs.cl;
    return String(tpl || '{art} {decor}')
      .replace(/\{art\}/g, p.art || '').replace(/\{decor\}/g, p.decor || '')
      .replace(/\{th\}/g, th || '').replace(/\{cl\}/g, cl || '').replace(/\{coll\}/g, p.coll || '')
      .replace(/\s+/g, ' ').trim();
  }

  /** «влагостойкая поверхность» → ['Влагостойкая', 'поверхность']: подпись в две строки. */
  function twoLines(text) {
    var w = String(text || '').trim().split(/\s+/).filter(Boolean);
    if (!w.length) return [];
    w[0] = w[0].charAt(0).toUpperCase() + w[0].slice(1);
    if (w.length < 2) return w;
    var half = Math.ceil(w.length / 2);
    return [w.slice(0, half).join(' '), w.slice(half).join(' ')];
  }

  /** Выбирает 4-й значок карточки из характеристик коллекции (или запасной из brand при наличии extraSource). */
  function resolveExtra(coll, brand) {
    var pref = coll && coll.extraPreference;
    var candidates = {
      emission: coll && coll.emission ? { top: 'Экокласс', bottom: '', value: String(coll.emission), green: true } : null,
      fireClass: coll && coll.fireClass ? { top: 'Пожарная', bottom: 'безопасность', value: String(coll.fireClass), green: false } : null,
      tech: coll && coll.techBadge ? { top: 'Технология', bottom: String(coll.techBadge), value: String(coll.techBadge), green: false } : null,
      warranty: coll && coll.warrantyYears ? { top: 'Гарантия', bottom: 'завода', value: String(coll.warrantyYears) + ' лет', green: false } : null,
    };
    if (pref && candidates[pref]) return candidates[pref];
    var order = ['emission', 'fireClass', 'tech', 'warranty'];
    for (var i = 0; i < order.length; i++) {
      if (candidates[order[i]]) return candidates[order[i]];
    }
    if (brand && brand.extraValue && brand.extraSource) {
      return {
        top: brand.extraTop || '',
        bottom: brand.extraBottom || '',
        value: String(brand.extraValue),
        green: !!brand.extraGreen,
      };
    }
    return null;
  }

  /**
   * Что нарисовать для товара. Возвращает { data, miss } — miss: каких значков нет и почему.
   * brand — оформление завода; coll — строка коллекции из data/collections.json / verified_products.json (или null).
   * Чего нет в источнике — того значка нет на карточке. Ничего не придумываем и не выводим из класса.
   */
  function cardData(p, brand, coll) {
    brand = brand || { name: p.factory || '' };
    var s = p.specs || {}, miss = [];
    var th = s.th, cl = s.cl, ch = s.ch;
    if (coll && coll.thickClass) {
      // завод — главный источник: значение каталога, которое он опровергает, не рисуем
      var src = coll.thickClass.split('/'), clash = false;
      if (src[0] && th && String(th) !== src[0]) { miss.push('толщина (каталог ' + th + ', завод ' + src[0] + ')'); th = 0; clash = true; }
      if (src[1] && cl && String(cl) !== src[1]) { miss.push('класс (каталог ' + cl + ', завод ' + src[1] + ')'); cl = 0; clash = true; }
      if (clash) coll = null;
    }
    if (coll && coll.bevel && (coll.bevel === '+' || coll.bevel === '-')) ch = coll.bevel === '+';
    if (!th) miss.push('толщина');
    if (!cl) miss.push('класс');
    if (ch !== true && ch !== false) miss.push('фаска');
    if (!coll) miss.push('нет строки коллекции в справочнике — AC, эко/доп., замок, влагостойкость, страна');

    var ac = '';
    if (coll && coll.ac) {
      if (AC_BY_CLASS[cl] === 'AC' + coll.ac) ac = 'AC' + coll.ac;
      else miss.push('AC' + coll.ac + ' не сходится с ' + (cl || '?') + ' классом');
    } else if (coll) miss.push('AC');
    var lock = coll && coll.lock || '';
    // «Aqua Lock» (или просто «Lock», как у 59967 Caspian) в названии 1С у Свисс Кроно = замок AquaOut (решение владельца 18.12.2026). Цифра — с сайта завода:
    // https://swisskrono.ru/polezno.html «AquaOut — … устойчивость к воздействию влаги в месте стыка панелей до 25 часов».
    var aquaOut = coll && p.factory === 'Свисс Кроно' && /aqua\s*(?:lock|out)|\block\b/i.test(p.nom || '');
    if (aquaOut && !lock) lock = 'AquaOut';
    // Кронопол: технология в названии 1С = официальное название коллекции на сайте завода (www.swisskrono.com/pl-ru, 18.12.2026).
    // «Aqua Block 24h» — «withstand 24 hours of spilled liquid on the floor surface» (страница KRONOPOL PLATINIUM).
    // «Aqua Zero 72h» — плита HDF + замок Aqua Pearl (страница KRONOPOL AURUM); 72 ч — только у коллекций из списка завода.
    var kp = p.factory === 'Кронопол' ? kronopolAqua(p.nom || '') : null;
    if (kp && kp.lock && !lock) lock = kp.lock;
    if ((coll || kp) && !lock) miss.push('замок');
    // Часы без того, что защищено (waterNote), не рисуем: «24 часа» само по себе ничего не говорит
    // дилеру и путает версии декора (EPL139: AQUA+ и обычная). Решение Claude, 18.12.2026 — см. docs/LOG.md.
    var water = [];
    if (coll) {
      var hrs = coll.waterNote && coll.waterHours ? String(coll.waterHours).trim() : '';
      if (coll.waterHours && !hrs) miss.push('влагостойкость ' + coll.waterHours + ' ч: не сказано, что защищено');
      if (hrs) water = [coll.waterLabel || 'Влагостойкость', hrs === '24' ? '24 часа' : hrs + ' ч'];
      else if (coll.waterNote) water = twoLines(coll.waterNote);
      else if (aquaOut) water = ['Влагостойкий', 'замок 25 ч'];
    }
    if (!water.length && kp && kp.water) water = kp.water;
    if ((coll || kp) && !water.length) miss.push('влагостойкость');
    // Эггер Хоум: уровень защиты от влаги каплями, как на упаковке (egger-russia.ru/products/flooring/home-2026/):
    // 0 — Стандарт, 1 — Стандарт+, 2 — Влагостойкая поверхность, 3 — Аква+ (24 ч). Число капель — только из справочника.
    var drops = coll && /^[0-3]$/.test(String(coll.waterDrops || '').trim()) ? +coll.waterDrops : null;
    var extra = resolveExtra(coll, brand);
    if (coll && !extra) miss.push('эко/доп. значок');
    var country = (coll && coll.country) || '';
    var bevelType = (coll && coll.bevelType) ? String(coll.bevelType) : '';
    var collectionLogo = coll && coll.showCollectionInHeader === false ? '' : collectionLogoOf(brand, p.coll || (coll && coll.collection));

    return { miss: miss, data: {
      // «Aqua Lock» из названия 1С — в конец заголовка, как на карточках владельца (18.12.2026)
      title: titleOf(brand.title, p) + (aquaOut && !/aqua\s*(?:lock|out)/i.test(titleOf(brand.title, p)) ? ' Aqua Lock' : ''),
      th: th ? String(th) : '', cl: cl ? String(cl) : '', ac: ac,
      bevel: ch === true ? true : ch === false ? false : null,
      bevelType: bevelType,
      plankMm: parseFloat(p.width) || 0,
      boardMm: ch === true && coll ? parseFloat(coll.boardWidth) || 0 : 0,
      lock: lock, water: water, waterDrops: water.length ? drops : null,
      country: country,
      madeInRussia: country === 'Россия',
      collectionLogo: collectionLogo,
      extra: extra, brand: brand,
    } };
  }

  /** Логотип коллекции от завода (brands.js → collections). Нет файла с источником — пусто: текст вместо логотипа не рисуем. */
  function collectionLogoOf(brand, name) {
    var all = brand && brand.collections || {}, want = String(name || '').trim().toLowerCase();
    var key = Object.keys(all).filter(function (k) { return k.toLowerCase() === want; })[0];
    return key && all[key].logo && all[key].logoSource ? all[key].logo : '';
  }
  /** Все файлы логотипов завода — чтобы загрузить их до рисования. */
  function logosOf(brand) {
    var c = brand && brand.collections || {};
    return [brand && brand.logo].concat(Object.keys(c).map(function (k) { return c[k].logo; })).filter(Boolean);
  }

  var KRONOPOL_ZERO_72 = /\b(sefora|symfonia|fiori|movie|volo|dolce)\b/i;
  function kronopolAqua(nom) {
    if (/aqua\s*block/i.test(nom)) return { water: ['Влагостойкий', 'Aqua Block 24 ч'] };
    if (/aqua\s*zero/i.test(nom)) {
      return { lock: 'Aqua Pearl', water: KRONOPOL_ZERO_72.test(nom) ? ['Влагостойкий', 'Aqua Zero 72 ч'] : null };
    }
    return null;
  }

  function wrapLockLabel(lock) {
    var s = String(lock || '').trim();
    if (!s) return [];
    if (s.length <= 11) return [s];
    var parts = s.split(/\s+/);
    if (parts.length <= 1) return [s];
    if (parts.length === 2) return parts;
    var mid = Math.ceil(parts.length / 2);
    return [parts.slice(0, mid).join(' '), parts.slice(mid).join(' ')];
  }

  // ───────── значки нижней панели ─────────
  // Равные просветы: край панели → значок → … → край, все промежутки одинаковые (docs/card-design.md).
  var PANEL_L = 14, PANEL_R = W - 14;
  var BOTTOM_LIFT = 24;   // px: нижний блок поднят, чтобы экокласс и другие значки не прижимались к краю (владелец, 29.12.2026) — для всех карточек
  var PANEL_R0 = 175;   // плавный угол верха панели (владелец, 26.12.2026: больше и мягче прежних 74 и 110)
  function iconCenters(n) {
    if (n < 1) return [];
    var gap = (PANEL_R - PANEL_L - n * ICON_W) / (n + 1), xs = [];
    for (var i = 0; i < n; i++) xs.push(PANEL_L + gap * (i + 1) + ICON_W * i + ICON_W / 2);
    return xs;
  }
  function iconsFor(d) {
    var b = d.brand, list = [];
    if (d.th) list.push({ kind: 'th', below: ['Толщина'] });
    if (d.cl) list.push({ kind: 'cl', above: ['Класс', 'нагрузки'] });
    if (d.ac) list.push({ kind: 'ac', below: ['Износо-', 'стойкость'] });
    if (d.extra) list.push({ kind: 'extra', above: [d.extra.top, d.extra.bottom] });
    if (d.water.length) list.push({ kind: 'water', below: d.water });
    if (d.bevel !== null) {
      var bevelLines = (d.bevel && d.bevelType)
        ? ['Фаска ' + d.bevelType, 'с 4-х сторон']
        : String(d.bevel ? b.bevelYes || 'С фаской' : b.bevelNo || 'Без фаски').split('|');
      list.push({ kind: 'bevel', above: bevelLines });
    }
    if (d.lock) list.push({ kind: 'lock', below: wrapLockLabel(d.lock) });
    // Свои характеристики товара (стеновые панели: ширина, длина, материал, сертификат): { top, bottom, value, green }
    (d.facts || []).forEach(function (f) { list.push({ kind: 'extra', extra: f, above: [f.top, f.bottom] }); });
    // подписи чередуются: над значком / под значком — как в шаблоне
    list.forEach(function (it, i) {
      var txt = it.above || it.below;
      it.high = i % 2 === 0; it.label = txt;
    });
    return list;
  }

  function drawIcon(g, it, cx, d, maxLabel, size) {
    var cy = it.high ? 978 : 1023;
    if (it.kind === 'water' && d.waterDrops !== null && d.waterDrops !== undefined) {
      dropFrame(g, cx, cy);
      waterDrops(g, cx, cy, d.waterDrops);
    } else if (it.kind === 'lock') {
      lockIcon(g, cx, cy);
    } else if (it.kind === 'water' || it.kind === 'bevel') {
      var name = it.kind === 'water' ? 'icon-water.png' : d.bevel ? 'icon-bevel.png' : 'icon-nobevel.png';
      var im = images[name];
      if (im) pngIcon(g, im, cx, cy); else dropFrame(g, cx, cy);
    } else {
      dropFrame(g, cx, cy);
      if (it.kind === 'th') {
        fitText(g, d.th + ' мм', cx, cy - 14, 70, 'italic', '900', 28, 13, NAVY);
        g.strokeStyle = NAVY; g.lineWidth = 4.5; g.lineCap = 'round'; g.lineJoin = 'round';
        var ay = cy + 15, ax0 = cx - 26, ax1 = cx + 26;
        g.beginPath(); g.moveTo(ax0, ay); g.lineTo(ax1, ay);
        g.moveTo(ax0 + 9, ay - 9); g.lineTo(ax0, ay); g.lineTo(ax0 + 9, ay + 9);
        g.moveTo(ax1 - 9, ay - 9); g.lineTo(ax1, ay); g.lineTo(ax1 - 9, ay + 9);
        g.stroke();
      } else if (it.kind === 'cl') {
        fitText(g, d.cl, cx, cy - 12, 74, 'normal', '700', 40, 18, NAVY);
        fitText(g, 'КЛАСС', cx, cy + 18, 70, 'normal', '700', 17, 10, NAVY);
      } else if (it.kind === 'ac') {
        fitText(g, d.ac, cx, cy + 1, 76, 'normal', '700', 43, 16, NAVY);
      } else if (it.kind === 'extra' && (it.extra || d.extra)) {
        var ex = it.extra || d.extra;
        var parts = String(ex.value).split(/\s+/).filter(Boolean);
        var color = ex.green ? GREEN : NAVY;
        if (parts.length > 1) {
          fitText(g, parts[0], cx, cy - 13, 74, 'normal', '700', 26, 12, color);
          fitText(g, parts.slice(1).join(' '), cx, cy + 15, 74, 'normal', '700', 26, 12, color);
        } else {
          fitText(g, parts[0] || '', cx, cy + 2, 72, 'normal', '700', 52, 16, color);
        }
      }
    }
    // подпись: над значком (для нижнего ряда) или под значком (для верхнего)
    g.letterSpacing = '1px';      // разрядка — как на карточках владельца (Ultrablack Азул Оникс)
    fitLines(g, it.label, cx, it.high ? CAPTION_LOW : CAPTION_HIGH, maxLabel, size, 22);
    g.letterSpacing = '0px';
  }

  /** Три капли, закрашено n — как уровень защиты на упаковке Эггер Хоум. */
  var DROP_BLUE = '#2E9BD6';
  function waterDrops(g, cx, cy, n) {
    for (var i = 0; i < 3; i++) {
      var x = cx + (i - 1) * 25, y = cy + 4, h = 34, w = 22;
      g.beginPath();
      g.moveTo(x, y - h / 2);
      g.bezierCurveTo(x + w * 0.15, y - h * 0.2, x + w / 2, y - h * 0.02, x + w / 2, y + h * 0.18);
      g.arc(x, y + h * 0.18, w / 2, 0, Math.PI, false);
      g.bezierCurveTo(x - w / 2, y - h * 0.02, x - w * 0.15, y - h * 0.2, x, y - h / 2);
      g.closePath();
      if (i < n) { g.fillStyle = DROP_BLUE; g.fill(); }
      g.lineWidth = 3; g.strokeStyle = i < n ? DROP_BLUE : NAVY; g.stroke();
    }
  }

  function drawStar(g, cx, cy, rOuter, rInner, points, color) {
    g.save();
    g.fillStyle = color;
    g.beginPath();
    for (var i = 0; i < points * 2; i++) {
      var r = i % 2 === 0 ? rOuter : rInner;
      var a = (i * Math.PI / points) - Math.PI / 2;
      if (i === 0) g.moveTo(cx + r * Math.cos(a), cy + r * Math.sin(a));
      else g.lineTo(cx + r * Math.cos(a), cy + r * Math.sin(a));
    }
    g.closePath();
    g.fill();
    g.restore();
  }

  var COUNTRY_META = {
    'Турция': { top: 'MADE IN', bottom: 'Türkiye', kind: 'tr' },
    'Германия': { top: 'MADE IN', bottom: 'Germany', kind: 'de' },
    'Беларусь': { top: 'Сделано', bottom: 'в Беларуси', kind: 'by' },
    'Польша': { top: 'MADE IN', bottom: 'Poland', kind: 'pl' },
    'Бельгия': { top: 'MADE IN', bottom: 'Belgium', kind: 'be' },
    'Китай': { top: 'MADE IN', bottom: 'China', kind: 'cn' },
    'Россия': { top: 'Сделано', bottom: 'в России', kind: 'ru' },
    'Узбекистан': { top: 'MADE IN', bottom: 'Uzbekistan', kind: 'uz' },
  };

  /** Плашки, которые владелец пока выключил (26.12.2026). Чтобы вернуть «Made in Uzbekistan», поставьте false. */
  var COUNTRY_OFF = { 'Узбекистан': true };

  /** «Made in Uzbekistan» — по образцу «Made in Türkiye» с карточек владельца (AGT Marco Polo). */
  function drawUzbekistanBadge(g, meta) {
    var x = 640, y = 661, h = 118, fx = 716, fy = 720, r = 46;
    g.save();
    roundRect(g, x, y, W - x + 20, h, 59, 0, 0, 59);
    g.fillStyle = CREAM; g.fill(); g.lineWidth = 6; g.strokeStyle = GOLD; g.stroke();
    g.beginPath(); g.arc(fx, fy, r + 4.5, 0, Math.PI * 2);
    g.fillStyle = '#fff'; g.fill(); g.lineWidth = 2.5; g.strokeStyle = '#1a1a1a'; g.stroke();
    // флаг в круге: полосы 80-5-80-5-80 из 250
    g.save();
    g.beginPath(); g.arc(fx, fy, r, 0, Math.PI * 2); g.clip();
    var u = r * 2 / 250;
    [['#0099B5', 0, 80], ['#CE1126', 80, 5], ['#FFFFFF', 85, 80], ['#CE1126', 165, 5], ['#1EB53A', 170, 80]].forEach(function (b) {
      g.fillStyle = b[0]; g.fillRect(fx - r, fy - r + b[1] * u, r * 2, b[2] * u + 0.6);
    });
    g.fillStyle = '#fff'; g.beginPath(); g.arc(fx - 17, fy - 29, 9.5, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#0099B5'; g.beginPath(); g.arc(fx - 13.2, fy - 29, 9.5, 0, Math.PI * 2); g.fill();
    [3, 4, 5].forEach(function (n, row) {      // 12 звёзд, ряды выровнены вправо
      for (var i = 0; i < n; i++) drawStar(g, fx + 23 - i * 6.6, fy - 36.5 + row * 7.5, 3.1, 1.25, 5, '#fff');
    });
    g.restore();
    g.fillStyle = '#111'; g.textBaseline = 'alphabetic';
    g.textAlign = 'right'; g.font = '600 19px MaffSans, Arial, sans-serif'; g.fillText(meta.top, 1058, 692);
    var s = 70, f = function () { g.font = s + 'px MaffScript, cursive'; };
    f(); while (s > 30 && g.measureText(meta.bottom).width > 276) { s -= 0.5; f(); }
    g.textAlign = 'center'; g.fillText(meta.bottom, 922, 751);
    g.restore();
  }

  /** «Made in Türkiye» — размеры сняты с карточки владельца (AGT Marco Polo Samoa), надпись — его файл. */
  function drawTurkiyeBadge(g, lettering) {
    var x = 728, y = 663, h = 115, fx = 802, fy = 721, r = 46;
    g.save();
    roundRect(g, x, y, W - x + 20, h, h / 2, 0, 0, h / 2);
    g.fillStyle = CREAM; g.fill(); g.lineWidth = 6; g.strokeStyle = GOLD; g.stroke();
    function disc(cx, cy, rad, color) { g.beginPath(); g.arc(cx, cy, rad, 0, Math.PI * 2); g.fillStyle = color; g.fill(); }
    disc(fx, fy, r + 5, '#1a1a1a'); disc(fx, fy, r + 2.5, '#fff'); disc(fx, fy, r, '#E30A17');
    disc(fx, fy, 26, '#fff'); disc(fx + 9.5, fy, 20.8, '#E30A17');
    drawStar(g, fx + 25, fy - 4, 8, 3.2, 5, '#fff');
    g.drawImage(lettering, 853, 679, 213, 213 * lettering.height / lettering.width);   // хвост «y» заходит на рамку, как в образце
    g.restore();
  }

  function drawCountryBadge(g, country) {
    if (!country || COUNTRY_OFF[country]) return;
    if (country === 'Россия' && images['made-in-russia.png']) {
      g.drawImage(images['made-in-russia.png'], 812, 690);
      return;
    }
    var meta = COUNTRY_META[country];
    if (!meta) return;
    if (meta.kind === 'uz') { drawUzbekistanBadge(g, meta); return; }
    if (meta.kind === 'tr' && images['made-in-turkiye.png']) { drawTurkiyeBadge(g, images['made-in-turkiye.png']); return; }

    var x = 730, y = 690, w = 356, h = 110;
    roundRect(g, x, y, w, h, 55, 0, 0, 55);
    g.fillStyle = CREAM; g.fill();
    g.lineWidth = 6; g.strokeStyle = GOLD; g.stroke();

    // Круглый флаг
    var fx = 785, fy = 745, fr = 36;
    g.save();
    g.beginPath(); g.arc(fx, fy, fr, 0, Math.PI * 2); g.clip();
    if (meta.kind === 'tr') {
      g.fillStyle = '#E30A17'; g.fillRect(fx - fr, fy - fr, fr * 2, fr * 2);
      g.fillStyle = '#fff'; g.beginPath(); g.arc(fx - 5, fy, 17, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#E30A17'; g.beginPath(); g.arc(fx - 1, fy, 13.5, 0, Math.PI * 2); g.fill();
      drawStar(g, fx + 14, fy, 8, 3.2, 5, '#fff');
    } else if (meta.kind === 'de') {
      g.fillStyle = '#111'; g.fillRect(fx - fr, fy - fr, fr * 2, fr * 2 / 3);
      g.fillStyle = '#DD0000'; g.fillRect(fx - fr, fy - fr / 3, fr * 2, fr * 2 / 3);
      g.fillStyle = '#FFCE00'; g.fillRect(fx - fr, fy + fr / 3, fr * 2, fr * 2 / 3);
    } else if (meta.kind === 'by') {
      g.fillStyle = '#D22730'; g.fillRect(fx - fr, fy - fr, fr * 2, fr * 4 / 3);
      g.fillStyle = '#009739'; g.fillRect(fx - fr, fy + fr / 3, fr * 2, fr * 2 / 3);
    } else if (meta.kind === 'pl') {
      g.fillStyle = '#fff'; g.fillRect(fx - fr, fy - fr, fr * 2, fr);
      g.fillStyle = '#DC143C'; g.fillRect(fx - fr, fy, fr * 2, fr);
    } else if (meta.kind === 'be') {
      g.fillStyle = '#111'; g.fillRect(fx - fr, fy - fr, fr * 2 / 3, fr * 2);
      g.fillStyle = '#FDDA24'; g.fillRect(fx - fr / 3, fy - fr, fr * 2 / 3, fr * 2);
      g.fillStyle = '#EF3340'; g.fillRect(fx + fr / 3, fy - fr, fr * 2 / 3, fr * 2);
    } else if (meta.kind === 'cn') {
      g.fillStyle = '#DE2910'; g.fillRect(fx - fr, fy - fr, fr * 2, fr * 2);
      drawStar(g, fx - 13, fy - 9, 10, 4, 5, '#FFDE00');
      drawStar(g, fx + 4, fy - 18, 3.5, 1.5, 5, '#FFDE00');
      drawStar(g, fx + 9, fy - 9, 3.5, 1.5, 5, '#FFDE00');
      drawStar(g, fx + 9, fy + 1, 3.5, 1.5, 5, '#FFDE00');
      drawStar(g, fx + 4, fy + 9, 3.5, 1.5, 5, '#FFDE00');
    } else {
      g.fillStyle = '#fff'; g.fillRect(fx - fr, fy - fr, fr * 2, fr * 2 / 3);
      g.fillStyle = '#0039A6'; g.fillRect(fx - fr, fy - fr / 3, fr * 2, fr * 2 / 3);
      g.fillStyle = '#D52B1E'; g.fillRect(fx - fr, fy + fr / 3, fr * 2, fr * 2 / 3);
    }
    g.restore();
    g.beginPath(); g.arc(fx, fy, fr, 0, Math.PI * 2);
    g.lineWidth = 2; g.strokeStyle = 'rgba(17,44,71,0.18)'; g.stroke();

    // Подпись справа от флага
    var tx = 950;
    fitText(g, meta.top, tx, 725, 220, 'normal', '700', 22, 14, '#222');
    fitText(g, meta.bottom, tx, 761, 225, 'italic', '900', 40, 20, '#111');
  }

  /** Форма панели в разрезе — плашка справа сверху. pts — контур [x, y] в мм, лицевая сторона сверху. */
  function drawProfile(g, pts, widthMm) {
    var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
    var x0 = Math.min.apply(null, xs), y0 = Math.min.apply(null, ys);
    var w = Math.max.apply(null, xs) - x0, h = Math.max.apply(null, ys) - y0;
    var bx = 736, bw = W - bx, bh = 150;
    smoothRect(g, bx, -40, bw + 40, bh + 40, 0, 0, 0, 96);
    g.fillStyle = CREAM; g.fill(); g.lineWidth = 6; g.strokeStyle = GOLD; g.stroke();
    var cx = bx + bw / 2, k = Math.min(280 / w, 52 / h);
    g.beginPath();
    pts.forEach(function (p, i) {
      var x = cx + (p[0] - x0 - w / 2) * k, y = 40 + (p[1] - y0 - h / 2) * k;
      if (i) g.lineTo(x, y); else g.moveTo(x, y);
    });
    g.closePath(); g.fillStyle = NAVY; g.fill();
    if (widthMm) {                                     // размерная линия под контуром
      var dy = 88, a = cx - w * k / 2, b = cx + w * k / 2, half = 48;
      g.strokeStyle = NAVY; g.lineWidth = 3; g.lineCap = 'round'; g.lineJoin = 'round';
      g.beginPath();
      g.moveTo(cx - half, dy); g.lineTo(a, dy); g.moveTo(a + 8, dy - 7); g.lineTo(a, dy); g.lineTo(a + 8, dy + 7);
      g.moveTo(cx + half, dy); g.lineTo(b, dy); g.moveTo(b - 8, dy - 7); g.lineTo(b, dy); g.lineTo(b - 8, dy + 7);
      g.stroke();
      fitText(g, widthMm + ' мм', cx, dy + 1, half * 2 - 8, 'italic', '900', 26, 14, NAVY);
    }
    fitText(g, 'Форма панели в разрезе', cx + 6, 122, 250, 'italic', '700', 21, 12, NAVY);
  }

  // ───────── предметы интерьера ─────────
  /** Наборы предметов: прозрачные картинки с тенью в масштабе пола VIEW_MM (docs/floor-view.md). Ставит только человек. */
  var PROPS = [
    { id: 'japandi', name: 'Джапанди' },
    { id: 'anor', name: 'Минимал и гранат' },
    { id: 'scandi', name: 'Сканди и книги' },
    { id: 'boucle', name: 'Букле и мрамор' },
    { id: 'kilim', name: 'Ковёр и икат' },
    { id: 'botanical', name: 'Фикус и джут' },
    { id: 'plov', name: 'Стол с пловом' },
    { id: 'loft', name: 'Лофт и стекло' },
    { id: 'choy', name: 'Чай и латунь' },
    { id: 'wabisabi', name: 'Ваби-саби' },
  ];
  function loadProps(id) {
    if (id === '') return Promise.resolve([]);
    if (id && PROPS.some(function (p) { return p.id === id; })) return asset('props/' + id + '.webp');
    return Promise.all(PROPS.map(function (p) { return asset('props/' + p.id + '.webp'); }));
  }
  /** Чем рисуем пол: 'print' — из сплошного рисунка, 'boards' — из досок с фото, 'ready' — фото уже в нужном масштабе, '' — фото как есть. */
  function floorKind(photo, d) {
    if (!photo) return '';
    if (photo.printMm && d.boardMm) return 'print';
    var L = LAYOUTS[photo.layout];
    // доска товара шире, чем на фото, — такой пол из него не собрать: показываем фото завода как есть
    if (L && !(d.plankMm > L.board[0] + 4)) return 'boards';
    return photo.viewMm === VIEW_MM ? 'ready' : '';
  }

  // ───────── сборка ─────────
  /**
   * Рисует карточку на canvas. photo — Image/Canvas/Bitmap с чистым фото декора.
   * Перед первым вызовом дождитесь CardGen.init().
   */
  /** «Сделано в России» для дверей (владелец, 30.12.2026): развевающийся флаг во всю высоту плашки. Рисунок свой: «птичка» РЭЦ — только по сертификату. */
  function drawDoorRussia(g) {
    var h = 76, w = 250, x = W - w, y = COMPACT_TOP - 52 - h, left = x - 6, span = 110, n = 60;
    var edges = [-14, h * 0.35, h * 0.67, h + 14];
    function tab() { roundRect(g, x, y, w + 20, h, h / 2, 0, 0, h / 2); }
    function wave(k, edge) { g.lineTo(left + k / n * span, y + edge + 7 * Math.sin(k / n * Math.PI * 1.75 + 0.5)); }
    g.save();
    tab(); g.fillStyle = CREAM; g.fill();
    g.save(); tab(); g.clip();
    ['#FFFFFF', '#0039A6', '#D52B1E'].forEach(function (c, i) {
      var k;
      g.beginPath();
      for (k = 0; k <= n; k++) wave(k, edges[i]);
      for (k = n; k >= 0; k--) wave(k, edges[i + 1] + (i < 2 ? 1 : 0));
      g.closePath(); g.fillStyle = c; g.fill();
    });
    var shade = g.createLinearGradient(left, 0, left + span, 0);      // складки ткани
    [[0, 0.10], [0.3, 0], [0.55, 0.16], [0.8, 0], [1, 0.10]].forEach(function (a) { shade.addColorStop(a[0], 'rgba(17,44,71,' + a[1] + ')'); });
    g.fillStyle = shade; g.fillRect(left, y, span, h);
    g.beginPath(); g.moveTo(x + 96, y - 4); g.bezierCurveTo(x + 74, y + h * 0.35, x + 112, y + h * 0.62, x + 86, y + h + 4);
    g.lineTo(W + 20, y + h + 4); g.lineTo(W + 20, y - 4); g.closePath();
    g.fillStyle = CREAM; g.fill(); g.lineWidth = 3; g.strokeStyle = GOLD; g.stroke();
    g.restore();
    tab(); g.lineWidth = 4; g.strokeStyle = GOLD; g.stroke();
    fitText(g, 'Сделано', x + 171, y + 25, 130, 'normal', '700', 26, 16, NAVY);
    fitText(g, 'в России', x + 171, y + 51, 130, 'normal', '700', 26, 16, NAVY);
    g.restore();
  }

  /** Низкий блок для дверей (владелец, 30.12.2026): название и до 5 характеристик { value, caption } в один ряд, около 15 % высоты. */
  var COMPACT_TOP = 914;
  function drawCompact(g, d) {
    if (d.country === 'Россия') drawDoorRussia(g);
    else {
      g.save(); g.translate(W * 0.2, 126 + 690 * 0.2 - 26); g.scale(0.8, 0.8);      // страна — меньше и сразу над блоком
      drawCountryBadge(g, d.country);
      g.restore();
    }
    smoothRect(g, 3, COMPACT_TOP, W - 6, H, 90, 90, 0, 0);
    g.fillStyle = CREAM; g.fill(); g.lineWidth = 6; g.strokeStyle = GOLD; g.stroke();
    g.letterSpacing = '1px';
    fitText(g, d.title, W / 2, COMPACT_TOP + 28, 900, 'italic', '900', 34, 22, TITLE);
    g.letterSpacing = '0px';
    var list = d.facts.slice(0, 5), n = list.length, pad = 24, gap = 10, w = (W - 2 * pad - (n - 1) * gap) / n;
    list.forEach(function (f, i) {
      var x = pad + i * (w + gap), y = COMPACT_TOP + 52;
      smoothRect(g, x, y, w, 46, 23, 10, 23, 23);
      g.lineWidth = 4; g.strokeStyle = NAVY; g.stroke();
      fitText(g, f.value, x + w / 2, y + 24, w - 18, 'normal', '700', 28, 18, NAVY);
      fitText(g, f.caption, x + w / 2, y + 65, w - 8, 'italic', '900', 21, 14, NAVY);
    });
  }

  function render(canvas, photo, d) {
    canvas.width = W; canvas.height = H;
    var g = canvas.getContext('2d');
    g.imageSmoothingQuality = 'high';
    g.fillStyle = '#ddd'; g.fillRect(0, 0, W, H);
    var floor = floorKind(photo, d), props = d.props && images['props/' + d.props + '.webp'];
    if (floor === 'print') drawBoards(g, photo, d.boardMm);
    else if (floor === 'boards') drawFloor(g, photo, d.bevel === true, d.plankMm);
    else if (photo) drawCover(g, upright(photo), 0, 0, W, H);
    // предметы — под логотипом, страной и панелью; масштаб пола неизвестен — предметов нет: вышли бы не того размера
    if (props && floor) g.drawImage(props, 0, 0, W, H);

    var b = d.brand;

    // Плашка с логотипом — только официальный логотип завода (logoSource — откуда он взят).
    // Логотипа без источника, текста вместо логотипа и логотипа, загруженного на странице, нет.
    var logo = b.logo && b.logoSource ? images[b.logo] : null;
    if (logo) {
      var cl = d.collectionLogo ? images[d.collectionLogo] : null;
      // ширина плашки — по логотипу: слева и справа одинаковый отступ LOGO_PAD
      // logoTab — высота плашки; меньше 100 только у дверей (владелец, 30.12.2026)
      var ph = b.logoTab || 100, tk = ph / 100, lk = Math.min(1, 436 * tk / logo.width, 76 * tk / logo.height);
      var lw = logo.width * lk, lh = logo.height * lk, lx = LOGO_PAD * tk, pw = lw + 2 * lx;
      var ck = cl ? Math.min(170 / cl.width, 60 / cl.height) : 0, clw = cl ? cl.width * ck : 0;
      if (cl) pw += 26 + clw;      // логотип завода + логотип коллекции, как на карточках владельца
      smoothRect(g, -40, -40, pw + 40, ph + 40, 0, 0, 92 * tk, 0);
      g.fillStyle = CREAM; g.fill(); g.lineWidth = tk < 1 ? 4 : 6; g.strokeStyle = GOLD; g.stroke();
      g.drawImage(logo, lx, (ph - lh) / 2, lw, lh);
      if (cl) g.drawImage(cl, lx + lw + 26, (ph - cl.height * ck) / 2, clw, cl.height * ck);
    }

    if (d.profile && d.profile.length > 2) drawProfile(g, d.profile, d.profileWidth);

    if (d.compact) { drawCompact(g, d); return canvas; }

    // Страна производства — справа над панелью
    drawCountryBadge(g, d.country || (d.madeInRussia ? 'Россия' : ''));

    // нижняя панель вместе с названием и значками; BOTTOM_LIFT — отступ под значками
    g.save(); g.translate(0, -BOTTOM_LIFT);
    smoothRect(g, 3, 862, W - 6, H, PANEL_R0, PANEL_R0, 0, 0);
    g.fillStyle = CREAM; g.fill(); g.lineWidth = 7; g.strokeStyle = GOLD; g.stroke();

    g.letterSpacing = '2px';
    fitText(g, d.title, W / 2 + 1, 894, 860, 'italic', '900', 40, 22, TITLE);
    g.letterSpacing = '0px';

    var icons = iconsFor(d), n = icons.length;
    var xs = iconCenters(n);
    var step = n > 1 ? xs[1] - xs[0] : 0;
    // подпись может занять место до соседнего значка, но не дальше края карточки
    var maxLabel = Math.min(170, n > 1 ? step * 2 - 110 : 400);
    var rooms = xs.map(function (cx) { return Math.min(maxLabel, 2 * Math.min(cx - 14, W - 14 - cx)); });
    g.letterSpacing = '1px';      // меряем с той же разрядкой, с какой рисуем
    var size = captionSize(g, icons.map(function (it, i) { return { lines: it.label, room: rooms[i] }; }));
    g.letterSpacing = '0px';
    icons.forEach(function (it, i) { drawIcon(g, it, xs[i], d, rooms[i], size); });
    g.restore();
    return canvas;
  }

  /** Уменьшенная копия canvas (для сетки каталога). */
  function scaled(src, size) {
    var c = document.createElement('canvas');
    c.width = size; c.height = Math.round(size * src.height / src.width);
    var g = c.getContext('2d'); g.imageSmoothingQuality = 'high';
    // уменьшаем ступенями — так мелкий текст остаётся читаемым
    var cur = src;
    while (cur.width / 2 > c.width) {
      var t = document.createElement('canvas');
      t.width = Math.round(cur.width / 2); t.height = Math.round(cur.height / 2);
      var tg = t.getContext('2d'); tg.imageSmoothingQuality = 'high';
      tg.drawImage(cur, 0, 0, t.width, t.height);
      cur = t;
    }
    g.drawImage(cur, 0, 0, c.width, c.height);
    return c;
  }

  /** WebP, а где браузер не умеет его делать (старый Safari) — JPEG. */
  function encode(canvas, quality) {
    var url = canvas.toDataURL('image/webp', quality);
    if (url.indexOf('data:image/webp') !== 0) url = canvas.toDataURL('image/jpeg', quality);
    return url;
  }

  var api = {
    W: W, H: H, DEFAULT_BRANDS: DEFAULT_BRANDS, AC_BY_CLASS: AC_BY_CLASS, COUNTRY_META: COUNTRY_META, COUNTRY_OFF: COUNTRY_OFF,
    init: init, asset: asset, upright: upright, cardData: cardData, titleOf: titleOf, logosOf: logosOf, iconsFor: iconsFor,
    render: render, scaled: scaled, encode: encode, drawCover: drawCover, resolveExtra: resolveExtra, iconCenters: iconCenters, BOTTOM_LIFT: BOTTOM_LIFT, floorBoards: floorBoards, floorPlan: floorPlan,
    PROPS: PROPS, loadProps: loadProps, floorKind: floorKind,
  };
  root.CardGen = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
