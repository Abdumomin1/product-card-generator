# Логотипы заводов

Правило — [AGENTS.md](../AGENTS.md), раздел «Логотипы». Решения — [decisions.md](decisions.md).

Владелец прислал три логотипа 12.12.2026 (исходники — `docs/logo-candidates/`). Каждый сверен со снимком шапки
официального сайта: совпадают. Фон у исходников уже прозрачный, файлы для карточки только обрезаны по краю.
- ЭГГЕР → `card/logo-egger-official.png`, `logoSource: https://www.egger-russia.ru/`. Старый `logo-egger.png` удалён.
- СВИСС КРОНО → `card/logo-swisskrono.png`, `logoSource: https://swisskrono.ru/`.
- PORTIKA → `card/logo-portika.png`, но в `brands.js` **не подключён**: portika.ru — фабрика дверей, в «Каталоге»
  её нет. С 30.12.2026 стоит на карточках дверей (`data/door_cards.json`, [doors.md](doors.md)).
- AGT → `card/logo-agt.png`, `logoSource: https://www.agt.com.tr/` (второй пакет логотипов, тоже 12.12.2026).
  Белый фон исходника убран, внутренний квадрат и просветы в буквах теперь прозрачные.
- AGT, коллекции → `card/agt/*.png`, 10 логотипов (26.12.2026) — [agt.md](agt.md).
- ZADOOR → `card/logo-zadoor.png`, совпадает с za-door.ru. Тоже двери, как PORTIKA: в `brands.js` не подключён, стоит на карточках дверей.
- JOSS BEAUMONT → `card/logo-joss-beaumont.png`, подключён. По решению владельца только надпись JOSS BEAUMONT,
  без «est 2016», подписи про завод и черты. Надпись совпадает с jossbeaumont.ru.
- KRONOTEX → `card/logo-kronotex.png`, `logoSource: https://www.kronotex.ru/` (третий пакет, 12.12.2026).
- ULTRAFLOOR → `card/logo-ultrafloor.png`, **не подключён**. Стиль тот же, что у логотипа ultradecor
  (сайт бренда, раздел ULTRAFLOOR), но самого логотипа «ultrafloor» на ultradecor.com нет: источник не найден.
  Спросить владельца, откуда файл (брендбук, письмо завода).
- KRONOPOL → `card/logo-kronopol.png`, подключён по решению владельца (сверить по сайту не удалось).
- Kronospan = Ultrafloor (слова владельца 12.12.2026; дилеры пишут так же: «Ultrafloor — новое имя Kronospan»).
  В `data/sites.json` «Кроношпан Егорьевск» и «Кроношпан Сморгонь» получили сайт ultradecor.com — там раздел
  ULTRAFLOOR с декорами K476, K478 и т. д. Логотип Ultrafloor для них подключить вместе с самим Ultrafloor.
- MELODIA → `card/logo-melodia.png`, подключён. Это СТМ Maff: источник — сам владелец, сайт не ищем.
  Исходник маленький (498×153), для плашки хватает. Для печати крупно понадобится файл побольше.
- kronopol-russia.ru убран из `data/sites.json` (это магазин, не завод) — решение владельца 12.12.2026.
  Фото Кронопола теперь только с www.swisskrono.com.
- Плашка проверена на рендере карточки ЭГГЕР 12.12.2026.
