"""Four-layer product specification discovery and cross-verification engine.

Layers (strict priority, never guessing):
1. Local verified DB (`data/verified_products.json`, `data/collections.json`) + Google Sheets "Каталог".
2. Official manufacturer websites (`data/sites.json`).
3. Independent multi-source web consensus (>= 2 distinct domains agree without contradiction).
4. Verified nomenclature & domain erudition rules (e.g., Swiss Krono Aqua Lock -> AquaOut lock, 25 h at the joint,
   EN 13329 checks, brand-verified country/emission defaults).
"""
from __future__ import annotations

import base64
import concurrent.futures
import csv
import html
import io
import json
import os
import re
import ssl
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
COLLECTIONS_PATH = DATA_DIR / "collections.json"
VERIFIED_PATH = DATA_DIR / "verified_products.json"
SITES_PATH = DATA_DIR / "sites.json"

CATALOG_SHEET_ID = "1JSCgXBTlrYnvWLD-bHXfp9DCtXOKgFXZEh1zn2bBoe4"
CATALOG_SHEETS = ("Ламинат", "SPC")
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

LOOK_TRANSLIT = str.maketrans("АВСЕНКМОРТХУ", "ABCEHKMOPTXY")
AC_BY_CLASS = {"31": "3", "32": "4", "33": "5", "34": "6"}
ALLOWED_THICKNESS = {"6", "7", "8", "9", "10", "11", "12", "14"}
ALLOWED_CLASSES = {"31", "32", "33", "34"}
ALLOWED_WATER_HOURS = {"24", "25", "48", "72", "96", "100", "120"}

SKIP_DOMAINS = {
    "youtube.com",
    "youtu.be",
    "pinterest.com",
    "pinterest.ru",
    "vk.com",
    "ok.ru",
    "instagram.com",
    "facebook.com",
    "t.me",
    "tiktok.com",
    "duckduckgo.com",
    "bing.com",
    "google.com",
    "yandex.ru",
}

BRAND_ALIASES = [
    ("Эггер Гагарин", ["egger", "эггер", "еггер", "pro26", "pro 26", "epl", "ehl", "ec10", "eb"]),
    ("AGT", ["agt", "marco polo", "марко поло", "pruva", "natura line", "effect", "mood", "yoga", "spark"]),
    (
        "Свисс Кроно",
        [
            "swiss krono",
            "swisskrono",
            "свисс кроно",
            "свисс",
            "eventum",
            "biom",
            "regista",
            "compliment",
            "synchropolis",
            "dovod",
            "grotesk",
            "magister",
            "mediator",
            "caspian",
            "fanat",
            "arto",
            "woodroyal",
            "royalife",
            "mixology",
        ],
    ),
    ("Ultrafloor", ["ultrafloor", "ультрафлор", "castello", "variostep", "forte vario", "vintage classic", "floordreams"]),
    ("Ultrablack", ["ultrablack"]),
    ("Кронотекс", ["kronotex", "кронотекс", "mega plus", "мега плюс", "mammut", "маммут", "robusto", "рабусто", "exquisit", "экскюсит", "herringbone"]),
    ("Кронопол", ["kronopol", "кронопол", "platinium", "akaba", "enigma"]),
    ("Бамонт", ["bamont", "бамонт", "joss", "beaumont", "жосс", "veritas", "gusto", "opus", "liberte"]),
    ("Кроношпан Егорьевск", ["егорьевск", "egoryevsk"]),
    ("Кроношпан Сморгонь", ["сморгонь", "smorgon"]),
    ("Melodia", ["melodia", "мелодия"]),
    ("Caravan", ["caravan", "караван"]),
]

BRAND_VERIFIED_DEFAULTS: dict[str, dict[str, dict[str, str]]] = {
    "Эггер Гагарин": {
        "country": {
            "value": "Россия",
            "source": "https://www.egger-russia.ru/ (заводы ЭГГЕР в г. Гагарин и Шуя)",
        },
        "emission": {
            "value": "E1",
            "source": "Решение Абдумомина 14.12.2026: класс эмиссии E1 для Эггера по умолчанию (если в паспорте не указан иной)",
        },
    },
    "Свисс Кроно": {
        "country": {
            "value": "Россия",
            "source": "https://swisskrono.ru/ (завод ООО «СВИСС КРОНО», г. Шарья)",
        },
        "emission": {
            "value": "E1",
            "source": "https://swisskrono.ru/polezno.html («Класс экологической безопасности — Е1»)",
        },
    },
    "AGT": {
        "country": {
            "value": "Турция",
            "source": "https://www.agt.com.tr/ / https://www.agtwood.com/ (производство AGT, Турция)",
        }
    },
    "Кронотекс": {
        "country": {
            "value": "Германия",
            "source": "https://www.kronotex.ru/ (завод SWISS KRONO, Хайлигенграбе, Германия)",
        }
    },
    "Кронопол": {
        "country": {
            "value": "Польша",
            "source": "https://www.swisskrono.com/pl-en/products/flooring/ (завод Kronopol, Польша)",
        }
    },
    "Ultrafloor": {
        "country": {
            "value": "Беларусь",
            "source": "Сверено по ≥2 источникам (решение 12.12.2026): производство Беларусь",
        }
    },
    "Ultrablack": {
        "country": {
            "value": "Беларусь",
            "source": "Сверено по ≥2 источникам (решение 12.12.2026): производство Беларусь",
        }
    },
    "Бамонт": {
        "country": {
            "value": "Россия",
            "source": "https://jossbeaumont.ru/news/partnyery_joss_beaumont_pobyvali_na_zavode_v_stupino/ (завод в Ступино)",
        }
    },
}

_FILE_LOCK = threading.Lock()
_CATALOG_CACHE: dict[str, Any] = {"ts": 0.0, "items": []}


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def load_collections() -> list[dict[str, Any]]:
    return _read_json(COLLECTIONS_PATH, {}).get("collections", [])


def load_sites() -> dict[str, list[str]]:
    return _read_json(SITES_PATH, {}).get("sites", {})


def load_verified(path: Path = VERIFIED_PATH) -> list[dict[str, Any]]:
    return _read_json(path, {}).get("items", [])


def save_verified_entry(entry: dict[str, Any], path: Path = VERIFIED_PATH) -> dict[str, Any]:
    """Upsert a verified product/collection entry into `data/verified_products.json`."""
    factory = str(entry.get("factory") or "").strip()
    collection = str(entry.get("collection") or "").strip()
    source = str(entry.get("source") or "").strip()
    if not factory or not (collection or entry.get("key")):
        raise ValueError("Обязательно укажите завод и коллекцию (или key).")
    if not source:
        raise ValueError("Укажите источник (ссылку или основание), чтобы характеристика была официальной.")

    thick_class = str(entry.get("thickClass") or "").strip()
    key = str(entry.get("key") or "").strip().lower()
    if not key:
        parts = [factory.lower(), collection.lower()]
        if thick_class:
            parts.append(thick_class.lower())
        key = "::".join(parts)

    clean_entry: dict[str, Any] = {
        "key": key,
        "factory": factory,
        "collection": collection,
    }
    aliases = entry.get("aliases")
    if isinstance(aliases, list):
        clean_aliases = [str(a).strip() for a in aliases if str(a).strip()]
        if clean_aliases:
            clean_entry["aliases"] = clean_aliases
    elif isinstance(aliases, str) and aliases.strip():
        clean_entry["aliases"] = [a.strip() for a in aliases.split(",") if a.strip()]

    for field in (
        "thickClass",
        "ac",
        "emission",
        "fireClass",
        "techBadge",
        "warrantyYears",
        "waterHours",
        "waterNote",
        "bevel",
        "bevelType",
        "lock",
        "country",
        "extraPreference",
        "verifiedBy",
        "name",
        "maker",
        "boardWidth",
    ):
        val = entry.get(field)
        if val not in (None, ""):
            clean_entry[field] = str(val).strip()

    if entry.get("showCollectionInHeader") is True:
        clean_entry["showCollectionInHeader"] = True
    clean_entry["source"] = source
    clean_entry["checked"] = str(entry.get("checked") or time.strftime("%Y-%m-%d"))

    with _FILE_LOCK:
        data = _read_json(
            path,
            {
                "about": (
                    "Подтверждённые платформой характеристики коллекций и товаров (с источниками). "
                    "Дополняют data/collections.json и не затираются при выгрузке из maff-dealer-promo."
                ),
                "items": [],
            },
        )
        # Official records are edited in the file only (owner, 2026-12-28): batch mode would stop using a record saved by hand.
        for it in data.get("items", []):
            same = str(it.get("key", "")).lower() == key or (
                it.get("factory") == factory and collection and norm_key(str(it.get("collection") or "")) == norm_key(collection)
            )
            if same and str(it.get("verifiedBy") or "").startswith("official"):
                raise ValueError(f"{factory} {it.get('collection')}: данные подтверждены заводом, из Студии их не перезаписываем.")
        old = next((it for it in data.get("items", []) if str(it.get("key", "")).lower() == key), {})
        for field in ("name", "maker", "boardWidth"):      # the Studio form does not show these: keep them
            if old.get(field) and field not in clean_entry:
                clean_entry[field] = old[field]
        items = [it for it in data.get("items", []) if str(it.get("key", "")).lower() != key]
        items.append(clean_entry)
        data["items"] = items
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        os.replace(tmp, path)
    return clean_entry


def delete_verified_entry(key: str, path: Path = VERIFIED_PATH) -> bool:
    target = str(key or "").strip().lower()
    if not target:
        return False
    with _FILE_LOCK:
        data = _read_json(path, {"about": "", "items": []})
        items = data.get("items", [])
        kept = [it for it in items if str(it.get("key", "")).lower() != target]
        if len(kept) == len(items):
            return False
        data["items"] = kept
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        os.replace(tmp, path)
    return True


def norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def norm_key(s: str) -> str:
    s = str(s or "").lower().replace("ё", "е")
    s = re.sub(r"[^0-9a-zа-я]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def up_lat(s: str) -> str:
    return str(s or "").upper().translate(LOOK_TRANSLIT)


def _ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    return ctx


def _http_get(url: str, timeout: float = 8.0) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,text/csv;q=0.9,*/*;q=0.8",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
        raw = resp.read(1_500_000)
        charset = resp.headers.get_content_charset() or "utf-8"
        try:
            return raw.decode(charset, errors="replace")
        except LookupError:
            return raw.decode("utf-8", errors="replace")


def load_catalog_products(force: bool = False) -> list[dict[str, Any]]:
    """Fetch Google Sheets 'Каталог' (Ламинат & SPC) with 15-minute cache."""
    now = time.time()
    if not force and _CATALOG_CACHE["items"] and (now - _CATALOG_CACHE["ts"] < 900):
        return _CATALOG_CACHE["items"]

    products: list[dict[str, Any]] = []
    for sheet in CATALOG_SHEETS:
        url = (
            f"https://docs.google.com/spreadsheets/d/{CATALOG_SHEET_ID}"
            f"/gviz/tq?tqx=out:csv&headers=1&sheet={urllib.parse.quote(sheet)}"
        )
        try:
            text = _http_get(url, timeout=6.0)
        except Exception:
            continue
        rows = list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))
        if not rows:
            continue
        head = [norm_text(h).lower() for h in rows[0]]
        col = {}
        for key, names in (
            ("factory", ("завод",)),
            ("spec", ("толщина и класс",)),
            ("coll", ("коллекция",)),
            ("art", ("артикул",)),
            ("nom", ("номенклатура",)),
            ("decor", ("модель", "декор")),
            ("th", ("толщина",)),
            ("cl", ("класс",)),
            ("ch", ("фаска",)),
        ):
            col[key] = -1
            for name in names:
                if name in head:
                    col[key] = head.index(name)
                    break

        def cell(row: list[str], k: str) -> str:
            idx = col[k]
            return norm_text(row[idx]) if 0 <= idx < len(row) else ""

        for r in rows[1:]:
            nom = cell(r, "nom")
            if not nom:
                continue
            spec = cell(r, "spec")
            th_val = cell(r, "th")
            cl_val = cell(r, "cl")
            ch_val = cell(r, "ch")
            th = ""
            cl = ""
            ch: bool | None = None
            m_tc = re.search(r"(\d+)\s*/\s*(\d+)", spec)
            if m_tc:
                if m_tc.group(1) in ALLOWED_THICKNESS:
                    th = m_tc.group(1)
                if m_tc.group(2) in ALLOWED_CLASSES:
                    cl = m_tc.group(2)
            elif re.search(r"(\d+)\s*мм", spec, re.I):
                m_th = re.search(r"(\d+)\s*мм", spec, re.I)
                if m_th and m_th.group(1) in ALLOWED_THICKNESS:
                    th = m_th.group(1)
            if re.search(r"без\s*фаск", spec, re.I):
                ch = False
            elif re.search(r"фаск", spec, re.I):
                ch = True
            if re.search(r"\d+", th_val):
                m_num = re.search(r"\d+", th_val)
                if m_num and m_num.group(0) in ALLOWED_THICKNESS:
                    th = m_num.group(0)
            if re.search(r"\d+", cl_val):
                m_num = re.search(r"\d+", cl_val)
                if m_num and m_num.group(0) in ALLOWED_CLASSES:
                    cl = m_num.group(0)
            if re.match(r"^([+да]|yes|true|1)$", ch_val, re.I):
                ch = True
            elif re.match(r"^([-—нет]|no|false|0)$", ch_val, re.I):
                ch = False
            art = cell(r, "art")
            art_main = "" if art == "—" else (art.split()[0] if art.split() else "")
            art_key = re.sub(r"[^0-9A-Z]", "", up_lat(art_main))
            products.append(
                {
                    "sheet": sheet,
                    "factory": cell(r, "factory"),
                    "coll": cell(r, "coll"),
                    "spec": spec,
                    "art": art_main,
                    "key": art_key,
                    "nom": nom,
                    "decor": cell(r, "decor") or nom,
                    "th": th,
                    "cl": cl,
                    "ch": ch,
                }
            )
    if products:
        _CATALOG_CACHE["ts"] = now
        _CATALOG_CACHE["items"] = products
    return _CATALOG_CACHE["items"]


def parse_query(query: str, factory_hint: str = "", collection_hint: str = "", article_hint: str = "") -> dict[str, Any]:
    """Parse product name / article into structured hints for the 4-layer lookup."""
    raw = norm_text(query)
    upper = up_lat(raw)
    low = raw.lower().replace("ё", "е")

    # Article extraction
    article = up_lat(article_hint).strip()
    if not article:
        for pat in (
            r"\b(E(?:PL|HL|BL|C|L)\s*\d{3,4}(?:F2C[LR]?)?)\b",
            r"\b(PRK\s*\d{3,4})\b",
            r"\b([KD]\s*\d{3,4})\b",
            r"\b(\d{4,5})\b",
        ):
            m = re.search(pat, upper)
            if m:
                cand = re.sub(r"\s+", "", m.group(1))
                # Do not mistake 1380/1200/2026 board sizes or years if obviously dimension
                if pat == r"\b(\d{4,5})\b" and cand in {"1200", "1285", "1292", "1380", "1387", "2025", "2026"}:
                    continue
                article = cand
                break

    # Factory detection
    factory = norm_text(factory_hint)
    if not factory:
        for fac, aliases in BRAND_ALIASES:
            for alias in aliases:
                if re.search(rf"(?<![a-zа-я0-9]){re.escape(alias)}(?![a-zа-я0-9])", low) or (
                    alias in {"epl", "ehl", "ec10", "eb"} and article.startswith(alias.upper())
                ):
                    factory = fac
                    break
            if factory:
                break
    if not factory and article.startswith("PRK"):
        factory = "AGT"
    elif not factory and re.match(r"^E(PL|HL|BL|C|L)\d", article):
        factory = "Эггер Гагарин"

    # Thickness / Class / Bevel hints from product name
    thickness = ""
    m_th = re.search(r"(?:^|\s|/)(\d{1,2})\s*(?:мм|mm)(?:\s|$|/|,)", low)
    if m_th and m_th.group(1) in ALLOWED_THICKNESS:
        thickness = m_th.group(1)

    load_class = ""
    m_cl = re.search(r"(?:^|\s|/)(\d{2})\s*(?:кл(?:асс)?|class)(?:\s|$|/|,)", low)
    if m_cl and m_cl.group(1) in ALLOWED_CLASSES:
        load_class = m_cl.group(1)
    if not thickness or not load_class:
        m_tc = re.search(r"\b(\d{1,2})\s*/\s*(\d{2})\b", low)
        if m_tc:
            if not thickness and m_tc.group(1) in ALLOWED_THICKNESS:
                thickness = m_tc.group(1)
            if not load_class and m_tc.group(2) in ALLOWED_CLASSES:
                load_class = m_tc.group(2)

    bevel: str | None = None
    bevel_type = ""
    if re.search(r"без\s*фаск", low):
        bevel = "-"
    elif re.search(r"\b(?:4v|v4|v-4|4-?х?\s*сторон\w*\s*фаск\w*|фаск\w*)\b", low):
        bevel = "+"
        if re.search(r"\b(?:4v|v4|v-4|4-?х?\s*сторон)\b", low):
            bevel_type = "V4"

    # Technologies in name
    # Plain "Lock" counts too: 59967 Caspian is named "... Lock" in 1C (owner, 18.12.2026). Applied to Swiss Krono only.
    has_aqua_out = bool(re.search(r"aqua\s*(?:out|lock)|\block\b", low))
    has_aqua_plus = bool(re.search(r"(?:aqua\s*\+|аква\s*\+|про\s*48|pro\s*48)", low))
    # Only the "ПРО 48" marking names the hours itself. Plain Aqua+ is 24 h in Egger Classic Aqua
    # (t.me/egger_ru/1428, /1585) and 48 h in PRO 48, so Aqua+ alone gives no hours.
    has_pro48 = bool(re.search(r"(?:про|pro)\s*48", low))
    has_orca = bool(re.search(r"o\.?r\.?c\.?a\.?", low))

    # Collection detection from known collections / aliases
    collection = norm_text(collection_hint)
    known_collections = [
        "Marco Polo",
        "Pruva",
        "Natura Line",
        "Effect Elegance",
        "Effect Premium",
        "Effect",
        "Mood",
        "Eventum",
        "BIOM",
        "Regista",
        "Compliment",
        "Synchropolis",
        "Dovod",
        "Grotesk",
        "Magister",
        "Mediator",
        "Caspian",
        "Fanat",
        "Arto",
        "Woodroyal",
        "Royalife",
        "PRO26+ Large",
        "PRO26+ Classic",
        "PRO26+ Aqua",
        "Large Aqua",
        "Comfort Large",
        "Comfort",
        "Classic",
        "Home",
        "Castello Classic",
        "Castello",
        "Variostep Classic",
        "Variostep",
        "Ultrablack",
        "Mega Plus",
        "Mammut Plus",
        "Robusto",
        "Exquisit Plus",
        "Exquisit",
        "Herringbone",
        "Platinium Akaba",
        "Platinium Enigma",
        "Veritas",
        "Gusto",
        "Opus",
        "Liberte",
    ]
    if not collection:
        for c_name in known_collections:
            if c_name.lower() in low:
                collection = c_name
                break

    return {
        "raw": raw,
        "article": article,
        "factory": factory,
        "collection": collection,
        "thickness": thickness,
        "loadClass": load_class,
        "bevel": bevel,
        "bevelType": bevel_type,
        "hasAquaOut": has_aqua_out,
        "hasAquaPlus": has_aqua_plus,
        "hasPro48": has_pro48,
        "hasOrca": has_orca,
    }


def _clean_html(raw_html: str) -> tuple[str, str]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.I | re.S)
    title = norm_text(html.unescape(re.sub(r"<[^>]+>", " ", title_m.group(1)))) if title_m else ""
    body = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw_html, flags=re.I | re.S)
    body = re.sub(r"<(br|p|div|li|tr|td|th|h[1-6])[^>]*>", "\n", body, flags=re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    body = html.unescape(body)
    lines = [norm_text(ln) for ln in body.splitlines()]
    text = "\n".join(ln for ln in lines if ln)
    return title, text


def extract_specs_from_text(text: str, url: str = "", title: str = "") -> dict[str, dict[str, str]]:
    """Extract normalized flooring specifications and evidence snippets from page text."""
    found: dict[str, dict[str, str]] = {}
    full = f"{title}\n{text}"

    def add(field: str, value: str, m: re.Match[str] | None = None) -> None:
        if not value or field in found:
            return
        snippet = ""
        if m:
            start = max(0, m.start() - 45)
            end = min(len(full), m.end() + 45)
            snippet = norm_text(full[start:end])
        found[field] = {"value": value, "url": url, "snippet": snippet}

    # Thickness (prefer context near Толщина / Thickness / dimension)
    for pat in (
        r"(?:толщина|thickness)\s*[:\-–]?\s*(\d{1,2})\s*(?:мм|mm)\b",
        r"\b\d{3,4}\s*[xх×*]\s*\d{2,3}\s*[xх×*]\s*(\d{1,2})\s*(?:мм|mm)?\b",
        r"\b(\d{1,2})\s*(?:мм|mm)\s*(?:толщин|thickness|ламинат|3[1-4]\s*кл)",
    ):
        m = re.search(pat, full, re.I)
        if m and m.group(1) in ALLOWED_THICKNESS:
            add("thickness", m.group(1), m)
            break

    # Load class (31..34)
    for pat in (
        r"(?:класс\s*(?:нагрузки|применения|износостойкости)?|class)\s*[:\-–]?\s*(3[1-4])\b",
        r"\b(3[1-4])\s*(?:класс|class)\b",
        r"\bAC\s*[3-6]\s*/\s*(3[1-4])\b",
        r"\b(3[1-4])\s*/\s*AC\s*[3-6]\b",
    ):
        m = re.search(pat, full, re.I)
        if m and m.group(1) in ALLOWED_CLASSES:
            add("loadClass", m.group(1), m)
            break

    # AC abrasion class (AC3..AC6 -> "3".."6")
    m_ac = re.search(r"\b(?:AC|АС)\s*([3-6])\b", full, re.I)
    if m_ac:
        add("ac", m_ac.group(1), m_ac)

    # Emission class (E0, E0.5, E1)
    for pat in (
        r"(?:эмисси[ия]|экологич\w*|emission|формальдегид\w*)\D{0,35}(?:^|[^a-zа-я0-9])([EЕ]\s*(?:0[.,]5|0|1))(?![0-9a-zа-я])",
        r"(?:^|[^a-zа-я0-9])([EЕ]\s*(?:0[.,]5|0|1))(?=\s*(?:класс|zero|эмисс|безопасн|эко))",
    ):
        m_em = re.search(pat, full, re.I)
        if m_em:
            val = up_lat(m_em.group(1)).replace(" ", "").replace(",", ".")
            add("emission", val, m_em)
            break

    # Fire safety class (KM2..KM5)
    for pat in (
        r"(?:пожар\w*\s*(?:безопасн\w*|опасн\w*|сертификат\w*)?|горючест\w*)\D{0,45}\b([КK][МM]\s*[1-5])\b",
        r"\b([КK][МM]\s*[1-5])\b(?=\D{0,35}(?:пожар|безопасн|опасн|сертификат|en\s*13501))",
    ):
        m_km = re.search(pat, full, re.I)
        if m_km:
            digits = re.search(r"[1-5]", m_km.group(1))
            if digits:
                add("fireClass", f"КМ{digits.group(0)}", m_km)
                break

    # Water resistance hours
    for pat in (
        r"(?:водостойк\w*|влагостойк\w*|aqua\s*(?:out|lock|\+|stop|block)?|water\s*resist\w*)[^\n.;]{0,45}?(\d{2,3})\s*(?:час\w*|ч\b|hours?|hrs?|h\b)",
        r"(\d{2,3})\s*(?:час\w*|hours?|hrs?)\s*(?:водостойк|влагостойк|water\s*resist|защит\w*\s*от\s*вод)",
    ):
        m_wh = re.search(pat, full, re.I)
        if m_wh and m_wh.group(1) in ALLOWED_WATER_HOURS:
            add("waterHours", m_wh.group(1), m_wh)
            break

    # Bevel (V4 / 4V / Без фаски)
    if re.search(r"без\s*фаск|without\s*bevel|no\s*bevel", full, re.I):
        m_nb = re.search(r"без\s*фаск|without\s*bevel|no\s*bevel", full, re.I)
        add("bevel", "-", m_nb)
    else:
        m_bv4 = re.search(
            r"\b(4\s*V|V\s*4|V-?4|4-?[хx]?\s*сторон\w*\s*фаск\w*|фаск\w*\s*(?:4\s*V|V\s*4|с\s*4-?[хx]?\s*сторон)|4-?side\s*v-?groove)\b",
            full,
            re.I,
        )
        if m_bv4:
            add("bevel", "+", m_bv4)
            add("bevelType", "V4", m_bv4)
        else:
            m_bv = re.search(r"(?:фаска|bevel|v-?groove)\s*[:\-–]?\s*(?:да|есть|с\s*фаской|yes|\+)", full, re.I)
            if m_bv:
                add("bevel", "+", m_bv)

    # Lock system
    for pat, label in (
        (r"\bL2C(?:\s*Lock(?:\s*System)?)?\b", "L2C Lock System"),
        (r"\bCLIC\s*it!?", "CLIC it!"),
        (r"\bAqua\s*(?:Out|Lock)\b", "AquaOut"),
        (r"\bJ-?Click\b", "JClick"),
        (r"\bUnifit\b", "Unifit"),
        (r"\bUniclic\b", "Uniclic"),
        (r"\bTwin\s*Clic\b", "Twin Clic"),
        (r"\b1clic\s*2go\b", "1clic 2go"),
        (r"\bExpress\s*Clic\b", "Express Clic"),
        (r"(?:замок|замков\w*|lock\w*)\D{0,25}\b(5G)\b", "5G"),
    ):
        m_lk = re.search(pat, full, re.I)
        if m_lk:
            add("lock", label, m_lk)
            break

    # Country of origin
    for pat, country in (
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Турци[яию]|Turkey|Türkiye)", "Турция"),
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Росси[яию]|Russia|Гагарин|Ступино|Шарья)", "Россия"),
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Германи[яию]|Germany)", "Германия"),
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Беларус[ьи]|Белорусси[яи]|Belarus)", "Беларусь"),
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Польш[аеу]|Poland)", "Польша"),
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Бельги[яию]|Belgium)", "Бельгия"),
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Кита[йя]|China)", "Китай"),
        (r"(?:страна|производств\w*|made\s*in|origin)\D{0,30}(Узбекистан\w*|Uzbekistan)", "Узбекистан"),
    ):
        m_cn = re.search(pat, full, re.I)
        if m_cn:
            add("country", country, m_cn)
            break

    # Warranty
    m_war = re.search(r"(?:гаранти\w*|warranty)\D{0,30}(\d{1,2})\s*(?:лет|года?|years?)\b", full, re.I)
    if m_war and 5 <= int(m_war.group(1)) <= 35:
        add("warrantyYears", m_war.group(1), m_war)

    return found


def _domain_of(url: str) -> str:
    try:
        host = urllib.parse.urlparse(url).netloc.lower()
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return ""


def _decode_bing_url(href: str) -> str:
    try:
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(html.unescape(href)).query)
        enc = (qs.get("u") or [""])[0]
        if enc.startswith("a1"):
            b64 = enc[2:] + "=" * (-len(enc[2:]) % 4)
            decoded = base64.urlsafe_b64decode(b64).decode("utf-8", errors="ignore")
            if decoded.startswith("http"):
                return decoded
    except Exception:
        pass
    return ""


def _read_env_var(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if val:
        return val
    env_file = ROOT / ".env"
    if env_file.exists():
        for ln in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.strip().startswith(f"{name}="):
                return ln.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def discover_official_urls(factory: str, article: str, collection: str) -> list[str]:
    """Build direct official manufacturer product/collection URLs (never multi-collection overview pages)."""
    urls: list[str] = []
    art_clean = re.sub(r"[^a-z0-9]", "", (article or "").lower())
    art_q = urllib.parse.quote_plus(article or collection or "")
    coll_slug = re.sub(r"[^a-z0-9]+", "-", (collection or "").lower()).strip("-")
    if factory == "Эггер Гагарин" and art_clean:
        search_url = f"https://www.egger-russia.ru/search/?q={art_q}"
        try:
            raw = _http_get(search_url, timeout=6.0)
            for m in re.findall(r'href="(/products/flooring/[^"]+)"', raw):
                if art_clean in m.lower().replace("-", ""):
                    full = "https://www.egger-russia.ru" + m
                    if full not in urls:
                        urls.append(full)
        except Exception:
            pass
    elif factory == "AGT" and coll_slug:
        urls.append(f"https://www.agtwood.ru/products/laminate-flooring/collections/{coll_slug}")
    elif factory == "Свисс Кроно" and coll_slug:
        urls.append(f"https://swisskrono.ru/{coll_slug}.html")
    elif factory == "Бамонт" and coll_slug:
        urls.append(f"https://jossbeaumont.ru/catalog/kollektsiya_{coll_slug}/")
    return urls[:3]


def search_web_urls(query: str, limit: int = 8) -> list[str]:
    """Search via Tavily (if key set), DuckDuckGo HTML, or Bing and return clean destination URLs."""
    urls: list[str] = []
    seen: set[str] = set()

    def push(u: str) -> None:
        if not u or not u.startswith("http"):
            return
        dom = _domain_of(u)
        if not dom or any(dom == s or dom.endswith("." + s) for s in SKIP_DOMAINS):
            return
        if u not in seen:
            seen.add(u)
            urls.append(u)

    # 0. Optional Tavily API (if TAVILY_API_KEY is configured)
    tavily_key = _read_env_var("TAVILY_API_KEY")
    if tavily_key:
        try:
            req = urllib.request.Request(
                "https://api.tavily.com/search",
                data=json.dumps({"api_key": tavily_key, "query": query, "max_results": limit}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8.0, context=_ssl_context()) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for item in data.get("results", []):
                    push(item.get("url", ""))
                if urls:
                    return urls[:limit]
        except Exception:
            pass

    # 1. DuckDuckGo HTML
    try:
        ddg_url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote_plus(query)
        page = _http_get(ddg_url, timeout=6.0)
        if "captcha" not in page.lower() and "anomaly" not in page.lower():
            for href in re.findall(r'href="([^"]+)"', page):
                if "uddg=" in href:
                    qs = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                    for target in qs.get("uddg", []):
                        push(target)
                elif href.startswith("http") and "duckduckgo.com" not in href:
                    push(href)
                if len(urls) >= limit:
                    return urls[:limit]
    except Exception:
        pass

    # 2. Bing HTML fallback (with base64 u=a1 decoder)
    if len(urls) < 2:
        try:
            bing_url = "https://www.bing.com/search?q=" + urllib.parse.quote_plus(query)
            page = _http_get(bing_url, timeout=6.0)
            for href in re.findall(r'<a[^>]+href="(https?://[^"]+)"', page):
                if "bing.com/ck/a" in href:
                    push(_decode_bing_url(href))
                else:
                    push(href)
                if len(urls) >= limit:
                    break
        except Exception:
            pass

    return urls[:limit]


def fetch_page_specs(url: str, timeout: float = 7.0) -> dict[str, Any]:
    try:
        raw = _http_get(url, timeout=timeout)
        title, text = _clean_html(raw)
        specs = extract_specs_from_text(text, url=url, title=title)
        return {"ok": True, "url": url, "domain": _domain_of(url), "title": title, "specs": specs}
    except Exception as exc:
        return {"ok": False, "url": url, "domain": _domain_of(url), "error": str(exc), "specs": {}}


def consensus_from_pages(
    pages: list[dict[str, Any]],
    min_domains: int = 2,
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Aggregate extracted specs across pages; accept a field only when >= min_domains distinct domains agree."""
    by_field: dict[str, dict[str, dict[str, dict[str, str]]]] = {}
    for pg in pages:
        if not pg.get("ok"):
            continue
        dom = pg.get("domain") or _domain_of(pg.get("url", ""))
        if not dom:
            continue
        for field, info in (pg.get("specs") or {}).items():
            val = str(info.get("value") or "").strip()
            if not val:
                continue
            by_field.setdefault(field, {}).setdefault(val, {})[dom] = info

    accepted: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []

    for field, val_map in by_field.items():
        ranked = sorted(val_map.items(), key=lambda kv: len(kv[1]), reverse=True)
        top_val, top_doms = ranked[0]
        if len(top_doms) < min_domains:
            continue

        # Check for tie / strong contradiction (another value also supported by >= min_domains)
        if len(ranked) > 1 and len(ranked[1][1]) >= min_domains:
            sec_val, sec_doms = ranked[1]
            accepted[field] = {
                "value": "",
                "status": "conflict",
                "sources": [info["url"] for info in list(top_doms.values()) + list(sec_doms.values())],
                "reason": (
                    f"Источники расходятся: «{top_val}» ({len(top_doms)} сайта: {', '.join(top_doms)}) "
                    f"против «{sec_val}» ({len(sec_doms)} сайта: {', '.join(sec_doms)})"
                ),
            }
            warnings.append(f"{field}: {accepted[field]['reason']}")
            continue

        evidence = list(top_doms.values())
        note = ""
        if len(ranked) > 1:
            others = ", ".join(f"{v} ({', '.join(ds)})" for v, ds in ranked[1:])
            note = f"В меньшинстве также встречалось: {others}"
        accepted[field] = {
            "value": top_val,
            "status": "multi_source",
            "sources": [e["url"] for e in evidence],
            "snippets": [e.get("snippet", "") for e in evidence if e.get("snippet")],
            "note": note,
        }

    return accepted, warnings


def _match_local_db(parsed: dict[str, Any], catalog: list[dict[str, Any]]) -> dict[str, Any]:
    """Layer 1: Match Google Sheets 'Каталог', `data/verified_products.json`, and `data/collections.json`."""
    verified = load_verified()
    collections = load_collections()

    q_norm = norm_key(parsed["raw"])
    q_up = up_lat(parsed["raw"])
    art = parsed["article"]
    fac = parsed["factory"]
    coll_hint = parsed["collection"]
    th_hint = parsed["thickness"]
    cl_hint = parsed["loadClass"]

    # 1a. Match catalog product
    cat_match: dict[str, Any] | None = None
    unclear: list[str] = []
    if catalog:
        if art:
            cands = [p for p in catalog if p["key"] == re.sub(r"[^0-9A-Z]", "", art)]
            if fac:
                fac_cands = [p for p in cands if p["factory"] == fac]
                if fac_cands:
                    cands = fac_cands
            # One article in several collections (PRK903: Effect, Effect Premium, Effect Elegance): take the one named in the
            # query, the longest name first; not named — warn, a person must choose (same as pickByCollection in match.js).
            asked = f" {q_norm} {norm_key(coll_hint)} "
            named = [p for p in cands if norm_key(p["coll"]) and f" {norm_key(p['coll'])} " in asked]
            if named:
                longest = max(len(norm_key(p["coll"])) for p in named)
                cands = [p for p in named if len(norm_key(p["coll"])) == longest]
            elif len({p["coll"] for p in cands}) > 1:
                unclear = list(dict.fromkeys(p["coll"] for p in cands))
            if len(cands) == 1:
                cat_match = cands[0]
            elif cands and th_hint:
                th_cands = [p for p in cands if p["th"] == th_hint and (not cl_hint or p["cl"] == cl_hint)]
                if th_cands:
                    cat_match = th_cands[0]
            elif cands:
                cat_match = cands[0]
        if not cat_match and q_norm:
            for p in catalog:
                dn = norm_key(p["decor"])
                if len(dn.split()) >= 2 and dn in q_norm and (not fac or p["factory"] == fac):
                    cat_match = p
                    break

    eff_factory = fac or (cat_match["factory"] if cat_match else "")
    eff_coll = coll_hint or (cat_match["coll"] if cat_match else "")
    if cat_match and cat_match["key"] and norm_key(cat_match["coll"]).startswith(norm_key(coll_hint)):
        eff_coll = cat_match["coll"]          # the hint may be just the start of the name: «Effect» for «Effect Premium»
    eff_th = th_hint or (cat_match["th"] if cat_match else "")
    eff_cl = cl_hint or (cat_match["cl"] if cat_match else "")

    def score_entry(it: dict[str, Any]) -> int:
        score = 0
        it_fac = str(it.get("factory") or "")
        it_coll = str(it.get("collection") or "")
        if eff_factory and it_fac != eff_factory:
            return -1
        if eff_factory and it_fac == eff_factory:
            score += 3
        if eff_coll and norm_key(it_coll) == norm_key(eff_coll):
            score += 8
        elif eff_coll and (norm_key(eff_coll) in norm_key(it_coll) or norm_key(it_coll) in norm_key(eff_coll)):
            score += 5
        elif it_coll and norm_key(it_coll) in q_norm:
            score += 5
        for al in it.get("aliases") or []:
            al_u = up_lat(str(al))
            if al_u and (al_u in q_up or (art and al_u == art)):
                score += 6
                break
        tc = str(it.get("thickClass") or "")
        if tc and eff_th and eff_cl and tc == f"{eff_th}/{eff_cl}":
            score += 4
        elif tc and eff_th and tc.startswith(f"{eff_th}/"):
            score += 1
        elif tc and eff_th and eff_cl and tc != f"{eff_th}/{eff_cl}":
            score -= 4
        return score

    # 1b. Match verified_products.json & collections.json
    ver_match: dict[str, Any] | None = None
    best_v = 4
    for it in verified:
        sc = score_entry(it)
        if sc > best_v:
            best_v = sc
            ver_match = it

    coll_match: dict[str, Any] | None = None
    best_c = 4
    for it in collections:
        sc = score_entry(it)
        if sc > best_c:
            best_c = sc
            coll_match = it

    return {
        "catalog": cat_match,
        "verified": ver_match,
        "collection": coll_match,
        "factory": eff_factory,
        "unclear": unclear,
        "collectionName": eff_coll or (ver_match or coll_match or {}).get("collection", ""),
    }


def _field_entry(value: str, status: str, sources: list[str] | None = None, note: str = "") -> dict[str, Any]:
    return {
        "value": value,
        "status": status,
        "sources": [s for s in (sources or []) if s],
        "note": note,
    }


def lookup_product(
    query: str,
    factory: str = "",
    collection: str = "",
    article: str = "",
    online: bool = True,
    use_catalog_sheet: bool = False,
) -> dict[str, Any]:
    """Run the 4-layer discovery and verification pipeline for a product."""
    parsed = parse_query(query, factory_hint=factory, collection_hint=collection, article_hint=article)
    catalog = load_catalog_products() if use_catalog_sheet else _CATALOG_CACHE.get("items", [])
    local = _match_local_db(parsed, catalog)

    eff_factory = local["factory"] or parsed["factory"]
    eff_coll_name = local["collectionName"] or parsed["collection"]
    cat = local["catalog"]
    ver = local["verified"]
    coll = local["collection"]

    fields: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    checked_urls: list[dict[str, Any]] = []
    if local["unclear"] and cat:
        warnings.append(
            f"Артикул есть в нескольких коллекциях: {', '.join(local['unclear'])}. Показана {eff_coll_name} — допишите нужную в запрос."
        )

    # An empty string in an official record means "checked, not confirmed": no later layer may fill it
    # (same rule as mergedCollection in match.js). Example: AGT Effect, bare "24 h" (owner, 2026-12-26).
    cleared = {k for k, v in (ver or {}).items() if v == ""} if str((ver or {}).get("verifiedBy") or "").startswith("official") else set()

    def set_if_empty(name: str, value: str, status: str, sources: list[str], note: str = "") -> None:
        if not value or name in cleared:
            return
        cur = fields.get(name)
        if cur and (cur.get("value") or cur.get("status") == "conflict"):
            return
        fields[name] = _field_entry(value, status, sources, note)

    # ─── Layer 1: Verified DB + Collections + Catalog ───
    def apply_db_record(rec: dict[str, Any] | None, tag: str) -> None:
        if not rec:
            return
        src = [rec.get("source", "")] if rec.get("source") else []
        tc = str(rec.get("thickClass") or "")
        if "/" in tc:
            p_th, p_cl = tc.split("/", 1)
            set_if_empty("thickness", p_th.strip(), tag, src)
            set_if_empty("loadClass", p_cl.strip(), tag, src)
        set_if_empty("ac", str(rec.get("ac") or ""), tag, src)
        set_if_empty("emission", str(rec.get("emission") or ""), tag, src)
        set_if_empty("fireClass", str(rec.get("fireClass") or ""), tag, src)
        set_if_empty("techBadge", str(rec.get("techBadge") or ""), tag, src)
        set_if_empty("warrantyYears", str(rec.get("warrantyYears") or ""), tag, src)
        set_if_empty("waterHours", str(rec.get("waterHours") or ""), tag, src)
        set_if_empty("waterNote", str(rec.get("waterNote") or ""), tag, src)
        set_if_empty("bevel", str(rec.get("bevel") or ""), tag, src)
        set_if_empty("bevelType", str(rec.get("bevelType") or ""), tag, src)
        set_if_empty("lock", str(rec.get("lock") or ""), tag, src)
        set_if_empty("country", str(rec.get("country") or ""), tag, src)

    apply_db_record(ver, (ver or {}).get("verifiedBy") or "official_site")
    apply_db_record(coll, "official_site")

    if cat:
        cat_src = ["Google Sheets «Каталог»"]
        if cat.get("th"):
            if "thickness" in fields and fields["thickness"]["value"] != cat["th"]:
                warnings.append(
                    f"Толщина: в таблице «Каталог» {cat['th']} мм, а у завода {fields['thickness']['value']} мм"
                )
            else:
                set_if_empty("thickness", cat["th"], "official_site", cat_src)
        if cat.get("cl"):
            if "loadClass" in fields and fields["loadClass"]["value"] != cat["cl"]:
                warnings.append(
                    f"Класс: в таблице «Каталог» {cat['cl']}, а у завода {fields['loadClass']['value']}"
                )
            else:
                set_if_empty("loadClass", cat["cl"], "official_site", cat_src)
        if cat.get("ch") is not None:
            cat_b = "+" if cat["ch"] else "-"
            if "bevel" in fields and fields["bevel"]["value"] != cat_b:
                warnings.append("Фаска в таблице «Каталог» расходится с данными завода")
            else:
                set_if_empty("bevel", cat_b, "official_site", cat_src)

    # ─── Layer 2 & 3: Live Official Sites + Multi-Source Consensus ───
    core_keys = ("thickness", "loadClass", "ac", "emission", "waterHours", "bevel", "lock", "country")
    missing_core = [k for k in core_keys if k not in cleared and not fields.get(k, {}).get("value")]

    if online and missing_core and parsed["raw"]:
        sites_map = load_sites()
        official_domains = sites_map.get(eff_factory, [])
        q_terms = " ".join(x for x in (eff_factory.split()[0] if eff_factory else "", eff_coll_name, parsed["article"]) if x).strip()
        if not q_terms:
            q_terms = parsed["raw"]

        # Layer 2: Official sites (direct site adapters + site: search)
        official_urls: list[str] = discover_official_urls(eff_factory, parsed["article"], eff_coll_name)
        for dom in official_domains[:2]:
            if len(official_urls) >= 3:
                break
            official_urls.extend(search_web_urls(f"site:{dom} {parsed['article'] or eff_coll_name or parsed['raw']}", limit=2))
        official_urls = list(dict.fromkeys(official_urls))[:3]

        if official_urls:
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
                off_pages = list(pool.map(fetch_page_specs, official_urls))
            for pg in off_pages:
                checked_urls.append({"url": pg["url"], "ok": pg.get("ok"), "layer": "official", "found": list((pg.get("specs") or {}).keys())})
                if pg.get("ok"):
                    for fk, finfo in (pg.get("specs") or {}).items():
                        set_if_empty(fk, finfo["value"], "official_site", [pg["url"]], finfo.get("snippet", ""))

        # Layer 3: Multi-source independent web consensus (>= 2 distinct domains)
        missing_after_off = [k for k in core_keys if k not in cleared and not fields.get(k, {}).get("value")]
        if missing_after_off:
            search_q = f"{q_terms} ламинат характеристики"
            cand_urls = search_web_urls(search_q, limit=8)
            off_set = {d.removeprefix("www.") for d in official_domains}
            ext_urls = [u for u in cand_urls if _domain_of(u) not in off_set][:6]
            if ext_urls:
                with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                    ext_pages = list(pool.map(fetch_page_specs, ext_urls))
                for pg in ext_pages:
                    checked_urls.append({"url": pg["url"], "ok": pg.get("ok"), "layer": "multi_source", "found": list((pg.get("specs") or {}).keys())})
                agreed, cons_warns = consensus_from_pages(ext_pages, min_domains=2)
                warnings.extend(cons_warns)
                for fk, finfo in agreed.items():
                    if fk in cleared:
                        continue
                    if finfo.get("status") == "conflict":
                        if not fields.get(fk, {}).get("value"):
                            fields[fk] = finfo
                    else:
                        set_if_empty(fk, finfo["value"], "multi_source", finfo.get("sources", []), finfo.get("note", ""))

    # ─── Layer 4: Verified Nomenclature & Domain Erudition Rules ───
    if parsed["thickness"]:
        set_if_empty("thickness", parsed["thickness"], "nomenclature_rule", ["Наименование товара (толщина)"])
    if parsed["loadClass"]:
        set_if_empty("loadClass", parsed["loadClass"], "nomenclature_rule", ["Наименование товара (класс нагрузки)"])
    if parsed["bevel"] in ("+", "-"):
        set_if_empty("bevel", parsed["bevel"], "nomenclature_rule", ["Наименование товара (фаска)"])
    if parsed["bevelType"]:
        set_if_empty("bevelType", parsed["bevelType"], "nomenclature_rule", ["Наименование товара (фаска V4)"])

    if parsed["hasAquaOut"] and eff_factory == "Свисс Кроно":
        # Owner's decision 18.12.2026: Swiss Krono only. Hours from swisskrono.ru/polezno.html:
        # "AquaOut — ... устойчивость к воздействию влаги в месте стыка панелей до 25 часов".
        src = ["Свисс Кроно: Aqua Lock в наименовании = замок AquaOut (решение владельца 18.12.2026)",
               "https://swisskrono.ru/polezno.html"]
        set_if_empty("lock", "AquaOut", "nomenclature_rule", src, "Замковая система с защитой от влаги AquaOut")
        set_if_empty("waterHours", "25", "nomenclature_rule", src, "Устойчивость к влаге в месте стыка панелей — до 25 часов")
        set_if_empty("waterNote", "замок AquaOut, 25 часов", "nomenclature_rule", src)

    if eff_factory == "Кронопол":
        # Official collection names on www.swisskrono.com/pl-ru (18.12.2026), same rule as card/cardgen.js.
        qlow = query.lower()
        if re.search(r"aqua\s*block", qlow):
            src = ["Кронопол: «Aqua Block 24h» в наименовании",
                   "https://www.swisskrono.com/pl-ru/produkcija/napolnye-pokrytija/kronopol-platinium/"]
            set_if_empty("waterHours", "24", "nomenclature_rule", src, "Пролитая жидкость на поверхности пола — 24 часа")
            set_if_empty("waterNote", "Aqua Block, пролив на поверхности", "nomenclature_rule", src)
        elif re.search(r"aqua\s*zero", qlow):
            src = ["Кронопол: «Aqua Zero» = плита HDF + замок Aqua Pearl",
                   "https://www.swisskrono.com/pl-ru/produkcija/napolnye-pokrytija/kronopol-aurum/"]
            set_if_empty("lock", "Aqua Pearl", "nomenclature_rule", src)
            if re.search(r"\b(sefora|symfonia|fiori|movie|volo|dolce)\b", qlow):
                set_if_empty("waterHours", "72", "nomenclature_rule", src, "Aqua Zero 72h — по названию коллекции на сайте завода")
                set_if_empty("waterNote", "Aqua Zero, плита и замок", "nomenclature_rule", src)

    if parsed.get("hasPro48"):
        # Hours only; what is protected must come from a source (waterNote), the card does not draw bare hours.
        set_if_empty("waterHours", "48", "nomenclature_rule", ["Маркировка ПРО 48 (48 часов) в наименовании"])

    if parsed["hasOrca"]:
        set_if_empty("techBadge", "O.R.C.A.", "nomenclature_rule", ["Маркировка технологии O.R.C.A. в названии"])

    # Verified brand-level defaults (country & official emission)
    if eff_factory in BRAND_VERIFIED_DEFAULTS:
        for fk, d_info in BRAND_VERIFIED_DEFAULTS[eff_factory].items():
            set_if_empty(fk, d_info["value"], "official_site", [d_info["source"]])

    # EN 13329 consistency check between loadClass and ac
    cl_val = fields.get("loadClass", {}).get("value", "")
    ac_val = fields.get("ac", {}).get("value", "")
    if cl_val and ac_val and AC_BY_CLASS.get(cl_val) != ac_val:
        warnings.append(
            f"Конфликт EN 13329: класс нагрузки {cl_val} не соответствует AC{ac_val} — AC скрыт до проверки"
        )
        fields["ac"] = {
            "value": "",
            "status": "conflict",
            "sources": fields.get("ac", {}).get("sources", []),
            "reason": f"AC{ac_val} противоречит {cl_val} классу нагрузки",
        }

    # Ensure bevelType is never set when bevel is "-", and default V4 when bevel="+" for known 4V factories
    if fields.get("bevel", {}).get("value") == "-":
        fields.pop("bevelType", None)
    elif fields.get("bevel", {}).get("value") == "+" and not fields.get("bevelType", {}).get("value"):
        if eff_factory in ("Свисс Кроно", "AGT", "Бамонт"):
            set_if_empty("bevelType", "V4", "official_site", ["Стандарт фаски 4V производителя"])

    # Build card-ready collection object
    coll_obj: dict[str, Any] = {
        "factory": eff_factory,
        "collection": eff_coll_name or parsed["raw"],
        "name": eff_coll_name or (coll or {}).get("name") or (ver or {}).get("collection") or "",
        "maker": (ver or {}).get("maker") or (coll or {}).get("maker") or "",
        "thickClass": (
            f"{fields['thickness']['value']}/{fields['loadClass']['value']}"
            if fields.get("thickness", {}).get("value") and fields.get("loadClass", {}).get("value")
            else ""
        ),
        "bevel": fields.get("bevel", {}).get("value", ""),
        "bevelType": fields.get("bevelType", {}).get("value", ""),
        "ac": fields.get("ac", {}).get("value", ""),
        "emission": fields.get("emission", {}).get("value", ""),
        "fireClass": fields.get("fireClass", {}).get("value", ""),
        "techBadge": fields.get("techBadge", {}).get("value", ""),
        "warrantyYears": fields.get("warrantyYears", {}).get("value", ""),
        "lock": fields.get("lock", {}).get("value", ""),
        "waterHours": fields.get("waterHours", {}).get("value", ""),
        "waterNote": fields.get("waterNote", {}).get("value", ""),
        "country": fields.get("country", {}).get("value", ""),
        "showCollectionInHeader": bool((ver or {}).get("showCollectionInHeader")),
    }

    # Count completeness of the 7 card badges
    has_extra = any(fields.get(k, {}).get("value") for k in ("emission", "fireClass", "techBadge", "warrantyYears"))
    seven_ready = sum(
        1
        for ok in (
            bool(fields.get("thickness", {}).get("value")),
            bool(fields.get("loadClass", {}).get("value")),
            bool(fields.get("ac", {}).get("value")),
            has_extra,
            bool(fields.get("waterHours", {}).get("value") or fields.get("waterNote", {}).get("value")),
            bool(fields.get("bevel", {}).get("value")),
            bool(fields.get("lock", {}).get("value")),
        )
        if ok
    )

    return {
        "ok": True,
        "query": parsed["raw"],
        "factory": eff_factory,
        "collection": eff_coll_name,
        "article": parsed["article"] or (cat or {}).get("art", ""),
        "decor": (cat or {}).get("decor") or parsed["raw"],
        "nom": (cat or {}).get("nom") or parsed["raw"],
        "fields": fields,
        "collObject": coll_obj,
        "sevenReady": seven_ready,
        "warnings": warnings,
        "checkedUrls": checked_urls,
        "matchedCatalog": bool(cat),
        "matchedVerified": bool(ver),
        "matchedCollection": bool(coll),
    }
