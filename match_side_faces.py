"""Darken the left side-profile face in the Mirudhula Trimukha Asura-Oni emblem
to match the exact darker terracotta-umber shade of the right side-profile face,
leaving the center face a shade lighter. Uses connected-component floodfill
bounded strictly by the artist's closed dark charcoal ink outlines so ZERO pixels
leak into the center ear, bloodshot eyes, fangs, snake earring, or gold crown.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).parent
LOGO_SRC = ROOT / "brand" / "mirudhula_logo.jpg"
SCRATCH = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/scratch"
)


def main():
    src = Image.open(LOGO_SRC).convert("RGB")
    arr = np.array(src, dtype=np.float32)

    # Measure exact median skin RGB of all 3 faces
    def get_med(x0, y0, x1, y1):
        sub = arr[y0:y1, x0:x1]
        r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
        m = (
            (r > 90) & (r < 200) & (g > 35) & (g < 120) & (b > 20) & (b < 88)
            & ((r - g) > 42) & ((g - b) > 4) & (r / np.maximum(g, 1.0) < 2.65)
        )
        return np.median(sub[m], axis=0)

    med_l = get_med(145, 450, 310, 740)
    med_c = get_med(355, 400, 670, 760)
    med_r = get_med(714, 450, 879, 740)
    gain = med_r / med_l
    print(f"BEFORE median RGB: L={med_l.round(1)}, C={med_c.round(1)}, R={med_r.round(1)}")
    print(f"Applying RGB gain to LEFT face skin: {gain.round(4)}")

    # Floodfill LEFT side-profile face skin strictly bounded by closed charcoal ink walls!
    x0, y0, x1, y1 = 138, 436, 336, 750
    sub = arr[y0:y1, x0:x1]
    r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    rg = r - g
    ratio_rg = r / np.maximum(g, 1.0)
    H, W = r.shape

    passable = (
        (r > 66) & (r < 210) & (g > 28) & (g < 138) & (b > 16) & (b < 102)
        & (rg > 22) & (ratio_rg > 1.32) & (ratio_rg < 2.55)
    )
    # Never enter the painted left eye or left half third-eye opening interiors
    yy, xx = np.mgrid[y0:y1, x0:x1]
    # Keep tiny inner terracotta ring around left half 3rd eye open to seeding, block only sclera/iris
    slum = 0.299 * r + 0.587 * g + 0.114 * b
    ssat = sub.max(axis=2) - sub.min(axis=2)
    in_3rd_interior = (xx >= 166) & (xx <= 185) & (yy >= 460) & (yy <= 492) & ((slum > 125) | (ssat < 46) | (ratio_rg > 2.2))
    in_eye_interior = (xx >= 200) & (xx <= 258) & (yy >= 522) & (yy <= 560) & ((slum > 128) | (ssat < 46) | (ratio_rg > 2.2) | (g > 118))
    passable &= (~in_3rd_interior) & (~in_eye_interior)

    seeds = [
        (175, 505), (200, 490), (245, 470), (240, 500), (175, 560), (205, 580),
        (255, 590), (295, 595), (180, 620), (235, 620), (275, 615), (205, 678),
        (240, 695), (210, 718), (245, 725), (285, 650), (190, 528), (265, 535),
        (225, 512), (240, 570), (183, 477), (290, 726), (305, 700),
    ]
    vis = np.zeros((H, W), dtype=bool)
    q = deque()
    for sx, sy in seeds:
        lx, ly = sx - x0, sy - y0
        if 0 <= lx < W and 0 <= ly < H and passable[ly, lx]:
            vis[ly, lx] = True
            q.append((lx, ly))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < W and 0 <= ny < H and not vis[ny, nx] and passable[ny, nx]:
                vis[ny, nx] = True
                q.append((nx, ny))

    # Gentle 1px dilation ONLY onto warm anti-aliased skin edges bordering charcoal ink
    # (prevents faint light-terracotta hairline rim next to brow, nose, mustache, jaw & ear!)
    dil = vis.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            sh = np.zeros_like(vis)
            sy0, sy1 = max(0, -dy), H - max(0, dy)
            sx0, sx1 = max(0, -dx), W - max(0, dx)
            sh[sy0 + dy:sy1 + dy, sx0 + dx:sx1 + dx] = vis[sy0:sy1, sx0:sx1]
            dil |= sh
    # Restrict edge dilation strictly to warm terracotta pixels (not ivory, gold, crimson, or ink)
    dil_ok = dil & (~in_3rd_interior) & (~in_eye_interior) & (rg > 14) & (g < 140) & (b < 105) & (ratio_rg < 2.55)
    # Full weight inside floodfilled core, half weight on 1px anti-aliased edge
    skin_w = np.where(vis, 1.0, np.where(dil_ok, 0.55, 0.0))

    # Ensure shadowed hatching under left chin (x=270..312, y=710..748) gets matched cleanly too!
    neck_shadow = (xx >= 268) & (xx <= 316) & (yy >= 712) & (yy <= 748) & (r > 60) & (r < 145) & (rg > 20) & (ratio_rg < 2.4)
    skin_w = np.where(neck_shadow, np.maximum(skin_w, 1.0), skin_w)

    out = arr.copy()
    w3 = skin_w[:, :, None]
    out[y0:y1, x0:x1] = sub * (1.0 - w3) + np.clip(sub * gain[None, None, :], 0.0, 255.0) * w3

    # Match the left forehead ash vibhuti stripes cleanly to the right forehead ash stripes
    r_fh = arr[442:512, 764:859]
    def is_ash(p):
        pr, pg, pb = p[:, :, 0], p[:, :, 1], p[:, :, 2]
        return (pr > 135) & (pr < 212) & (pg > 96) & (pg < 168) & (pb > 68) & (pb < 132) & ((pr - pg) > 20) & ((pr - pg) < 58)
    m_la = is_ash(arr[442:512, 165:260])
    m_ra = is_ash(r_fh)
    if m_la.sum() > 20 and m_ra.sum() > 20:
        ash_l = np.median(arr[442:512, 165:260][m_la], axis=0)
        ash_r = np.median(r_fh[m_ra], axis=0)
        ash_gain = ash_r / ash_l
        print(f"Ash vibhuti L={ash_l.round(1)}, R={ash_r.round(1)}, gain={ash_gain.round(4)}")
        yyf, xxf = np.mgrid[442:512, 165:260]
        not_3rd = ~((xxf >= 166) & (xxf <= 185) & (yyf >= 460) & (yyf <= 492))
        prev_w = skin_w[442 - y0:512 - y0, 165 - x0:260 - x0]
        rem_w = np.where(m_la & not_3rd, np.clip(1.0 - prev_w, 0.0, 1.0), 0.0)[:, :, None]
        orig_fh = arr[442:512, 165:260]
        out[442:512, 165:260] = out[442:512, 165:260] * (1.0 - rem_w) + np.clip(orig_fh * ash_gain[None, None, :], 0, 255) * rem_w

    out_u8 = np.clip(out, 0, 255).astype(np.uint8)
    # Verify final median RGBs!
    aa = out_u8.astype(np.float32)
    def gm(x0_, y0_, x1_, y1_):
        s = aa[y0_:y1_, x0_:x1_]
        r_, g_, b_ = s[:, :, 0], s[:, :, 1], s[:, :, 2]
        m = (r_ > 90) & (r_ < 200) & (g_ > 35) & (g_ < 120) & (b_ > 20) & (b_ < 88) & ((r_ - g_) > 42) & ((g_ - b_) > 4) & (r_ / np.maximum(g_, 1.0) < 2.65)
        return np.median(s[m], axis=0)
    ml2, mc2, mr2 = gm(145, 450, 310, 740), gm(355, 400, 670, 760), gm(714, 450, 879, 740)
    print(f"AFTER  median RGB: L={ml2.round(1)}, C={mc2.round(1)}, R={mr2.round(1)}")
    print(f"Luminance: L={0.299*ml2[0]+0.587*ml2[1]+0.114*ml2[2]:.1f}, "
          f"C={0.299*mc2[0]+0.587*mc2[1]+0.114*mc2[2]:.1f}, "
          f"R={0.299*mr2[0]+0.587*mr2[1]+0.114*mr2[2]:.1f}")

    out_path = SCRATCH / "logo_matched_faces_test.jpg"
    Image.fromarray(out_u8).save(out_path, quality=96)

    b_s = Image.fromarray(np.array(src)[420:740, 130:894]).resize((764 * 2, 320 * 2), Image.LANCZOS)
    a_s = Image.fromarray(out_u8[420:740, 130:894]).resize((764 * 2, 320 * 2), Image.LANCZOS)
    sheet = Image.new("RGB", (b_s.width, b_s.height * 2 + 16), (235, 227, 212))
    sheet.paste(b_s, (0, 0))
    sheet.paste(a_s, (0, b_s.height + 16))
    sheet.save(SCRATCH / "side_faces_match_compare.png")
    print("Saved:", out_path, "and", SCRATCH / "side_faces_match_compare.png")


if __name__ == "__main__":
    main()
