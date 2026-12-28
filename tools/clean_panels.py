"""Remove camera noise from the owner's photos of AGT wall panels: python tools/clean_panels.py
Reads the main photo of every confirmed item in incoming/agt-panels/list.json, writes incoming/agt-panels/clean/<name>.webp
(tools/render_panels.js takes it instead of the original; originals stay untouched).
Only filters, nothing is drawn or generated: the decor pattern stays the factory's own. The mean colour is kept,
except FACTORY_LAB: photos darker than the factory sample are matched to it.
Needs Pillow, numpy, opencv-python-headless.
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

DIR = Path(__file__).resolve().parent.parent / 'incoming' / 'agt-panels'
PLAIN = {'734', '723', '3011', '3023'}      # one-colour decors: any fine texture on the photo is camera noise
STRAIGHT = {'3011', '3023'}                 # flat shots with strictly vertical relief: average along the panel
SPECKLED = {'390'}                          # stone
# Mean colour (CIE Lab) of the factory samples www.agtwood.com/products/panel/panel/trendy-panel/teak and /natural-touch-oak,
# read on 2026-12-28; lightness x 0.95 for the shadows of the relief. The owner's decision, 2026-12-28.
FACTORY_LAB = {('LB-2200', '248'): (56.1, 7.6, 24.4), ('LB-2200', '397'): (60.0, 9.8, 30.1),
               # samples 734 and 3023 at www.agt.com.tr (page LB-2050), read on 2026-12-28, the same x 0.95.
               # 3023: tint of the sample, lightness of the photo: a photographed AGT panel has the same (42), the screen sample is almost black (24)
               ('LB-3771', '734'): (94.7, -0.3, 2.0), ('LB-2050', '734'): (94.7, -0.3, 2.0), ('LB-2050', '3023'): (42.0, 1.6, -2.9)}


SOFT = {('LB-3771', '248')}                 # the photo itself is out of focus: no smoothing, stronger sharpening

SAWN_TOP = {('LB-3771', '734'): 12}         # px of bare MDF (sawn end) seen above the white face
FRINGE = {('LB-3771', '734'): 6, ('LB-2200', '248'): 4, ('LB-2050', '734'): 0}      # px of old background along the outline


def sharpen_soft(rgb):
    out = rgb.astype(np.float32)
    lum = cv2.cvtColor(out / 255, cv2.COLOR_RGB2LAB)[..., 0]
    lum = cv2.bilateralFilter(lum, 5, 2, 1.5)                          # JPEG blocks, before they get sharpened
    add = 1.6 * (lum - cv2.GaussianBlur(lum, (0, 0), 3.5)) + 1.0 * (lum - cv2.GaussianBlur(lum, (0, 0), 1.6))
    return out + 1.6 * np.clip(add, -9, 9)[..., None]                 # limited: no halos along the ribs


def crisp_edge(alpha, rgb, it):
    """Cut-out edge about 3 px wide (some photos fade over 9), without the fringe of the old background."""
    key = (it['model'], it['art'])
    if it.get('whiteBackground'):                                      # JPEG: white connected to the border is background
        n, lab, stats, _ = cv2.connectedComponentsWithStats((rgb.min(axis=2) >= 200).astype(np.uint8), connectivity=4)
        border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        alpha = np.where(np.isin(lab, border[border > 0]), 0, 255).astype(np.uint8)
    if alpha.min() > 128:
        return alpha                                                   # a flat shot without background
    solid = (alpha > 128).astype(np.uint8)
    if key in SAWN_TOP:                                                # the same depth everywhere: the outline keeps its shape
        cut = SAWN_TOP[key]
        solid[cut:] &= solid[:-cut].copy()
        solid[:cut] = 0
    solid = cv2.erode(solid, np.ones((3, 3), np.uint8), iterations=FRINGE.get(key, 1)) if FRINGE.get(key, 1) else solid
    soft = cv2.GaussianBlur(solid.astype(np.float32) * 255, (0, 0), 2.5)          # evens out the steps of the outline
    return np.clip((soft - 128) * 2.2 + 128, 0, 255).astype(np.uint8)


def clean(rgb, art):
    if art in SPECKLED:                                                # fine speckle is the decor: only sharpen
        out, amount = rgb.astype(np.float32), 0.35
    elif art in STRAIGHT:
        out, amount = cv2.blur(rgb.astype(np.float32), (1, 151), borderType=cv2.BORDER_REFLECT), 0.5
        if art == '3023':                                              # soft on the photo; the drawing has clear ridges
            out = cv2.GaussianBlur(out, (0, 0), 3)                     # JPEG steps
            out += 1.2 * (out - cv2.GaussianBlur(out, (0, 0), 9))
    elif art in PLAIN:                                                 # float Lab: 8 bits give colour blotches
        lab = cv2.cvtColor(cv2.medianBlur(rgb, 7).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)      # median: dust specks
        lum = lab[..., 0].copy()
        for _ in range(3):
            lum = cv2.bilateralFilter(lum, 15, 3, 9)                   # noise goes, edges stay
        ab = lab[..., 1:]
        even = cv2.GaussianBlur(ab, (0, 0), 30)                        # one colour: even out the tint...
        far = np.abs(ab - even).max(axis=2, keepdims=True)
        k = np.clip((far - 4) / 4, 0, 1)                               # ...except real colour edges (bare MDF)
        lab = np.dstack([lum, even * (1 - k) + ab * k]).astype(np.float32)
        out, amount = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB) * 255, 0.5
    else:                                                              # wood: the pattern stays
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
        lum = cv2.fastNlMeansDenoising(lab[..., 0], None, 3, 5, 15)
        a, b = (cv2.bilateralFilter(lab[..., i], 9, 12, 5) for i in (1, 2))
        out = cv2.cvtColor(cv2.merge([lum, a, b]), cv2.COLOR_LAB2RGB).astype(np.float32)
        amount = 0.35
    soft = cv2.GaussianBlur(out, (0, 0), 2.0)
    detail = (out - soft).mean(axis=2, keepdims=True)                  # sharpen brightness only
    detail = np.sign(detail) * np.maximum(np.abs(detail) - 1.0, 0)     # below 1 level it is noise
    return out + amount * detail


def match_colour(rgb, mask, target, one_tint=False):
    lab = cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    mean = lab[mask].mean(axis=0)
    gamma = np.log(target[0] / 100) / np.log(mean[0] / 100)            # lightness by a curve: no clipped highlights
    lab[..., 0] = 100 * np.clip(lab[..., 0] / 100, 0, 1) ** gamma
    if one_tint:                                                       # one-colour flat shot: coloured reflections on the ridges go
        lab[..., 1:] = np.array(target[1:], np.float32)
    else:
        lab[..., 1:] += np.array(target[1:], np.float32) - mean[1:]
    return np.clip(np.rint(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB) * 255), 0, 255).astype(np.uint8)


def process(it):
    src = DIR / it['files'][0]
    im = np.array(Image.open(src).convert('RGBA'))
    rgb, alpha = im[..., :3].copy(), im[..., 3]
    mask = alpha > 128
    if it.get('whiteBackground'):
        mask &= rgb.min(axis=2) < 200
    if it.get('crop'):
        x, y, w, h = it['crop']
        mask[:] = False
        mask[y:y + h, x:x + w] = True
        work = rgb[y:y + h, x:x + w]
    else:
        work = rgb.copy()
        if (alpha <= 128).any():                                   # keep background colour out of the edges
            work = cv2.inpaint(work, (alpha <= 250).astype(np.uint8), 3, cv2.INPAINT_TELEA)
    res = sharpen_soft(work) if (it['model'], it['art']) in SOFT else clean(work, it['art'])
    full = rgb.astype(np.float32)
    if it.get('crop'):
        full[y:y + h, x:x + w] = res
    else:
        full = res
    full += (rgb[mask].mean(axis=0) - full[mask].mean(axis=0))     # keep the mean colour (within 1 level of 255)
    noise = np.random.default_rng(0).random(full.shape, np.float32) - 0.5   # rounding dither: no banding
    out = np.clip(np.rint(full + (noise if it['art'] in PLAIN else 0)), 0, 255).astype(np.uint8)
    target = FACTORY_LAB.get((it['model'], it['art']))
    if target:
        background = (rgb.min(axis=2) >= 200) if it.get('whiteBackground') else None
        out = match_colour(out, mask, target, it['art'] == '3023')
        if background is not None:
            out[background] = 255                                  # render_panels.js clears white around the panel
    Image.fromarray(np.dstack([out, crisp_edge(alpha, rgb, it)])).save(DIR / 'clean' / (src.stem + '.webp'), quality=96, method=6, exact=True)
    print('clean:', src.stem, 'factory colour' if target else 'photo colour', 'mean colour shift', np.abs(out[mask].mean(axis=0) - rgb[mask].mean(axis=0)).max().round(2))


def main():
    (DIR / 'clean').mkdir(exist_ok=True)
    items = json.loads((DIR / 'list.json').read_text(encoding='utf-8'))['items']
    with ProcessPoolExecutor() as pool:
        list(pool.map(process, [it for it in items if it['confirmed'] and not it.get('angledOnly')]))


if __name__ == '__main__':
    main()
