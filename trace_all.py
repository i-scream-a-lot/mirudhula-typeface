"""Upscale, binarize (sharp_128), and trace all glyphs (base A-Z + .alt + ligatures) with potrace."""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).parent
PNG_DIR = ROOT / "glyphs_png"
SVG_DIR = ROOT / "glyphs_svg"
PBM_DIR = ROOT / "glyphs_pbm"
SVG_DIR.mkdir(exist_ok=True)
PBM_DIR.mkdir(exist_ok=True)

THRESH = 128
pngs = sorted(PNG_DIR.glob("*.png"))
print(f"Found {len(pngs)} glyph PNGs to trace...")

for src in pngs:
    name = src.stem
    img = Image.open(src).convert("L")
    # Keep target working height roughly ~900-1200 px before potrace for consistent curve fidelity
    scale = 5 if img.height < 250 else (3 if img.height > 420 else 4)
    up = img.resize((img.width * scale, img.height * scale), Image.Resampling.LANCZOS)
    sharp = up.filter(ImageFilter.UnsharpMask(radius=3.0, percent=185, threshold=2))
    arr = np.array(sharp)
    bw = np.where(arr < THRESH, 0, 255).astype(np.uint8)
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
            "4",
            "-a",
            "1.0",
            "-O",
            "0.25",
            "--unit",
            "10",
        ],
        check=True,
    )
    print(f"  {name:6s} (scale={scale}x, src={img.width}x{img.height}) -> {svg_path.stat().st_size:,} bytes")
