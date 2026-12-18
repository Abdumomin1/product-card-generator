# Источники: откуда брать фото и характеристики

Один список для всех ИИ (Claude, Antigravity) и для обоих проектов: `maff-dealer-promo` ссылается сюда.
Как список литературы в книге: у каждого факта на карточке есть источник, и он записан здесь или в «Источнике» справочника.

## 1. Порядок поиска: сначала первоисточник

Ищем сверху вниз. На следующий уровень переходим, **только если на уровне выше данных нет**.

| Уровень | Что это | Фото | Характеристики |
|---|---|---|---|
| **1. Сайт завода** | официальный сайт производителя (таблицы ниже) | ✅ через `tools/add_photo.py` | ✅ |
| **2. Материалы завода** | медиабанк завода, PDF-каталоги и техлисты с сайта завода, этикетки образцов, официальный канал завода | ✅ только медиабанк завода¹ | ✅ |
| **3. Документы партии** | паспорт, сертификат, этикетка с пачки на складе, письмо поставщика; для СТМ Maff — данные владельца | ⚠️ только по решению владельца, с пометкой «исключение» | ✅ |
| **4. Сайты продавцов** | интернет-магазины и дилеры | ❌ никогда | ⚠️ только если значение совпало **на ≥2 независимых сайтах и ни один не противоречит** |

¹ Медиабанка (egger.picvar.io) пока нет в `data/sites.json`, поэтому `add_photo.py` его не примет. Добавлять — с согласия владельца.

**Нельзя** ни на каком уровне: маркетплейсы (Ozon, Wildberries, Яндекс Маркет), папки на Диске и фото от сотрудников,
память ИИ, автопоиск ИИ, который сам подставляет значения, «по аналогии с коллекцией», пустая клетка соседней строки.

**Если источники спорят:** верхний уровень важнее нижнего, а противоречие записываем в «Источник».
Если спорят источники одного уровня — значение не берём (значка нет), вопрос владельцу.

**Одна версия декора — одна строка.** Один артикул бывает в нескольких версиях (EPL139: AQUA+ и обычная;
старая и новая партия Joss Beaumont). Перед тем как взять значение, сверить, **какая версия у Maff**: название в 1С и
коллекция в «Каталоге» («Classic» и «Classic Aqua» — разные строки). Продавцы версии часто не различают —
их «влагостойкий» может относиться к другой версии того же артикула (ошибка 18.12.2026, нашёл Antigravity).

Правила целиком — [AGENTS.md](AGENTS.md). Как заполнять справочник коллекций — `maff-dealer-promo/docs/specs-sources.md`.

## 2. Как добавить источник (Claude и Antigravity одинаково)
1. Открыть ссылку и убедиться, что она работает и там есть то, что написано. По памяти не добавлять.
2. Строка в таблицу завода: **Уровень · Ссылка · Что там · Проверено (дата, кто)**.
3. Сайт, с которого берём **фото**, — ещё и в `data/sites.json` (иначе `add_photo.py` его не возьмёт).
   Тест `node --test tests/sources.test.js` проверяет, что каждый сайт из `data/sites.json` есть в этом файле.
4. Продавец ошибся в известном факте — переносим его в «Ненадёжные» его завода, с примером.
5. Запись в `docs/LOG.md`, коммит (последняя строка — кто сделал).

---

## 3. Ламинат (заводы — как в таблице «Каталог»)

### Эггер Гагарин
Артикулы: **EPL, EHL, EL, EC, EBL** + 3–4 цифры.

| Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|
| 1 | https://www.egger-russia.ru/products/flooring/ | декоры Home 2026 и Pro 2026: фото с подписью «Декор», характеристики коллекций. Старых коллекций (Classic, EPL034–EPL248, Comfort) на сайте нет | 18.12.2026, Claude |
| 2 | https://egger-russia.ru/support/downloads/ | загрузки завода: PDF, сертификаты | 18.12.2026, владелец |
| 2 | https://egger-russia.ru/upload/iblock/d78/qdcotc6f1q3iyr4njqhynfuq3mco402l.pdf | PDF: замок CLIC it! | 14.12.2026, Claude |
| 2 | https://egger.picvar.io/links/LtdjXYM82gWEPXzCB8LrzN | медиабанк: фото декоров и интерьеров ПРО 26+ | 12.12.2026, владелец |
| 2 | https://egger.picvar.io/links/PHSNE5mKbj9HbcZwpqch8N | медиабанк: фото декоров КОМФОРТ 26+ | 12.12.2026, владелец |
| 2 | https://egger.picvar.io/links/icEhFs23f7SjZsA9PGMh6H | этикетки образцов КОМФОРТ (EC062, EC1007–EC1067, EC2040–EC2936) | 12.12.2026, владелец |
| 2 | https://egger.picvar.io/links/Qm9VTFi9X8DGf5hbE4dtYS | этикетки образцов ПРО 26+ | 12.12.2026, владелец |
| 2 | https://egger.picvar.io/links/4gXp3Fu95M6KByFdmoDrLd | этикетки образцов ХОУМ 2026 | 12.12.2026, владелец |
| 2 | https://t.me/egger_ru | официальный канал ЭГГЕР в России: декоры, версии (AQUA+ / обычная), замок, гарантия. Пример: /1909, /1970 — EPL139 в двух версиях | 18.12.2026, Antigravity; /1909 и /1970 — Claude |
| 1 | https://www.egger-russia.ru/products/flooring/home-2026/ | Хоум: уровни защиты от влаги каплями, как на упаковке — Стандарт (0), Стандарт+ (1), Влагостойкая поверхность (2), Аква+ (3, до 24 ч) | 18.12.2026, Claude |
| 2 | https://t.me/egger_ru/1428 | Classic Aqua (AQUA+ из Laminate PRO): «выдерживает воздействие 24 часа», плита-основа AQUA+ и замок CLICit! | 18.12.2026, Claude |
| 1 | https://ever-home.ru/ | официальный сайт ЭГГЕР для Eversense (ссылки из @egger_ru; в футере @egger_ru и vk.com/egger_design): класс, толщина, V4, CLIC it!, 72 ч, 30 лет, Гагарин | 18.12.2026, Antigravity; контакты завода и info-ru@egger-russia.ru на сайте — Claude |
| 4 | https://www.eversense.moscow/ | официальный дистрибьютор (ООО «НикА»), не сам завод — фото не брать | 12.12.2026, список владельца; 18.12.2026, Antigravity |
| 2 | https://ep.egger-russia.ru/doc/bOv3sFeKRD3Xfmk2222U?exact_mode=Y&externalLinkContext=eyJsaW5rSWQiOjM0MzY3LCJvYmplY3RJZCI6NDYwMTk2OSwidW5pcXVlQ29kZSI6ImJPdjNzRmVLUkQzWGZtazIyMjJVIiwiYXR0YWNoZWRJZCI6MCwidmVyc2lvbklkIjowfQ.736f4cca57da391afda1a3bbdf674eee718639122ce8ee2c345a9a431790371e | презентация «ЭГГЕР ПРО 26+» (клиентский вариант, PDF 41,3 МБ) | 18.12.2026, владелец / Antigravity |
| 2 | https://egger-russia.ru/about-us/environment-sustainability/downloads/ | загрузки по экологии и сертификатам | 18.12.2026, Antigravity |
| 1 | https://www.egger.com/en/flooring/ | международный сайт ЭГГЕР (общие характеристики и техдокументация) | 18.12.2026, Antigravity |
| — | https://portal.kausa.ru/s/xv0kSXfra4qBvXE | 12.12.2026 отвечал «File not found» | 12.12.2026 |

Продавцы (ур. 4), по которым уже сверяли: mnogopol.by, td-tandem.kz, vmetre.by, dostroydom.by, undhaus.ru, paluba.by,
21vek.by, euro-standart.by, magbo.ru, zhd.dokaclub.ru, napolspb.ru, floors-outlet.ru, bilanfloor.ru, keram-market.
**Осторожно с версиями:** magbo.ru, zhd.dokaclub.ru — у EPL139 описывают версию AQUA+, а у Maff обычная.
**Ненадёжные:** hotdecor.ru — у EPL139 пишет 32 класс и замок Uniclic (на самом деле 33 класс). evro-parket — «немецкий производитель» (о бренде, не о заводе; решение владельца 18.12.2026).

### Свисс Кроно
| Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|
| 1 | https://swisskrono.ru/napolnye.html | коллекции: толщина, AC, класс, фаска V4. Замок назван только у ECO-TEC (Double Click) | 12.12.2026, Claude |
| 1 | https://swisskrono.ru/polezno.html | «Замковая система AquaOut — устойчивость к воздействию влаги в месте стыка панелей до 25 часов»; E1; «не использовать в местах прямого контакта с водой». Какие коллекции с AquaOut — не сказано (берём по «Aqua Lock» в названии 1С, решение 18.12.2026) | 18.12.2026, Claude |
| 1 | https://www.swisskrono.com/ | сайт группы; фото декоров | 12.12.2026, Claude |
| 2 | https://swisskrono.ru/cert.html | сертификаты ООО «СВИСС КРОНО»; прямой PDF на ламинат: https://swisskrono.ru/cert_files/Flooring_certification_lp.pdf (4,4 МБ) | 18.12.2026, Antigravity |
| 2 | https://swisskrono.ru/zagruzki.html | загрузки завода: техлисты и инструкции по замкам AquaOut (https://swisskrono.ru/zagruzki_files/Installation_AquaOut_system.pdf) и DoubleClick (https://swisskrono.ru/zagruzki_files/Installation_DoubleClick_system.pdf) | 18.12.2026, Antigravity |
| 2 | https://swisskrono.ru/montage.html | монтаж и инструкции по укладке (AquaOut, DoubleClick) | 18.12.2026, Antigravity |
| 1 | https://swisskrono.ru/garantiya.html | официальная страница гарантии производителя | 18.12.2026, Antigravity |

### Ultrafloor, Кроношпан Егорьевск, Кроношпан Сморгонь
Kronospan = Ultrafloor (решение 12.12.2026).

| Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|
| 1 | https://ultradecor.com/ | фото декоров (сейчас не отдаёт: Cloudflare / «Database Error»); «Integrated Aqua Stop System». Характеристик коллекций нет, замок не назван | 12.12.2026, Claude |
| 1 | https://www.ultradecor.ru/ | характеристики коллекций (ошибка SSL-сертификата) | 12.12.2026, Claude |
| 1 | https://kronospan.com/ru_UZ/decors/ | декоры Kronospan с фото и характеристиками коллекции (замок, класс, AC, гарантия). Castello K470: Twin Clic, 32, AC4, 20 лет; 8072 и 8075 там нет (404). Влагостойкость и страну не пишет | 18.12.2026, Claude |
| 1 | https://kronospan.com/ru_RU/products/kronoflooring/ | русский раздел напольных покрытий Kronospan (открывается стабильно) | 18.12.2026, Antigravity |
| 2 | https://kronospan.com/ru_RU/express-services/downloads/ | загрузки и документы Kronospan (рус.) | 18.12.2026, Antigravity |
| 2 | https://www.krono-original.com/downloads/technical-documents | техдокументы Krono Original (группа Kronospan): инструкции по замку 1clic2go pure, O.R.C.A., гарантии; старые серии СНГ сверять осторожно | 18.12.2026, Antigravity |
| 2 | https://www.krono-original.com/downloads/brochures-and-catalogues | брошюры и каталоги Krono Original (группа Kronospan) | 18.12.2026, Antigravity |
| 4 | https://parket-step.ru/catalog/laminat/ultrafloor/ | Castello: Twin Clic, «влагостойкость да», Россия, КМ5 (дал владелец) | 18.12.2026, Claude |
| 4 | https://floors-outlet.ru/catalog/laminat_ultrafloor/ | только список коллекций (Castello 8/32 без фаски; MAJESTIC 8/33 4V — у них бренд Eurohome), характеристик нет (дал владелец) | 18.12.2026, Claude |
| 4 | https://www.rusroyal.ru/brands/ultrafloor/ | список товаров Atlantic, O.R.C.A.; Castello, MAJESTIC, ULTRASTEP нет (дал владелец) | 18.12.2026, Claude |
| 4 | https://vmetre.by/laminat/ultrafloor/ | общий текст на весь бренд (Twin Click, «влагостойкая пропитка замков», фаска 4V — для Castello неверно), страна: «заводы Kastamonu в России» | 18.12.2026, Claude |

Не источник: kronospan-laminate.ru — магазин официального дилера, не завод.

### AGT
Артикулы: **PRK** + цифры.

| Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|
| 1 | https://www.agt.com.tr/ | фото декоров (swatch), коллекции | 12.12.2026, Claude |
| 1 | https://www.agtwood.ru/ | русский сайт AGT, характеристики | 12.12.2026, Claude |
| 1 | https://www.agtwood.com/ | международный сайт завода AGT (добавлен в `data/sites.json` Antigravity; 618 стр. против 449 на .ru, есть Concept Neo, Marco Polo Premium) | 18.12.2026, Claude; 18.12.2026, Antigravity |
| 2 | https://www.agtwood.com/corporate/downloads/certificates | сертификаты AGT (международный сайт, загрузки) | 18.12.2026, владелец / Antigravity |
| 2 | https://www.agtwood.com/about-us/certificates | сертификаты AGT по категориям (ламинат — /laminate-flooring: E0, Blue Angel, ISO 4760) | 18.12.2026, владелец / Antigravity |
| 2 | https://www.agtwood.ru/corporate/downloads/catalogs | официальные PDF-каталоги AGT на русском | 18.12.2026, Antigravity |
| 2 | https://www.agtwood.ru/about-us/certificates/laminate-flooring | сертификаты на ламинат AGT (русская версия; также /corporate/downloads/certificates) | 18.12.2026, Antigravity |

### Joss Beaumont (в «Каталоге» — «Бамонт»)
| Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|
| 1 | https://jossbeaumont.ru/catalog/ | декоры; в галерее последним — декор крупно; без `resize_cache/…/700_700_2/` — оригинал до 3780 px. Сайт описывает новую партию 34 класса | 12.12.2026, Claude |
| 2 | https://t.me/JossBeaumont_zavod | официальный канал завода: данные по всем 4 коллекциям Maff (Gusto, Veritas, Opus, Liberte: AC5, JClick, V4, 24 ч, E 0,5 / E0) | 15.12.2026, Claude; 18.12.2026, Antigravity |
| 2 | https://jossbeaumont.ru/certificates/ | официальные PDF-сертификаты завода: E0, КМ2, 33 и 34 класс, влагостойкая поверхность, Табер-тест, ISO 9001 | 18.12.2026, Antigravity |
| 1 | https://jossbeaumont.ru/useful_information/marking/ | заводская маркировка ламината | 18.12.2026, Antigravity |

Что с них взято и почему — [docs/joss-beaumont.md](docs/joss-beaumont.md).

### Кронопол
| Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|
| 1 | https://www.swisskrono.com/pl-en/products/flooring/ | Кронопол входит в группу Swiss Krono (польский завод). Сайт закрыт защитой от роботов | 12.12.2026, Claude |
| 1 | https://www.swisskrono.com/pl-ru/produkcija/napolnye-pokrytija/kronopol-platinium/ | Platinium: список коллекций с форматом и AC (ENIGMA, PALOMA, AKABA, TESTA … AQUA BLOCK 24h); «Aqua Block 24h … withstand 24 hours of spilled liquid on the floor surface» | 18.12.2026, Claude (открывается через Firecrawl) |
| 1 | https://www.swisskrono.com/pl-ru/produkcija/napolnye-pokrytija/kronopol-aurum/ | Aurum: SEFORA, SYMFONIA, FIORI, MOVIE, VOLO, DOLCE — AQUA ZERO 72h; Aqua Zero = плита HDF + замок Aqua Pearl. Infinity в списке нет | 18.12.2026, Claude |

Дилер / магазин (ур. 4, фото не брать): https://kronopol-russia.ru/ — интернет-магазин (убран из уровня 1 12.12.2026).

### Кронотекс
| Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|
| 1 | https://www.kronotex.ru/ | официальный сайт KRONOTEX в России; гарантии — /Preimushchestva-laminata-0614293750.html | 12.12.2026, Claude |
| 1 | https://www.swisskrono.com/de-ru/produkcija/napolnye-pokrytija/kronotex-kollekcija/ | коллекции Кронотекс на сайте группы; крупный план декора — только баннер 1170×400 | 15.12.2026, Claude |
| 1 | https://www.kronotex.ru/pokrytiya-zashchitoi-ot-vlazhnosti-2833383942.html | с 2026 у ROBUSTO замок 5G, до 120 ч (NALFA, внутренний тест); AQUA-PEARL — до 24 ч (ISO 4760) только у AQUA AMAZONE. Коллекции AQUA ROBUSTO на сайте больше нет | 18.12.2026, Claude |

Дилер / магазин (ур. 4, фото не брать): https://www.kronotex-floors.ru/ — официальный дилер в Москве, не сайт завода.

### Без официального источника
- **MELODIA** — СТМ Maff: данные и логотип даёт владелец (уровень 3).
- **Korta** (Jiahui Decor), **Caravan** — источника нет; Caravan: СТМ или завод? — [docs/open-questions.md](docs/open-questions.md).

---

## 4. Двери
| Бренд | Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|---|
| Portika | 1 | https://portika.ru/mezhkomnatnyie-dveri/ | сайт фабрики Portika (домен elporta.ru перенаправляет сюда) | 12.12.2026, список владельца; 18.12.2026, Antigravity |
| Portika / Порта Х | 1 | https://xn--80avjdgm0eg.com/catalog/mezhkomnatnye-dveri/ekoshpon/porta-x/ | эльпорта.com (18.12.2026 не открывается из-за старого SSL-сертификата) | 12.12.2026, список владельца; 18.12.2026, Antigravity |
| Portika | 4 | https://portika-spb.ru/ | официальный дистрибьютор/магазин в СПб (portika-spb@yandex.ru), не сайт фабрики | 18.12.2026, владелец / Antigravity |
| Задор / Дельта | 1 | https://za-door.ru/ , https://shop.za-door.ru/ | сайт фабрики (Растуново) и официальный магазин фабрики; сертификаты — https://shop.za-door.ru/company/sertifikaty/ | 12.12.2026, список владельца; 18.12.2026, Antigravity |
| Задор / Дельта | 4 | https://zadoor-shop.ru/ | розничный интернет-магазин (Москва и МО, без реквизитов фабрики), не завод | 18.12.2026, Antigravity |
| Gapsys | 1 | https://gapsys.uz/ | производитель в Ташкенте: скрытые двери под покраску и алюминиевые профили | 18.12.2026, владелец / Antigravity |

Карточки дверей пока не делаем — вопрос в [docs/open-questions.md](docs/open-questions.md).

## 5. Паркет
| Бренд | Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|---|
| Косвик (Coswick) | 1 | https://www.coswick.ru/?d=1 | официальный сайт паркетной фабрики Coswick (Беларусь, Заславль); отвечает HTTP 202 (JS-проверка, открывается в браузере) | 18.12.2026, владелец / Antigravity |
| Тарвуд (Tarwood) | 1 | https://www.xn--80aeg0cij.xn--p1ai/ | официальный сайт паркетной доски Tarwood (`тарвуд.рф`, Беларусь, Брест) | 18.12.2026, владелец / Antigravity |

## 6. Профили, плинтусы, подложка
| Бренд | Ур. | Ссылка | Что там | Проверено |
|---|---|---|---|---|
| Солид | 1 | https://www.solidgroup.ru/catalog/ | подложка, плинтусы UHD, сопутствующие (ссылка https://solidgroup.ru/eng/catalog/multiuse_molding_uhd/ при проверке 18.12.2026 ответила таймаутом) | 12.12.2026, Claude; 18.12.2026, Antigravity |
| Русский профиль | 1 | https://rusprof.ru/ | завод-производитель: алюминиевые пороги, плинтусы и профили для напольных покрытий | 18.12.2026, владелец / Antigravity |
| Эко пробка | 2 | https://www.instagram.com/probka.uz/ | официальная страница ООО «ECO PROBKA» (Ташкент): пробковые покрытия и подложка (домен probka.uz не открывается) | 18.12.2026, владелец / Antigravity |
| Gapsys | 1 | https://gapsys.uz/ | производитель в Ташкенте: алюминиевые теневые и скрытые профили, плинтусы, скрытые двери | 18.12.2026, владелец / Antigravity |

---

## 7. Пробелы (заполнить)
- Медиабанк Эггера (`egger.picvar.io`), `ever-home.ru` и `agtwood.com` для фото — добавлять ли в `data/sites.json`.
- `Krono Floor SPC` (есть в 1С) — нужен официальный сайт, если будем делать карточки SPC.
