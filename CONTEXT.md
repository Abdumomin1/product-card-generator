---
project: product-card-generator
type: work
branch: "Работа/Инструменты_и_Базы"
status: active
obsidian_card: 'D:\Project V\Obsidian\Работа\Инструменты_и_Базы\product-card-generator.md'
repo: "https://github.com/Abdumomin1/product-card-generator"
keywords: [maff, cards, photos, manifest, github-pages, google-sheets, python, js]
updated: 2026-12-28
---

# Контекст проекта: product-card-generator

## 1. Карточка в Obsidian и ключевые файлы

- Карточка в Obsidian: `D:\Project V\Obsidian\Работа\Инструменты_и_Базы\product-card-generator.md`
- Обзор и порядок работы: [README.md](README.md)
- Жёсткие правила проекта: [AGENTS.md](AGENTS.md)
- Навигация по заметкам: [docs/INDEX.md](docs/INDEX.md)
- Открытые вопросы и задачи: [docs/open-questions.md](docs/open-questions.md)

## 2. Суть

Платформа карточек `1080×1080` для дилеров Maff (ООО Palisandr):
- **Студия карточки** — фото + название → автопоиск характеристик и проверка источников ([docs/platform.md](docs/platform.md));
- **Пакетный режим** — карточки по «Каталогу» и реестру фото `photos/manifest.json`.

Правила (фото, характеристики, логотипы, текст рассылки) — только в [AGENTS.md](AGENTS.md), здесь не повторяем.

## 3. Стек и проверка

- **Локальная платформа (Python 3 stdlib)**: `start_platform.bat` → `platform/server.py` (порт `8090`) + `platform/verifier.py` (без внешних зависимостей).
- **Фронтенд (платформа и GitHub Pages)**: Vanilla JS + HTML (`index.html`, `match.js`, `brands.js`, `card/cardgen.js`, `card/caption.js`, `vendor/jszip.min.js`), URL: `https://abdumomin1.github.io/product-card-generator/`.
- **Инструменты (Python + Pillow)**: `tools/add_photo.py`.
- **Тесты** — раздел «Проверка» ниже.

## 4. Связанные проекты

- **Catalog**: получает готовые ZIP-карточки через папку «Каталог» на Google Диске.
- **maff-dealer-promo**: мастер-справочник `specs/collections.xlsx` (источник `data/collections.json`) и эталон текста рассылки (`promo/card_text.py` ↔ `card/caption.js`).
- **Web-site-for-B2B** (`shop.maff.uz`): использует общую логику отрисовки карточек (`public/card/cardgen.js` ↔ `card/cardgen.js`).

## 5. Текущий статус и следующие 2–3 шага

- [x] Платформа, Студия, 7 значков и плашки стран работают; 8 карточек новинок от 18.12.2026 стоят в боте.
- [x] AGT: 57 карточек, у пола с фаской — вид сверху со швами ([docs/floor-view.md](docs/floor-view.md)), логотипы коллекций и характеристики по каталогу завода ([docs/agt.md](docs/agt.md)).
- [x] Стеновые панели AGT: 10 карточек в `incoming/agt-panels/cards/`, версия 3:4 для бота — в `cards-3x4/` ([docs/agt-panels.md](docs/agt-panels.md)).
- [ ] AGT в `collections.json` (мастер — `maff-dealer-promo`) старые, от 12.12; уточняет их `verified_products.json`: пустое значение в официальной записи убирает старое.
- [ ] Промо новинок: ZIP для рассылки с пометкой «Новый декор» (19.12.2026).
- [ ] Ultrafloor (Castello 8072/8075/K470, MAJESTIC U601, ULTRASTEP 2598): нет официальных фото — [docs/open-questions.md](docs/open-questions.md).
- [ ] Обновить старую копию `card/cardgen.js` на `shop.maff.uz`.

## Проверка
```
node --test tests/match.test.js tests/caption.test.js tests/cardgen.test.js tests/sources.test.js
python -m unittest discover -s tests -p "test_verifier.py"
python -m pytest tests/        # add_photo.py, нужен Pillow
```
