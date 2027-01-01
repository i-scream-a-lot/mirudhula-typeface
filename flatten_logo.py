"""Apply Option A (flat solid heritage colors, preserving crisp woodblock hatching
lines) to the Mirudhula Trimukha Asura-Oni emblem in brand/mirudhula_logo.jpg.
Removes soft tonal gradients and shadow falloff while keeping all hand-drawn ink
linework, bloodshot crimson eye veins, darker side faces, and clean neck collar intact.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).parent
LOGO_PATH = ROOT / "brand" / "mirudhula_logo.jpg"
# Always read from the clean pre-flat matched-sides backup so re-runs stay idempotent!
CLEAN_SRC = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/"
    "mirudhula_trimukha_asura_oni_emblem_v6_matched_sides.jpg"
)
SCRATCH = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/scratch"
)

# Clean flat heritage mineral palette
C_BG     = np.array([236.0, 227.0, 210.0])
C_INK    = np.array([46.0,  40.0,  35.0])
C_HAIR   = np.array([82.0,  75.0,  68.0])
C_SKIN_C = np.array([163.0, 92.0,  67.0])
C_SKIN_S = np.array([128.0, 69.0,  51.0])
C_ASH_C  = np.array([196.0, 152.0, 122.0])
C_ASH_S  = np.array([162.0, 118.0, 93.0])
C_GOLD   = np.array([190.0, 157.0, 97.0])
C_IVORY  = np.array([212.0, 199.0, 174.0])
C_SLATE  = np.array([88.0,  106.0, 112.0])


def exterior_bg_mask(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    bg = np.median(arr[:20, :20].reshape(-1, 3), axis=0)
    dist = np.linalg.norm(arr - bg, axis=2)
    is_bg = dist < 24.0
    buf = Image.fromarray(np.where(is_bg, 255, 0).astype(np.uint8), mode="L")
    pad = Image.new("L", (w + 2, h + 2), 255)
    pad.paste(buf, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128, thresh=0)
    return np.array(pad)[1:-1, 1:-1] == 128


def eye_boxes_mask(h: int, w: int) -> np.ndarray:
    m = np.zeros((h, w), dtype=bool)
    boxes = [
        (198, 522, 260, 560),
        (402, 505, 470, 550),
        (495, 428, 529, 480),
        (554, 505, 622, 550),
        (764, 522, 826, 560),
        (166, 460, 185, 492),
        (839, 460, 858, 492),
    ]
    for x0, y0, x1, y1 in boxes:
        m[y0:y1, x0:x1] = True
    return m


def eye_preserve_mask(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    boxes = eye_boxes_mask(h, w)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = arr.max(axis=2) - arr.min(axis=2)
    ratio_rg = r / np.maximum(g, 1.0)
    non_skin = (lum > 136) | (sat < 42) | (ratio_rg > 2.25) | (g > 118)
    return boxes & non_skin


def apply_option_a(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = arr.max(axis=2) - arr.min(axis=2)
    rg, gb = r - g, g - b
    ext_bg = exterior_bg_mask(arr)
    in_eyes = eye_boxes_mask(h, w)
    eye_keep = eye_preserve_mask(arr)
    yy, xx = np.mgrid[0:h, 0:w]

    # Exact left/right side-profile face masks (excluding center ears)
    is_left_side = (xx < 328) & (yy >= 440) & (yy <= 748) & ~((xx >= 306) & (yy >= 478) & (yy <= 580)) & ~((xx >= 318) & (yy >= 580) & (yy <= 645))
    is_right_side = (xx > 695) & (yy >= 440) & (yy <= 748) & ~((xx <= 717) & (yy >= 478) & (yy <= 580)) & ~((xx <= 705) & (yy >= 580) & (yy <= 645))
    is_side = is_left_side | is_right_side

    in_mouths = ((xx >= 380) & (xx <= 644) & (yy >= 605) & (yy <= 712)) | ((xx >= 170) & (xx <= 268) & (yy >= 624) & (yy <= 676)) | ((xx >= 756) & (xx <= 854) & (yy >= 624) & (yy <= 676))
    in_horns = ((xx >= 190) & (xx <= 370) & (yy >= 60) & (yy <= 420)) | ((xx >= 654) & (xx <= 834) & (yy >= 60) & (yy <= 420))
    # Zones containing forehead vibhuti ash stripes (zero gold jewelry exists here!)
    in_fh_c = (yy >= 400) & (yy <= 474) & (xx >= 400) & (xx <= 624)
    in_fh_s = (yy >= 444) & (yy <= 515) & is_side

    is_slate = (b >= r - 6) & (sat > 10) & (lum >= 58) & (lum <= 165) & (yy < 520)
    is_ivory = ((lum >= 145) & (rg < 44) & ((r - b) < 58) & (~ext_bg)) | (in_mouths & (lum >= 112) & (sat < 48)) | (in_horns & (lum >= 112) & (sat < 45))
    # Exclude forehead & eye boxes from gold so ash stripes & lower eyelids never pick up gold flecks!
    is_gold = (
        (r > 115) & (g > 94) & (gb > 24) & (rg > 10) & (rg < 56) & (lum >= 92)
        & (~is_ivory) & (~is_slate) & (~in_fh_c) & (~in_fh_s) & (~in_eyes)
    )

    # Terracotta skin & shadowed skin under brow/chin/neck
    is_skin = ((rg >= 28) & (r > 72) & (g < 130) & (b < 100) & (~is_gold) & (~is_ivory)) | (
        (rg >= 16) & (r > 58) & (r <= 125) & (g < 85) & (yy >= 380) & (yy <= 795) & (~is_gold) & (~is_slate)
    )
    # Clean ash vibhuti forehead stripes (pure flat ash, zero gold contamination)
    is_ash_c = in_fh_c & (r > 140) & (g > 100) & (rg >= 16) & (rg <= 52) & (lum >= 116) & (~is_ivory)
    is_ash_s = in_fh_s & (r > 120) & (g > 82) & (rg >= 16) & (rg <= 54) & (lum >= 98) & (~is_ivory) & (~in_eyes)

    flat = np.zeros_like(arr)
    flat[:] = C_HAIR
    flat[is_gold] = C_GOLD
    flat[is_ivory] = C_IVORY
    flat[is_slate] = C_SLATE
    flat[is_skin & (~is_side)] = C_SKIN_C
    flat[is_skin & is_side] = C_SKIN_S
    flat[is_ash_c] = C_ASH_C
    flat[is_ash_s] = C_ASH_S
    flat[ext_bg] = C_BG

    # Smooth 3x3 median removes isolated 1px speckles on snake earrings, crown beads & ash stripes
    flat_clean = np.array(Image.fromarray(flat.astype(np.uint8)).filter(ImageFilter.MedianFilter(3)), dtype=np.float32)

    # Clean anti-aliased ink ramp (keep hair slightly gentler so it stays rich charcoal)
    ink_w = np.clip((76.0 - lum) / 28.0, 0.0, 1.0)
    is_hair_px = (~is_gold) & (~is_ivory) & (~is_slate) & (~is_skin) & (~is_ash_c) & (~is_ash_s) & (~ext_bg)
    ink_hair = np.clip((64.0 - lum) / 20.0, 0.0, 1.0)
    ink_horn = np.clip((84.0 - lum) / 28.0, 0.0, 1.0)
    ink_gold = np.clip((66.0 - lum) / 22.0, 0.0, 1.0)
    ink_w = np.where(is_hair_px, ink_hair, ink_w)
    ink_w = np.where(is_gold | is_ash_c | is_ash_s, ink_gold, ink_w)
    ink_w = np.where(in_horns & is_ivory, ink_horn, ink_w)

    out = flat_clean * (1.0 - ink_w[:, :, None]) + C_INK[None, None, :] * ink_w[:, :, None]

    # Preserve bloodshot eyes sharply, flattening only soft sclera gradient to clean warm ivory
    eye_flat = arr.copy()
    is_sclera_like = (lum > 140) & ((r - b) < 76) & (r / np.maximum(g, 1.0) < 1.55)
    eye_flat[is_sclera_like] = np.array([242.0, 232.0, 206.0])
    out[eye_keep] = eye_flat[eye_keep]
    out[ext_bg] = C_BG

    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    src = Image.open(CLEAN_SRC).convert("RGB")
    arr = np.array(src, dtype=np.float32)
    flat_a = apply_option_a(arr)
    out_im = Image.fromarray(flat_a)

    # Save comparison proof before overwriting
    zbox = (240, 390, 784, 758)
    zw, zh = zbox[2] - zbox[0], zbox[3] - zbox[1]
    sheet = Image.new("RGB", (zw * 2 + 32, zh + 48), (236, 227, 210))
    d = ImageDraw.Draw(sheet)
    sheet.paste(src.crop(zbox), (12, 36))
    sheet.paste(out_im.crop(zbox), (zw + 20, 36))
    d.text((16, 12), "BEFORE (shaded)", fill=(46, 40, 35))
    d.text((zw + 24, 12), "AFTER (Option A polished flat)", fill=(46, 40, 35))
    sheet.save(SCRATCH / "option_a_final_check.png")

    # Write final Option A logo (high quality JPEG to avoid ringing artifacts)
    out_im.save(LOGO_PATH, quality=97, subsampling=0)
    print(f"Updated {LOGO_PATH} ({out_im.size}) and saved option_a_final_check.png")


if __name__ == "__main__":
    main()
