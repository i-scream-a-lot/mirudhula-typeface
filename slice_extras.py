"""Slice the 10 alternates and 8 double-letter ligatures from our 3 new sheets."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "glyphs_png"
OUT.mkdir(exist_ok=True)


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
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < min_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


def slice_grid(img_name, row_specs, debug_name, ink_thresh=175, min_row_h=60, min_col_w=25):
    path = SRC / img_name
    img = Image.open(path).convert("L")
    arr = np.array(img)
    h, w = arr.shape
    ink = arr < ink_thresh

    row_proj = ink.sum(axis=1)
    row_smooth = np.convolve(row_proj, np.ones(3) / 3, mode="same")
    bands = find_runs(row_smooth > 10, min_len=min_row_h, min_gap=8)
    print(f"\n[{img_name}] {w}x{h} -> row bands: {bands}")
    assert len(bands) == len(row_specs), f"{img_name}: expected {len(row_specs)} rows, got {len(bands)}: {bands}"

    debug = img.convert("RGB")
    draw = ImageDraw.Draw(debug)
    colors = ["#e6194b", "#3cb44b", "#0082c8", "#f58231", "#911eb4"]
    saved = {}

    for ri, ((y0, y1), names) in enumerate(zip(bands, row_specs)):
        if names is None:
            continue
        y0p, y1p = max(0, y0 - 3), min(h, y1 + 3)
        sub = ink[y0p:y1p, :]
        col_proj = sub.sum(axis=0)
        chosen = None
        for thresh in [0, 1, 2, 3, 5, 8]:
            runs = find_runs(col_proj > thresh, min_len=min_col_w, min_gap=6)
            if len(runs) == len(names):
                chosen = runs
                print(f"  Row {ri+1} ({names}): exact split at thresh={thresh} -> {runs}")
                break
        if chosen is None:
            runs0 = find_runs(col_proj > 0, min_len=min_col_w, min_gap=3)
            raise RuntimeError(f"{img_name} row {ri+1} could not split into {len(names)}: got {runs0}")

        for ci, (gname, (x0, x1)) in enumerate(zip(names, chosen)):
            x0p, x1p = max(0, x0 - 2), min(w, x1 + 2)
            crop_ink = ink[y0p:y1p, x0p:x1p]
            ys, xs = np.where(crop_ink)
            bx0 = x0p + int(xs.min())
            bx1 = x0p + int(xs.max()) + 1
            by0 = y0p + int(ys.min())
            by1 = y0p + int(ys.max()) + 1

            col = colors[ci % len(colors)]
            draw.rectangle([bx0, by0, bx1, by1], outline=col, width=3)
            draw.text((bx0 + 4, max(0, by0 - 15)), gname, fill=col)

            pad = 4
            crop = arr[max(0, by0 - pad):min(h, by1 + pad), max(0, bx0 - pad):min(w, bx1 + pad)]
            out_path = OUT / f"{gname}.png"
            Image.fromarray(crop, mode="L").save(out_path)
            saved[gname] = {"source": img_name, "x0": bx0, "y0": by0, "x1": bx1, "y1": by1}

    debug.save(SRC / debug_name)
    print(f"  Saved debug -> {SRC / debug_name}")
    return saved


def slice_explicit(img_name, items, debug_name, ink_thresh=175):
    """Slice explicit (gname, x0, y0, x1, y1) regions and tighten ink bounds."""
    path = SRC / img_name
    img = Image.open(path).convert("L")
    arr = np.array(img)
    h, w = arr.shape
    ink = arr < ink_thresh
    debug = img.convert("RGB")
    draw = ImageDraw.Draw(debug)
    colors = ["#e6194b", "#3cb44b", "#0082c8", "#f58231", "#911eb4"]
    saved = {}
    for ci, (gname, rx0, ry0, rx1, ry1) in enumerate(items):
        crop_ink = ink[ry0:ry1, rx0:rx1]
        ys, xs = np.where(crop_ink)
        bx0 = rx0 + int(xs.min())
        bx1 = rx0 + int(xs.max()) + 1
        by0 = ry0 + int(ys.min())
        by1 = ry0 + int(ys.max()) + 1
        col = colors[ci % len(colors)]
        draw.rectangle([bx0, by0, bx1, by1], outline=col, width=3)
        draw.text((bx0 + 4, max(0, by0 - 15)), gname, fill=col)
        pad = 4
        crop = arr[max(0, by0 - pad):min(h, by1 + pad), max(0, bx0 - pad):min(w, bx1 + pad)]
        Image.fromarray(crop, mode="L").save(OUT / f"{gname}.png")
        saved[gname] = {"source": img_name, "x0": bx0, "y0": by0, "x1": bx1, "y1": by1}
    debug.save(SRC / debug_name)
    print(f"  Saved debug -> {SRC / debug_name}")
    return saved


all_boxes = {}

# Sheet A: Top-10 alternates (keep E, O, I, N, S, H, D; skip T, A, R — replaced below!)
# Row 1 auto-split showed T & A foot slightly touch inside [286, 757]; E, O, I have wide clean gaps!
s_alt_r1 = slice_explicit(
    "alternates_top10.jpg",
    [
        ("E.alt", 40, 68, 275, 398),
        ("O.alt", 762, 68, 1052, 398),
        ("I.alt", 1058, 68, 1210, 398),
    ],
    "slice_debug_alternates_r1.png",
)
s_alt_r2 = slice_grid(
    "alternates_top10.jpg",
    [
        None,
        ["N.alt", "S.alt", "H.alt", "_skip_R", "D.alt"],
    ],
    "slice_debug_alternates_r2.png",
)
for k in ["_skip_R"]:
    (OUT / f"{k}.png").unlink(missing_ok=True)
    s_alt_r2.pop(k, None)
all_boxes.update(s_alt_r1)
all_boxes.update(s_alt_r2)

# Sheet B: Refined T, A, R alternates (v1 — stepped cut cleanly separates T scroll & A knee!)
tar_img = Image.open(SRC / "alternates_tar_fixed.jpg").convert("L")
tar_arr = np.array(tar_img)
bg_val = int(np.median(tar_arr))
th, tw = tar_arr.shape

def save_masked_tar(gname, mask_fn, rx0, ry0, rx1, ry1):
    sub = tar_arr.copy()
    yy, xx = np.mgrid[0:th, 0:tw]
    keep = mask_fn(xx, yy)
    sub[~keep] = bg_val
    crop_ink = (sub[ry0:ry1, rx0:rx1] < 175)
    ys, xs = np.where(crop_ink)
    bx0, bx1 = rx0 + int(xs.min()), rx0 + int(xs.max()) + 1
    by0, by1 = ry0 + int(ys.min()), ry0 + int(ys.max()) + 1
    pad = 4
    crop = sub[max(0, by0 - pad):min(th, by1 + pad), max(0, bx0 - pad):min(tw, bx1 + pad)]
    Image.fromarray(crop, mode="L").save(OUT / f"{gname}.png")
    return {"source": "alternates_tar_fixed.jpg", "x0": bx0, "y0": by0, "x1": bx1, "y1": by1}

all_boxes["T.alt"] = save_masked_tar("T.alt", lambda x, y: np.where(y < 300, x <= 465, x <= 420), 40, 100, 470, 650)
all_boxes["A.alt"] = save_masked_tar("A.alt", lambda x, y: np.where(y < 300, x >= 470, x >= 420) & (x <= 916), 415, 100, 918, 650)
all_boxes["R.alt"] = save_masked_tar("R.alt", lambda x, y: x >= 917, 915, 100, 1310, 650)
tar_dbg = tar_img.convert("RGB")
td = ImageDraw.Draw(tar_dbg)
for gn, col in [("T.alt", "#e6194b"), ("A.alt", "#3cb44b"), ("R.alt", "#0082c8")]:
    b = all_boxes[gn]
    td.rectangle([b["x0"], b["y0"], b["x1"], b["y1"]], outline=col, width=3)
    td.text((b["x0"] + 4, max(0, b["y0"] - 16)), gn, fill=col)
tar_dbg.save(SRC / "slice_debug_tar.png")
print(f"  Saved debug -> {SRC / 'slice_debug_tar.png'}")

# Sheet C: Double-letter ligatures (keep LL, FF, SS, EE, TT, PP; skip MM, OO — replaced below!)
s_lig = slice_grid(
    "ligatures_double.jpg",
    [
        ["L_L", "_skip_MM", "F_F", "S_S"],
        ["E_E", "_skip_OO", "T_T", "P_P"],
    ],
    "slice_debug_ligatures.png",
)
for k in ["_skip_MM", "_skip_OO"]:
    (OUT / f"{k}.png").unlink(missing_ok=True)
    s_lig.pop(k, None)
all_boxes.update(s_lig)

# Sheet D: Refined MM & OO ligatures
s_mmoo = slice_grid(
    "ligatures_mm_oo.jpg",
    [["M_M", "O_O"]],
    "slice_debug_mm_oo.png",
)
all_boxes.update(s_mmoo)

(SRC / "boxes_v2_extras.json").write_text(json.dumps(all_boxes, indent=2))
print(f"\nDONE! Sliced {len(all_boxes)} new glyphs: {sorted(all_boxes.keys())}")
