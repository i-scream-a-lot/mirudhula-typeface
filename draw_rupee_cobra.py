"""Generate a museum-grade Madhubani cutout King Cobra Rupee (₹) glyph
at high resolution (clean uniform knockout lines matching punct_quest.png,
punct_amp.png, and punct_slash.png) obeying classical U+20B9 proportions.

Uses arc-length-resampled smooth spline centerlines, smooth C1 width profiles,
and masked interior cutout layers so zero lines ever leak, step, or overlap.
"""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
SCRATCH = Path(
    "/Users/radhasriram/.gemini/antigravity/brain/"
    "809a7bb7-bebe-427b-890c-0ecee5ce43bd/scratch"
)

# Design canvas: 600 x 800 logical units rendered at 4x supersampling (2400 x 3200)
W, H = 600, 800
SS = 4
BLK = (44, 42, 40, 255)      # flat dark charcoal silhouette matching Mirudhula glyphs
BG = (238, 238, 238, 255)    # clean neutral light ground for potrace
WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)


def spt(x: float, y: float) -> tuple[float, float]:
    return (x * SS, y * SS)


def eval_cubic(p0, p1, p2, p3, n=120):
    pts = []
    for i in range(n):
        t = i / (n - 1)
        mt = 1.0 - t
        pts.append((
            mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
            mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1],
        ))
    return pts


def eval_quad(p0, p1, p2, n=60):
    pts = []
    for i in range(n):
        t = i / (n - 1)
        mt = 1.0 - t
        pts.append((
            mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
            mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
        ))
    return pts


def resample_arclen(pts, step=2.0):
    """Resample polyline uniformly by arc length so scales & ribs stay perfectly even."""
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    total = cum[-1]
    n_out = max(2, int(round(total / step)) + 1)
    out = []
    j = 0
    for k in range(n_out):
        s = (total * k) / (n_out - 1)
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        d = cum[j + 1] - cum[j]
        t = (s - cum[j]) / d if d > 1e-9 else 0.0
        out.append((
            pts[j][0] + (pts[j + 1][0] - pts[j][0]) * t,
            pts[j][1] + (pts[j + 1][1] - pts[j][1]) * t,
        ))
    return out, total


def tangents_normals(curve):
    n = len(curve)
    ts, ns = [], []
    for i, (x, y) in enumerate(curve):
        a = curve[max(0, i - 2)]
        b = curve[min(n - 1, i + 2)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        tx, ty = dx / ln, dy / ln
        ts.append((tx, ty))
        ns.append((-ty, tx))
    return ts, ns


def smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def draw_stroke(draw: ImageDraw.ImageDraw, pts, width: float, fill=WHITE):
    if len(pts) < 2:
        return
    sp = [spt(x, y) for x, y in pts]
    sw = max(2, int(round(width * SS)))
    draw.line(sp, fill=fill, width=sw, joint="curve")
    r = sw * 0.5
    for x, y in (sp[0], sp[-1]):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def draw_dot(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, fill=WHITE):
    draw.ellipse([spt(x - r, y - r), spt(x + r, y + r)], fill=fill)


def draw_ring(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, width: float, fill=WHITE):
    draw.ellipse([spt(x - r, y - r), spt(x + r, y + r)], outline=fill, width=max(2, int(round(width * SS))))


def build_royal_arrow(y_mid: float, x_left: float, x_right: float, shaft_h: float = 32.0, vane_h: float = 24.0) -> tuple[Image.Image, Image.Image]:
    """Return (silhouette_mask_L, cutout_mask_L) for a crisp horizontal royal arrow."""
    sil = Image.new("L", (W * SS, H * SS), 0)
    cut = Image.new("L", (W * SS, H * SS), 0)
    ds = ImageDraw.Draw(sil)
    dc = ImageDraw.Draw(cut)

    half = shaft_h * 0.5
    head_len = 96.0
    collar_x = x_right - head_len - 18.0

    # 5 bold crisp angled fletching vanes top & bottom
    n_vanes = 5
    vane_w = 15.0
    vane_gap = 7.0
    for sign in (-1, 1):
        for i in range(n_vanes):
            bx = x_left + 16.0 + i * (vane_w + vane_gap)
            tx = bx - 18.0
            y0 = y_mid + sign * (half - 1.5)
            y1 = y_mid + sign * (half + vane_h)
            ds.polygon([spt(bx, y0), spt(bx + vane_w, y0), spt(tx + vane_w, y1), spt(tx, y1)], fill=255)

    # Shaft bar with crisp tail nock
    ds.rectangle([spt(x_left + 8.0, y_mid - half), spt(collar_x, y_mid + half)], fill=255)
    dc.polygon([
        spt(x_left + 7.0, y_mid - half + 1.0),
        spt(x_left + 21.0, y_mid),
        spt(x_left + 7.0, y_mid + half - 1.0),
    ], fill=255)

    # Crisp double rail + chevron Madhubani shaft inlay (matches punct_slash.png!)
    inner_l = x_left + 28.0
    inner_r = collar_x - 10.0
    ih = half - 5.5
    draw_stroke(dc, [(inner_l, y_mid - ih), (inner_r, y_mid - ih)], 3.8, 255)
    draw_stroke(dc, [(inner_l, y_mid + ih), (inner_r, y_mid + ih)], 3.8, 255)
    draw_stroke(dc, [(inner_l, y_mid - ih), (inner_l, y_mid + ih)], 3.6, 255)
    draw_stroke(dc, [(inner_r, y_mid - ih), (inner_r, y_mid + ih)], 3.6, 255)
    cx = inner_l + 9.0
    while cx + 12.0 < inner_r - 2.0:
        draw_stroke(dc, [(cx, y_mid - ih + 1.5), (cx + 9.0, y_mid), (cx, y_mid + ih - 1.5)], 3.4, 255)
        cx += 21.0

    # Single bold sculpted lotus ferrule collar
    ds.rounded_rectangle(
        [spt(collar_x + 4.0, y_mid - half - 9.0), spt(collar_x + 17.0, y_mid + half + 9.0)],
        radius=5 * SS, fill=255,
    )
    draw_stroke(dc, [(collar_x + 10.5, y_mid - half - 4.0), (collar_x + 10.5, y_mid + half + 4.0)], 3.2, 255)

    # Leaf-bladed lotus arrowhead
    hx0 = collar_x + 22.0
    head_pts = (
        eval_quad((hx0, y_mid - 13.0), (hx0 + 24.0, y_mid - 35.0), (x_right, y_mid), 36)
        + list(reversed(eval_quad((hx0, y_mid + 13.0), (hx0 + 24.0, y_mid + 35.0), (x_right, y_mid), 36)))
    )
    ds.polygon([spt(x, y) for x, y in head_pts], fill=255)
    # Concentric leaf rib knockout
    in_t = eval_quad((hx0 + 11.0, y_mid - 5.0), (hx0 + 28.0, y_mid - 19.0), (x_right - 16.0, y_mid), 26)
    in_b = list(reversed(eval_quad((hx0 + 11.0, y_mid + 5.0), (hx0 + 28.0, y_mid + 19.0), (x_right - 16.0, y_mid), 26)))
    draw_stroke(dc, in_t + in_b, 3.8, 255)
    draw_stroke(dc, [(hx0 + 10.0, y_mid), (x_right - 17.0, y_mid)], 3.4, 255)

    return sil, cut


def draw_king_cobra_rupee() -> Image.Image:
    # ── 1) Layer 1: Arrows (top bar y=56, middle bar y=248) ──────────────────
    # Top bar sits slightly lower & fuses seamlessly into the Cobra's crown/brow + hood neck
    # so the silhouette reads as ONE solid welded ₹ glyph (zero gap!).
    top_y = 56.0
    mid_y = 248.0
    top_sil, top_cut = build_royal_arrow(y_mid=top_y, x_left=18.0, x_right=578.0, shaft_h=34.0, vane_h=22.0)
    mid_sil, mid_cut = build_royal_arrow(y_mid=mid_y, x_left=18.0, x_right=556.0, shaft_h=33.0, vane_h=22.0)

    # ── 2) Layer 2: Smooth C1 King Cobra Spine obeying exact ₹ proportions ───
    # Hood starts RIGHT INSIDE the top arrow (y=72) so the curved र arch fuses solidly
    # into the shirorekha bar with zero air gap and zero bump poking above y=39!
    c_hood = eval_cubic((256.0, 82.0), (400.0, 82.0), (426.0, 214.0), (370.0, 332.0), 100)
    c_belly = eval_cubic((370.0, 332.0), (318.0, 438.0), (194.0, 466.0), (94.0, 472.0), 90)
    # Tight crisp hair-pin bend rounded cleanly at Devanagari ₹ knee!
    c_diag = eval_cubic((94.0, 472.0), (170.0, 530.0), (324.0, 650.0), (464.0, 756.0), 110)
    c_tail = eval_cubic((464.0, 756.0), (496.0, 778.0), (522.0, 756.0), (506.0, 734.0), 40)

    # Combine smoothly & resample by arc length (2px spacing)
    raw_upper = c_hood + c_belly[1:]
    raw_lower = c_diag + c_tail[1:]
    upper, len_u = resample_arclen(raw_upper, step=2.0)
    lower, len_l = resample_arclen(raw_lower, step=2.0)
    tu, nu = tangents_normals(upper)
    tl, nl = tangents_normals(lower)

    # Smooth continuous C1 width functions (NO steps or notches!)
    def upper_widths(f: float) -> tuple[float, float]:
        # wl = INNER (concave/left), wr = OUTER (convex/right hood!)
        # Flared majestic cobra hood peaks smoothly around f=0.22..0.34,
        # beefed up ~16% to match the visual ink weight of ? and &!
        hood_bell = math.exp(-((f - 0.25) / 0.20) ** 2)
        wr = 38.0 + 38.0 * hood_bell - 2.0 * smoothstep(0.65, 1.0, f)
        wl = 34.0 + 18.0 * hood_bell - 1.0 * smoothstep(0.65, 1.0, f)
        return wl, wr

    def lower_widths(f: float) -> tuple[float, float]:
        # Bold tapered torso slicing straight down-right into a delicate whip tail
        wl = 36.0 * (1.0 - 0.56 * smoothstep(0.0, 0.84, f)) * (1.0 - 0.84 * smoothstep(0.84, 1.0, f))
        wr = 36.0 * (1.0 - 0.56 * smoothstep(0.0, 0.84, f)) * (1.0 - 0.84 * smoothstep(0.84, 1.0, f))
        wl = max(wl, 2.6)
        wr = max(wr, 2.6)
        return wl, wr

    def tube_poly(curve, norms, wfunc):
        n = len(curve)
        left, right = [], []
        for i, ((x, y), (nx, ny)) in enumerate(zip(curve, norms)):
            wl, wr = wfunc(i / (n - 1))
            left.append(spt(x + nx * wl, y + ny * wl))
            right.append(spt(x - nx * wr, y - ny * wr))
        return left + list(reversed(right))

    # Build cobra silhouette + white clearance halo (so middle arrow weaves behind cobra!)
    cobra_sil = Image.new("L", (W * SS, H * SS), 0)
    cobra_halo = Image.new("L", (W * SS, H * SS), 0)
    cobra_cut = Image.new("L", (W * SS, H * SS), 0)
    dcs = ImageDraw.Draw(cobra_sil)
    dch = ImageDraw.Draw(cobra_halo)
    dcc = ImageDraw.Draw(cobra_cut)

    # Halo polygons (12px white buffer around cobra so middle arrow stops crisply!)
    halo_u = tube_poly(upper, nu, lambda f: (upper_widths(f)[0] + 12.0, upper_widths(f)[1] + 12.0))
    halo_l = tube_poly(lower, nl, lambda f: (lower_widths(f)[0] + 12.0, lower_widths(f)[1] + 12.0))
    dch.polygon(halo_u, fill=255)
    dch.polygon(halo_l, fill=255)
    dch.ellipse([spt(48, 430), spt(136, 514)], fill=255)

    # Sleek royal hooded King Cobra HEAD facing LEFT, FUSED directly up into the top arrow!
    # Crown welds flush into bottom of top arrow shaft (y=56..73); eye, brow, jaw & tongue sit
    # cleanly below y=73 and right of the top arrow's bottom feather vanes!
    head_poly = [
        (308.0, 56.0), (218.0, 56.0), (190.0, 72.0), (156.0, 96.0),   # flat crown fused flush into arrow!
        (134.0, 118.0), (139.0, 134.0), (168.0, 136.0), (200.0, 130.0), # crisp upper snout
        (184.0, 145.0), (156.0, 157.0), (143.0, 169.0), (168.0, 176.0), # fierce open lower jaw!
        (218.0, 169.0), (272.0, 156.0), (318.0, 124.0),                 # muscular throat joins hood!
    ]
    lower_head_halo = [(156.0, 96.0), (134.0, 118.0), (139.0, 134.0), (168.0, 136.0),
                       (184.0, 145.0), (156.0, 157.0), (143.0, 169.0), (168.0, 176.0),
                       (218.0, 169.0), (272.0, 156.0)]
    draw_stroke(dch, lower_head_halo, 20.0, 255)

    # Solid cobra silhouette: upper hood/belly + rounded ₹ knee coil + straight tapered diagonal tail + head!
    dcs.polygon(tube_poly(upper, nu, upper_widths), fill=255)
    dcs.polygon(tube_poly(lower, nl, lower_widths), fill=255)
    dcs.ellipse([spt(58, 438), spt(130, 508)], fill=255)
    dcs.polygon([spt(x, y) for x, y in head_poly], fill=255)
    # Welded smooth neck fillet bridging head straight into flared upper hood curve!
    dcs.polygon([spt(218, 56), spt(334, 56), spt(356, 116), spt(254, 158)], fill=255)

    # Whisking forked King Cobra tongue in crisp open space LEFT of mouth (y=134..166)
    t_stem = eval_quad((164.0, 146.0), (122.0, 144.0), (88.0, 146.0), 26)
    t_up = eval_quad((90.0, 146.0), (72.0, 136.0), (56.0, 128.0), 18)
    t_dn = eval_quad((90.0, 146.0), (72.0, 157.0), (56.0, 166.0), 18)
    draw_stroke(dcs, t_stem, 6.2, 255)
    draw_stroke(dcs, t_up, 4.6, 255)
    draw_stroke(dcs, t_dn, 4.6, 255)

    # ── 3) Crisp Madhubani KNOCKOUT details inside cobra_cut (auto-clipped!) ─
    # 3a. Head anatomy: fangs, classic Mithila almond eye, fierce brow, royal headplates!
    dcc.polygon([spt(157, 134), spt(167, 134), spt(159, 150)], fill=255)
    dcc.polygon([spt(177, 133), spt(184, 133), spt(180, 144)], fill=255)
    dcc.polygon([spt(156, 160), spt(164, 157), spt(160, 150)], fill=255)

    eye_t = eval_quad((176.0, 108.0), (198.0, 94.0), (220.0, 106.0), 22)
    eye_b = list(reversed(eval_quad((176.0, 108.0), (198.0, 120.0), (220.0, 106.0), 22)))
    dcc.polygon([spt(x, y) for x, y in (eye_t + eye_b)], fill=255)
    draw_dot(dcc, 197.0, 107.0, 7.6, 0)         # dark pupil (zero out white)
    draw_dot(dcc, 193.5, 104.0, 2.3, 255)       # crisp white life glint
    draw_stroke(dcc, eval_quad((166, 101), (198, 84), (232, 94), 20), 4.2, 255)    # fierce brow
    draw_dot(dcc, 150.0, 119.0, 3.0, 255)       # nostril
    draw_stroke(dcc, eval_quad((194, 83), (232, 80), (272, 85), 18), 3.6, 255)     # crown plate seam right under arrow!
    draw_stroke(dcc, eval_quad((234, 103), (252, 123), (242, 156), 18), 3.6, 255)  # cheek jaw curve
    draw_stroke(dcc, eval_quad((166, 168), (204, 167), (248, 155), 18), 3.2, 255)  # chin band

    # 3b. Upper Cobra inner/outer contour border & ventral belly divider
    u_in, u_out, u_div = [], [], []
    for i in range(4, len(upper) - 4):
        f = i / (len(upper) - 1)
        x, y = upper[i]
        nx, ny = nu[i]
        wl, wr = upper_widths(f)
        u_in.append((x + nx * (wl - 6.5), y + ny * (wl - 6.5)))
        u_out.append((x - nx * (wr - 6.5), y - ny * (wr - 6.5)))
        u_div.append((x + nx * (wl * 0.22), y + ny * (wl * 0.22)))
    draw_stroke(dcc, u_in, 4.0, 255)
    draw_stroke(dcc, u_out, 4.0, 255)
    draw_stroke(dcc, u_div, 3.6, 255)

    # Ventral belly plate ribs on UPPER curve
    for i in range(10, len(upper) - 10, 9):
        f = i / (len(upper) - 1)
        x, y = upper[i]
        nx, ny = nu[i]
        wl, _ = upper_widths(f)
        draw_stroke(dcc, [(x + nx * (wl * 0.22), y + ny * (wl * 0.22)),
                          (x + nx * (wl - 6.5), y + ny * (wl - 6.5))], 3.5, 255)

    # 3c. Iconic FLARED HOOD *SPECTACLE* / NAGA OCELLUS & lotus crest!
    # Centered smoothly inside the dorsal hood bulge (around f=0.25 of upper curve!)
    idx_h = int(len(upper) * 0.25)
    hx, hy = upper[idx_h]
    hnx, hny = nu[idx_h]
    htx, hty = tu[idx_h]
    scx, scy = hx - hnx * 31.0, hy - hny * 31.0
    # Twin spectacle rings aligned along hood tangent
    for sgn in (-1, 1):
        ox = scx + htx * (sgn * 20.0)
        oy = scy + hty * (sgn * 20.0)
        draw_ring(dcc, ox, oy, 14.5, 4.0, 255)
        draw_dot(dcc, ox, oy, 5.6, 255)
    # Ornate connecting Madhubani U-arch / tilak collar hugging spectacle rings
    p_a = (scx - htx * 34.0 - hnx * 4.0, scy - hty * 34.0 - hny * 4.0)
    p_b = (scx + hnx * 24.0, scy + hny * 24.0)
    p_c = (scx + htx * 34.0 - hnx * 4.0, scy + hty * 34.0 - hny * 4.0)
    draw_stroke(dcc, eval_quad(p_a, p_b, p_c, 28), 3.6, 255)
    # Scalloped lotus border dots crowning the outer flared hood rim!
    for i in range(int(len(upper) * 0.08), int(len(upper) * 0.44), 9):
        f = i / (len(upper) - 1)
        x, y = upper[i]
        nx, ny = nu[i]
        _, wr = upper_widths(f)
        draw_dot(dcc, x - nx * (wr - 15.0), y - ny * (wr - 15.0), 3.4, 255)

    # 3d. Ornate Madhubani chevron-collar band separating flared hood from torso scales!
    idx_col = int(len(upper) * 0.47)
    cx_, cy_ = upper[idx_col]
    cnx, cny = nu[idx_col]
    ctx, cty = tu[idx_col]
    wl_c, wr_c = upper_widths(0.47)
    for off in (-9.0, 9.0):
        bx, by = cx_ + ctx * off, cy_ + cty * off
        draw_stroke(dcc, [(bx + cnx * (wl_c * 0.22), by + cny * (wl_c * 0.22)),
                          (bx - cnx * (wr_c - 6.5), by - cny * (wr_c - 6.5))], 3.6, 255)
    # Tiny zigzag teeth inside the collar band
    span_c = wl_c * 0.22 + wr_c - 6.5
    n_zig = 4
    zpts = []
    for k in range(n_zig * 2 + 1):
        u_pos = -(wr_c - 6.5) + (span_c * k) / (n_zig * 2)
        side = -6.5 if k % 2 == 0 else 6.5
        zpts.append((cx_ + cnx * u_pos + ctx * side, cy_ + cny * u_pos + cty * side))
    draw_stroke(dcc, zpts, 3.0, 255)

    # 3e. Clean staggered imbricated COBRA SCALES along mid-body (f=0.52..0.94 of upper)!
    for row_k, i in enumerate(range(int(len(upper) * 0.53), len(upper) - 8, 12)):
        f = i / (len(upper) - 1)
        x, y = upper[i]
        nx, ny = nu[i]
        tx, ty = tu[i]
        wl, wr = upper_widths(f)
        p_in = wl * 0.22
        p_out = -(wr - 6.5)
        span = p_in - p_out
        n_sc = 2
        shift = 0.0 if (row_k % 2 == 0) else 0.16
        for r_i in range(n_sc):
            a_u = p_out + max(0.0, (r_i - shift)) * (span / n_sc)
            b_u = p_out + min(float(n_sc), (r_i + 1.0 - shift)) * (span / n_sc)
            if b_u - a_u < 10.0:
                continue
            mid_u = 0.5 * (a_u + b_u)
            pa = (x + nx * a_u, y + ny * a_u)
            pb = (x + nx * b_u, y + ny * b_u)
            pk = (x + nx * mid_u + tx * 15.0, y + ny * mid_u + ty * 15.0)
            draw_stroke(dcc, eval_quad(pa, pk, pb, 16), 3.6, 255)
            draw_dot(dcc, x + nx * mid_u + tx * 3.5, y + ny * mid_u + ty * 3.5, 2.5, 255)

    # 3f. Crisp Mithila lotus-eye rosette crowning the ₹ left knee coil!
    draw_dot(dcc, 94.0, 473.0, 20.0, 0)  # clear overlapping lines behind rosette!
    draw_ring(dcc, 94.0, 473.0, 17.5, 4.0, 255)
    draw_dot(dcc, 94.0, 473.0, 6.2, 255)

    # 3g. Lower diagonal torso & whip-tail: clean border + belly ribs + staggered diamond scales!
    l_in, l_out, l_div = [], [], []
    for i in range(10, len(lower) - 18):
        f = i / (len(lower) - 1)
        x, y = lower[i]
        nx, ny = nl[i]
        wl, wr = lower_widths(f)
        margin = 5.5 if f < 0.78 else 3.8
        l_in.append((x + nx * (wl - margin), y + ny * (wl - margin)))
        l_out.append((x - nx * (wr - margin), y - ny * (wr - margin)))
        if f < 0.80:
            l_div.append((x + nx * (wl * 0.14), y + ny * (wl * 0.14)))
    draw_stroke(dcc, l_in, 3.6, 255)
    draw_stroke(dcc, l_out, 3.6, 255)
    draw_stroke(dcc, l_div, 3.2, 255)

    # Belly plate ribs (outer-lower side of diagonal -> clean uniform bars!)
    for i in range(14, int(len(lower) * 0.78), 10):
        f = i / (len(lower) - 1)
        x, y = lower[i]
        nx, ny = nl[i]
        wl, _ = lower_widths(f)
        draw_stroke(dcc, [(x + nx * (wl * 0.14), y + ny * (wl * 0.14)),
                          (x + nx * (wl - 5.5), y + ny * (wl - 5.5))], 3.2, 255)

    # Staggered arched scales along the dorsal band of diagonal leg!
    for row_k, i in enumerate(range(16, int(len(lower) * 0.78), 12)):
        f = i / (len(lower) - 1)
        x, y = lower[i]
        nx, ny = nl[i]
        tx, ty = tl[i]
        wl, wr = lower_widths(f)
        p_in = wl * 0.14
        p_out = -(wr - 5.5)
        span = p_in - p_out
        if span >= 20.0:
            mid_u = 0.5 * (p_in + p_out)
            pa = (x + nx * p_out, y + ny * p_out)
            pb = (x + nx * p_in, y + ny * p_in)
            pk = (x + nx * mid_u + tx * 14.0, y + ny * mid_u + ty * 14.0)
            draw_stroke(dcc, eval_quad(pa, pk, pb, 16), 3.4, 255)
            draw_dot(dcc, x + nx * mid_u + tx * 3.0, y + ny * mid_u + ty * 3.0, 2.3, 255)

    # Tail bands along curling whip-tip
    for i in range(int(len(lower) * 0.80), len(lower) - 14, 9):
        f = i / (len(lower) - 1)
        x, y = lower[i]
        nx, ny = nl[i]
        wl, wr = lower_widths(f)
        draw_stroke(dcc, [(x + nx * (wl - 3.0), y + ny * (wl - 3.0)),
                          (x - nx * (wr - 3.0), y - ny * (wr - 3.0))], 3.0, 255)

    # ── 4) Composite all layers strictly clipped to each silhouette mask! ────
    # Order: (bottom) middle arrow -> white halo cutout -> cobra body -> top arrow!
    # So the middle arrow cleanly passes BEHIND the cobra hood, and the top arrow
    # forms a razor-straight unbroken shirorekha bar!
    mid_ink = np.maximum(np.array(mid_sil, dtype=np.int16) - np.array(mid_cut, dtype=np.int16), 0)
    halo_arr = np.array(cobra_halo, dtype=np.int16)
    cobra_ink = np.maximum(np.array(cobra_sil, dtype=np.int16) - np.array(cobra_cut, dtype=np.int16), 0)
    cobra_sil_arr = np.array(cobra_sil, dtype=np.int16)
    top_ink = np.maximum(np.array(top_sil, dtype=np.int16) - np.array(top_cut, dtype=np.int16), 0)

    # Clip cobra silhouette strictly below the flat top edge of the top arrow (y >= 39)
    # so zero rounded hood hump ever pokes above the razor-flat shirorekha bar!
    yy_w, xx_w = np.ogrid[:H * SS, :W * SS]
    cobra_sil_arr = np.where(yy_w >= int(39 * SS), cobra_sil_arr, 0)

    # Punch white halo through middle arrow only (where cobra crosses in front)
    comp = np.where(halo_arr > 127, 0, mid_ink)
    # Paint cobra over its silhouette (replacing whatever was behind it cleanly!)
    comp = np.where(cobra_sil_arr > 127, cobra_ink, comp)
    # Paint top arrow cleanly along the top shirorekha, fusing solidly into the cobra's
    # crown/neck with zero stray white bottom-rail slit across the weld!
    top_sil_arr = np.array(top_sil, dtype=np.int16)
    comp = np.where(top_sil_arr > 127, top_ink, comp)
    in_weld = (yy_w >= int(66 * SS)) & (yy_w <= int(76 * SS)) & (xx_w >= int(204 * SS)) & (xx_w <= int(358 * SS))
    comp = np.where(in_weld & (top_sil_arr > 127) & (cobra_sil_arr > 127), 255, comp)

    # Map ink alpha [0..255] between BG (238) and BLK (44)
    a = comp.astype(np.float32) / 255.0
    rgb = np.zeros((H * SS, W * SS, 3), dtype=np.uint8)
    for c in range(3):
        rgb[:, :, c] = np.clip(BG[c] * (1.0 - a) + BLK[c] * a, 0, 255).astype(np.uint8)

    final_full = Image.fromarray(rgb, mode="RGB").resize((1200, 1600), Image.Resampling.LANCZOS)
    arr = np.array(final_full)
    mask = arr.mean(axis=2) < 220
    ys, xs = np.where(mask)
    pad = 16
    x0, x1 = max(0, int(xs.min()) - pad), min(1200, int(xs.max()) + pad + 1)
    y0, y1 = max(0, int(ys.min()) - pad), min(1600, int(ys.max()) + pad + 1)
    cropped = final_full.crop((x0, y0, x1, y1))

    target_h = 800
    target_w = int(round(cropped.width * (target_h / cropped.height)))
    high = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)
    high.save(SCRATCH / "rupee_cobra_preview.png")

    # Side-by-side comparison vs old rupee, punct_quest, punct_amp, AND small-size readability check
    old_r = Image.open(ROOT / "glyphs_png/punct_rupee.png").convert("RGB")
    q_im = Image.open(ROOT / "glyphs_png/punct_quest.png").convert("RGB")
    a_im = Image.open(ROOT / "glyphs_png/punct_amp.png").convert("RGB")

    ch = 440
    def fit_h(img, h):
        return img.resize((int(round(img.width * h / img.height)), h), Image.Resampling.LANCZOS)

    panels = [fit_h(old_r, ch), fit_h(high, ch), fit_h(q_im, ch), fit_h(a_im, ch)]
    sheet_w = sum(p.width for p in panels) + 120
    sheet = Image.new("RGB", (sheet_w, ch + 140), (235, 227, 212))
    cx = 24
    for p in panels:
        sheet.paste(p, (cx, 24))
        cx += p.width + 24
    sx = 32
    for sz in (96, 64, 42, 28):
        mini = fit_h(high, sz)
        sheet.paste(mini, (sx, ch + 36 + (96 - sz) // 2))
        sx += mini.width + 32
    sheet.save(SCRATCH / "rupee_cobra_compare.png")
    print(f"Saved v2 preview {high.size} -> {SCRATCH / 'rupee_cobra_preview.png'}")


if __name__ == "__main__":
    draw_king_cobra_rupee()
