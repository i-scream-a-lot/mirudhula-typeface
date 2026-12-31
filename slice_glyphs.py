"""Detect and inspect bounding boxes for all 26 glyphs (A-Z) on specimen_v11.jpg."""
import json
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
SRC = ROOT / "src" / "specimen_v11.jpg"
OUT_PNG = ROOT / "glyphs_png"
OUT_PNG.mkdir(exist_ok=True)

ROWS = [
    ["A", "B", "C", "D", "E"],
    ["F", "G", "H", "I", "J"],
    ["K", "L", "M", "N", "O"],
    ["P", "Q", "R", "S", "T"],
    ["U", "V", "W", "X", "Y", "Z"],
]

img = Image.open(SRC).convert("L")
arr = np.array(img)
h, w = arr.shape
print(f"Image size: {w} x {h}, min={arr.min()}, max={arr.max()}, median={np.median(arr):.1f}")

# Parchment background is light (~235); ink silhouettes are dark (~66)
# Ink mask for layout detection (generous threshold to capture fine charcoal lines too)
ink = arr < 175

# Find horizontal row bands using row ink count
row_proj = ink.sum(axis=1)
row_smooth = np.convolve(row_proj, np.ones(3) / 3, mode="same")
in_band = row_smooth > 15
bands = []
start = None
for y, v in enumerate(in_band):
    if v and start is None:
        start = y
    elif not v and start is not None:
        if y - start > 40:
            bands.append((max(0, start - 2), min(h, y + 2)))
        start = None
if start is not None and h - start > 40:
    bands.append((max(0, start - 2), h))

print("Detected row bands:", bands)
assert len(bands) == 5, f"Expected 5 row bands, got {len(bands)}"

def find_runs(mask_1d, min_len=4, min_gap=1):
    runs = []
    s = None
    for i, v in enumerate(mask_1d):
        if v and s is None:
            s = i
        elif not v and s is not None:
            if i - s >= min_len:
                runs.append([s, i])
            s = None
    if s is not None and len(mask_1d) - s >= min_len:
        runs.append([s, len(mask_1d)])
    # merge tiny gaps
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < min_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged

boxes = {}
debug = img.convert("RGB")
draw = ImageDraw.Draw(debug)
colors = ["#e6194b", "#3cb44b", "#0082c8", "#f58231", "#911eb4", "#008080"]

for ri, (y0, y1) in enumerate(bands):
    letters = ROWS[ri]
    sub = ink[y0:y1, :]
    col_proj = sub.sum(axis=0)
    # Try finding exact vertical splits matching len(letters)
    chosen = None
    for thresh in [0, 1, 2, 3, 4, 6, 8, 10, 14]:
        runs = find_runs(col_proj > thresh, min_len=15, min_gap=4)
        if len(runs) == len(letters):
            chosen = runs
            print(f"Row {ri+1} ({''.join(letters)}): exact split at thresh={thresh} -> {runs}")
            break
    if chosen is None:
        # Fallback: find best low-density valleys splitting into len(letters) chunks
        print(f"Row {ri+1} ({''.join(letters)}): fallback! thresh=0 runs={find_runs(col_proj > 0, min_len=10, min_gap=3)}")
        runs = find_runs(col_proj > 2, min_len=20, min_gap=5)
        chosen = runs

    for ci, (letter, (x0, x1)) in enumerate(zip(letters, chosen)):
        # Tighten top/bottom/left/right using connected ink >= thresh inside slice
        x0p, x1p = max(0, x0 - 2), min(w, x1 + 2)
        crop_ink = ink[y0:y1, x0p:x1p]
        ys, xs = np.where(crop_ink)
        if len(ys) == 0:
            continue
        bx0 = x0p + int(xs.min())
        bx1 = x0p + int(xs.max()) + 1
        by0 = y0 + int(ys.min())
        by1 = y0 + int(ys.max()) + 1
        boxes[letter] = {"x0": bx0, "y0": by0, "x1": bx1, "y1": by1, "row": ri}
        col = colors[ci % len(colors)]
        draw.rectangle([bx0, by0, bx1, by1], outline=col, width=2)
        draw.text((bx0 + 3, max(0, by0 - 12)), letter, fill=col)

        pad = 3
        c = arr[max(0, by0 - pad):min(h, by1 + pad), max(0, bx0 - pad):min(w, bx1 + pad)]
        Image.fromarray(c, mode="L").save(OUT_PNG / f"{letter}.png")

debug.save(ROOT / "src" / "slice_debug.png")
(ROOT / "src" / "boxes.json").write_text(json.dumps(boxes, indent=2))
print(f"Saved {len(boxes)} glyph boxes and slice_debug.png")
