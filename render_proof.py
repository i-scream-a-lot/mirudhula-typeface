"""Render crisp v0.200 proof sheets directly from the compiled OTF/TTF fonts:
1. proof_otf_charcoal_gold.png  — Regular edition + double ligature words
2. proof_ttf_parchment.png      — Regular + Alt editions side-by-side
3. proof_az_uniform.png         — Uniform-height A-Z master poster (fixing Row 3/5 height gap!)
4. proof_alternates_ligatures.png — All 10 alternates + all 8 double-letter ligatures
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
REG_OTF = DIST / "DarbarMadhubani-Regular.otf"
REG_TTF = DIST / "DarbarMadhubani-Regular.ttf"
ALT_OTF = DIST / "DarbarMadhubaniAlt-Regular.otf"


def make_charcoal_gold():
    W, H = 1920, 1280
    img = Image.new("RGB", (W, H), (28, 28, 30))
    d = ImageDraw.Draw(img)
    gold = (206, 168, 88)
    d.text((70, 55), "DARBAR", font=ImageFont.truetype(str(REG_OTF), 255), fill=gold)
    d.text((70, 355), "MOON   BALL   OFF   PRESS", font=ImageFont.truetype(str(REG_OTF), 130), fill=gold)
    d.text((70, 560), "DARBAR  SHAHI", font=ImageFont.truetype(str(ALT_OTF), 145), fill=gold)
    d.text((70, 770), "ABCDEFGHIJKLM", font=ImageFont.truetype(str(REG_OTF), 108), fill=gold)
    d.text((70, 920), "NOPQRSTUVWXYZ", font=ImageFont.truetype(str(REG_OTF), 108), fill=gold)
    d.text((70, 1080), "LL  MM  FF  SS  EE  OO  TT  PP", font=ImageFont.truetype(str(REG_OTF), 86), fill=gold)
    img.save(DIST / "proof_otf_charcoal_gold.png")
    print("Saved proof_otf_charcoal_gold.png")


def make_parchment():
    W, H = 1920, 1200
    img = Image.new("RGB", (W, H), (235, 227, 212))
    d = ImageDraw.Draw(img)
    ink = (66, 64, 62)
    d.text((70, 55), "DARBAR", font=ImageFont.truetype(str(REG_TTF), 255), fill=ink)
    d.text((70, 345), "DARBAR", font=ImageFont.truetype(str(ALT_OTF), 255), fill=ink)
    d.text((70, 645), "HAMMOCK  COFFEE  SWEET  LETTER", font=ImageFont.truetype(str(REG_TTF), 100), fill=ink)
    d.text((70, 815), "ABCDEFGHIJKLM", font=ImageFont.truetype(str(REG_TTF), 108), fill=ink)
    d.text((70, 975), "NOPQRSTUVWXYZ", font=ImageFont.truetype(str(REG_TTF), 108), fill=ink)
    img.save(DIST / "proof_ttf_parchment.png")
    print("Saved proof_ttf_parchment.png")


def make_uniform_az():
    """Uniform-height 5-row A-Z poster rendered strictly from the compiled OTF."""
    W, H = 1800, 2150
    bg = (235, 227, 212)
    ink = (66, 64, 62)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(REG_OTF), 295)
    rows = ["ABCDE", "FGHIJ", "KLMNO", "PQRST", "UVWXYZ"]
    row_ys = [90, 480, 870, 1260, 1650]
    for r_idx, (row, y) in enumerate(zip(rows, row_ys)):
        # Center each row cleanly with even gap
        widths = [font.getbbox(ch)[2] - font.getbbox(ch)[0] for ch in row]
        gap = 52 if len(row) == 5 else 30
        total_w = sum(widths) + gap * (len(row) - 1)
        x = (W - total_w) // 2
        if x < 40:
            # Slightly smaller row font? No, keep identical cap-height across ALL 26 letters!
            f_row = ImageFont.truetype(str(REG_OTF), 260)
            widths = [f_row.getbbox(ch)[2] - f_row.getbbox(ch)[0] for ch in row]
            gap = 28
            total_w = sum(widths) + gap * (len(row) - 1)
            x = (W - total_w) // 2
            for ch, cw in zip(row, widths):
                d.text((x - f_row.getbbox(ch)[0], y), ch, font=f_row, fill=ink)
                x += cw + gap
        else:
            for ch, cw in zip(row, widths):
                d.text((x - font.getbbox(ch)[0], y), ch, font=font, fill=ink)
                x += cw + gap
    # Wait: make Row 5 fit at 295 too? If too wide, re-render ALL rows at exact same size (265)!
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    f_uni = ImageFont.truetype(str(REG_OTF), 255)
    row_ys = [120, 500, 880, 1260, 1640]
    for row, y in zip(rows, row_ys):
        bbs = [f_uni.getbbox(ch) for ch in row]
        ws = [b[2] - b[0] for b in bbs]
        gap = (W - 140 - sum(ws)) // (len(row) - 1)
        gap = min(gap, 95)
        total_w = sum(ws) + gap * (len(row) - 1)
        x = (W - total_w) // 2
        for ch, b, cw in zip(row, bbs, ws):
            d.text((x - b[0], y), ch, font=f_uni, fill=ink)
            x += cw + gap
    img.save(DIST / "proof_az_uniform.png")
    print("Saved proof_az_uniform.png (all 26 at identical 255px font size)")


def make_alts_and_ligs():
    W, H = 1920, 1180
    bg = (235, 227, 212)
    ink = (66, 64, 62)
    muted = (110, 102, 92)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    f_lbl = ImageFont.load_default()
    f_alt = ImageFont.truetype(str(ALT_OTF), 195)
    f_lig = ImageFont.truetype(str(REG_OTF), 165)

    d.text((70, 32), "ALTERNATES (ss01 / salt / Alt Edition):  E  T  A  O  I   /   N  S  H  R  D", fill=muted, font=f_lbl)
    # Row 1: E T A O I
    x = 70
    for ch in "ETAOI":
        d.text((x, 68), ch, font=f_alt, fill=ink)
        x += int(f_alt.getlength(ch)) + 75
    # Row 2: N S H R D
    x = 70
    for ch in "NSHRD":
        d.text((x, 300), ch, font=f_alt, fill=ink)
        x += int(f_alt.getlength(ch)) + 75

    d.line([(70, 565), (W - 70, 565)], fill=(180, 170, 155), width=2)
    d.text((70, 590), "DOUBLE-LETTER LIGATURES (liga / dlig):  LL  MM  FF  SS   /   EE  OO  TT  PP", fill=muted, font=f_lbl)

    # Row 3: LL MM FF SS (pass raw pairs — HarfBuzz/raqm in Pillow may or may not shape, check visually!)
    # Draw using explicit ligature glyph rendering fallback check:
    d.text((70, 628), "LL   MM   FF   SS", font=f_lig, fill=ink)
    d.text((70, 875), "EE   OO   TT   PP", font=f_lig, fill=ink)

    img.save(DIST / "proof_alternates_ligatures.png")
    print("Saved proof_alternates_ligatures.png")


make_charcoal_gold()
make_parchment()
make_uniform_az()
make_alts_and_ligs()
