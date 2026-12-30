"""Nano Banana prompts for the door interiors: python tools/make_door_prompts.py <TZ folder>

Reads data/door_prompts.json and data/door_cards.json, writes PROMPTY_nanobanana.md and updates the room columns
of spisok.csv in the TZ folder. The prompts never ask the model for logos or text: podpis.py lays those on top.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# The model once built a separate room on each side of the door. Words that invite that are not allowed in a scene.
BANNED = re.compile(r"niche|alcove|window|curtain|corner of|in the corner|side wall|\bwalls\b|column|pillar|archway|open wardrobe", re.I)
WALL = ("The wall, the most important rule after the door: the whole background is ONE single flat wall, seen straight on, running without a break "
        "from the left edge of the image to the right edge. The door is set into this very wall. To the left of the door, above the door and to the right of the door "
        "it is the same surface in the same plane, with the same colour and finish. One skirting board, one floor and, if a cornice is visible, one cornice run "
        "in a straight level line across the whole image, interrupted only by the door. The wall never ends, turns, steps back or opens beside the door. "
        "All furniture stands on the same floor directly in front of this wall, with its back to it, and all pictures and textiles hang on it. "
        "There is only one room in the image: no niches, no alcoves, no recesses, no columns, no projecting wall pieces, no openings, no second room, "
        "no side walls, no room corners and no windows in the frame.")
FRONT = "A broad soft neutral light from behind the camera lights the door and the wall beside it."
FADE = (" From there the wall dims smoothly and gradually towards the left and right edges and stays the same wall in the same colour, "
        "with no hard edge between light and dark.")
TIME = {
    "утро": "Soft early morning daylight comes from behind the camera and lights the whole wall evenly.",
    "день": "Soft diffused daylight comes from behind the camera and lights the whole wall evenly.",
    "вечер": "It is evening, small lamps glow warmly beside the furniture. " + FRONT + FADE,
    "ночь": "It is night, the mood is calm and cosy, small lamps glow warmly beside the furniture. " + FRONT + FADE,
}


def prompt(p):
    return "\n\n".join(filter(None, [
        "Photorealistic interior photograph, square 1:1, for a door catalogue. The attached photo shows the exact product: "
        "%s. Place this very door, unchanged, into the wall of the room described below." % p["look"],
        p.get("extra"),
        WALL,
        "Composition: straight frontal eye-level view, vertical lines perfectly vertical. The door is closed and horizontally centred. "
        "The top of its casing is at about 9% of the image height and its bottom edge at about 79%, so the whole door with its casing is visible and a strip of bare floor shows right below it. "
        "The lowest fifth of the image is floor with a rug, nothing important lies there. The furniture starts about a hand's width away from the casing on both sides, "
        "and between them the same wall is simply visible. The upper left area of the image is plain wall.",
        "Room: %s. It looks lived-in and designed by an interior stylist, with layers of furniture, textiles, light and decor on both sides of the door, all in front of the one wall." % p["room"],
        "Uzbek details, exactly these and no more: %s. They are the main accent of the decor: recognisable at first glance even on a phone screen, in saturated national colours, in sharp focus and well lit, close to the door but not touching it, not cut off by the frame. They are authentic, natural in size and part of everyday life." % p["uz"],
        "Light: %s The door itself is lit evenly by neutral white light and keeps exactly the colour of the attached photo. "
        "Its surface is clean: no sunbeams, lamp glow, coloured reflections or cast shadows on it. "
        "The door is equally bright from top to bottom, with no darkening near the floor." % TIME[p["time"]],
        "Style: editorial interior magazine photo, 50 mm lens, flat frontal perspective, natural materials, true colours, sharp focus on the door.",
        "Keep the door identical to the attached photo: the same number, shape and position of panels, glass, inserts and lines, the same colour "
        "and grain, the same handle on the same side, the same hinges and casing. Books have blank spines and pictures are abstract ornaments. "
        "No people, no text, no letters, no logos, no watermarks.",
    ]))


def load():
    cards = {d["n"]: d for d in json.loads((ROOT / "data/door_cards.json").read_text(encoding="utf-8"))["doors"]}
    return [(p, cards[p["n"]]) for p in json.loads((ROOT / "data/door_prompts.json").read_text(encoding="utf-8"))]


def main(folder):
    folder = Path(folder)
    with open(folder / "spisok.csv", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        fields, rows = reader.fieldnames, list(reader)
    by_n = {int(r["№"]): r for r in rows}
    out = ["# Промпты для Nano Banana", "",
           "К каждому промпту приложи **одно** фото, которое указано над ним. Формат 1:1, размер 2K. Одна дверь — один новый чат.",
           "Логотип, название и характеристики модель не рисует: их накладывает `podpis/podpis.py`.", ""]
    for p, card in load():
        r = by_n[p["n"]]
        if r["Статус"] != "делать" or card.get("wait"):
            raise SystemExit("prompt for a waiting door: " + card["file"])
        if not (folder / r["Исходное фото"]).exists():
            raise SystemExit("no source photo: " + r["Исходное фото"])
        bad = BANNED.search(p["room"] + " " + p["uz"])
        if bad:
            raise SystemExit("door %d: '%s' breaks the single wall" % (p["n"], bad.group()))
        r["Комната"], r["Время суток"] = p["ru"].lower(), p["time"]
        out += ["## %d. %s" % (p["n"], card["title"]), "%s, %s" % (p["ru"], p["time"]), "",
                "- Приложить фото: `%s`" % r["Исходное фото"],
                "- Сохранить как: `interiery/%s.jpg`" % card["file"], "", "```", prompt(p), "```", ""]
    (folder / "PROMPTY_nanobanana.md").write_text("\n".join(out), encoding="utf-8")
    with open(folder / "spisok.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fields, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print("prompts:", len(load()))


if __name__ == "__main__":
    main(sys.argv[1])
