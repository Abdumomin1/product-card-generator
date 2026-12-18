# Генератор карточек Maff — с чего начать

Эта папка открывается в Obsidian как хранилище (корень репозитория → «Open folder as vault»).
Те же файлы читает Claude: правим одно место, копий нет.

## Читать по порядку
1. [CLAUDE.md](../CLAUDE.md) — правила: фото, характеристики, логотипы, текст рассылки. Нарушать нельзя.
2. [open-questions.md](open-questions.md) — что сейчас открыто и чьё это дело.
3. [decisions.md](decisions.md) — решения владельца с датами.

## По темам
| Тема | Заметка | Данные |
|---|---|---|
| Фото декоров | [photos.md](photos.md) | `photos/manifest.json`, `tools/add_photo.py`, `tools/collect_*.py` |
| Логотипы | [logos.md](logos.md) | `brands.js`, `card/logo-*.png` |
| Характеристики коллекций | [data/COLLECTIONS.md](../data/COLLECTIONS.md) | `data/collections.json` ← `maff-dealer-promo/specs/collections.xlsx` |
| Аудит 85 коллекций | [collections-audit.md](collections-audit.md) | Сводка 85 коллекций, 1С, каналы заводов, вопросы владельцу |
| Сайты заводов | [SOURCES.md](../SOURCES.md) | `data/sites.json` |
| Текст для рассылки | [telegram.md](telegram.md) | `card/caption.js` |
| Ссылки владельца | [links.md](links.md) | — |
| Платформа создания карточек | [platform.md](platform.md) | `platform/server.py`, `platform/verifier.py`, `data/verified_products.json` |
| Как пользоваться | [README.md](../README.md) | — |

## Связанный репозиторий
`maff-dealer-promo` — промо-рассылки дилерам, справочник коллекций, отправка в бот. Его заметки — там же, в `docs/`.

## Правила для заметок
- Один факт — одно место. Нужен в другой заметке — ссылка, а не копия.
- Ссылки обычные markdown (`[текст](файл.md)`): их понимают и Obsidian, и GitHub.
- Новая тема → новая заметка + строка в таблице выше.
