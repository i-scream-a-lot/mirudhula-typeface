"""Compare binarization strategies on sample glyphs (A, G, P, X) before running potrace."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT = Path(__file__).parent
PNG_DIR = ROOT / "glyphs_png"
SAMPLES = ["A", "G", "P", "X"]
SCALE = 5

def binarize_variant(gray_img, mode):
    up = gray_img.resize((gray_img.width * SCALE, gray_img.height * SCALE), Image.Resampling.LANCZOS)
    if mode == "global_135":
        a = np.array(up)
        return (a < 135)
    if mode == "global_150":
        a = np.array(up)
        return (a < 150)
    if mode == "sharp_145":
        sharp = up.filter(ImageFilter.UnsharpMask(radius=3.5, percent=170, threshold=2))
        a = np.array(sharp)
        return (a < 145)
    if mode == "sharp_130":
        sharp = up.filter(ImageFilter.UnsharpMask(radius=3.0, percent=180, threshold=2))
        a = np.array(sharp)
        return (a < 130)
    if mode == "sharp_120":
        sharp = up.filter(ImageFilter.UnsharpMask(radius=2.5, percent=200, threshold=2))
        a = np.array(sharp)
        return (a < 120)
    raise ValueError(mode)

modes = ["global_135", "sharp_120", "sharp_130", "sharp_145"]
tile_w, tile_h = 340, 420
sheet = Image.new("RGB", (tile_w * len(modes), tile_h * len(SAMPLES)), (245, 240, 232))
draw = ImageDraw.Draw(sheet)

for r, letter in enumerate(SAMPLES):
    g = Image.open(PNG_DIR / f"{letter}.png").convert("L")
    for c, mode in enumerate(modes):
        mask = binarize_variant(g, mode)
        bw = Image.fromarray((~mask).astype(np.uint8) * 255, mode="L").convert("RGB")
        bw.thumbnail((tile_w - 20, tile_h - 36), Image.Resampling.LANCZOS)
        x = c * tile_w + (tile_w - bw.width) // 2
        y = r * tile_h + 28 + (tile_h - 36 - bw.height) // 2
        sheet.paste(bw, (x, y))
        draw.text((c * tile_w + 10, r * tile_h + 8), f"{letter} — {mode}", fill=(30, 30, 30))

out = ROOT / "src" / "threshold_compare.png"
sheet.save(out)
print("Saved", out)
