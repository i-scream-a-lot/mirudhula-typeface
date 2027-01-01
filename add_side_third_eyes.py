"""Reveal half of the vertical bloodshot third eye on the forehead of both
side-profile faces in the Mirudhula Trimukha Asura-Oni emblem, matching the
exact colors, outline weight, iris, and crimson flame veins of the center third eye.
"""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
LOGO_SRC = ROOT / "brand" / "mirudhula_logo.jpg"
SCRATCH = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/scratch"
)
SS = 8

# Exact colors sampled from center third eye in brand/mirudhula_logo.jpg
COL_INK = (46, 38, 34, 255)
COL_IVORY = np.array([242.0, 230.0, 198.0])
COL_OCHRE = np.array([218.0, 162.0, 66.0])
COL_OXBLOOD = (128, 18, 15, 255)
COL_CRIMSON = (184, 30, 22, 255)
COL_SCARLET = (214, 74, 28, 255)
COL_IRIS_RING = (46, 44, 42, 255)
COL_IRIS_SLATE = (79, 96, 102, 255)
COL_IRIS_INNER = (104, 121, 126, 255)
COL_PUPIL = (34, 34, 34, 255)


def eval_quad(p0, p1, p2, n=48):
    out = []
    for i in range(n):
        t = i / (n - 1)
        mt = 1.0 - t
        out.append((
            mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
            mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
        ))
    return out


def tapered_poly(pts, w0, w1, ox, oy, n=32):
    curve = eval_quad(*pts, n=n) if len(pts) == 3 else pts
    left, right = [], []
    for i, (x, y) in enumerate(curve):
        t = i / (len(curve) - 1)
        a = curve[max(0, i - 1)]
        b = curve[min(len(curve) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        hw = 0.5 * (w1 + (w0 - w1) * (1.0 - t) ** 1.15)
        left.append(((x + nx * hw - ox) * SS, (y + ny * hw - oy) * SS))
        right.append(((x - nx * hw - ox) * SS, (y - ny * hw - oy) * SS))
    return left + list(reversed(right))


def draw_half_third_eye_left(base_rgb: np.ndarray) -> np.ndarray:
    """Paint the left side-profile demon's half vertical third eye EXACTLY inside its
    pre-existing carved forehead contour (outer forehead ink at x=167..174, inner dark
    eyelid arch at x=179..180, outer double-crease at x=186 preserved untouched!).
    """
    x0, y0, x1, y1 = 160, 456, 196, 498
    w, h = x1 - x0, y1 - y0
    out = base_rgb.copy()

    # Snapped EXACTLY to measured forehead pixels so ZERO pixels bulge into parchment sky!
    outer_edge = eval_quad((175.0, 462.5), (171.6, 476.5), (169.8, 490.0), 40)
    inner_edge = list(reversed(eval_quad((175.0, 462.5), (183.4, 476.5), (169.8, 490.0), 40)))
    eye_poly = outer_edge + inner_edge
    eye_ss = [((x - x0) * SS, (y - y0) * SS) for x, y in eye_poly]

    # Sclera mask
    mask_im = Image.new("L", (w * SS, h * SS), 0)
    dm = ImageDraw.Draw(mask_im)
    dm.polygon(eye_ss, fill=255)

    # Distance shading inside sclera (warm ivory around iris -> antique ochre near tips/lid)
    mask_l = np.array(mask_im.resize((w, h), Image.LANCZOS), dtype=np.float32) / 255.0
    yy, xx = np.mgrid[y0:y1, x0:x1]
    icx, icy = 172.0, 476.5
    dist_iris = np.hypot((xx - icx) * 1.15, (yy - icy) * 0.85)
    t_ochre = np.clip((dist_iris - 6.0) / 6.5, 0.0, 1.0) ** 1.15
    bg_rgb = (
        COL_IVORY[None, None, :] * (1.0 - t_ochre[:, :, None])
        + COL_OCHRE[None, None, :] * t_ochre[:, :, None]
    )

    # Supersampled eye interior art: crimson flame veins + half slate-blue iris + half pupil + glint
    art = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    da = ImageDraw.Draw(art)

    # 1) Bold crimson flame blood vessels plunging from top & bottom corners matching center 3rd eye!
    veins = [
        # Top corner shooting downward
        [(175.0, 463.0), (175.0, 467.8), (175.6, 471.2)],
        [(175.6, 464.0), (177.8, 469.2), (178.4, 473.5)],
        # Bottom corner shooting upward
        [(170.0, 489.5), (171.8, 485.0), (173.4, 482.2)],
        [(170.8, 488.8), (174.8, 485.0), (177.0, 480.8)],
    ]
    for vpts in veins:
        da.polygon(tapered_poly(vpts, 2.3, 0.25, x0, y0), fill=COL_OXBLOOD)
        da.polygon(tapered_poly(vpts, 1.5, 0.12, x0, y0), fill=COL_CRIMSON)
        da.polygon(tapered_poly(vpts, 0.8, 0.04, x0, y0), fill=COL_SCARLET)

    # Solid small corner blood-roots right at top & bottom tear points
    da.polygon([((x - x0) * SS, (y - y0) * SS) for x, y in [(175.0, 462.5), (172.8, 467.5), (175.2, 467.0), (177.6, 468.2)]], fill=COL_OXBLOOD)
    da.polygon([((x - x0) * SS, (y - y0) * SS) for x, y in [(169.8, 490.0), (170.4, 484.8), (173.0, 485.2), (175.4, 484.4)]], fill=COL_OXBLOOD)

    # 2) Half tilted vertical slate-blue iris + dark limbal ring + half pupil + pinpoint glint!
    def draw_tilted_ellipse(rx, ry, fill):
        pts = []
        ang = math.radians(10.0)
        ca, sa = math.cos(ang), math.sin(ang)
        for k in range(60):
            th = (2.0 * math.pi * k) / 60.0
            lx, ly = rx * math.cos(th), ry * math.sin(th)
            wx = icx + lx * ca - ly * sa
            wy = icy + lx * sa + ly * ca
            pts.append(((wx - x0) * SS, (wy - y0) * SS))
        da.polygon(pts, fill=fill)

    draw_tilted_ellipse(5.8, 8.2, COL_IRIS_RING)
    draw_tilted_ellipse(4.7, 6.8, COL_IRIS_SLATE)
    draw_tilted_ellipse(3.6, 5.2, COL_IRIS_INNER)
    draw_tilted_ellipse(2.6, 3.8, COL_PUPIL)
    gx, gy, gr = 174.4, 474.2, 0.85
    da.ellipse([((gx - gr - x0) * SS, (gy - gr - y0) * SS),
                ((gx + gr - x0) * SS, (gy + gr - y0) * SS)], fill=(242, 232, 208, 255))

    # Downsample art & mask strictly inside eye_poly!
    art_small = np.array(art.resize((w, h), Image.LANCZOS), dtype=np.float32)
    aa = art_small[:, :, 3:4] / 255.0
    painted = bg_rgb * (1.0 - aa) + art_small[:, :, :3] * aa

    # Crisp dark charcoal eyelid outline drawn right around the exact eye contour
    lid_im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lid_im)
    dl.line(eye_ss + [eye_ss[0]], fill=COL_INK, width=int(1.8 * SS), joint="curve")
    lid_small = np.array(lid_im.resize((w, h), Image.LANCZOS), dtype=np.float32)
    la = lid_small[:, :, 3:4] / 255.0

    sub = out[y0:y1, x0:x1].astype(np.float32)
    comp = sub * (1.0 - mask_l[:, :, None]) + painted * mask_l[:, :, None]
    comp = comp * (1.0 - la) + lid_small[:, :, :3] * la
    out[y0:y1, x0:x1] = np.clip(comp, 0.0, 255.0).astype(np.uint8)
    return out


def main():
    src = Image.open(LOGO_SRC).convert("RGB")
    arr = np.array(src, dtype=np.uint8)

    # Paint LEFT side-profile forehead half third eye
    edited = draw_half_third_eye_left(arr)
    # Paint RIGHT side-profile forehead half third eye via exact horizontal mirror!
    mirrored = np.fliplr(edited).copy()
    mirrored = draw_half_third_eye_left(mirrored)
    edited = np.fliplr(mirrored).copy()

    out_full = SCRATCH / "logo_side3rd_test.jpg"
    Image.fromarray(edited).save(out_full, quality=96)

    # Contact sheet: BEFORE | AFTER zoomed side faces + full face strip + 78px header size!
    orig = np.array(src)
    strip_b = Image.fromarray(orig[418:565, 145:880]).resize((735 * 2, 147 * 2), Image.LANCZOS)
    strip_a = Image.fromarray(edited[418:565, 145:880]).resize((735 * 2, 147 * 2), Image.LANCZOS)
    z_lb = Image.fromarray(orig[435:500, 155:210]).resize((55 * 4, 65 * 4), Image.NEAREST)
    z_la = Image.fromarray(edited[435:500, 155:210]).resize((55 * 4, 65 * 4), Image.NEAREST)
    z_rb = Image.fromarray(orig[435:500, 814:869]).resize((55 * 4, 65 * 4), Image.NEAREST)
    z_ra = Image.fromarray(edited[435:500, 814:869]).resize((55 * 4, 65 * 4), Image.NEAREST)

    sheet = Image.new("RGB", (strip_b.width, strip_b.height * 2 + 290), (235, 227, 212))
    sheet.paste(strip_b, (0, 0))
    sheet.paste(strip_a, (0, strip_b.height + 12))
    by = strip_b.height * 2 + 24
    sheet.paste(z_lb, (24, by))
    sheet.paste(z_la, (24 + z_lb.width + 12, by))
    sheet.paste(z_rb, (520, by))
    sheet.paste(z_ra, (520 + z_rb.width + 12, by))
    # Small header-scale preview
    sheet.paste(Image.fromarray(edited).resize((156, 156), Image.LANCZOS), (1040, by + 40))
    sheet.paste(Image.fromarray(edited).resize((78, 78), Image.LANCZOS), (1220, by + 78))
    sheet.save(SCRATCH / "side_3rd_compare.png")
    print("Saved:", out_full, "and", SCRATCH / "side_3rd_compare.png")


if __name__ == "__main__":
    main()
