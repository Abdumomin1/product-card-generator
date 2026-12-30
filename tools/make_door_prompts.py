"""Nano Banana prompts for the door interiors: python tools/make_door_prompts.py <TZ folder>

Reads data/door_prompts.json and data/door_cards.json, writes PROMPTY_nanobanana.md and updates the room columns
of spisok.csv in the TZ folder. The prompts never ask the model for logos or text: podpis.py lays those on top.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIME = {
    "утро": "Soft early morning daylight fills the room.",
    "день": "Soft diffused daylight fills the room.",
    "вечер": "It is evening: dusk outside, lamps glowing warmly at the sides of the room.",
    "ночь": "It is night: darkness outside the window, lamps glowing warmly at the sides of the room, a cosy half-light in the corners.",
}


def prompt(p):
    return "\n\n".join(filter(None, [
        "Photorealistic interior photograph, square 1:1, for a door catalogue. The attached photo shows the exact product: "
        "%s. Place this very door, unchanged, into the wall of the room described below." % p["look"],
        p.get("extra"),
        "Composition: straight frontal eye-level view, vertical lines perfectly vertical. The door is closed and horizontally centred. "
        "The top of its casing is at about 9% of the image height and its bottom edge at about 79%, so the whole door with its casing is visible, a strip of bare floor shows right below it "
        "and the lowest fifth of the image is only floor with a rug. A strip of clear wall about a hand wide stays on both sides of the casing; "
        "all furniture and objects stand beyond it, to the left and to the right. The upper left corner is plain wall.",
        "Room: %s. It looks lived-in and designed by an interior stylist, with several layers of furniture, textiles, light and decor on both sides." % p["room"],
        "Uzbek details, exactly these and no more: %s. They are the main accent of the decor: recognisable at first glance even on a phone screen, in saturated national colours, in sharp focus and well lit, placed beside the door at mid height, not on the floor and not cut off by the frame. They are authentic, natural in size and part of everyday life." % p["uz"],
        "Light: %s The door itself is lit evenly by neutral white light and keeps exactly the colour of the attached photo. "
        "Its surface is clean: sunbeams, lamp glow, coloured reflections and cast shadows fall only on the side walls and the floor. "
        "The door is equally bright from top to bottom, with no darkening near the floor." % TIME[p["time"]],
        "Style: editorial interior magazine photo, 35 mm lens, natural materials, true colours, sharp focus on the door.",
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
