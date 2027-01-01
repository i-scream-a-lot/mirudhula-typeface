"""Trace the 16 punctuation glyphs (punct_*.png) cleanly with potrace."""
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

for src in sorted(PNG_DIR.glob("punct_*.png")):
    name = src.stem
    img = Image.open(src).convert("L")
    # Upscale small marks (period, hyphen, comma) generously so curves stay silky!
    target_h = 800 if img.height >= 120 else 500
    scale = max(3, int(round(target_h / float(img.height))))
    up = img.resize((img.width * scale, img.height * scale), Image.Resampling.LANCZOS)
    sharp = up.filter(ImageFilter.UnsharpMask(radius=2.5, percent=170, threshold=2))
    arr = np.array(sharp)
    bw = np.where(arr < 142, 0, 255).astype(np.uint8)
    pbm_path = PBM_DIR / f"{name}.pbm"
    Image.fromarray(bw, mode="L").convert("1", dither=Image.Dither.NONE).save(pbm_path)

    svg_path = SVG_DIR / f"{name}.svg"
    subprocess.run(
        ["potrace", str(pbm_path), "--svg", "-o", str(svg_path), "-t", "4", "-a", "1.0", "-O", "0.25", "--unit", "10"],
        check=True,
    )
    print(f"  {name:16s} (src={img.width}x{img.height}, scale={scale}x) -> {svg_path.stat().st_size:,} B")
