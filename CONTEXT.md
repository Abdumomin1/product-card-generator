---
project: product-card-generator
type: work
branch: "Работа/Инструменты_и_Базы"
status: active
obsidian_card: 'D:\Project V\Obsidian\Работа\Инструменты_и_Базы\product-card-generator.md'
repo: "https://github.com/Abdumomin1/product-card-generator"
keywords: [maff, cards, photos, manifest, github-pages, google-sheets, python, js]
updated: 2026-12-17
---

# Контекст проекта: product-card-generator

## 1. Карточка в Obsidian и ключевые файлы

- Карточка в Obsidian: `D:\Project V\Obsidian\Работа\Инструменты_и_Базы\product-card-generator.md`
- Обзор и порядок работы: [README.md](README.md)
- Жёсткие правила проекта: [CLAUDE.md](CLAUDE.md)
- Навигация по заметкам: [docs/INDEX.md](docs/INDEX.md)
- Открытые вопросы и задачи: [docs/open-questions.md](docs/open-questions.md)

## 2. Суть и жёсткие правила

- Платформа создания карточек `1080×1080` для дилеров Maff (ООО Palisandr):
  - **Студия карточки** (фото + название → автопоиск 7 характеристик в 4 слоя + проверка источников + сохранение в `data/verified_products.json`); подробнее — [docs/platform.md](docs/platform.md).
  - **Пакетный режим** и реестр фото декоров (`photos/manifest.json`).
- **Фото**: в пакетном режиме — только из реестра `photos/manifest.json` (`tools/add_photo.py` с сайтов `data/sites.json`); в Студии карточки можно загрузить своё фото с явной отметкой источника (SHA-256 реестр vs вручную).
- **Характеристики**: толщина/класс/фаска — из Google Sheets «Каталог» или маркировки; AC, эко/пожарный класс, замок, влагостойкость и страна — из `data/collections.json` (выгружается из `maff-dealer-promo/specs/collections.xlsx`), `data/verified_products.json` и 4-слойного автопоиска `platform/verifier.py` (сайт завода → ≥2 независимых сайта → правила маркировки).
- **Логотипы**: только официальные из `brands.js` с подтверждённым `logoSource` (или СТМ владельца). Секреты и учётные данные в репозитории не хранятся.

## 3. Стек и проверка

- **Локальная платформа (Python 3 stdlib)**: `start_platform.bat` → `platform/server.py` (порт `8090`) + `platform/verifier.py` (без внешних зависимостей).
- **Фронтенд (платформа и GitHub Pages)**: Vanilla JS + HTML (`index.html`, `match.js`, `brands.js`, `card/cardgen.js`, `card/caption.js`, `vendor/jszip.min.js`), URL: `https://abdumomin1.github.io/product-card-generator/`.
- **Инструменты (Python + Pillow)**: `tools/add_photo.py`.
- **Тесты**:
  - `node --test tests/match.test.js`
  - `node --test tests/caption.test.js`
  - `node --test tests/cardgen.test.js`
  - `python -m unittest discover -s tests -p "test_verifier.py" -v`

## 4. Связанные проекты

- **Catalog**: получает готовые ZIP-карточки через папку «Каталог» на Google Диске.
- **maff-dealer-promo**: мастер-справочник `specs/collections.xlsx` (источник `data/collections.json`) и эталон текста рассылки (`promo/card_text.py` ↔ `card/caption.js`).
- **Web-site-for-B2B** (`shop.maff.uz`): использует общую логику отрисовки карточек (`public/card/cardgen.js` ↔ `card/cardgen.js`).

## 5. Текущий статус и следующие 2–3 шага

- [x] Запустить локальную платформу создания карточек (`platform/server.py`, `platform/verifier.py`, Студия в `index.html`, 7 значков и страны в `card/cardgen.js`)
- [ ] Закрыть открытые вопросы владельца по фото/логотипам (AGT YOGA, Kronotex, Kronopol/Ultrafloor, Portika/Zadoor, Caravan) и правкам таблицы «Каталог»
- [ ] Заполнить недостающие характеристики коллекций (Swiss Krono, AGT, Egger, Joss Beaumont) в `maff-dealer-promo` и перевыгрузить `data/collections.json`
- [ ] Обновить устаревшую копию `card/cardgen.js` в `Web-site-for-B2B` (`shop.maff.uz`) и добавить 4-й значок класса эмиссии из справочника коллекций
