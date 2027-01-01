"""Cleanly remove all hair locks hanging underneath the golden kantha neck chain
on the Mirudhula Trimukha Asura-Oni emblem, preserving the crisp dark charcoal
outer border of the neck chain and the flowing side mane locks left/right of it.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
LOGO_SRC = ROOT / "brand" / "mirudhula_logo.jpg"
SCRATCH = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/scratch"
)


def fit_collar_circle(arr: np.ndarray) -> tuple[float, float, float]:
    """Fit exact circle (cx, cy, r_outer) to the outermost golden band of the kantha collar."""
    # Gold collar pixels are warm yellow-ochre (r > 150, g > 125, b < 115, r - b > 65)
    # inside the lower neck region (y=755..888, x=335..690).
    sub = arr[755:890, 335:690].astype(np.float32)
    r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    is_gold = (r > 145) & (g > 115) & (b < 115) & ((r - b) > 55) & ((g - b) > 35)

    # For each x column, take the BOTTOM-most gold pixel (the outer edge of the bottom gold band)
    pts_x, pts_y = [], []
    for lx in range(0, sub.shape[1], 4):
        ys = np.where(is_gold[:, lx])[0]
        if len(ys) > 0:
            pts_x.append(335.0 + lx)
            pts_y.append(755.0 + float(ys.max()))
    x = np.array(pts_x)
    y = np.array(pts_y)
    # Enforce exact horizontal symmetry cx = 511.5 (logo symmetry axis) via least squares on (cy, r^2-cy^2)
    cx = 511.5
    # (x-cx)^2 + (y-cy)^2 = R^2  =>  2*y*cy + C = (x-cx)^2 + y^2   where C = R^2 - cy^2
    A = np.column_stack([2.0 * y, np.ones_like(y)])
    rhs = (x - cx) ** 2 + y ** 2
    # Two-pass robust fit rejecting outliers (like side curls or notches)
    params, _, _, _ = np.linalg.lstsq(A, rhs, rcond=None)
    cy, C = params
    R = float(np.sqrt(C + cy * cy))
    resid = np.abs(np.hypot(x - cx, y - cy) - R)
    keep = resid < 3.0
    params, _, _, _ = np.linalg.lstsq(A[keep], rhs[keep], rcond=None)
    cy, C = params
    R = float(np.sqrt(C + cy * cy))
    print(f"Fitted collar gold outer rim: cx={cx:.2f}, cy={cy:.2f}, R_gold={R:.2f} (n={keep.sum()}/{len(x)})")
    return cx, float(cy), R


def main():
    src = Image.open(LOGO_SRC).convert("RGB")
    arr = np.array(src, dtype=np.float32)
    h, w, _ = arr.shape
    bg = np.median(arr[:20, :20].reshape(-1, 3), axis=0)

    cx, cy, R_gold = fit_collar_circle(arr)
    # Outer dark charcoal border line of the kantha collar sits ~3.0 px outside the gold pixels!
    # We keep the dark charcoal outline crisp and intact by cutting at R_gold + 3.2 px
    # with a silky 1.5px anti-aliased feather ONLY inside the under-chain zone!
    R_cut = R_gold + 3.2

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.hypot(xx - cx, yy - cy)

    # Exact natural parchment sky gap separating the left/right side mane curls
    # (including the dainty side tip ending at x~326, y~834) from the hair locks
    # growing underneath the golden kantha collar:
    #   Left gap center:  x=334 at y=795 -> x=331 at y=815 -> x=332 at y=835 -> x=332 downward
    #   Right gap center: exact mirror around cx=511.5 (x=689 -> 692 -> 691)
    # Above y=795, follow the crisp diagonal curve joining the outer collar rim at (345, 770).
    gap_y = np.array([765.0, 780.0, 795.0, 810.0, 825.0, 845.0, 890.0])
    gap_xl = np.array([348.0, 341.0, 334.0, 331.0, 332.0, 332.0, 332.0])
    # Interpolate left and mirrored right gap x-coordinates for every row y
    xl_row = np.interp(yy[:, 0], gap_y, gap_xl)[:, None]
    xr_row = (2.0 * cx - xl_row)

    under_zone = (yy >= 770.0) & (xx >= xl_row) & (xx <= xr_row) & (dist > R_cut - 1.2)

    # Smooth 1.8px anti-aliased alpha along the circular cut edge so the gold collar's bottom
    # dark charcoal rim looks razor-sharp and naturally hand-inked!
    edge_alpha = np.clip((dist - (R_cut - 0.8)) / 1.8, 0.0, 1.0)
    erase_a = np.where(under_zone, edge_alpha, 0.0)
    # Also ensure everything strictly below the outer collar & inside the gap band is 100% parchment
    hard_below = (yy >= 840.0) & (xx >= xl_row) & (xx <= xr_row) & (dist > R_cut + 1.0)
    erase_a = np.where(hard_below, 1.0, erase_a)
    erase_a = np.where(yy >= 888.0, 1.0, erase_a)

    # Restore exact flat warm parchment background where erased
    out = arr * (1.0 - erase_a[:, :, None]) + bg[None, None, :] * erase_a[:, :, None]
    out_u8 = np.clip(out, 0, 255).astype(np.uint8)

    # Close the tiny 24px charcoal outline segment along the natural cleft at left/right collar shoulders
    # (anti-aliased at 4x supersampling) so even zoomed 4x there is zero raw edge!
    im_out = Image.fromarray(out_u8)
    ss = 4
    ov = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    do = ImageDraw.Draw(ov)
    ink = (48, 42, 38, 255)
    # Left seam from collar join down to where original J-curl outer outline resumes
    do.line([(348 * ss, 770 * ss), (341 * ss, 780 * ss), (334 * ss, 795 * ss)], fill=ink, width=int(2.6 * ss), joint="curve")
    # Right exact mirror
    rx0, rx1, rx2 = (2 * cx - 348) * ss, (2 * cx - 341) * ss, (2 * cx - 334) * ss
    do.line([(rx0, 770 * ss), (rx1, 780 * ss), (rx2, 795 * ss)], fill=ink, width=int(2.6 * ss), joint="curve")
    ov_small = ov.resize((w, h), Image.LANCZOS)
    im_out = Image.alpha_composite(im_out.convert("RGBA"), ov_small).convert("RGB")
    out_u8 = np.array(im_out)

    out_path = SCRATCH / "logo_no_neck_hair_test.jpg"
    im_out.save(out_path, quality=96)

    # Before / after comparison zoomed onto collar + full emblem!
    b = np.array(src)
    b_c = Image.fromarray(b[735:990, 200:824]).resize((624 * 2, 255 * 2), Image.LANCZOS)
    a_c = Image.fromarray(out_u8[735:990, 200:824]).resize((624 * 2, 255 * 2), Image.LANCZOS)
    sheet = Image.new("RGB", (b_c.width, b_c.height * 2 + 16), (235, 227, 212))
    sheet.paste(b_c, (0, 0))
    sheet.paste(a_c, (0, b_c.height + 16))
    sheet.save(SCRATCH / "neck_hair_compare.png")
    print("Saved:", out_path, "and", SCRATCH / "neck_hair_compare.png")


if __name__ == "__main__":
    main()
