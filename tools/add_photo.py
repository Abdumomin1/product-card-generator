"""Download a decor photo from the factory's official site and record it in photos/manifest.json.

The card generator only accepts photos from this registry. Each record keeps the factory,
the article and the decor as the factory's page shows them, the page and image URLs, the date
and a SHA-256 fingerprint of the saved file. If a wrong photo ever goes out, the record shows
which factory page it came from.

    python tools/add_photo.py --factory "Эггер Гагарин" --art EPL265 --decor "Дуб Уэно Айвори" \
        --page https://www.egger-russia.ru/products/flooring/pro-2026/2026-epl265-ivory%C2%A0-ueno-oak/ \
        --image https://www.egger-russia.ru/upload/iblock/53c/9u7c2vu19456un895dvz45wy7v13w4bg.jpg

Checks, any failure = nothing is saved:
  1. page and image are on the factory's official site (data/sites.json);
  2. the page names this article (or --expect text, for factories whose pages have no article);
  3. the image is on that page (its file name appears in the page's HTML).
Needs Pillow (pip install pillow): the photo is saved as JPEG, longest side 1600 px. A photo smaller than the card
(1080 px) is enlarged and sharpened here, otherwise the browser stretches it into a blur; `enlargedFrom` keeps its size.

    python tools/add_photo.py --enlarge AGT      # redo the small photos already in the registry
"""
import argparse
import datetime
import hashlib
import io
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITES = ROOT / "data" / "sites.json"
MANIFEST = ROOT / "photos" / "manifest.json"
MAX_SIDE = 1600
CARD = 1080
QUALITY = 92
LOOK = str.maketrans("АВСЕНКМОРТХУ", "ABCEHKMOPTXY")   # Cyrillic look-alikes in articles: «К405» = «K405»
UA = {"User-Agent": "Mozilla/5.0 (photo registry)"}


class Refused(Exception):
    pass


def norm(text):
    text = urllib.parse.unquote(unicodedata.normalize("NFKC", text)).upper().translate(LOOK)
    return re.sub(r"[^0-9A-ZА-ЯЁ]+", "", text)


def get(url, tries=3):
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError:
            raise                      # the site answered (404 etc.): retrying will not help
        except OSError:
            if n == tries - 1:
                raise
            time.sleep(3 * (n + 1))    # dropped connection: wait and retry


def check_hosts(factory, page, image, sites):
    hosts = sites.get(factory)
    if not hosts:
        raise Refused(f"для завода «{factory}» нет официального сайта в data/sites.json")
    for what, url in (("страница", page), ("фото", image)):
        host = urllib.parse.urlparse(url).hostname or ""
        if host not in hosts:
            raise Refused(f"{what} на {host}, а официальный сайт «{factory}»: {', '.join(hosts)}")


def check_page(image, expect, html):
    if norm(expect) not in norm(html):
        raise Refused(f"на странице завода нет «{expect}» — это страница другого декора?")
    name = urllib.parse.unquote(Path(urllib.parse.urlparse(image).path).name)
    if not name or name not in urllib.parse.unquote(html):
        raise Refused(f"фото {name} не найдено на этой странице завода")


def slug(text):
    return re.sub(r"[\\/:*?\"<>|]+", " ", text).strip()


SHARPEN = 25        # percent; 100 made matte floors look grainy and glossy (owner, 2026-12-26)
GRAINY = 5.5        # factory photos with this much fine contrast are only enlarged


def grain(im):
    """Fine contrast: mean difference between the photo and its slightly blurred copy, 0-255."""
    from PIL import ImageChops, ImageFilter, ImageStat
    light = im.convert("L")
    return ImageStat.Stat(ImageChops.difference(light, light.filter(ImageFilter.GaussianBlur(1.4)))).mean[0]


def enlarge(im):
    """Fit a small photo to the card and sharpen it slightly. Only lightness changes, equally in R, G and B: the decor
    keeps its colour, and nothing is redrawn (neural upscalers invent wood grain, so they are not used)."""
    from PIL import Image, ImageChops, ImageFilter
    k = CARD / min(im.size)
    if k <= 1:
        return im
    big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if grain(big) > GRAINY:
        return big
    light = big.convert("L")
    sharp = light.filter(ImageFilter.UnsharpMask(radius=1.4, percent=SHARPEN, threshold=0))
    up, down = ImageChops.subtract(sharp, light), ImageChops.subtract(light, sharp)
    return ImageChops.subtract(ImageChops.add(big, Image.merge("RGB", [up] * 3)), Image.merge("RGB", [down] * 3))


def is_small(size):
    """Smaller than the card, and still within MAX_SIDE once enlarged (a wide photo would be shrunk right back)."""
    return min(size) < CARD and max(size) * CARD / min(size) <= MAX_SIDE


def handmade(entry):
    """Prepared by hand by the owner's decision (from a catalogue, an interior, colour matched to samples): never overwritten."""
    return bool(entry.get("source")) or "по живым образцам" in entry.get("note", "")


def handmade_arts(factory):
    return {e["art"] for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["photos"] if e["factory"] == factory and handmade(e)}


def same_picture(a, b):
    """Is the file on the factory's site still the picture we registered?"""
    from PIL import Image, ImageChops, ImageStat
    a, b = (x.convert("RGB").resize((64, 64), Image.BOX) for x in (a, b))
    return max(ImageStat.Stat(ImageChops.difference(a, b)).mean) < 3


def enlarge_registered(factory, fetch=get):
    """Redo the registered photos of a factory that are smaller than the card (or were enlarged before), from the factory's own files."""
    from PIL import Image
    sites = json.loads(SITES.read_text(encoding="utf-8"))["sites"]
    reg, done, skipped = json.loads(MANIFEST.read_text(encoding="utf-8")), [], []
    for e in reg["photos"]:
        path = ROOT / e["file"]
        if e["factory"] != factory or not e.get("image", "").startswith("http"):
            continue
        with Image.open(path) as f:
            old = f.convert("RGB")
        host = urllib.parse.urlparse(e["image"]).hostname
        if handmade(e) or not (is_small(old.size) or e.get("enlargedFrom")) or host not in sites.get(factory, []) or re.search(r"\.pdf", e["image"], re.I):
            continue
        try:
            src = Image.open(io.BytesIO(fetch(e["image"]))).convert("RGB")
        except OSError as err:
            skipped.append(f"{e['file']}: {err}")
            continue
        if not same_picture(old, src):
            skipped.append(f"{e['file']}: на сайте завода уже другая картинка")
            continue
        data = jpeg(enlarge(src))
        path.write_bytes(data)
        e["sha256"], e["enlargedFrom"] = hashlib.sha256(data).hexdigest(), min(src.size)
        done.append(e["file"])
    MANIFEST.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return done, skipped


def jpeg(im):
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=QUALITY, optimize=True)
    return buf.getvalue()


def add(factory, art, decor, page, image, expect=None, fetch=get, today=None, coll=""):
    sites = json.loads(SITES.read_text(encoding="utf-8"))["sites"]
    check_hosts(factory, page, image, sites)          # before any request: never download from elsewhere
    rel = Path("photos") / slug(factory) / (" ".join(x for x in (slug(art), slug(decor), slug(coll)) if x) + ".jpg")
    reg = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {"photos": []}
    old = next((e for e in reg["photos"] if e["file"] == rel.as_posix()), {})
    if handmade(old):
        raise Refused(f"{rel.as_posix()} подготовлено вручную по решению владельца — не перезаписываю")
    try:
        html = fetch(page).decode("utf-8", "replace")
    except OSError as err:
        raise Refused(f"страница завода не открылась: {err}")
    check_page(image, expect or art or decor, html)

    from PIL import Image
    try:
        raw = fetch(image)
    except OSError as err:
        raise Refused(f"фото не скачалось: {err}")
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    small = min(im.size) if is_small(im.size) else 0   # of the factory's own file
    if small:
        im = enlarge(im)
    im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    data = jpeg(im)

    (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / rel).write_bytes(data)
    entry = {
        "file": rel.as_posix(), "sha256": hashlib.sha256(data).hexdigest(),
        "factory": factory, "art": art, "decor": decor, "page": page, "image": image,
        "downloaded": (today or datetime.date.today()).strftime("%d.%m.%Y"),
    }
    if small:
        entry["enlargedFrom"] = small
    if coll:   # photo from one collection's page: the generator gives it only to that collection
        entry["coll"] = coll
    for key in ("printMm", "seamMm", "layout", "layoutX", "viewMm"):   # how the boards lie on the picture: needed to build the floor
        if old.get(key):
            entry[key] = old[key]
    reg["photos"] = [e for e in reg["photos"] if e["file"] != entry["file"]] + [entry]
    reg["photos"].sort(key=lambda e: (e["factory"], e["art"]))
    MANIFEST.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return entry


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--enlarge"] and len(argv) == 2:
        done, skipped = enlarge_registered(argv[1])
        print(f"Увеличено фото: {len(done)}")
        for line in skipped:
            print(f"Пропущено: {line}", file=sys.stderr)
        return 1 if skipped else 0
    ap = argparse.ArgumentParser(description="Фото декора с официального сайта завода → реестр")
    ap.add_argument("--factory", required=True, help="завод как в таблице «Каталог»")
    ap.add_argument("--art", default="", help="артикул как на сайте завода (у Joss Beaumont артикулов нет)")
    ap.add_argument("--decor", required=True, help="название декора как на сайте завода")
    ap.add_argument("--page", required=True, help="страница декора на сайте завода")
    ap.add_argument("--image", required=True, help="адрес фото с этой страницы")
    ap.add_argument("--coll", default="", help="коллекция, если фото подходит только ей (как в «Каталоге»)")
    ap.add_argument("--expect", help="текст, который должен быть на странице (по умолчанию — артикул, без него — декор)")
    a = ap.parse_args(argv)
    try:
        e = add(a.factory, a.art, a.decor, a.page, a.image, a.expect, coll=a.coll)
    except Refused as err:
        print(f"Не записано: {err}", file=sys.stderr)
        return 1
    print(f"Записано: {e['file']} ({e['sha256'][:12]}…)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
