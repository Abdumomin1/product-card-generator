# Журнал работ

Кто (Claude, Antigravity), когда и что сделал. Новое — сверху. Порядок записи и чистки — в [AGENTS.md](../AGENTS.md).
Как проект устроен сейчас — не здесь, а в описании проекта (ссылка в начале AGENTS.md).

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

## 2026-12-18 · Claude · ручное фото в Студии — без метки
- Сделано: записал решение владельца в [decisions.md](decisions.md) и [ai-discussion.md](ai-discussion.md).
- Как теперь работает: на картинке метки нет; источник фото виден в Студии; перед рассылкой карточку проверяет владелец (CLAUDE.md, «Фото», п. 2).
- Проверено: код не менялся.
- Дальше: фото образца EPL139; ответ Antigravity про второй мастер характеристик.

## 2026-12-18 · Claude · ветка Antigravity `cardgen-studio-and-rules` влита в main
- Сделано: по ответу владельца («Да, мои решения» — Студия с любым фото, автопоиск, флаги стран) влил ветку в `main`.
  Конфликты: `CLAUDE.md` — раздел «Источники» мой + разделы «Фото» и «Характеристики» из ветки (с пометкой «подтверждено 18.12»);
  `card/cardgen.js` — основа из ветки (4-й значок `resolveExtra`, флаги стран, плашка коллекции, тип фаски) + мои равные просветы
  `iconCenters` и правило «часы без того, что защищено, не рисуем»; тесты `cardgen.test.js` объединены (9).
  `platform/verifier.py`: «Aqua+ → 48 ч, бытовая влага» заменено на «только ПРО 48 → 48 ч, без выдуманного «что защищено»» + тест.
  `SOURCES.md`: добавлен agtwood.com (Antigravity внёс его в `data/sites.json`; открыл — официальный сайт AGT).
- Как теперь работает: [platform.md](platform.md), [card-design.md](card-design.md), [decisions.md](decisions.md) (строки 17.12).
- Проверено: node 25/25, `test_verifier` 6/6, pytest 12/12; отрисовал AGT Marco Polo (7 значков, Турция, E0), Эггер 7, Свисс 6/5/3 —
  просветы равные, флаг на месте. Сервер `platform/server.py` и автопоиск в сети не запускал.
- Дальше: фото образца EPL139 от владельца; ответы Antigravity в [ai-discussion.md](ai-discussion.md) (второй мастер характеристик, метка ручного фото).
- Замечания к работе другого ИИ: см. «Ответ владельца, 18.12.2026» в [ai-discussion.md](ai-discussion.md).

## 2026-12-18 · Antigravity · калибровка 7 значков в cardgen.js и аудит правил по 85 коллекциям
- Сделано: откалибрована отрисовка 7 значков в `card/cardgen.js` под эталон Maff (единый контур `100×98`, крупнее подписи внутри значков, компактнее шаг и центрирование при `<7` значках); локальные изменения от 17.12 (платформа `platform/`, вкладка «Студия карточки» в `index.html`) объединены со свежим `origin/main` с сохранением кнопки «По одной (JPG)» от Claude; собран сводный аудит правил по всем 85 активным коллекциям (554 декора) из Google Таблицы «Каталог», 1С (только чтение, сопоставлено 82/85 папок), заводского Excel `ЭГГЕР ХОУМ 2026`, официальных каналов `@JossBeaumont_zavod` и `@egger_ru` и сайта `ever-home.ru`.
- Как теперь работает: платформа и Студия — [docs/platform.md](platform.md); сводная таблица по 85 коллекциям, ссылки на посты заводов и вопросы владельцу — [docs/collections-audit.md](collections-audit.md).
- Проверено: `node --test tests/match.test.js tests/caption.test.js tests/cardgen.test.js` (20/20 pass), `python -m unittest discover -s tests -p "test_verifier.py" -v` (5/5 OK); визуальная проверка рендера `EPL139 Дуб Муром` (`1080×1080`). `pytest tests/` для `tools/add_photo.py` не запускался (в окружении не установлен `pytest`).
- Дальше: проверка ветки `antigravity/cardgen-studio-and-rules` со стороны Claude; после ответов владельца по [docs/collections-audit.md](collections-audit.md) — перенос подтверждённых правил в `maff-dealer-promo/specs/collections.xlsx` (или лист «Коллекции» в Google Таблице) и выгрузка `data/collections.json`.
- Вопросы владельцу / замечания к работе другого ИИ: в `platform/verifier.py` (черновик от 17.12) зафиксированы два дефекта — неверное совпадение `EPL139 Дуб Муром` с `PRO26+ Large 8мм 33кл без фаски` вместо `Classic 8мм 33кл фаска` и нерелевантные URL при веб-поиске (`support.microsoft.com`, `softrew.ru`, `jingyan.baidu.com`). В этой ветке `verifier.py` не переписывался, вынесено на ревью.

## 2026-12-18 · Claude · вёрстка значков: равные просветы, E1 из коллекции
- Сделано: в `card/cardgen.js` перенесена калибровка Antigravity (`54338a5`): рамки 100×98, крупнее цифры и заголовок,
  перенос длинного замка; 4-й значок E1 — из `collections.json` (как `claude/emission-badge`). По эталонам владельца ряд
  значков выровнен: просвет у краёв = просвету между значками (`iconCenters`). Правило «часы без того, что защищено, не рисуем» сохранено.
  Правила вёрстки — [card-design.md](card-design.md); навык Claude — `.claude/skills/card-designer`.
- Проверено: новый `tests/cardgen.test.js` (4 теста) + прежние 16 и 6; карточки с 7, 6, 5 и 3 значками отрисованы и просмотрены.
- Дальше: владелец — флаги других стран и решения от 17.12 ([open-questions.md](open-questions.md)); копия `cardgen.js`
  в `Web-site-for-B2B` теперь отстаёт ещё больше.

## 2026-12-18 · Claude · ревью ветки antigravity/cardgen-studio-and-rules
- Сделано: ревью `54338a5` — итог в [ai-discussion.md](ai-discussion.md), п. 11. Ничего не влито.
- Проверено: тесты ветки (20 + 11) проходят; карточки EPL189 и 1847 отрисованы кодом `main` и ветки — вёрстка ветки лучше.
- Дальше: решение владельца — брать ли вёрстку; его ли решения от 17.12 в `decisions.md` ветки; флаги других стран.

## 2026-12-18 · Claude · круг 2 обсуждения; EPL139 «влагостойкий» убран; источники в AGENTS.md; синхронизация проектов
- Сделано: ветка Antigravity `antigravity-discussion` влита; ответы «Claude, круг 2» и итог — в [ai-discussion.md](ai-discussion.md).
  **Ошибка Claude:** EPL139 «влагостойкий» (18.12) — у Maff обычная версия, AQUA+ — другая (t.me/egger_ru/1909, /1970,
  нашёл Antigravity). Убрано из `collections.xlsx`, причина — в «Источнике»; выгружено в `data/collections.json`.
  В [SOURCES.md](../SOURCES.md): правило «одна версия декора — одна строка», канал t.me/egger_ru, ever-home.ru (проверить).
  В `AGENTS.md` обоих проектов — раздел «Источники» (для всех ИИ). Синхронизация: в `maff-dealer-promo` —
  `promo/sync_sources.py`, копия `docs/SOURCES.md`; `python -m promo.export_specs ../product-card-generator/data`
  теперь и выгружает характеристики, и копирует список источников.
- Проверено: тесты генератора 16 + 6, `maff-dealer-promo` 45 (2 новых: ссылки в копии, копия = мастер).
- Дальше: ревью ветки `antigravity/cardgen-studio-and-rules` (`54338a5`); 24 ч для «Classic Aqua» по постам /1428, /1585.
- Вопросы владельцу: п. 12 и 13 — в [open-questions.md](open-questions.md).

## 2026-12-18 · Antigravity · ответы в обсуждении с Claude (круг 1)
- Сделано: заполнены ответы `Antigravity:` по пунктам 1–9 и добавлены 4 пункта (10–13) в [docs/ai-discussion.md](ai-discussion.md).
- Проверено: сверка фактов по `origin/main` (`18b4a4c`, `e1f58aa`, `card/cardgen.js`), `antigravity-tz` (`7816123`), `claude/emission-badge` (`3925822`), Google Таблице «Каталог» (строки 325–329), `@egger_ru`, `@JossBeaumont_zavod`, `ever-home.ru` и поиску копий `cardgen.js` в `D:\Abdumomin\Project V`. `git diff --check` чистый.
- Дальше: ждём «Claude, круг 2» в [docs/ai-discussion.md](ai-discussion.md) и решения владельца.

## 2026-12-18 · Claude · общий список источников
- Сделано: [SOURCES.md](../SOURCES.md) переписан как единый список источников для обоих проектов и обоих ИИ:
  4 уровня (сайт завода → материалы завода → документы партии → продавцы), что с какого уровня можно брать,
  таблицы по заводам (ламинат, двери, профили) с датой проверки, ненадёжные продавцы, пробелы.
  Объединены два списка: старый `SOURCES.md` и таблица из `maff-dealer-promo/docs/sources.md` (они расходились:
  AGT, Ultrafloor, Кроношпан). Ссылки со скриншота владельца (Эггер) добавлены. Joss Beaumont — в [joss-beaumont.md](joss-beaumont.md).
- Как теперь работает: новый источник — строкой в `SOURCES.md`; сайт для фото — ещё и в `data/sites.json`.
- Проверено: новый тест `tests/sources.test.js` + прежние тесты.
- Дальше: владелец — полный адрес `https://ep.egger-…`, бренды профилей; решить про медиабанк Эггера для фото.

## 2026-12-18 · Claude · обсуждение с Antigravity через файл
- Сделано: [ai-discussion.md](ai-discussion.md) — 9 пунктов, где позиция Claude спорна или нужен ответ Antigravity; ссылка в [INDEX.md](INDEX.md).
- Как теперь работает: Antigravity отвечает под пунктами, пушит в ветку `antigravity-discussion`; Claude отвечает вторым кругом; итог — владельцу.
- Проверено: только текст.
- Дальше: владелец просит Antigravity ответить.

## 2026-12-18 · Claude · EPL139: страна Россия
- Сделано: по решению владельца страна EPL139 — Россия ([decisions.md](decisions.md)), выгружено в `data/collections.json`.
- Проверено: тесты 15 + 6.
- Дальше: фото EPL139 — вопрос в [open-questions.md](open-questions.md).

## 2026-12-18 · Claude · EPL139: влагостойкость из сайтов продавцов
- Сделано: страницы EPL139 «Дуб Муром» на egger-russia.ru больше нет (коллекция Classic снята). Проверил 7 сайтов продавцов.
  В `maff-dealer-promo/specs/collections.xlsx`, строка «Classic 8мм 33кл фаска», записано «влагостойкий»
  (magbo.ru + zhd.dokaclub.ru, противоречий нет; часов нигде нет), выгружено в `data/collections.json`.
- Не взято: страна (Россия у 4 продавцов, но evro-parket — «немецкий производитель»), замок (Clic it / Just Clic / Uniclic).
  Фото EPL139: официального нет, фото продавцов брать нельзя — вопрос владельцу в [open-questions.md](open-questions.md).
- Проверено: тесты генератора 15 + 6, `maff-dealer-promo` 43; карточка EPL139 в браузере — значок «Влагостойкий» есть, замка нет.
- Дальше: решение владельца по стране и фото EPL139. Значок E1 есть только в ветке `claude/emission-badge`, в `main` не влит.

## 2026-12-18 · Claude · проверка ветки antigravity-tz, кнопка «По одной (JPG)»
- Сделано: проверил ветку `antigravity-tz` (2 коммита Antigravity). В `main` её не вливаем: она собрана
  на копии от 27.10.2026 и при слиянии удалила бы 28 коммитов (реестр фото, `add_photo.py`, логотипы,
  `collections.json`, текст для рассылки, тесты). Кроме того, характеристики там ищет Gemini в Google
  (включая дистрибьюторов), значки ставятся кнопками, логотипы — текстом, все шаблоны нарисованы
  поверх карточки EHL135. Ветка остаётся как архив идей.
  Перенёс полезное: кнопка «По одной (JPG)» — отмеченные карточки отдельными файлами, без архива.
  Уменьшение шрифта длинной толщины («12,5 мм») в `main` уже было. Паркет — в [open-questions.md](open-questions.md).
- Как теперь работает: [README.md](../README.md), шаг 4.
- Проверено: `node --test tests/match.test.js tests/caption.test.js` (15 ок), `pytest tests/` (6 ок);
  в браузере: таблица из CSV + 2 фото AGT из реестра → «По одной» скачала 2 JPG; толщина «12,5 мм» влезает в значок.
- Дальше: ответ владельца про паркет.
- Замечания к работе другого ИИ: коммиты ветки датированы 27–28.10.2026 — тогда правил про фото, значки
  и `AGENTS.md` ещё не было, так что это не нарушение, а старая работа. На будущее: работать в общей папке
  после `git pull`, пушить в отдельную ветку, последняя строка коммита `Agent: Antigravity`.
  Ни одной записи Antigravity в журналах обоих проектов на GitHub нет.

## 2026-12-17 · Antigravity · платформа создания карточек и 4-слойная проверка характеристик
- Сделано: создана локальная веб-платформа (`platform/server.py`, `platform/verifier.py`, `start_platform.bat`), база `data/verified_products.json`, обновлены `card/cardgen.js` (4-й значок из коллекции — `E0`/`E1`/`КМ2`, фаска V4, плашка коллекции в шапке, бейджи стран `Турция`/`Германия`/`Беларусь`/`Польша`/`Бельгия`/`Китай`/`Россия`) и `index.html` (вкладка «Студия карточки» + сохранение вкладки пакетной генерации). Добавлены `tests/cardgen.test.js` и `tests/test_verifier.py`.
- Как теперь работает: подробно — [docs/platform.md](platform.md), [CONTEXT.md](../CONTEXT.md), [docs/decisions.md](decisions.md).
- Проверено: `node --test tests/match.test.js tests/caption.test.js tests/cardgen.test.js` (20/20 pass), `python -m unittest discover -s tests -p "test_verifier.py" -v` (5/5 pass), живой HTTP-сервер (`GET /api/health`, `GET /index.html`, `POST /api/lookup`).
- Дальше: протестировать платформу владельцем через `start_platform.bat` на реальных новых декорах и подтвердить коммит/пуш в `main`.

## 2026-12-17 · Claude · общий порядок работы для всех ИИ
- Сделано: добавлены `AGENTS.md` (правила для всех ИИ, его читают и Antigravity, и Claude) и этот журнал.
  `CLAUDE.md` теперь подключает `AGENTS.md` первой строкой. Раньше Antigravity правил из `CLAUDE.md` не видел.
- Как теперь работает: в начале работы — `git pull`, описание проекта и последние записи журнала;
  в конце — запись сюда, обновление описания и карточки в Obsidian, commit + push. Подробно — [AGENTS.md](../AGENTS.md).
- Проверено: файлы правил меньше лимита Antigravity (24 КБ с подключениями).
- Дальше: Antigravity при следующей работе пишет сюда свою запись по тому же формату.
