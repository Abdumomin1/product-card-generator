# Журнал работ

Кто (Claude, Antigravity), когда и что сделал. Новое — сверху. Порядок записи и чистки — в [AGENTS.md](../AGENTS.md).
Как проект устроен сейчас — не здесь, а в [CONTEXT.md](../CONTEXT.md). Старые записи — [log-archive/2026.md](log-archive/2026.md).

## 2026-12-26 · Claude · AGT: логотипы коллекций и характеристики
- Сделано: 10 логотипов коллекций вместо текста в плашке; E0, AC, L2C, гарантия по каталогу завода — [agt.md](agt.md). Пакетный режим теперь дополняет справочник записями `verified_products.json` («MARCO POLO» раньше не находился). Заголовок AGT — без размеров из 1С. Студия без сервера не путает Effect Premium с Effect.
- Фото YOGA PRK923–925 — с agt.com.tr. Там же «24 часа» без уточнения, что защищено, — значка пока нет.
- Проверено: карточки всех 10 коллекций на строках «Каталога»; node 33, pytest 14, test_verifier 8.
- Дальше: перенести данные AGT в `collections.xlsx` (`maff-dealer-promo`), чтобы тексты рассылки совпадали.
- Вопросы владельцу: страна и «24 часа» для коллекций AGT; фото PRUVA PRK223.

## 2026-12-26 · Claude · стиль карточек владельца и плашка Узбекистана
- Сделано: по просьбе владельца `card/cardgen.js` подогнан под его карточку Ultrablack (разрядка, жирные подписи, рамки 100×98), скругление панели 74 → 110; страна «Узбекистан» — плашка и автопоиск. Подробно — [card-design.md](card-design.md).
- Проверено: карточки с 7, 6, 5 и 3 значками (AGT, Эггер, Свисс Кроно, Бамонт, Melodia) просмотрены «было / стало»; node 30, test_verifier 8, pytest 14.
- Дальше: влить ветку `claude/quirky-franklin-q8ovcy` в `main`; обновить копию `cardgen.js` и шрифты на shop.maff.uz.

## 2026-12-18 · Antigravity · обновлена ссылка на specs-sources.md в SOURCES.md
- Сделано: в [SOURCES.md](../SOURCES.md) ссылка `maff-dealer-promo/docs/sources.md` заменена на `maff-dealer-promo/docs/specs-sources.md` (устранён конфликт регистров на Windows).
- Проверено: `node --test tests/sources.test.js tests/match.test.js tests/caption.test.js tests/cardgen.test.js` (29/29) и `test_verifier.py` (8/8).
- Дальше: без изменений.

## 2026-12-18 · Claude · SOURCES.md — исключение из лимита
- Сделано: решение владельца — в [decisions.md](decisions.md), в лимиты общего раздела `AGENTS.md` (во всех проектах) и в проверку «Синхронизировать».
- Проверено: проверка размеров больше не показывает SOURCES.md.

## 2026-12-18 · Claude · файлы в пределах лимитов
- Сделано: Закрытые документы в архив: обсуждение ИИ → [archive/ai-discussion-2026-12.md](archive/ai-discussion-2026-12.md), аудит 85 коллекций → [archive/collections-audit-2026-12-18.md](archive/collections-audit-2026-12-18.md). 10 вопросов аудита и вопрос про второй справочник — в [open-questions.md](open-questions.md).
- Проверено: ссылки открываются; node 29, test_verifier 8, pytest 14.

## 2026-12-18 · Claude · правила ИИ сжаты, лимиты размера
- Сделано: по решению владельца общий раздел «Совместная работа ИИ» сжат (5,4 → 3,5 КБ), добавлены лимиты размера и п. 5 «папка на main». Итог обсуждения — Obsidian «Обсуждение ИИ — экономия токенов». Правила из `CLAUDE.md` → `AGENTS.md` (`CLAUDE.md` = `@AGENTS.md`), тесты → [CONTEXT.md](../CONTEXT.md#проверка), ссылки на `CLAUDE.md` поправлены. Журнал: старые записи → [log-archive/2026.md](log-archive/2026.md).
- Проверено: node 29, test_verifier 8, pytest 14.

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

