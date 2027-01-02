"""Render crisp v0.300 proof sheets directly from the compiled Mirudhula OTF/TTF fonts."""
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
REG_OTF = DIST / "Mirudhula-Regular.otf"
REG_TTF = DIST / "Mirudhula-Regular.ttf"
ALT_OTF = DIST / "MirudhulaAlt-Regular.otf"

LIGS = {"LL": "L_L", "MM": "M_M", "FF": "F_F", "SS": "S_S", "EE": "E_E", "OO": "O_O", "TT": "T_T", "PP": "P_P"}
PUA = {k: chr(0xE000 + i) for i, k in enumerate(LIGS)}


def shape_text(s: str) -> str:
    for k, v in PUA.items():
        s = s.replace(k, v)
    return s


def make_tmp_shaped(src: Path, dst: Path):
    f = TTFont(str(src))
    cmap = f["cmap"].getcmap(3, 1).cmap
    for i, gn in enumerate(LIGS.values()):
        cmap[0xE000 + i] = gn
    f.save(str(dst))


def main():
    t_reg_otf = Path("/tmp/m_reg.otf")
    t_reg_ttf = Path("/tmp/m_reg.ttf")
    t_alt_otf = Path("/tmp/m_alt.otf")
    make_tmp_shaped(REG_OTF, t_reg_otf)
    make_tmp_shaped(REG_TTF, t_reg_ttf)
    make_tmp_shaped(ALT_OTF, t_alt_otf)

    # 1. Charcoal / Gold OTF proof
    img = Image.new("RGB", (1920, 1280), (28, 28, 30))
    d = ImageDraw.Draw(img)
    gold = (206, 168, 88)
    d.text((70, 55), "MIRUDHULA", font=ImageFont.truetype(str(t_reg_otf), 210), fill=gold)
    d.text((70, 330), shape_text("MOON  BALL  OFF  PRESS"), font=ImageFont.truetype(str(t_reg_otf), 130), fill=gold)
    d.text((70, 540), "MIRUDHULA  SHAHI", font=ImageFont.truetype(str(t_alt_otf), 132), fill=gold)
    d.text((70, 760), "ABCDEFGHIJKLM", font=ImageFont.truetype(str(t_reg_otf), 108), fill=gold)
    d.text((70, 915), "NOPQRSTUVWXYZ", font=ImageFont.truetype(str(t_reg_otf), 108), fill=gold)
    d.text((70, 1080), shape_text("LL  MM  FF  SS  EE  OO  TT  PP"), font=ImageFont.truetype(str(t_reg_otf), 86), fill=gold)
    img.save(DIST / "proof_otf_charcoal_gold.png")

    # 2. Parchment TTF proof (Regular vs Alt Mirudhula)
    img2 = Image.new("RGB", (1920, 1200), (235, 227, 212))
    d2 = ImageDraw.Draw(img2)
    ink = (66, 64, 62)
    d2.text((70, 55), "MIRUDHULA", font=ImageFont.truetype(str(t_reg_ttf), 210), fill=ink)
    d2.text((70, 330), "MIRUDHULA", font=ImageFont.truetype(str(t_alt_otf), 210), fill=ink)
    d2.text((70, 625), shape_text("HAMMOCK  COFFEE  SWEET  LETTER"), font=ImageFont.truetype(str(t_reg_ttf), 96), fill=ink)
    d2.text((70, 805), "ABCDEFGHIJKLM", font=ImageFont.truetype(str(t_reg_ttf), 108), fill=ink)
    d2.text((70, 965), "NOPQRSTUVWXYZ", font=ImageFont.truetype(str(t_reg_ttf), 108), fill=ink)
    img2.save(DIST / "proof_ttf_parchment.png")

    # 3. Uniform A-Z poster
    W, H = 1800, 2150
    bg = (235, 227, 212)
    img3 = Image.new("RGB", (W, H), bg)
    d3 = ImageDraw.Draw(img3)
    f_uni = ImageFont.truetype(str(REG_OTF), 255)
    for row, y in zip(["ABCDE", "FGHIJ", "KLMNO", "PQRST", "UVWXYZ"], [120, 500, 880, 1260, 1640]):
        bbs = [f_uni.getbbox(ch) for ch in row]
        ws = [b[2] - b[0] for b in bbs]
        gap = min((W - 140 - sum(ws)) // (len(row) - 1), 95)
        x = (W - (sum(ws) + gap * (len(row) - 1))) // 2
        for ch, b, cw in zip(row, bbs, ws):
            d3.text((x - b[0], y), ch, font=f_uni, fill=ink)
            x += cw + gap
    img3.save(DIST / "proof_az_uniform.png")

    # 4. Alternates & Ligatures proof
    img4 = Image.new("RGB", (1920, 1220), bg)
    d4 = ImageDraw.Draw(img4)
    f_lbl = ImageFont.load_default()
    f_alt = ImageFont.truetype(str(ALT_OTF), 195)
    f_lig = ImageFont.truetype(str(t_reg_otf), 195)
    d4.text((70, 32), "MIRUDHULA ALTERNATES (ss01 / salt / Alt Edition):  E  T  A  O  I   /   N  S  H  R  D", fill=(110, 102, 92), font=f_lbl)
    x = 70
    for ch in "ETAOI":
        d4.text((x, 68), ch, font=f_alt, fill=ink)
        x += int(f_alt.getlength(ch)) + 78
    x = 70
    for ch in "NSHRD":
        d4.text((x, 300), ch, font=f_alt, fill=ink)
        x += int(f_alt.getlength(ch)) + 78
    d4.line([(70, 565), (1850, 565)], fill=(180, 170, 155), width=2)
    d4.text((70, 590), "MIRUDHULA DOUBLE-LETTER LIGATURES (liga / dlig):  LL  MM  FF  SS   /   EE  OO  TT  PP", fill=(110, 102, 92), font=f_lbl)
    x = 70
    for i in range(4):
        ch = chr(0xE000 + i)
        d4.text((x, 632), ch, font=f_lig, fill=ink)
        x += int(f_lig.getlength(ch)) + 68
    x = 70
    for i in range(4, 8):
        ch = chr(0xE000 + i)
        d4.text((x, 900), ch, font=f_lig, fill=ink)
        x += int(f_lig.getlength(ch)) + 68
    img4.save(DIST / "proof_alternates_ligatures.png")

    # 5. Punctuation & Symbol proof
    img5 = Image.new("RGB", (1920, 1080), bg)
    d5 = ImageDraw.Draw(img5)
    f_p = ImageFont.truetype(str(REG_OTF), 155)
    d5.text((70, 35), "MIRUDHULA v0.430 — FIGURATIVE & MAURYAN/BENGALI PUNCTUATION", fill=(110, 102, 92), font=f_lbl)
    d5.text((70, 80), "MIRUDHULA!", font=ImageFont.truetype(str(ALT_OTF), 175), fill=ink)
    d5.text((70, 315), "(CHOLA & MAURYA)", font=ImageFont.truetype(str(REG_OTF), 125), fill=ink)
    d5.text((70, 520), "‘SHAHI’ — “₹” * YES?", font=ImageFont.truetype(str(REG_OTF), 118), fill=ink)
    d5.text((70, 745), ".  ,  :  ;  '  \"  !  ?  -  —  /  (  )  &  *  ₹", font=ImageFont.truetype(str(REG_OTF), 108), fill=ink)
    img5.save(DIST / "proof_punctuation.png")

    for p in (t_reg_otf, t_reg_ttf, t_alt_otf):
        p.unlink(missing_ok=True)
    print("All 5 Mirudhula v0.430 proof sheets rendered!")


if __name__ == "__main__":
    main()
