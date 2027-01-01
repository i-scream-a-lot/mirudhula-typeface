"""Create clean transparent-background PNG + favicons from brand/mirudhula_logo.jpg,
and slice all 16 core punctuation marks from src/punctuation_16.jpg.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
BRAND = ROOT / "brand"
SRC = ROOT / "src"
OUT = ROOT / "glyphs_png"
OUT.mkdir(exist_ok=True)


def make_transparent_logo():
    im = Image.open(BRAND / "mirudhula_logo.jpg").convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    # Background is flat warm parchment (~235, 227, 212) — compute distance from corner color
    bg = np.median(arr[:20, :20, :3].reshape(-1, 3), axis=0)
    dist = np.linalg.norm(arr[:, :, :3].astype(np.float32) - bg, axis=2)
    is_bg = dist < 26.0
    # Exterior floodfill in C using 1px white border so ivory horns/eyes INSIDE the logo stay 100% opaque!
    buf = Image.fromarray(np.where(is_bg, 255, 0).astype(np.uint8), mode="L")
    padded = Image.new("L", (w + 2, h + 2), 255)
    padded.paste(buf, (1, 1))
    ImageDraw.floodfill(padded, (0, 0), 128, thresh=0)
    ext_bg = np.array(padded)[1:-1, 1:-1] == 128

    # Soft feather 1px around edge for silky anti-aliased transparency
    alpha = np.where(ext_bg, 0, 255).astype(np.uint8)
    edge_near_bg = (~ext_bg) & (dist < 48.0)
    # Check 4-neighbors for exterior bg
    p = np.pad(ext_bg, 1, mode="constant", constant_values=True)
    touches_ext = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    soft_zone = edge_near_bg & touches_ext
    alpha[soft_zone] = np.clip((dist[soft_zone] - 20.0) / 28.0 * 255.0, 0, 255).astype(np.uint8)
    arr[:, :, 3] = alpha

    # Tight crop to non-transparent bbox with subtle padding
    ys, xs = np.where(alpha > 10)
    pad = 12
    x0, x1 = max(0, int(xs.min()) - pad), min(w, int(xs.max()) + pad + 1)
    y0, y1 = max(0, int(ys.min()) - pad), min(h, int(ys.max()) + pad + 1)
    cropped = Image.fromarray(arr[y0:y1, x0:x1], mode="RGBA")
    cropped.save(BRAND / "mirudhula_logo_transparent.png")

    # Square padded favicon versions
    side = max(cropped.width, cropped.height) + 16
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(cropped, ((side - cropped.width) // 2, (side - cropped.height) // 2), cropped)
    sq.resize((256, 256), Image.Resampling.LANCZOS).save(BRAND / "mirudhula_icon_256.png")
    sq.resize((64, 64), Image.Resampling.LANCZOS).save(BRAND / "mirudhula_favicon_64.png")
    print(f"Logo transparent: {cropped.size}, bg={bg.round(1)}")


def find_runs(mask_1d, min_len=4, min_gap=2):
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
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < min_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


def slice_punctuation():
    img = Image.open(SRC / "punctuation_16.jpg").convert("L")
    arr = np.array(img)
    h, w = arr.shape
    ink = arr < 175
    bands = [(40, 385), (390, 725)]
    print(f"punctuation_16.jpg {w}x{h} -> row bands: {bands}")

    row_names = [
        ["punct_period", "punct_comma", "punct_colon", "punct_semicolon", "punct_apos", "punct_quote", "punct_excl", "punct_quest"],
        ["punct_hyphen", "punct_emdash", "punct_slash", "punct_lparen", "punct_rparen", "punct_amp", "punct_ast", "punct_rupee"],
    ]

    dbg = img.convert("RGB")
    dr = ImageDraw.Draw(dbg)
    colors = ["#e6194b", "#3cb44b", "#0082c8", "#f58231", "#911eb4", "#008080", "#d63384", "#0d6efd"]
    boxes = {}

    for ri, ((y0, y1), names) in enumerate(zip(bands, row_names)):
        y0p, y1p = max(0, y0 - 4), min(h, y1 + 4)
        cp = ink[y0p:y1p, :].sum(axis=0)
        if ri == 0:
            runs = find_runs(cp > 0, min_len=15, min_gap=20)
        else:
            runs = [[80, 155], [209, 389], [396, 520], [549, 642], [664, 758], [799, 998], [1004, 1106], [1141, 1291]]
        print(f"  Row {ri+1}: {len(runs)} runs -> {runs}")
        assert len(runs) == 8, f"Row {ri+1}: expected 8 marks, got {len(runs)}: {runs}"
        for ci, (gname, (x0, x1)) in enumerate(zip(names, runs)):
            x0p, x1p = max(0, x0 - 2), min(w, x1 + 2)
            ys, xs = np.where(ink[y0p:y1p, x0p:x1p])
            bx0, bx1 = x0p + int(xs.min()), x0p + int(xs.max()) + 1
            by0, by1 = y0p + int(ys.min()), y0p + int(ys.max()) + 1
            # Record position relative to row band so vertical baseline/cap placement stays exact!
            boxes[gname] = {
                "x0": bx0, "y0": by0, "x1": bx1, "y1": by1,
                "row": ri, "row_y0": y0p, "row_y1": y1p,
            }
            col = colors[ci % len(colors)]
            dr.rectangle([bx0, by0, bx1, by1], outline=col, width=3)
            dr.text((bx0 + 3, max(0, by0 - 15)), gname.replace("punct_", ""), fill=col)
            pad = 4
            crop = arr[max(0, by0 - pad):min(h, by1 + pad), max(0, bx0 - pad):min(w, bx1 + pad)]
            Image.fromarray(crop, mode="L").save(OUT / f"{gname}.png")

    dbg.save(SRC / "slice_debug_punct.png")
    (SRC / "boxes_punct.json").write_text(json.dumps(boxes, indent=2))
    print(f"Sliced {len(boxes)} punctuation glyphs!")


if __name__ == "__main__":
    make_transparent_logo()
    slice_punctuation()
