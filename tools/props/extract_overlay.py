"""Extract a top-down studio prop image on a white floor into a transparent RGBA WebP with soft shadows.

Uses:
  1. Least-squares 2D linear studio-white plane fit over empty bright-neutral floor samples
     so gentle lighting gradients never tint shadows or stall BFS.
  2. Edge-aware `spread3 + chroma` 4-connected BFS flood-fill so smooth warm bounce-lit shadows
     clear cleanly while textured light stone/boucle/wood objects stay 100% opaque.
  3. 1 px contact-shadow rim closure + 2 px de-halo pass to eliminate white fringes on dark floors.

Usage:
    python3 tools/props/extract_overlay.py <input_img> <output.webp> \
        [--min-k 0.46] [--white-chroma 10] [--shadow-chroma 19] [--max-spread 14] \
        [--white-floor 0.968] [--seed X,Y ...] [--shadow-region X0,Y0,X1,Y1,CHROMA ...] \
        [--scale 1.0] [--anchor top-right]
"""
from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
from statistics import median

from PIL import Image, ImageChops, ImageFilter

SIZE = 1080
SAFE_SAMPLE_PTS = [
    (100, 60),
    (280, 60),
    (540, 960),
    (200, 960),
    (900, 960),
    (900, 760),
]


def is_bright_neutral(r: int, g: int, b: int) -> bool:
    return min(r, g, b) >= 218 and (max(r, g, b) - min(r, g, b)) <= 18


def _solve_3x3(m: list[list[float]], rhs: list[float]) -> tuple[float, float, float] | None:
    a = [row[:] + [val] for row, val in zip(m, rhs)]
    for col in range(3):
        piv = max(range(col, 3), key=lambda r: abs(a[r][col]))
        if abs(a[piv][col]) < 1e-9:
            return None
        a[col], a[piv] = a[piv], a[col]
        div = a[col][col]
        for j in range(col, 4):
            a[col][j] /= div
        for r in range(3):
            if r != col:
                f = a[r][col]
                for j in range(col, 4):
                    a[r][j] -= f * a[col][j]
    return (a[0][3], a[1][3], a[2][3])


def fit_bg_plane(raw: bytes) -> tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]:
    """Return ((a,b,c) for R, G, B) where channel(x,y) = a + b*(x/SIZE) + c*(y/SIZE)."""
    pts: list[tuple[float, float, int, int, int]] = []
    for x, y in SAFE_SAMPLE_PTS:
        off = (y * SIZE + x) * 3
        r, g, b = raw[off], raw[off + 1], raw[off + 2]
        if is_bright_neutral(r, g, b):
            pts.append((x / SIZE, y / SIZE, r, g, b))
    sample_coords = []
    for x in range(0, SIZE, 27):
        sample_coords.append((x, 0))
        sample_coords.append((x, SIZE - 1))
        sample_coords.append((x, 940))
    for y in range(0, SIZE, 27):
        sample_coords.append((0, y))
        sample_coords.append((SIZE - 1, y))
    for x, y in sample_coords:
        off = (y * SIZE + x) * 3
        r, g, b = raw[off], raw[off + 1], raw[off + 2]
        if is_bright_neutral(r, g, b):
            pts.append((x / SIZE, y / SIZE, r, g, b))

    if not pts:
        return ((252.0, 0.0, 0.0), (252.0, 0.0, 0.0), (252.0, 0.0, 0.0))

    lum_med = median((r + g + b) / 3.0 for _, _, r, g, b in pts)
    kept = [p for p in pts if (p[2] + p[3] + p[4]) / 3.0 >= lum_med - 22.0]
    if len(kept) < 6:
        kept = pts

    s1 = float(len(kept))
    su = sum(p[0] for p in kept)
    sv = sum(p[1] for p in kept)
    suu = sum(p[0] * p[0] for p in kept)
    suv = sum(p[0] * p[1] for p in kept)
    svv = sum(p[1] * p[1] for p in kept)
    mat = [[s1, su, sv], [su, suu, suv], [sv, suv, svv]]

    planes: list[tuple[float, float, float]] = []
    for ch in (2, 3, 4):
        sy = sum(float(p[ch]) for p in kept)
        suy = sum(p[0] * float(p[ch]) for p in kept)
        svy = sum(p[1] * float(p[ch]) for p in kept)
        sol = _solve_3x3(mat, [sy, suy, svy])
        if sol is None:
            med = float(median(p[ch] for p in kept))
            planes.append((med, 0.0, 0.0))
        else:
            planes.append(sol)
    return (planes[0], planes[1], planes[2])


def extract(
    src_path: Path,
    dst_path: Path,
    min_k: float = 0.46,
    white_chroma: int = 10,
    shadow_chroma: int = 19,
    max_spread: int = 14,
    white_floor: float = 0.968,
    extra_seeds: list[tuple[int, int]] | None = None,
    shadow_regions: list[tuple[int, int, int, int, int]] | None = None,
    scale: float = 1.0,
    anchor: str = "top-right",
) -> dict[str, object]:
    with Image.open(src_path) as im:
        rgb_img = im.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    raw = rgb_img.tobytes()
    diff3 = ImageChops.difference(
        rgb_img.filter(ImageFilter.MaxFilter(3)),
        rgb_img.filter(ImageFilter.MinFilter(3)),
    ).tobytes()

    (ar, br, cr), (ag, bg_sl, cg), (ab, bb, cb) = fit_bg_plane(raw)
    inv_s = 1.0 / SIZE
    u_arr = [x * inv_s for x in range(SIZE)]

    n = SIZE * SIZE
    regions = shadow_regions or []
    local_sc_map: bytearray | None = None
    if regions:
        local_sc_map = bytearray([shadow_chroma]) * n
        for x0, y0, x1, y1, rc in regions:
            cx0 = max(0, min(SIZE - 1, x0))
            cx1 = max(0, min(SIZE - 1, x1))
            cy0 = max(0, min(SIZE - 1, y0))
            cy1 = max(0, min(SIZE - 1, y1))
            for ry in range(cy0, cy1 + 1):
                rrow = ry * SIZE
                for rx in range(cx0, cx1 + 1):
                    ridx = rrow + rx
                    if rc > local_sc_map[ridx]:
                        local_sc_map[ridx] = rc

    ks = [0.0] * n
    chromas = [0] * n
    spreads = [0] * n
    for y in range(SIZE):
        v = y * inv_s
        r_y = ar + cr * v
        g_y = ag + cg * v
        b_y = ab + cb * v
        row = y * SIZE
        for x in range(SIZE):
            u = u_arr[x]
            bgr = max(180.0, min(255.0, r_y + br * u))
            bgg = max(180.0, min(255.0, g_y + bg_sl * u))
            bgb = max(180.0, min(255.0, b_y + bb * u))
            i = row + x
            o = i * 3
            r, g, b = raw[o], raw[o + 1], raw[o + 2]
            ks[i] = (r / bgr + g / bgg + b / bgb) / 3.0
            mx = r if (r >= g and r >= b) else (g if g >= b else b)
            mn = r if (r <= g and r <= b) else (g if g <= b else b)
            chromas[i] = mx - mn
            d0, d1, d2 = diff3[o], diff3[o + 1], diff3[o + 2]
            spreads[i] = d0 if (d0 >= d1 and d0 >= d2) else (d1 if d1 >= d2 else d2)

    exterior = bytearray(n)
    q: deque[int] = deque()

    for x, y in SAFE_SAMPLE_PTS:
        idx = y * SIZE + x
        if not exterior[idx] and ks[idx] >= 0.90 and chromas[idx] <= 14:
            exterior[idx] = 1
            q.append(idx)
    for x in range(SIZE):
        for y in (0, SIZE - 1):
            idx = y * SIZE + x
            if not exterior[idx] and ks[idx] >= 0.92 and chromas[idx] <= 12 and spreads[idx] <= max_spread:
                exterior[idx] = 1
                q.append(idx)
    for y in range(1, SIZE - 1):
        for x in (0, SIZE - 1):
            idx = y * SIZE + x
            if not exterior[idx] and ks[idx] >= 0.92 and chromas[idx] <= 12 and spreads[idx] <= max_spread:
                exterior[idx] = 1
                q.append(idx)
    for sx, sy in extra_seeds or []:
        if 0 <= sx < SIZE and 0 <= sy < SIZE:
            idx = sy * SIZE + sx
            if not exterior[idx]:
                exterior[idx] = 1
                q.append(idx)

    # Edge-aware 4-connected BFS flood fill through white floor & smooth neutral shadows
    while q:
        idx = q.popleft()
        pk = ks[idx]
        x = idx % SIZE
        y = idx // SIZE

        if x > 0:
            ni = idx - 1
            if not exterior[ni]:
                nk, nc, ns = ks[ni], chromas[ni], spreads[ni]
                lsc = local_sc_map[ni] if local_sc_map is not None else shadow_chroma
                if (nk >= 0.94 and nc <= white_chroma) or (
                    min_k <= nk < 0.94 and nc <= lsc and ns <= max_spread and abs(nk - pk) <= 0.14
                ):
                    exterior[ni] = 1
                    q.append(ni)
        if x < SIZE - 1:
            ni = idx + 1
            if not exterior[ni]:
                nk, nc, ns = ks[ni], chromas[ni], spreads[ni]
                lsc = local_sc_map[ni] if local_sc_map is not None else shadow_chroma
                if (nk >= 0.94 and nc <= white_chroma) or (
                    min_k <= nk < 0.94 and nc <= lsc and ns <= max_spread and abs(nk - pk) <= 0.14
                ):
                    exterior[ni] = 1
                    q.append(ni)
        if y > 0:
            ni = idx - SIZE
            if not exterior[ni]:
                nk, nc, ns = ks[ni], chromas[ni], spreads[ni]
                lsc = local_sc_map[ni] if local_sc_map is not None else shadow_chroma
                if (nk >= 0.94 and nc <= white_chroma) or (
                    min_k <= nk < 0.94 and nc <= lsc and ns <= max_spread and abs(nk - pk) <= 0.14
                ):
                    exterior[ni] = 1
                    q.append(ni)
        if y < SIZE - 1:
            ni = idx + SIZE
            if not exterior[ni]:
                nk, nc, ns = ks[ni], chromas[ni], spreads[ni]
                lsc = local_sc_map[ni] if local_sc_map is not None else shadow_chroma
                if (nk >= 0.94 and nc <= white_chroma) or (
                    min_k <= nk < 0.94 and nc <= lsc and ns <= max_spread and abs(nk - pk) <= 0.14
                ):
                    exterior[ni] = 1
                    q.append(ni)

    # Remove isolated low-chroma shadow/JPEG speckles (< 400 px) completely surrounded by exterior
    seen_obj = bytearray(n)
    for start in range(n):
        if exterior[start] or seen_obj[start]:
            continue
        comp: list[int] = [start]
        seen_obj[start] = 1
        head = 0
        while head < len(comp):
            ci = comp[head]
            head += 1
            cx = ci % SIZE
            cy = ci // SIZE
            if cx > 0 and not exterior[ci - 1] and not seen_obj[ci - 1]:
                seen_obj[ci - 1] = 1
                comp.append(ci - 1)
            if cx < SIZE - 1 and not exterior[ci + 1] and not seen_obj[ci + 1]:
                seen_obj[ci + 1] = 1
                comp.append(ci + 1)
            if cy > 0 and not exterior[ci - SIZE] and not seen_obj[ci - SIZE]:
                seen_obj[ci - SIZE] = 1
                comp.append(ci - SIZE)
            if cy < SIZE - 1 and not exterior[ci + SIZE] and not seen_obj[ci + SIZE]:
                seen_obj[ci + SIZE] = 1
                comp.append(ci + SIZE)
        if len(comp) < 400:
            mean_c = sum(chromas[i] for i in comp) / len(comp)
            mean_k = sum(ks[i] for i in comp) / len(comp)
            if mean_c < 22.0 and mean_k >= min_k:
                for i in comp:
                    exterior[i] = 1

    # 2 px contact-shadow rim closure for neutral shadow pixels only (stops dead at tinted objects)
    for rim_c in (shadow_chroma - 2, 13):
        rim_delta = max(0, shadow_chroma - rim_c)
        rim_add: list[int] = []
        for y in range(SIZE):
            row = y * SIZE
            for x in range(SIZE):
                idx = row + x
                if exterior[idx]:
                    continue
                local_rim_c = (local_sc_map[idx] - rim_delta) if local_sc_map is not None else rim_c
                if chromas[idx] <= max(rim_c, local_rim_c) and ks[idx] >= min_k:
                    if (
                        (x > 0 and exterior[idx - 1])
                        or (x < SIZE - 1 and exterior[idx + 1])
                        or (y > 0 and exterior[idx - SIZE])
                        or (y < SIZE - 1 and exterior[idx + SIZE])
                    ):
                        rim_add.append(idx)
        for idx in rim_add:
            exterior[idx] = 1

    out = bytearray(n * 4)
    for i in range(n):
        o = i * 4
        if exterior[i]:
            k = ks[i]
            if k < white_floor:
                t = min(1.0, max(0.0, (white_floor - k) / white_floor))
                a = int(round(255 * min(0.74, (t ** 1.05) * 1.15)))
                out[o] = 16
                out[o + 1] = 11
                out[o + 2] = 7
                out[o + 3] = a
        else:
            s = i * 3
            out[o] = raw[s]
            out[o + 1] = raw[s + 1]
            out[o + 2] = raw[s + 2]
            out[o + 3] = 255

    # 2 px interior boundary mask adjacent to exterior for gentle de-halo pass
    ring1 = bytearray(n)
    ring2 = bytearray(n)
    for y in range(SIZE):
        row = y * SIZE
        for x in range(SIZE):
            idx = row + x
            if exterior[idx]:
                continue
            if (
                (x > 0 and exterior[idx - 1])
                or (x < SIZE - 1 and exterior[idx + 1])
                or (y > 0 and exterior[idx - SIZE])
                or (y < SIZE - 1 and exterior[idx + SIZE])
            ):
                ring1[idx] = 1

    for y in range(SIZE):
        row = y * SIZE
        for x in range(SIZE):
            idx = row + x
            if exterior[idx] or ring1[idx]:
                continue
            if (
                (x > 0 and ring1[idx - 1])
                or (x < SIZE - 1 and ring1[idx + 1])
                or (y > 0 and ring1[idx - SIZE])
                or (y < SIZE - 1 and ring1[idx + SIZE])
            ):
                ring2[idx] = 1

    for y in range(SIZE):
        v = y * inv_s
        r_y = ar + cr * v
        g_y = ag + cg * v
        b_y = ab + cb * v
        row = y * SIZE
        for x in range(SIZE):
            i = row + x
            if not (ring1[i] or ring2[i]):
                continue
            k = ks[i]
            nc = chromas[i]
            if k > 0.78 and nc < 22:
                u = u_arr[x]
                bgr = max(180.0, min(255.0, r_y + br * u))
                bgg = max(180.0, min(255.0, g_y + bg_sl * u))
                bgb = max(180.0, min(255.0, b_y + bb * u))
                s = i * 3
                o = i * 4
                r, g, b = raw[s], raw[s + 1], raw[s + 2]
                dist = max(abs(bgr - r), abs(bgg - g), abs(bgb - b)) / 255.0
                chroma_f = nc / 22.0
                factor = max(dist * 2.8, chroma_f)
                if ring2[i]:
                    factor = min(1.0, factor * 1.45 + 0.18)
                alpha_f = max(0.0, min(1.0, factor))
                if alpha_f < 0.08:
                    out[o] = out[o + 1] = out[o + 2] = out[o + 3] = 0
                else:
                    blend = 0.68 if ring1[i] else 0.35
                    a_un = max(alpha_f, 0.25)
                    out[o] = int(round(max(0.0, min(255.0, r * (1.0 - blend) + ((r - (1.0 - a_un) * bgr) / a_un) * blend))))
                    out[o + 1] = int(round(max(0.0, min(255.0, g * (1.0 - blend) + ((g - (1.0 - a_un) * bgg) / a_un) * blend))))
                    out[o + 2] = int(round(max(0.0, min(255.0, b * (1.0 - blend) + ((b - (1.0 - a_un) * bgb) / a_un) * blend))))
                    out[o + 3] = int(round(alpha_f * 255))

    # Optional corner-anchored scaling before bottom safe fade and safe-zone metrics
    if abs(scale - 1.0) > 1e-6:
        if scale <= 0:
            raise ValueError(f"scale must be > 0, got {scale}")
        rgba_tmp = Image.frombytes("RGBA", (SIZE, SIZE), bytes(out))
        nw = max(1, round(SIZE * scale))
        nh = max(1, round(SIZE * scale))
        resized = rgba_tmp.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        if anchor == "top-right":
            pos = (SIZE - nw, 0)
        elif anchor == "top-left":
            pos = (0, 0)
        elif anchor == "mid-left":
            pos = (0, (SIZE - nh) // 2)
        elif anchor == "mid-right":
            pos = (SIZE - nw, (SIZE - nh) // 2)
        else:
            pos = ((SIZE - nw) // 2, (SIZE - nh) // 2)
        canvas.paste(resized, pos)
        out = bytearray(canvas.tobytes())

    # Bottom safe fade into specs panel
    for y in range(840, SIZE):
        row = y * SIZE
        if y >= 860:
            for x in range(SIZE):
                o = (row + x) * 4
                out[o] = out[o + 1] = out[o + 2] = out[o + 3] = 0
        else:
            mult = (860 - y) / 20.0
            for x in range(SIZE):
                o = (row + x) * 4
                a = out[o + 3]
                if a:
                    out[o + 3] = int(round(a * mult))

    rgba = Image.frombytes("RGBA", (SIZE, SIZE), bytes(out))
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(dst_path, "WEBP", quality=88, method=6)

    opaque_above = 0
    logo_opaque = 0
    country_opaque = 0
    for y in range(862):
        row = y * SIZE
        for x in range(SIZE):
            if out[(row + x) * 4 + 3] > 128:
                opaque_above += 1
                if x <= 460 and y <= 105:
                    logo_opaque += 1
                if x >= 725 and y >= 660:
                    country_opaque += 1

    tl_bg = (round(ar, 1), round(ag, 1), round(ab, 1))
    br_bg = (round(ar + br + cr, 1), round(ag + bg_sl + cg, 1), round(ab + bb + cb, 1))
    return {
        "bg_tl": tl_bg,
        "bg_br": br_bg,
        "size_kb": round(dst_path.stat().st_size / 1024.0, 1),
        "opaque_pct": round(opaque_above / (862 * SIZE) * 100.0, 1),
        "logo_opaque": logo_opaque,
        "country_opaque": country_opaque,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Extract white-studio top-down prop image to transparent WebP.")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--min-k", type=float, default=0.46)
    ap.add_argument("--white-chroma", type=int, default=10)
    ap.add_argument("--shadow-chroma", type=int, default=19)
    ap.add_argument("--max-spread", type=int, default=14)
    ap.add_argument("--white-floor", type=float, default=0.968)
    ap.add_argument("--seed", action="append", default=[], help="Extra exterior seed X,Y (repeatable)")
    ap.add_argument(
        "--shadow-region",
        action="append",
        default=[],
        help="Local shadow chroma override X0,Y0,X1,Y1,CHROMA in source 1080x1080 coords (repeatable)",
    )
    ap.add_argument("--scale", type=float, default=1.0, help="Scale factor before bottom safe fade (default 1.0)")
    ap.add_argument(
        "--anchor",
        choices=["top-right", "top-left", "mid-left", "mid-right", "center"],
        default="top-right",
        help="Anchor corner/edge when --scale != 1.0 (default top-right)",
    )
    args = ap.parse_args(argv)

    seeds: list[tuple[int, int]] = []
    for s in args.seed:
        x_str, y_str = s.split(",")
        seeds.append((int(x_str.strip()), int(y_str.strip())))

    shadow_regions: list[tuple[int, int, int, int, int]] = []
    for sr in args.shadow_region:
        parts = [int(p.strip()) for p in sr.split(",")]
        if len(parts) != 5:
            raise ValueError(f"--shadow-region expects X0,Y0,X1,Y1,CHROMA, got {sr!r}")
        shadow_regions.append((parts[0], parts[1], parts[2], parts[3], parts[4]))

    stats = extract(
        args.input,
        args.output,
        min_k=args.min_k,
        white_chroma=args.white_chroma,
        shadow_chroma=args.shadow_chroma,
        max_spread=args.max_spread,
        white_floor=args.white_floor,
        extra_seeds=seeds,
        shadow_regions=shadow_regions,
        scale=args.scale,
        anchor=args.anchor,
    )
    print(
        f"{args.output.name}: {stats['size_kb']} KB | bg={stats['bg_tl']}->{stats['bg_br']} | "
        f"opaque={stats['opaque_pct']}% | logo={stats['logo_opaque']} px | country={stats['country_opaque']} px"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
