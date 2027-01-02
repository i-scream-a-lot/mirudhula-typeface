"""Rebuild glyphs_png/K.png and glyphs_svg/K.svg with both horse front legs
planted straight down-right parallel to preserve a crisp capital K shape
(matching R.alt's stance) and trim the stray sliver behind the left ankle.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).parent
PNG_PATH = ROOT / "glyphs_png" / "K.png"
PBM_PATH = ROOT / "glyphs_pbm" / "K.pbm"
SVG_PATH = ROOT / "glyphs_svg" / "K.svg"
ORIG_BACKUP = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/scratch/K_orig_backup.png"
)


def find_interior_white(ink: np.ndarray) -> np.ndarray:
    white = ~ink
    h, w = white.shape
    buf = Image.fromarray(np.where(white, 255, 0).astype(np.uint8), mode="L")
    padded = Image.new("L", (w + 2, h + 2), 255)
    padded.paste(buf, (1, 1))
    ImageDraw.floodfill(padded, (0, 0), 128, thresh=0)
    return np.array(padded)[1:-1, 1:-1] == 255


def dilate_cross(mask: np.ndarray, iters: int) -> np.ndarray:
    m = mask.copy()
    for _ in range(iters):
        p = np.pad(m, 1, mode="constant", constant_values=False)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def chaikin(ctrl, ss: int, passes: int = 3):
    pts = [(x * ss, y * ss) for x, y in ctrl]
    for _ in range(passes):
        nxt = [pts[0]]
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            nxt.append((p0[0] * 0.75 + p1[0] * 0.25, p0[1] * 0.75 + p1[1] * 0.25))
            nxt.append((p0[0] * 0.25 + p1[0] * 0.75, p0[1] * 0.25 + p1[1] * 0.75))
        nxt.append(pts[-1])
        pts = nxt
    return pts


def main():
    src_file = ORIG_BACKUP if ORIG_BACKUP.exists() else PNG_PATH
    src = Image.open(src_file).convert("L")
    if not ORIG_BACKUP.exists():
        src.save(ORIG_BACKUP)
    w, h = src.size  # 143 x 188
    bg_val = 223
    ink_val = 62
    ss = 4

    up = src.resize((w * ss, h * ss), Image.Resampling.LANCZOS)
    up_arr = np.array(up, dtype=np.float32)

    def sp(x, y):
        return (x * ss, y * ss)

    # Erase raised bent front leg AND the striped cone + stray sliver right behind left ankle!
    erase = Image.new("L", (w * ss, h * ss), 0)
    de = ImageDraw.Draw(erase)
    de.polygon([
        sp(97.5, 98.5), sp(125, 98.5), sp(125, 145), sp(104, 145),
        sp(98.5, 122), sp(96.5, 118), sp(97.5, 102),
    ], fill=255)
    # Trim the entire striped wedge + tiny upper sliver behind the left leg (x >= 106..118, y >= 153)
    de.polygon([
        sp(105.8, 152.0), sp(138, 152.0), sp(138, 185), sp(120.2, 185),
        sp(120.0, 174.5), sp(116.5, 166.5), sp(111.5, 159.0),
    ], fill=255)
    up_arr = np.where(np.array(erase) > 127, float(bg_val), up_arr)

    draw_im = Image.fromarray(up_arr.astype(np.uint8), mode="L")
    dr = ImageDraw.Draw(draw_im)

    # Smooth outer curve of existing left leg down to clean flat planted hoof at y=181
    existing_leg_outer_clean = [
        sp(102.5, 151.0), sp(106.2, 156.5), sp(111.0, 165.5), sp(117.5, 173.5),
        sp(120.2, 181.0), sp(111.2, 181.0), sp(108.5, 171.5), sp(102.5, 162.5),
    ]
    dr.polygon(existing_leg_outer_clean, fill=ink_val)
    dr.line([sp(109.6, 175.0), sp(118.2, 175.0)], fill=bg_val, width=int(1.05 * ss))

    # Smooth spline SECOND front leg running straight down-right parallel to left leg
    outer_edge = chaikin([
        (96.4, 99.6), (101.8, 102.2), (106.8, 108.2), (109.8, 117.0),
        (111.5, 128.0), (116.0, 141.5), (121.6, 155.0), (126.8, 166.0),
        (129.6, 170.0), (133.2, 174.8), (136.4, 180.9),
    ], ss)
    inner_edge = chaikin([
        (123.8, 180.9), (123.2, 175.0), (121.0, 171.2), (118.4, 165.0),
        (113.0, 153.0), (107.2, 139.0), (102.2, 127.0), (96.0, 117.5),
        (96.4, 99.6),
    ], ss)
    dr.polygon(outer_edge + inner_edge, fill=ink_val)

    sh_div = chaikin([(96.2, 100.0), (97.2, 109.0), (95.4, 117.8)], ss)
    dr.line(sh_div, fill=bg_val, width=int(1.25 * ss), joint="curve")
    dr.line([sp(123.2, 175.0), sp(133.0, 175.0)], fill=bg_val, width=int(1.05 * ss))
    dr.polygon([sp(120.6, 171.5), sp(123.0, 174.8), sp(120.4, 174.8)], fill=bg_val)

    # Save native-dimension K.png so future trace_all.py runs apply dilate_iters=1 consistently
    draw_im.resize((w, h), Image.Resampling.LANCZOS).save(PNG_PATH)

    # Trace SVG directly from crisp 4x artwork at TARGET_H=1000 matching trace_all.py flags
    target_h = 1000
    nw = int(round(w * (target_h / float(h))))
    scaled = draw_im.resize((nw, target_h), Image.Resampling.LANCZOS)
    sharp = scaled.filter(ImageFilter.UnsharpMask(radius=3.5, percent=210, threshold=1))
    ink = np.array(sharp) < 154
    iw = find_interior_white(ink)
    ink = ink & (~dilate_cross(iw, 1))
    bw = np.where(ink, 0, 255).astype(np.uint8)
    Image.fromarray(bw, mode="L").convert("1", dither=Image.Dither.NONE).save(PBM_PATH)
    subprocess.run(
        ["potrace", str(PBM_PATH), "--svg", "-o", str(SVG_PATH), "-t", "5", "-a", "1.0", "-O", "0.25", "--unit", "10"],
        check=True,
    )
    print(f"Updated {PNG_PATH} ({w}x{h}) and traced {SVG_PATH} ({SVG_PATH.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
