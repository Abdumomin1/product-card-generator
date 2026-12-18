# Журнал работ

Кто (Claude, Antigravity), когда и что сделал. Новое — сверху. Порядок записи и чистки — в [AGENTS.md](../AGENTS.md).
Как проект устроен сейчас — не здесь, а в [CONTEXT.md](../CONTEXT.md). Полная история старых записей — в истории git.

## 2026-12-18 · Claude · правило про карточку в Obsidian на мелких правках
- Сделано: по решению владельца в `AGENTS.md` (раздел «Конец работы», п. 3) добавлено: мелкая правка, которая не меняет статус
  и следующие шаги, — карточку в Obsidian можно не трогать. Так же во всех `AGENTS.md` проектов в `D:\Project V` и в Obsidian.
- Проверено: код не менялся.

## 2026-12-18 · Claude · ветка Antigravity `sources-update` влита в main
- Сделано: по просьбе владельца влил правку [SOURCES.md](../SOURCES.md) от Antigravity (лежала в отдельной ветке).
  Конфликты: Эггер — оставлены строки про капли Хоум и /1428, от Antigravity взяты Eversense (ever-home.ru — сайт завода, ур. 1;
  eversense.moscow — дистрибьютор, ур. 4), полная ссылка на презентацию ПРО 26+, загрузки и egger.com; Ultrafloor — оставлены подробная строка
  kronospan.com (Castello) и продавцы, добавлены русские разделы Kronospan и Krono Original; Кронопол — оставлены мои строки (страница открывается
  через Firecrawl, данные по Aqua Block / Aqua Zero), строка «HTTP 403» не взята.
  Из строк магазинов убраны ФИО, ИНН и почта — в открытом репозитории они не нужны.
- Как теперь работает: [SOURCES.md](../SOURCES.md); копия в `maff-dealer-promo/docs/SOURCES.md` обновлена.
- Проверено: ever-home.ru открыт — на сайте контакты завода и почта egger-russia.ru; тесты — ниже в коммите.
- Замечания к работе другого ИИ: ветка пролежала отдельно полдня, пока в main SOURCES.md менялся трижды, — правку источников лучше вливать сразу.

## 2026-12-18 · Claude · влагостойкость: капли Эггер Хоум, Classic Aqua, Кронопол Aqua Block / Aqua Zero
- Сделано по просьбе владельца, только из официальных источников ([SOURCES.md](../SOURCES.md)):
  Эггер Хоум — капли как на упаковке (Home 8/33, 10/33, 12/33 — 2 капли; Home 8/32 без фаски — 1, «Стандарт+»);
  Classic Aqua 8/33 — новая строка справочника: 24 ч, плита AQUA+ и замок CLIC it! (канал завода /1428);
  Кронопол — правило по названию 1С: «Aqua Block» → 24 ч, «Aqua Zero» → замок Aqua Pearl и 72 ч (только коллекции из списка завода).
  То же правило — в `platform/verifier.py`. Новая колонка справочника «Влагостойкость: капли (Эггер Хоум)» → `waterDrops`.
- Как теперь работает: [card-design.md](card-design.md), [platform.md](platform.md), [decisions.md](decisions.md).
- Проверено: node 29, test_verifier 8, pytest 14, maff-dealer-promo 45; пробные карточки (Home 1 и 2 капли, Classic Aqua, Paloma, Fiori)
  просмотрены — фото на пробе чужие, это только проверка вида.
- Не сделано: Кронотекс «Рабусто AQUA» (какая версия партии), Aurum Infinity, Кронопол без «Aqua» в названии,
  Home 8/32 с фаской (сайт и этикетка расходятся) — в [open-questions.md](open-questions.md). Paloma и Aurum в «Каталоге» пока нет.

## 2026-12-18 · Claude · автопоиск: Aqua Lock — 25 ч, только Свисс Кроно
- Сделано: по решению владельца в `platform/verifier.py` (слой 4) правило «Aqua Lock → замок AquaOut» работает только для Свисс Кроно
  и даёт 25 ч (было 24 ч для любого завода); «Lock» без «Aqua» тоже считается, как в `card/cardgen.js`. 25 добавлено в допустимые часы.
- Как теперь работает: [platform.md](platform.md), [decisions.md](decisions.md).
- Проверено: `test_verifier` 7 (новый: Свисс Кроно — AquaOut и 25 ч, Эггер с «Aqua Lock» — ничего), node 27, pytest 13.
- Замечания к работе другого ИИ: правило было Antigravity; изменено по прямому решению владельца.

## 2026-12-18 · Claude · правила сжаты, журнал почищен
- Сделано: по просьбе владельца `CLAUDE.md` сжат вдвое (подробности — в `docs/`, повторы с `CONTEXT.md` и `SOURCES.md` убраны);
  в `AGENTS.md` раздел «Источники» — ссылка на [SOURCES.md](../SOURCES.md) и команда синхронизации; раздел «Совместная работа ИИ» не менялся
  (он общий для всех проектов). Журнал: удалены записи об отменённом и устаревшем (ветка `antigravity-tz`, EPL139 «влагостойкий»,
  круги обсуждения, промежуточные шаги), похожие записи слиты. По просьбе владельца удалено, а не перенесено в архив (история есть в git).
  `docs/HANDOFF.md` удалён (устарел). Расхождение 24 ч / 25 ч у Aqua Lock — в [open-questions.md](open-questions.md).
- Проверено: тесты проекта.

## 2026-12-18 · Claude · 8 карточек новинок в боте
- Сделано: фото «Декор» с egger-russia.ru в реестре: EPL185, EPL186, EPL269, EPL276 (версии сверены со страницей завода).
  Карточки: эти 4, EPL205, Mediator 1876, Dovod 50427, 59967 Caspian (старая карточка была с AC5 и замком Эггера; у завода 8/AC4/32).
  Владелец опубликовал их в teletype, ссылки вставлены в шаблон бота, владелец загрузил и проверил 59967 — новая карточка в боте.
  Порядок — `maff-dealer-promo/docs/bot.md`.
- Замечание: EPL276 на сайте — «Дуб Жоржина Натуральный Светлый», в 1С — «Дуб Жоржина Натуральный»; артикул тот же.
- Дальше: промо новинок; Ultrafloor (Castello 8072/8075/K470, MAJESTIC U601, ULTRASTEP 2598) — нет официальных фото
  (ultradecor.com отдаёт 500; на kronospan.com только K470, сайт не в `data/sites.json`); MAJESTIC у floors-outlet — бренд Eurohome.

## 2026-12-18 · Claude · Свисс Кроно: Aqua Lock и заголовок; Ultrafloor
- Сделано (решения владельца — [decisions.md](decisions.md)): у Свисс Кроно «Aqua Lock» или «Lock» в названии 1С → значки «AquaOut»
  и «Влагостойкий замок 25 ч» (swisskrono.ru/polezno.html); заголовок `{art} {decor} {coll}` + «Aqua Lock» (`brands.js`, `card/cardgen.js`), тесты.
  Ultrafloor: все коллекции — Россия; Castello — замок Twin Clic, гарантия 20 лет в жилых помещениях (kronospan.com). Влагостойкость
  Castello не взята — завод не пишет.
- Проверено: тесты обоих проектов, карточки просмотрены.

## 2026-12-18 · Antigravity · пополнение и проверка SOURCES.md
- Сделано: обновлена единая база источников [SOURCES.md](../SOURCES.md) по итогам проверки всех ссылок:
  - Эггер Гагарин: закрыта обрезанная ссылка `ep.egger-russia.ru` (презентация «ЭГГЕР ПРО 26+», PDF 41,3 МБ); `ever-home.ru` подтверждён как уровень 1 (ссылки из `@egger_ru`), `eversense.moscow` перенесён в уровень 4 (дистрибьютор ООО «НикА», фото не брать); добавлены `egger-russia.ru/about-us/environment-sustainability/downloads/` и `egger.com/en/flooring/`.
  - Свисс Кроно: добавлены работающие разделы `cert.html` (PDF на ламинат `Flooring_certification_lp.pdf`), `zagruzki.html` и `montage.html` (инструкции по замкам AquaOut и DoubleClick) и `garantiya.html`.
  - AGT: дополнена строка `agtwood.com`, добавлены официальные сертификаты и PDF-каталоги (`agtwood.com/corporate/downloads/certificates`, `agtwood.com/about-us/certificates`, `agtwood.ru/corporate/downloads/catalogs`, `agtwood.ru/about-us/certificates/laminate-flooring`).
  - Joss Beaumont: добавлены `certificates/` и `marking/`, дополнена строка `@JossBeaumont_zavod` (по всем 4 коллекциям Maff).
  - Ultrafloor / Кроношпан, Кронопол, Кронотекс: добавлены `kronospan.com/ru_RU/products/kronoflooring/`, `express-services/downloads/`, `krono-original.com` (техдокументы и брошюры), `swisskrono.com/pl-ru/.../kronopol-platinium/` (HTTP 403); дилерские магазины `kronopol-russia.ru` и `kronotex-floors.ru` отмечены как уровень 4 (фото не брать).
  - Двери: добавлены колонка «Что там», `gapsys.uz` (ур. 1), сертификаты `shop.za-door.ru/company/sertifikaty/`, отметка о перенаправлении `elporta.ru` → `portika.ru` и проблеме SSL у `xn--80avjdgm0eg.com`; магазины `zadoor-shop.ru` и `portika-spb.ru` отмечены как уровень 4.
  - Новый раздел «5. Паркет» (`coswick.ru`, `xn--80aeg0cij.xn--p1ai` — `тарвуд.рф`) и пополнение раздела «6. Профили, плинтусы, подложка» (`rusprof.ru`, `instagram.com/probka.uz/`, `gapsys.uz`, уточнение таймаута `solidgroup.ru/eng/...`).
- Проверено: все добавленные URL открыты и проверены 18.12.2026; прогнаны автотесты `node --test tests/sources.test.js tests/match.test.js tests/caption.test.js tests/cardgen.test.js`.
- Дальше: после ревью и влития ветки в `main` — выполнить `python -m promo.export_specs ../product-card-generator/data` в `maff-dealer-promo` для синхронизации `docs/SOURCES.md` и решить по добавлению медиабанка Эггера, `ever-home.ru` и `agtwood.com` в `data/sites.json`.

## 2026-12-18 · Antigravity · калибровка 7 значков в cardgen.js и аудит правил по 85 коллекциям
- Сделано: откалибрована отрисовка 7 значков в `card/cardgen.js` под эталон Maff (единый контур `100×98`, крупнее подписи внутри значков, компактнее шаг и центрирование при `<7` значках); локальные изменения от 17.12 (платформа `platform/`, вкладка «Студия карточки» в `index.html`) объединены со свежим `origin/main` с сохранением кнопки «По одной (JPG)» от Claude; собран сводный аудит правил по всем 85 активным коллекциям (554 декора) из Google Таблицы «Каталог», 1С (только чтение, сопоставлено 82/85 папок), заводского Excel `ЭГГЕР ХОУМ 2026`, официальных каналов `@JossBeaumont_zavod` и `@egger_ru` и сайта `ever-home.ru`.
- Как теперь работает: платформа и Студия — [docs/platform.md](platform.md); сводная таблица по 85 коллекциям, ссылки на посты заводов и вопросы владельцу — [docs/collections-audit.md](collections-audit.md).
- Проверено: `node --test tests/match.test.js tests/caption.test.js tests/cardgen.test.js` (20/20 pass), `python -m unittest discover -s tests -p "test_verifier.py" -v` (5/5 OK); визуальная проверка рендера `EPL139 Дуб Муром` (`1080×1080`). `pytest tests/` для `tools/add_photo.py` не запускался (в окружении не установлен `pytest`).
- Дальше: проверка ветки `antigravity/cardgen-studio-and-rules` со стороны Claude; после ответов владельца по [docs/collections-audit.md](collections-audit.md) — перенос подтверждённых правил в `maff-dealer-promo/specs/collections.xlsx` (или лист «Коллекции» в Google Таблице) и выгрузка `data/collections.json`.
- Вопросы владельцу / замечания к работе другого ИИ: в `platform/verifier.py` (черновик от 17.12) зафиксированы два дефекта — неверное совпадение `EPL139 Дуб Муром` с `PRO26+ Large 8мм 33кл без фаски` вместо `Classic 8мм 33кл фаска` и нерелевантные URL при веб-поиске (`support.microsoft.com`, `softrew.ru`, `jingyan.baidu.com`). В этой ветке `verifier.py` не переписывался, вынесено на ревью.

## 2026-12-18 · Claude · работа Antigravity влита: Студия, автопоиск, 7 значков
- Сделано: ревью и слияние ветки `antigravity/cardgen-studio-and-rules` по решению владельца. В `card/cardgen.js` — калибровка значков
  Antigravity + равные просветы `iconCenters` ([card-design.md](card-design.md)), 4-й значок и плашки стран из коллекции,
  правило «часы без того, что защищено, не рисуем». В `platform/verifier.py` «Aqua+ → 48 ч» заменено на «только ПРО 48 → 48 ч».
  Ручное фото в Студии — без метки на картинке ([decisions.md](decisions.md)).
- Проверено: все тесты; карточки AGT, Эггер, Свисс с 7, 6, 5 и 3 значками. Сервер `platform/server.py` в сети не запускал.

## 2026-12-18 · Claude · общий список источников и синхронизация проектов
- Сделано: [SOURCES.md](../SOURCES.md) — один список для обоих проектов и обоих ИИ: 4 уровня, таблицы по заводам, ненадёжные продавцы.
  Правило «одна версия декора — одна строка» — после ошибки Claude с EPL139 (у Maff обычная версия, не AQUA+; нашёл Antigravity).
  Синхронизация: `python -m promo.export_specs ../product-card-generator/data` в `maff-dealer-promo`. Тест `tests/sources.test.js`.
- Проверено: тесты обоих проектов.
