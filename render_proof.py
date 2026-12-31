"""Render specimen proof images directly from the compiled TTF and OTF fonts."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
TTF = DIST / "DarbarMadhubaniDraft-Regular.ttf"
OTF = DIST / "DarbarMadhubaniDraft-Regular.otf"

def render_proof(font_path: Path, out_path: Path, bg, fg, title):
    W, H = 1800, 1280
    img = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(img)

    f_big = ImageFont.truetype(str(font_path), 240)
    f_med = ImageFont.truetype(str(font_path), 145)
    f_sm = ImageFont.truetype(str(font_path), 108)

    # Row 1: DARBAR
    draw.text((80, 70), "DARBAR", font=f_big, fill=fg)
    # Row 2: SHAHI RAJPUT
    draw.text((80, 355), "SHAHI CHOLA", font=f_med, fill=fg)
    # Row 3: full A-M
    draw.text((80, 560), "ABCDEFGHIJKLM", font=f_sm, fill=fg)
    # Row 4: full N-Z
    draw.text((80, 715), "NOPQRSTUVWXYZ", font=f_sm, fill=fg)
    # Row 5: lowercase typing test
    draw.text((80, 910), "peshwa  ahom  sikh", font=f_sm, fill=fg)
    # Row 6: subtle baseline guide line under row 6 test word
    y_text = 1070
    draw.text((80, y_text), "VIJAYANAGARA", font=f_sm, fill=fg)

    img.save(out_path)
    print(f"Rendered {title} -> {out_path}")

render_proof(TTF, DIST / "proof_ttf_parchment.png", (235, 227, 212), (66, 64, 62), "TTF parchment")
render_proof(OTF, DIST / "proof_otf_charcoal_gold.png", (28, 28, 30), (206, 168, 88), "OTF charcoal gold")
