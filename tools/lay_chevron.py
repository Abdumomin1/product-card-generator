"""Lay a wider chevron floor from the slats of a small factory swatch.

The factory catalog shows AGT Pruva (188 mm) only as a swatch of three columns, so the card
looked too close. This cuts the nine complete slats out of that swatch and lays them in five
columns, at the original resolution. Slats are turned or mirrored, never recoloured or redrawn.

    python tools/lay_chevron.py swatch.png out.jpg
"""
import random
import sys

import numpy as np
from PIL import Image

COLUMNS = [(1, 199, 1), (202, 398, -1), (403, 601, 1)]   # x0, x1, slope sign (1 = descending)
SLOPE, FIRST, PITCH = 175, 87, 137                       # px: drop across a column, first seam, slat height
WIDTH, COLS = 200, 5


def slats(a):
    """Complete slats, each sheared to a rectangle, all in the descending orientation."""
    out = []
    for x0, x1, sign in COLUMNS:
        col = a[:, x0:x1]
        if sign < 0:
            col = col[:, ::-1]
        w = col.shape[1]
        drop = [round(SLOPE * x / (w - 1)) for x in range(w)]
        for n in range(3):
            y = FIRST + 1 + n * PITCH
            s = np.stack([col[y + d:y + d + PITCH, x] for x, d in enumerate(drop)], 1)
            out.append(np.asarray(Image.fromarray(s).resize((WIDTH, PITCH), Image.LANCZOS)))
    return out


def plan(rows, kinds, seed):
    """Choose slats so that equal ones are as far apart as possible."""
    rnd, put = random.Random(seed), []
    for c in range(COLS):
        for r in range(rows):
            def score(k):
                near = [((c - c2) * WIDTH) ** 2 + ((r - r2) * PITCH) ** 2 for c2, r2, k2 in put if k2 == k]
                return (min(near) if near else 10 ** 9) + rnd.random()
            put.append((c, r, max(range(kinds), key=score)))
    return put


def lay(a, seed=3):
    parts, size = slats(a), WIDTH * COLS
    rows = (size + SLOPE) // PITCH + 2
    out, used = np.zeros((size, size, 3), np.uint8), {}
    strips = [np.zeros((rows * PITCH, WIDTH, 3), np.uint8) for _ in range(COLS)]
    for c, r, k in plan(rows, len(parts), seed):
        used[k] = used.get(k, 0) + 1
        s = parts[k] if used[k] % 2 else parts[k][::-1, ::-1]   # the same slat laid the other way round
        strips[c][r * PITCH:(r + 1) * PITCH] = s
    for c, strip in enumerate(strips):
        for x in range(WIDTH):
            d = round(SLOPE * x / (WIDTH - 1))
            y0 = SLOPE - d                       # descending: the seam goes down as x grows
            out[:, c * WIDTH + (x if c % 2 == 0 else WIDTH - 1 - x)] = strip[y0:y0 + size, x]
    return out


if __name__ == "__main__":
    src = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
    Image.fromarray(lay(src)).save(sys.argv[2], "JPEG", quality=95, optimize=True)
