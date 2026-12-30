"""Draws a wall panel in perspective from its cross-section and the factory's decor sample. Not a photo, no neural networks.

Usage: python -I tools/render_panel_view.py <LB-2050|LB-3783|LB-3786|LB-3821> <sample.jpg> <LB-2050_3063> [r,g,b]
r,g,b: mean colour, when a photo of the real panel disagrees with the sample (LB-3786 3057: 124,120,116).
Used only when there is no sharp photo of the panel (docs/agt-panels.md). Shape: data/agt_profiles.json (AGT drawings);
LB-3786 has no drawing, its outline is measured on the model's picture at www.agtwood.com (195 x 12 mm, read on 2026-12-29).
Colour and relief: the sample's own pixels, laid without stretching; the light is normalised so that a flat face keeps the sample's colour.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LB3786 = [[0, 12], [0, 7.4], [14, 7.4], [14, 3.4], [8.2, 3.4], [8.2, 0], [86.9, 0], [87.3, 2.8], [94.3, 2.8], [97.8, 0], [176.5, 0],
          [176.5, 3.8], [195, 3.8], [195, 7.2], [180, 7.2], [180, 12]]
PITCH = {'LB-2050': 127.2, 'LB-3821': 114.0, 'LB-3786': 180.2, 'LB-3783': 140.0}      # one panel to the next, mm
LENGTH, MM = {'LB-2050': 330, 'LB-3821': 300, 'LB-3786': 420, 'LB-3783': 340}, 3.4   # visible length, mm; sample pixels per mm
W, SS = 1500, 3
model, sample, name = sys.argv[1:4]
rng = np.random.default_rng(7)
lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-9, None) ** (1 / 2.4) - .055)


def quilt(src, h, w, p=210, o=60):
    """More of the same surface: overlapping pieces of the sample, joined along the least visible line."""
    out = np.zeros((h + p, w + p, 3), np.float32)
    for y in range(0, h, p - o):
        for x in range(0, w, p - o):
            best = None
            for _ in range(60):
                sy, sx = rng.integers(0, src.shape[0] - p + 1), rng.integers(0, src.shape[1] - p + 1)
                b, e = src[sy:sy + p, sx:sx + p], 0
                if x: e += ((b[:, :o] - out[y:y + p, x:x + o]) ** 2).sum()
                if y: e += ((b[:o] - out[y:y + o, x:x + p]) ** 2).sum()
                if best is None or e < best[0]: best = (e, b)
            b, m = best[1], np.ones((p, p), np.float32)

            def cut(d):                                               # d: overlap error, seam runs along axis 0
                c = d.copy()
                for i in range(1, len(c)):
                    q = np.pad(c[i - 1], 1, constant_values=1e18)
                    c[i] += np.minimum(np.minimum(q[:-2], q[1:-1]), q[2:])
                k = int(c[-1].argmin()); r = np.zeros_like(d)
                for i in range(len(c) - 1, -1, -1):
                    r[i, k:] = 1
                    if i:
                        lo = max(k - 1, 0); k = lo + int(c[i - 1, lo:k + 2].argmin())
                return r
            if x: m[:, :o] = np.minimum(m[:, :o], cut(((b[:, :o] - out[y:y + p, x:x + o]) ** 2).sum(2)))
            if y: m[:o] = np.minimum(m[:o], cut(((b[:o] - out[y:y + o, x:x + p]) ** 2).sum(2).T).T)
            m = cv2.GaussianBlur(m, (0, 0), 1.2, borderType=cv2.BORDER_REPLICATE)[..., None]
            out[y:y + p, x:x + p] = b * m + out[y:y + p, x:x + p] * (1 - m)
    return out[:h, :w]


poly = np.array(LB3786 if model == 'LB-3786' else json.loads((ROOT / 'data/agt_profiles.json').read_text())['profiles'][model], float)
if np.allclose(poly[0], poly[-1]): poly = poly[:-1]
if (poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1]).sum() < 0: poly = poly[::-1]
th = poly[:, 1].max()
polys = [np.c_[poly[:, 0] + k * PITCH[model], th - poly[:, 1]] for k in (0, 1)]    # y up now
L, full = LENGTH[model], polys[1][:, 0].max()
A = np.vstack(polys); B = np.vstack([np.roll(p, -1, 0) for p in polys]); D = B - A
ln = np.hypot(*D.T); N = np.c_[-D[:, 1], D[:, 0]] / ln[:, None]
which = np.repeat([0, 1], len(poly)); s0 = np.r_[0, np.cumsum(ln[:len(poly)])[:-1]]; s0 = np.r_[s0, s0]


def hit(ox, oy, dx, dy):
    """Nearest segment along a 2D ray: distance, segment number, position on it."""
    bt = np.full(ox.shape, np.inf); bi = np.full(ox.shape, -1); bu = np.zeros(ox.shape)
    for i, (a, d) in enumerate(zip(A, D)):
        det = dx * d[1] - dy * d[0]
        with np.errstate(divide='ignore', invalid='ignore'):
            t = ((a[0] - ox) * d[1] - (a[1] - oy) * d[0]) / det; u = ((a[0] - ox) * dy - (a[1] - oy) * dx) / det
        ok = (t > 1e-4) & (u >= -1e-6) & (u <= 1 + 1e-6) & (t < bt)
        bt[ok], bi[ok], bu[ok] = t[ok], i, u[ok]
    return bt, bi, bu


# Light on the section: a wide soft source, stronger from the left
ang = (np.arange(180) + .5) * np.pi / 180; sky = .5 + 1.5 * np.exp(-((ang - np.radians(128)) / .5) ** 2)
flat = (sky * np.sin(ang)).sum(); LS = 64; light = np.zeros((len(A), LS))
for i in range(len(A)):
    n = N[i]
    for sgn in (1, -1):                                               # the outward side sees no material right next to it
        q = A[i] + D[i] * .5 + n * sgn * .02
        inside = np.zeros(1, bool)
        for a, b in zip(A[which == which[i]], B[which == which[i]]):
            if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]: inside = ~inside
        if not inside[0]: n = n * sgn; break
    N[i] = n
    u = (np.arange(LS) + .5) / LS
    P = A[i] + D[i] * u[:, None] + n * .03
    dx, dy = np.broadcast_to(np.cos(ang), (LS, 180)), np.broadcast_to(np.sin(ang), (LS, 180))
    t, _, _ = hit(np.broadcast_to(P[:, :1], (LS, 180)), np.broadcast_to(P[:, 1:], (LS, 180)), dx, dy)
    light[i] = (np.isinf(t) * sky * np.clip(dx * n[0] + dy * n[1], 0, None)).sum(1) / flat
light = .12 + .88 * light                                             # light reflected inside the grooves

m = len(poly); ramp = (np.arange(LS) + .5) / LS; fix = np.zeros_like(light)
for i in range(2 * m):                                                # curves are drawn as short lines: hide their joints
    j = i // m * m + (i + 1) % m
    if (N[i] * N[j]).sum() > .9:
        gap = (light[j, 0] - light[i, -1]) / 2; fix[i] += gap * ramp; fix[j] -= gap * (1 - ramp)
light += fix

# Camera: in front of the sawn end, above it
cam = np.array([full * .5, full * .95, -full * 1.5]); tgt = np.array([full * .5, 0, L * .36])
f = tgt - cam; f /= np.linalg.norm(f); r = np.array([1., 0, 0]); up = np.cross(f, r); up *= np.sign(up[1])
pts = np.array([[x, y, z] for x in (0, full) for y in (0, th) for z in (0, L)]) - cam
q = np.c_[pts @ r, pts @ up] / (pts @ f)[:, None]
x0, x1, y0, y1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(); pad = (x1 - x0) * .01
x0 -= pad; x1 += pad; y0 -= pad; y1 += pad
w, h = W * SS, int(W * (y1 - y0) / (x1 - x0)) * SS
src = np.array(Image.open(sample).convert('RGB')).astype(np.float32) / 255
if len(sys.argv) > 4:
    v = lin(src); src = srgb(v * lin(np.array([int(c) for c in sys.argv[4].split(',')]) / 255) / v.mean((0, 1))).astype(np.float32)
tex = [lin(quilt(src, int(L * MM) + 8, int(ln[:len(poly)].sum() * MM) + 8)).astype(np.float32) for _ in (0, 1)]
grain = sum(cv2.resize(rng.standard_normal((int(th * k) + 2, int(full * k) + 2)).astype(np.float32), (int(full * 12), int(th * 12)), interpolation=cv2.INTER_CUBIC) * a
            for k, a in ((6, .05), (2.5, .05), (.8, .03)))
MDF = lin(np.array([196, 154, 106]) / 255)
rows = []
for j0 in range(0, h, 300):
    yy, xx = np.mgrid[j0:min(j0 + 300, h), 0:w]
    d = f + (x0 + (xx[..., None] + .5) / w * (x1 - x0)) * r + (y1 - (yy[..., None] + .5) / h * (y1 - y0)) * up
    col = np.zeros(d.shape, np.float32); a = np.zeros(d.shape[:2], np.float32)
    tc = (0 - cam[2]) / d[..., 2]; cx, cy = cam[0] + d[..., 0] * tc, cam[1] + d[..., 1] * tc       # the plane of the saw cut
    ins = np.zeros(cx.shape, bool)
    for p in polys:
        k = np.zeros(cx.shape, bool)
        for s, e in zip(p, np.roll(p, -1, 0)):
            if s[1] != e[1]: k ^= ((s[1] > cy) != (e[1] > cy)) & (cx < (e[0] - s[0]) * (cy - s[1]) / (e[1] - s[1]) + s[0])
        ins |= k
    k = (cx > PITCH[model] - 1.5) & (cx < poly[:, 0].max() + 1.5) & (cy > 0) & (cy < th) & ~ins   # the slot inside the closed joint: a stray line on the cut
    for q in (1, -1):                                                 # only where there is material both above and below
        cover = np.zeros(cx.shape, bool)
        for p in polys:
            for s, e in zip(p, np.roll(p, -1, 0)):
                if s[0] != e[0]: cover |= ((s[0] > cx) != (e[0] > cx)) & (q * ((e[1] - s[1]) * (cx - s[0]) / (e[0] - s[0]) + s[1] - cy) > 0)
        k &= cover
    ins |= k
    g = grain[np.clip((cy * 12).astype(int), 0, grain.shape[0] - 1), np.clip((cx * 12).astype(int), 0, grain.shape[1] - 1)]
    col[ins] = (MDF * (.82 + g[..., None]))[ins]; a[ins] = 1
    t, i, u = hit(cx, cy, d[..., 0], d[..., 1]); z = d[..., 2] * t
    ok = ~ins & (i >= 0) & (z >= 0) & (z <= L)
    i, u, z = np.where(ok, i, 0), np.where(ok, u, 0), np.where(ok, z, 0)
    tx, ty = ((s0[i] + u * ln[i]) * MM).astype(np.float32), ((L - z) * MM).astype(np.float32); c = np.zeros(d.shape, np.float32)
    for k in (0, 1):
        c = np.where((which[i] == k)[..., None], cv2.remap(tex[k], tx, ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), c)
    v = np.clip(u * LS - .5, 0, LS - 1.001); vi = v.astype(int); v -= vi
    li = (light[i, vi] * (1 - v) + light[i, vi + 1] * v) * (1.06 - .14 * z / L)
    col[ok] = (c * li[..., None])[ok]; a[ok] = 1
    rows.append(np.dstack([col * a[..., None], a]))
im = np.vstack(rows).astype(np.float32); im = cv2.resize(im, (w // SS, h // SS), interpolation=cv2.INTER_AREA)
rgb = srgb(im[..., :3] / np.maximum(im[..., 3:], 1e-4))
Image.fromarray(np.clip(np.dstack([rgb, im[..., 3]]) * 255 + .5, 0, 255).astype(np.uint8)).save(ROOT / 'incoming/agt-panels/angled' / (name + '.webp'), quality=95, exact=True)
print(name, im.shape[1::-1])
