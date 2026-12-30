# Генератор карточек Maff — с чего начать

Эта папка открывается в Obsidian как хранилище (корень репозитория → «Open folder as vault»).
Те же файлы читает Claude: правим одно место, копий нет.

## Читать по порядку
1. [AGENTS.md](../AGENTS.md) — правила: фото, характеристики, логотипы, текст рассылки. Нарушать нельзя.
2. [open-questions.md](open-questions.md) — что сейчас открыто и чьё это дело.
3. [decisions.md](decisions.md) — решения владельца с датами.

## По темам
| Тема | Заметка | Данные |
|---|---|---|
| Фото декоров | [photos.md](photos.md) | `photos/manifest.json`, `tools/add_photo.py`, `tools/collect_*.py` |
| Стеновые панели AGT (фото владельца, размеры, сертификаты) | [agt-panels.md](agt-panels.md) | `incoming/agt-panels/list.json`, `tools/render_panels.js` |
| Панели AGT: ссылки на картинки для бота | [agt-panels-links.md](agt-panels-links.md) | `incoming/agt-panels/cards-angled-1x1/`, `cards/` |
| Панели AGT без чёткого фото: вид по чертежу и образцу | [agt-panels-views.md](agt-panels-views.md) | `tools/render_panel_view.py` |
| Двери в боте: картинки, проверка, ссылки | [doors.md](doors.md), [doors-links.md](doors-links.md) | `incoming/doors/bot/`, `data/door_cards.json`, `tools/render_door_overlays.js`, `tools/make_door_prompts.py` |
| Логотипы | [logos.md](logos.md) | `brands.js`, `card/logo-*.png` |
| AGT: логотипы коллекций, характеристики | [agt.md](agt.md) | `brands.js`, `card/agt/`, `data/verified_products.json` |
| Характеристики коллекций | [data/COLLECTIONS.md](../data/COLLECTIONS.md) | `data/collections.json` ← `maff-dealer-promo/specs/collections.xlsx` |
| Источники: порядок поиска и список по заводам | [SOURCES.md](../SOURCES.md) | `data/sites.json` |
| Дизайн карточки (вёрстка, баланс значков) | [card-design.md](card-design.md) | `card/cardgen.js`, `tests/cardgen.test.js` |
| Вид на пол сверху, швы, предметы интерьера | [floor-view.md](floor-view.md) | `card/cardgen.js`, `photos/manifest.json`, `tools/props/` |
| Аудит 85 коллекций (Antigravity) | [collections-audit.md](archive/collections-audit-2026-12-18.md) | Сводка 85 коллекций, 1С, каналы заводов, вопросы владельцу |
| Joss Beaumont | [joss-beaumont.md](joss-beaumont.md) | — |
| Текст для рассылки | [telegram.md](telegram.md) | `card/caption.js` |
| Как готовую карточку поставить в каталог бота (teletype → шаблон → «Загрузить фото») | [maff-dealer-promo/docs/bot.md](https://github.com/Abdumomin1/maff-dealer-promo/blob/main/docs/bot.md) | — |
| Обсуждение Claude ↔ Antigravity | [ai-discussion.md](archive/ai-discussion-2026-12.md) | — |
| Ссылки владельца | [links.md](links.md) | — |
| Платформа создания карточек | [platform.md](platform.md) | `platform/server.py`, `platform/verifier.py`, `data/verified_products.json` |
| Как пользоваться | [README.md](../README.md) | — |

## Связанный репозиторий
`maff-dealer-promo` — промо-рассылки дилерам, справочник коллекций, отправка в бот. Его заметки — там же, в `docs/`.

## Правила для заметок
- Один факт — одно место. Нужен в другой заметке — ссылка, а не копия.
- Ссылки обычные markdown (`[текст](файл.md)`): их понимают и Obsidian, и GitHub.
- Новая тема → новая заметка + строка в таблице выше.
