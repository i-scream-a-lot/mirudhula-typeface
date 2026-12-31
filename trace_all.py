"""Normalize all 44 glyphs to 1000 px working height, equalize interior Madhubani
cutout line widths (~8-10 px at 1000px height so CoreText/Chrome/Safari never wash
them out on dark backgrounds), and trace clean SVGs with potrace.
"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).parent
PNG_DIR = ROOT / "glyphs_png"
SVG_DIR = ROOT / "glyphs_svg"
PBM_DIR = ROOT / "glyphs_pbm"
SVG_DIR.mkdir(exist_ok=True)
PBM_DIR.mkdir(exist_ok=True)

TARGET_H = 1000
THRESH = 154


def find_interior_white(ink: np.ndarray) -> np.ndarray:
    """Fast C-accelerated exterior floodfill returning True only for interior white cutouts."""
    white = ~ink
    h, w = white.shape
    buf = Image.fromarray(np.where(white, 255, 0).astype(np.uint8), mode="L")
    padded = Image.new("L", (w + 2, h + 2), 255)
    padded.paste(buf, (1, 1))
    ImageDraw.floodfill(padded, (0, 0), 128, thresh=0)
    pa = np.array(padded)[1:-1, 1:-1]
    return pa == 255


def dilate_cross(mask: np.ndarray, iters: int) -> np.ndarray:
    m = mask.copy()
    for _ in range(iters):
        p = np.pad(m, 1, mode="constant", constant_values=False)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


pngs = sorted(PNG_DIR.glob("*.png"))
print(f"Found {len(pngs)} glyph PNGs — equalizing interior cutouts at {TARGET_H}px height...")

for src in pngs:
    name = src.stem
    img = Image.open(src).convert("L")
    orig_h = img.height

    # Adaptive interior cutout widening based on source artwork resolution:
    #   v11 base (<250px): cutouts ~6-8px -> +1 pass
    #   alternates_top10 / ligatures (250-440px): cutouts ~4-6px -> +2 passes
    #   high-res TAR (A.alt, R.alt, T.alt >440px): cutouts ~3-4px -> +3 passes
    if orig_h > 440:
        dilate_iters = 3
    elif orig_h >= 250:
        dilate_iters = 2
    else:
        dilate_iters = 1

    scale = TARGET_H / float(orig_h)
    nw = max(1, int(round(img.width * scale)))
    up = img.resize((nw, TARGET_H), Image.Resampling.LANCZOS)
    sharp = up.filter(ImageFilter.UnsharpMask(radius=3.5, percent=210, threshold=1))
    arr = np.array(sharp)
    ink = arr < THRESH

    if dilate_iters > 0:
        iw = find_interior_white(ink)
        iw_wide = dilate_cross(iw, dilate_iters)
        # Carve wider cutouts ONLY inside the original silhouette (outer edges untouched!)
        ink = ink & (~iw_wide)

    bw = np.where(ink, 0, 255).astype(np.uint8)
    pbm_path = PBM_DIR / f"{name}.pbm"
    Image.fromarray(bw, mode="L").convert("1", dither=Image.Dither.NONE).save(pbm_path)

    svg_path = SVG_DIR / f"{name}.svg"
    subprocess.run(
        [
            "potrace",
            str(pbm_path),
            "--svg",
            "-o",
            str(svg_path),
            "-t",
            "5",
            "-a",
            "1.0",
            "-O",
            "0.25",
            "--unit",
            "10",
        ],
        check=True,
    )
    print(f"  {name:6s} (src={img.width}x{orig_h}, dilate={dilate_iters}) -> {svg_path.stat().st_size:,} B")
