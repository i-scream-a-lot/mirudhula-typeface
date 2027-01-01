"""Paint crisp, folk-art crimson flame-like blood vessels into all 5 eyes
of the Mirudhula Trimukha Asura-Oni emblem (preserving 100% of the logo
outside the sclera masks, matching the muted mineral woodblock palette).
"""
from __future__ import annotations

import math
from pathlib import Path
from collections import deque
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
BASE_SRC = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/"
    "mirudhula_trimukha_asura_oni_emblem_v2_1798764009723.jpg"
)
OUT_DIR = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/scratch"
)
SS = 8  # 8x supersampling for razor-sharp anti-aliased veins

# Palette harmonized to Mirudhula's muted mineral woodblock inks
COL_IVORY = np.array([242.0, 230.0, 198.0])       # luminous warm parchment sclera center
COL_OCHRE = np.array([218.0, 162.0, 66.0])        # antique saffron-ochre rim (reference warmth, muted)
COL_DEEP_AMBER = np.array([194.0, 114.0, 38.0])   # deeper amber tucked right under lids/corners
COL_INK_EDGE = (74, 20, 16, 255)                  # subtle oxblood woodblock outline
COL_OXBLOOD = (128, 18, 15, 255)                  # deep popping blood-vessel root & dark vein edge
COL_CRIMSON = (184, 30, 22, 255)                  # fierce cinnabar-crimson flame vein body
COL_SCARLET = (214, 74, 28, 255)                  # warm fiery core highlight inside thick flares


def eval_bezier(pts: list[tuple[float, float]], n: int = 40) -> list[tuple[float, float]]:
    if len(pts) == 2:
        (x0, y0), (x1, y1) = pts
        return [(x0 + (x1 - x0) * t / (n - 1), y0 + (y1 - y0) * t / (n - 1)) for t in range(n)]
    if len(pts) == 3:
        (x0, y0), (x1, y1), (x2, y2) = pts
        out = []
        for i in range(n):
            t = i / (n - 1)
            mt = 1.0 - t
            out.append((
                mt * mt * x0 + 2 * mt * t * x1 + t * t * x2,
                mt * mt * y0 + 2 * mt * t * y1 + t * t * y2,
            ))
        return out
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    out = []
    for i in range(n):
        t = i / (n - 1)
        mt = 1.0 - t
        out.append((
            mt**3 * x0 + 3 * mt**2 * t * x1 + 3 * mt * t**2 * x2 + t**3 * x3,
            mt**3 * y0 + 3 * mt**2 * t * y1 + 3 * mt * t**2 * y2 + t**3 * y3,
        ))
    return out


def tapered_ribbon_poly(
    pts: list[tuple[float, float]],
    w_start: float,
    w_end: float,
    ox: float,
    oy: float,
    power: float = 1.35,
    wiggle: float = 0.0,
    wiggle_freq: float = 2.0,
    phase: float = 0.0,
    n: int = 48,
) -> list[tuple[float, float]]:
    curve = eval_bezier(pts, n)
    left, right = [], []
    for i, (x, y) in enumerate(curve):
        t = i / (n - 1)
        if i == 0:
            dx, dy = curve[1][0] - x, curve[1][1] - y
        elif i == n - 1:
            dx, dy = x - curve[-2][0], y - curve[-2][1]
        else:
            dx, dy = curve[i + 1][0] - curve[i - 1][0], curve[i + 1][1] - curve[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w_off = math.sin(t * math.pi * wiggle_freq + phase) * wiggle * (1.0 - t) * t * 4.0
        hw = 0.5 * (w_end + (w_start - w_end) * ((1.0 - t) ** power))
        cx, cy = x + nx * w_off, y + ny * w_off
        left.append(((cx + nx * hw - ox) * SS, (cy + ny * hw - oy) * SS))
        right.append(((cx - nx * hw - ox) * SS, (cy - ny * hw - oy) * SS))
    return left + list(reversed(right))


def draw_flame_vein(
    draw_edge: ImageDraw.ImageDraw,
    draw_dark: ImageDraw.ImageDraw,
    draw_mid: ImageDraw.ImageDraw,
    draw_core: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    w_start: float,
    ox: float,
    oy: float,
    wiggle: float = 0.45,
    phase: float = 0.0,
    power: float = 1.25,
    edge_extra: float = 1.05,
):
    # Subtle dark ink halo right around thick root
    p_edge = tapered_ribbon_poly(pts, w_start + edge_extra, 0.22, ox, oy, power=power, wiggle=wiggle, phase=phase)
    draw_edge.polygon(p_edge, fill=COL_INK_EDGE)
    # Deep oxblood body
    p_dark = tapered_ribbon_poly(pts, w_start, 0.16, ox, oy, power=power, wiggle=wiggle, phase=phase)
    draw_dark.polygon(p_dark, fill=COL_OXBLOOD)
    # Fierce crimson inner ribbon
    p_mid = tapered_ribbon_poly(pts, w_start * 0.72, 0.05, ox, oy, power=power * 1.1, wiggle=wiggle, phase=phase)
    draw_mid.polygon(p_mid, fill=COL_CRIMSON)
    # Warm scarlet-amber flame core (only over the basal 72% so tips stay deep crimson)
    if w_start >= 2.2:
        full_c = eval_bezier(pts, 48)
        sub_pts = full_c[:36]
        # Build tapered core along first 72%
        left, right = [], []
        for i, (x, y) in enumerate(sub_pts):
            t = i / (len(sub_pts) - 1)
            if i == 0:
                dx, dy = sub_pts[1][0] - x, sub_pts[1][1] - y
            elif i == len(sub_pts) - 1:
                dx, dy = x - sub_pts[-2][0], y - sub_pts[-2][1]
            else:
                dx, dy = sub_pts[i + 1][0] - sub_pts[i - 1][0], sub_pts[i + 1][1] - sub_pts[i - 1][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            t_full = i / 47.0
            w_off = math.sin(t_full * math.pi * 2.0 + phase) * wiggle * (1.0 - t_full) * t_full * 4.0
            hw = 0.5 * (w_start * 0.40) * ((1.0 - t) ** 1.15)
            cx, cy = x + nx * w_off, y + ny * w_off
            left.append(((cx + nx * hw - ox) * SS, (cy + ny * hw - oy) * SS))
            right.append(((cx - nx * hw - ox) * SS, (cy - ny * hw - oy) * SS))
        draw_core.polygon(left + list(reversed(right)), fill=COL_SCARLET)


def flood_sclera(
    arr: np.ndarray,
    roi: tuple[int, int, int, int],
    seeds: list[tuple[int, int]],
    iris_center: tuple[float, float],
    iris_radius: float,
    lum_thresh: float = 112.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (binary_interior_mask, blend_alpha_float) inside ROI."""
    x0, y0, x1, y1 = roi
    sub = arr[y0:y1, x0:x1].astype(np.float32)
    h, w, _ = sub.shape
    lum = 0.299 * sub[:, :, 0] + 0.587 * sub[:, :, 1] + 0.114 * sub[:, :, 2]
    sat = sub.max(axis=2) - sub.min(axis=2)

    yy, xx = np.mgrid[y0:y1, x0:x1]
    dist_iris = np.hypot(xx - iris_center[0], yy - iris_center[1])
    passable = (lum >= lum_thresh) & (sat <= 72.0) & (dist_iris >= iris_radius)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for sx, sy in seeds:
        lx, ly = sx - x0, sy - y0
        if 0 <= lx < w and 0 <= ly < h and passable[ly, lx]:
            visited[ly, lx] = True
            q.append((lx, ly))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not visited[ny, nx] and passable[ny, nx]:
                visited[ny, nx] = True
                q.append((nx, ny))

    # Dilate 1px to smoothly tint anti-aliased edge pixels just under dark charcoal lids
    dil = visited.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            shifted = np.zeros_like(visited)
            sy0, sy1 = max(0, -dy), h - max(0, dy)
            sx0, sx1 = max(0, -dx), w - max(0, dx)
            shifted[sy0 + dy:sy1 + dy, sx0 + dx:sx1 + dx] = visited[sy0:sy1, sx0:sx1]
            dil |= shifted
    dil &= (dist_iris >= iris_radius - 0.5) & (lum >= 85.0) & (sat <= 75.0)

    # Smooth feather alpha based on original pixel luminosity so charcoal outline stays sharp
    alpha = np.where(dil, np.clip((lum - 84.0) / (152.0 - 84.0), 0.0, 1.0), 0.0)
    # Full coverage inside core passable sclera
    alpha = np.where(visited & (lum >= 130.0), 1.0, alpha)
    return visited, alpha


def compute_edge_distance(mask: np.ndarray) -> np.ndarray:
    """Simple chamfer/BFS distance from outside `mask` in pixels."""
    h, w = mask.shape
    dist = np.full((h, w), 999.0, dtype=np.float32)
    q = deque()
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                dist[y, x] = 0.0
                q.append((x, y))
    while q:
        x, y = q.popleft()
        nd = dist[y, x] + 1.0
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and dist[ny, nx] > nd:
                dist[ny, nx] = nd
                q.append((nx, ny))
    return dist


def paint_eye(
    base_rgb: np.ndarray,
    roi: tuple[int, int, int, int],
    seeds: list[tuple[int, int]],
    iris_center: tuple[float, float],
    iris_radius: float,
    corner_polygons: list[list[tuple[float, float]]],
    veins: list[dict],
    ochre_width: float = 5.6,
    amber_width: float = 2.6,
) -> np.ndarray:
    x0, y0, x1, y1 = roi
    h, w = y1 - y0, x1 - x0
    out = base_rgb.copy()
    sub = base_rgb[y0:y1, x0:x1].astype(np.float32)
    lum = 0.299 * sub[:, :, 0] + 0.587 * sub[:, :, 1] + 0.114 * sub[:, :, 2]

    visited, alpha = flood_sclera(base_rgb, roi, seeds, iris_center, iris_radius)

    # Distance from eyelids (outer boundary of full eye = visited | iris disk)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dist_iris = np.hypot(xx - iris_center[0], yy - iris_center[1])
    eye_interior = visited | (dist_iris < iris_radius + 0.4)
    lid_dist = compute_edge_distance(eye_interior)

    # Luminous ochre-amber sclera rim fading smoothly into warm ivory around iris
    t_ochre = np.clip(1.0 - (lid_dist - 0.5) / ochre_width, 0.0, 1.0) ** 1.4
    t_amber = np.clip(1.0 - (lid_dist - 0.5) / amber_width, 0.0, 1.0) ** 1.6
    # Extra subtle warm glow right along left/right corners far from iris
    t_corner = np.clip((dist_iris - iris_radius - 3.0) / 14.0, 0.0, 1.0) * 0.65
    t_ochre = np.clip(t_ochre + t_corner * 0.55, 0.0, 1.0)

    sclera_bg = (
        COL_IVORY[None, None, :] * (1.0 - t_ochre[:, :, None])
        + COL_OCHRE[None, None, :] * t_ochre[:, :, None]
    )
    sclera_bg = (
        sclera_bg * (1.0 - 0.55 * t_amber[:, :, None])
        + COL_DEEP_AMBER[None, None, :] * (0.55 * t_amber[:, :, None])
    )

    # Keep subtle original woodblock paper grain
    med_lum = float(np.median(lum[visited])) if visited.any() else 200.0
    grain = np.clip(lum / max(med_lum, 1.0), 0.89, 1.06)
    sclera_bg = np.clip(sclera_bg * grain[:, :, None], 0.0, 255.0)

    # Supersampled 8x crisp folk-art crimson flame veins & flooded corner wedges
    layer_edge = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    layer_dark = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    layer_mid = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    layer_core = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    de = ImageDraw.Draw(layer_edge)
    dd = ImageDraw.Draw(layer_dark)
    dm = ImageDraw.Draw(layer_mid)
    dc = ImageDraw.Draw(layer_core)

    for poly in corner_polygons:
        sp = [((px - x0) * SS, (py - y0) * SS) for px, py in poly]
        dd.polygon(sp, fill=COL_OXBLOOD)
        # Slightly inset crimson fill inside corner flare
        cx = sum(p[0] for p in sp) / len(sp)
        cy = sum(p[1] for p in sp) / len(sp)
        sp_in = [(cx + (p[0] - cx) * 0.78, cy + (p[1] - cy) * 0.78) for p in sp]
        dm.polygon(sp_in, fill=COL_CRIMSON)

    for v in veins:
        draw_flame_vein(
            de, dd, dm, dc,
            pts=v["pts"],
            w_start=v["w"],
            ox=x0, oy=y0,
            wiggle=v.get("wiggle", 0.4),
            phase=v.get("phase", 0.0),
            power=v.get("power", 1.25),
            edge_extra=v.get("edge", 0.9),
        )

    composed = Image.alpha_composite(layer_edge, layer_dark)
    composed = Image.alpha_composite(composed, layer_mid)
    composed = Image.alpha_composite(composed, layer_core)
    vein_rgba = np.array(composed.resize((w, h), Image.LANCZOS), dtype=np.float32)

    # Blend veins over sclera_bg (also respecting grain gently for woodblock cohesion)
    va = (vein_rgba[:, :, 3:4] / 255.0)
    vein_rgb = np.clip(vein_rgba[:, :, :3] * (0.93 + 0.07 * grain[:, :, None]), 0.0, 255.0)
    painted = sclera_bg * (1.0 - va) + vein_rgb * va

    # Composite inside exact anti-aliased sclera mask only
    a3 = alpha[:, :, None]
    out[y0:y1, x0:x1] = np.clip(sub * (1.0 - a3) + painted * a3, 0.0, 255.0).astype(np.uint8)
    return out


def mirror_x_pts(pts: list[tuple[float, float]], axis: float = 1023.0) -> list[tuple[float, float]]:
    return [(axis - x, y) for x, y in pts]


def main():
    src = Image.open(BASE_SRC).convert("RGB")
    arr = np.array(src, dtype=np.uint8)

    # --- 1) Center face LEFT eye (viewer's left) ---
    # Sclera x=[407..465], y=[509..546], iris centered ~(439.5, 526.5), r=14.8
    cl_iris = (439.5, 526.5)
    cl_r = 14.2
    cl_corners = [
        # Scalloped concave outer corner crimson root (flows seamlessly into flame tendrils)
        [(404, 519), (415, 512), (411, 519), (416, 523), (410, 526), (415, 531), (411, 535), (404, 531)],
        # Scalloped concave inner tear-duct root
        [(469, 521), (458, 513), (461, 521), (457, 527), (461, 533), (458, 538), (469, 536)],
    ]
    cl_veins = [
        # OUTER corner -> shooting RIGHT toward iris (4 sharp fiery flame tendrils + forks)
        {"pts": [(405, 520), (414, 513), (427, 510), (441, 510)], "w": 5.4, "wiggle": 0.55, "phase": 0.4},
        {"pts": [(406, 523), (414, 520), (421, 523), (428, 520)], "w": 5.0, "wiggle": 0.65, "phase": 1.6},
        {"pts": [(407, 526), (416, 530), (422, 533), (429, 535)], "w": 4.8, "wiggle": 0.55, "phase": 2.7},
        {"pts": [(410, 531), (420, 540), (432, 544), (446, 543)], "w": 4.2, "wiggle": 0.45, "phase": 0.9},
        # Fine forked capillaries off outer trunks
        {"pts": [(415, 516), (421, 517), (427, 514)], "w": 1.9, "wiggle": 0.35, "edge": 0.45},
        {"pts": [(415, 526), (420, 526), (425, 529)], "w": 1.7, "wiggle": 0.4, "edge": 0.45},
        {"pts": [(418, 536), (426, 538), (434, 539)], "w": 1.6, "wiggle": 0.35, "edge": 0.4},

        # INNER corner -> shooting LEFT toward iris (bold jagged crimson forks)
        {"pts": [(468, 525), (461, 517), (455, 513), (447, 511)], "w": 4.8, "wiggle": 0.55, "phase": 1.1},
        {"pts": [(468, 529), (461, 526), (457, 525), (452, 523)], "w": 5.2, "wiggle": 0.6, "phase": 2.2},
        {"pts": [(466, 532), (460, 536), (455, 536), (449, 539)], "w": 4.6, "wiggle": 0.55, "phase": 0.3},
        {"pts": [(460, 531), (456, 530), (452, 532)], "w": 2.0, "wiggle": 0.35, "edge": 0.45},
        {"pts": [(459, 520), (455, 519), (450, 518)], "w": 1.8, "wiggle": 0.35, "edge": 0.45},
    ]

    arr = paint_eye(
        arr, (396, 502, 476, 554),
        seeds=[(417, 524), (459, 526)],
        iris_center=cl_iris, iris_radius=cl_r,
        corner_polygons=cl_corners, veins=cl_veins,
        ochre_width=4.8, amber_width=2.3,
    )

    # --- 2) Center face RIGHT eye (exact mirror around x=511.5 -> x' = 1023 - x) ---
    cr_iris = (1023.0 - cl_iris[0], cl_iris[1])
    cr_corners = [mirror_x_pts(p) for p in cl_corners]
    cr_veins = [{**v, "pts": mirror_x_pts(v["pts"])} for v in cl_veins]
    arr = paint_eye(
        arr, (547, 502, 627, 554),
        seeds=[(606, 524), (564, 526)],
        iris_center=cr_iris, iris_radius=cl_r,
        corner_polygons=cr_corners, veins=cr_veins,
        ochre_width=4.8, amber_width=2.3,
    )

    # --- 3) Center forehead VERTICAL THIRD eye ---
    # Sclera x=[496..528], y=[432..475], iris centered ~(512.0, 453.5), r=11.0
    th_iris = (512.0, 453.5)
    th_r = 10.7
    th_corners = [
        [(512, 429), (506, 437), (510, 436), (512, 441), (514, 436), (518, 437)],
        [(512, 478), (506, 470), (510, 471), (512, 466), (514, 471), (518, 470)],
    ]
    th_veins = [
        # Top point shooting DOWN toward iris (sharp sinuous vertical flame tips)
        {"pts": [(512, 431), (511, 436), (513, 440), (512, 444)], "w": 3.4, "wiggle": 0.45},
        {"pts": [(510, 433), (505, 440), (501, 447), (500, 454)], "w": 3.5, "wiggle": 0.4},
        {"pts": [(514, 433), (519, 440), (523, 447), (524, 454)], "w": 3.5, "wiggle": 0.4},
        {"pts": [(508, 437), (506, 441), (503, 445)], "w": 1.6, "wiggle": 0.35, "edge": 0.4},
        {"pts": [(516, 437), (518, 441), (521, 445)], "w": 1.6, "wiggle": 0.35, "edge": 0.4},
        # Bottom point shooting UP toward iris
        {"pts": [(512, 476), (513, 471), (511, 467), (512, 463)], "w": 3.4, "wiggle": 0.45},
        {"pts": [(510, 474), (505, 467), (501, 460), (500, 453)], "w": 3.5, "wiggle": 0.4},
        {"pts": [(514, 474), (519, 467), (523, 460), (524, 453)], "w": 3.5, "wiggle": 0.4},
        {"pts": [(508, 470), (506, 466), (503, 462)], "w": 1.6, "wiggle": 0.35, "edge": 0.4},
        {"pts": [(516, 470), (518, 466), (521, 462)], "w": 1.6, "wiggle": 0.35, "edge": 0.4},
    ]
    arr = paint_eye(
        arr, (492, 424, 533, 484),
        seeds=[(512, 438), (512, 469)],
        iris_center=th_iris, iris_radius=th_r,
        corner_polygons=th_corners, veins=th_veins,
        ochre_width=3.8, amber_width=1.8,
    )

    # --- 4) LEFT side-profile eye (facing left) ---
    pl_iris = (221.0, 540.5)
    pl_r = 12.2
    pl_corners = [
        # Scalloped concave outer right corner crimson root -> merges seamlessly into flames
        [(256, 528), (244, 525), (247, 530), (241, 534), (245, 539), (240, 544), (254, 539)],
        # Tight inner left corner crimson wedge
        [(203, 544), (209, 538), (210, 546), (212, 555), (205, 554)],
    ]
    pl_veins = [
        # Right outer corner -> shooting LEFT straight at iris
        {"pts": [(255, 529), (242, 527), (231, 527), (221, 529)], "w": 5.0, "wiggle": 0.5, "phase": 0.5},
        {"pts": [(253, 533), (243, 533), (237, 536), (231, 536)], "w": 5.4, "wiggle": 0.65, "phase": 1.8},
        {"pts": [(250, 538), (242, 542), (236, 544), (231, 545)], "w": 4.9, "wiggle": 0.55, "phase": 2.9},
        {"pts": [(246, 543), (238, 549), (229, 553), (219, 553)], "w": 4.3, "wiggle": 0.45, "phase": 0.8},
        # Forked secondary capillaries
        {"pts": [(244, 530), (238, 532), (233, 531)], "w": 1.9, "wiggle": 0.35, "edge": 0.45},
        {"pts": [(243, 539), (237, 540), (233, 539)], "w": 1.8, "wiggle": 0.35, "edge": 0.45},
        {"pts": [(240, 547), (234, 548), (229, 549)], "w": 1.6, "wiggle": 0.35, "edge": 0.4},
        # Narrow inner left corner slivers
        {"pts": [(207, 543), (210, 538), (213, 534)], "w": 2.8, "wiggle": 0.25},
        {"pts": [(208, 548), (212, 550), (216, 552)], "w": 2.7, "wiggle": 0.25},
    ]
    arr = paint_eye(
        arr, (195, 518, 266, 560),
        seeds=[(240, 536), (209, 543)],
        iris_center=pl_iris, iris_radius=pl_r,
        corner_polygons=pl_corners, veins=pl_veins,
        ochre_width=4.6, amber_width=2.2,
    )

    # --- 5) RIGHT side-profile eye (exact mirror around x=511.5 -> x'=1023-x) ---
    pr_iris = (1023.0 - pl_iris[0], pl_iris[1])
    pr_corners = [mirror_x_pts(p) for p in pl_corners]
    pr_veins = [{**v, "pts": mirror_x_pts(v["pts"])} for v in pl_veins]
    arr = paint_eye(
        arr, (757, 518, 828, 560),
        seeds=[(783, 536), (814, 543)],
        iris_center=pr_iris, iris_radius=pl_r,
        corner_polygons=pr_corners, veins=pr_veins,
        ochre_width=4.6, amber_width=2.2,
    )

    out_full = OUT_DIR / "logo_veins_test.jpg"
    Image.fromarray(arr).save(out_full, quality=96)

    # Build a crisp BEFORE | AFTER zoomed face strip + small icon scale test
    orig = Image.open(BASE_SRC).convert("RGB")
    edited = Image.fromarray(arr)

    strip_h = 200
    b_crop = orig.crop((160, 410, 864, 585)).resize((704 * 2, 175 * 2), Image.LANCZOS)
    a_crop = edited.crop((160, 410, 864, 585)).resize((704 * 2, 175 * 2), Image.LANCZOS)
    sheet = Image.new("RGB", (b_crop.width, b_crop.height * 2 + 120), (235, 227, 212))
    sheet.paste(b_crop, (0, 0))
    sheet.paste(a_crop, (0, b_crop.height + 16))
    # Icon-scale previews along the bottom (78px and 64px, plus 180px preview)
    px = 40
    for sz in (96, 78, 64, 48):
        sheet.paste(orig.resize((sz, sz), Image.LANCZOS), (px, b_crop.height * 2 + 24))
        sheet.paste(edited.resize((sz, sz), Image.LANCZOS), (px + sz + 16, b_crop.height * 2 + 24))
        px += sz * 2 + 56
    # Close-up of center left eye (8x) on right of bottom band
    eye_zoom_b = orig.crop((396, 502, 476, 554)).resize((160, 104), Image.NEAREST)
    eye_zoom_a = edited.crop((396, 502, 476, 554)).resize((160, 104), Image.NEAREST)
    sheet.paste(eye_zoom_b, (px + 20, b_crop.height * 2 + 20))
    sheet.paste(eye_zoom_a, (px + 196, b_crop.height * 2 + 20))
    sheet.save(OUT_DIR / "logo_veins_compare.png")
    print("Saved:", out_full, "and", OUT_DIR / "logo_veins_compare.png")


if __name__ == "__main__":
    main()
