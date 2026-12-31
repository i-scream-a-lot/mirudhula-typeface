"""Upscale, binarize (sharp_128), and trace all 26 glyphs (A-Z) to SVG with potrace."""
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

SCALE = 5
THRESH = 128
LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]

for letter in LETTERS:
    src = PNG_DIR / f"{letter}.png"
    img = Image.open(src).convert("L")
    up = img.resize((img.width * SCALE, img.height * SCALE), Image.Resampling.LANCZOS)
    sharp = up.filter(ImageFilter.UnsharpMask(radius=3.0, percent=185, threshold=2))
    arr = np.array(sharp)
    # 0 = black (ink), 255 = white (background)
    bw = np.where(arr < THRESH, 0, 255).astype(np.uint8)
    pbm_path = PBM_DIR / f"{letter}.pbm"
    Image.fromarray(bw, mode="L").convert("1", dither=Image.Dither.NONE).save(pbm_path)

    svg_path = SVG_DIR / f"{letter}.svg"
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
    print(f"Traced {letter}: {svg_path.stat().st_size:,} bytes")
