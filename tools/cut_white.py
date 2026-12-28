"""Cuts a panel out of a photo on a white studio background for render_panels.js --angled.

Usage: python -I tools/cut_white.py <photo> <LB-3783_231> [--rotate] [--white N] [--shrink N] [--highest] [--neutral]
--rotate: a quarter turn, the sawn end goes up, as on the LB-2050 390 card. --white: background level (JPEG: 244).
--highest: of two pieces take the one that starts higher. --neutral: takes the blue cast off a white foil
(factory sample Bute White 231, www.agtwood.com, read on 2026-12-28: 240, 241, 240). Otherwise colours stay as shot.
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / 'incoming/agt-panels/angled'


def neutral(rgb, inside):
    lab = cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    foil = np.clip((lab[..., 0] - 55) / 12, 0, 1) * np.clip((4 - lab[..., 2]) / 4, 0, 1)      # not the brown sawn end
    foil = cv2.GaussianBlur(foil, (0, 0), 1)[..., None]
    sure = (foil[..., 0] > .9) & inside
    lin = ((lab[..., :1] + 16) / 116) ** 3
    gain = ((92.5 + 16) / 116) ** 3 / np.percentile(lin[sure], 90)
    out = lab.copy()
    out[..., :1] = np.minimum(116 * np.cbrt(lin * gain) - 16, 97)
    mean = lab[..., 1:][sure].mean(0)
    out[..., 1:] = np.array((-.3, .8)) + .1 * mean + .3 * (lab[..., 1:] - mean)
    lab = out * foil + lab * (1 - foil)
    return np.clip(np.rint(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_LAB2RGB) * 255), 0, 255).astype(np.uint8)


ap = argparse.ArgumentParser()
ap.add_argument('photo'); ap.add_argument('name')
ap.add_argument('--rotate', action='store_true'); ap.add_argument('--highest', action='store_true')
ap.add_argument('--neutral', action='store_true')
ap.add_argument('--white', type=int, default=247); ap.add_argument('--shrink', type=int, default=2)
o = ap.parse_args()
im = Image.open(o.photo).convert('RGB')
if o.rotate:
    im = im.transpose(Image.ROTATE_90)
rgb = np.array(im)
_, lab, _, _ = cv2.connectedComponentsWithStats((rgb.min(2) >= o.white).astype(np.uint8), connectivity=4)
border = np.setdiff1d(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]], [0])
f = cv2.morphologyEx((~np.isin(lab, border)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
_, lab, st, _ = cv2.connectedComponentsWithStats(f)
big = 1 + np.argsort(-st[1:, 4])[:2]
f = (lab == (min(big, key=lambda k: st[k][1]) if o.highest else big[0])).astype(np.uint8)
f = cv2.erode(f, np.ones((3, 3), np.uint8), iterations=o.shrink)
ys, xs = np.where(f)
s = np.s_[max(ys.min() - 4, 0):ys.max() + 5, max(xs.min() - 4, 0):xs.max() + 5]
rgb, f = rgb[s], f[s]
if o.neutral:
    rgb = neutral(rgb, f > 0)
a = np.clip((cv2.GaussianBlur(f.astype(np.float32) * 255, (0, 0), 1.6) - 128) * 2 + 128, 0, 255).astype(np.uint8)
im = Image.fromarray(np.dstack([rgb, a]))
im.thumbnail((2000, 2000), Image.LANCZOS)
im.save(OUT / (o.name + '.webp'), quality=95, exact=True)
print(o.name, im.size, 'mean colour', rgb[f > 0].mean(0).round())
