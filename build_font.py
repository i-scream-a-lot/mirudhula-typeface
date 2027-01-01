"""Compile all 44 SVG glyphs (26 base + 10 alternates + 8 double-letter ligatures)
into Mirudhula v0.300 (TTF, OTF, WOFF2) — both Regular and Alt editions —
with real OpenType GSUB tables (salt, ss01, liga, dlig).
"""
import xml.etree.ElementTree as ET
from pathlib import Path
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

ROOT = Path(__file__).parent
SVG_DIR = ROOT / "glyphs_svg"
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)

UPM = 1000
CAP_HEIGHT = 800
ASCENDER = 850
DESCENDER = -100
SPACE_WIDTH = 340

BASE_LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
ALT_LETTERS = ["A", "D", "E", "H", "I", "N", "O", "R", "S", "T"]
LIG_PAIRS = [
    ("L", "L", "L_L"),
    ("M", "M", "M_M"),
    ("F", "F", "F_F"),
    ("S", "S", "S_S"),
    ("E", "E", "E_E"),
    ("O", "O", "O_O"),
    ("T", "T", "T_T"),
    ("P", "P", "P_P"),
]
LIG_NAMES = [x[2] for x in LIG_PAIRS]

# 16 core punctuation & symbol glyphs: (glyph_name, unicode_codepoints, target_h, y_bottom, lsb, rsb)
PUNCT_SPECS = [
    ("punct_period",    [0x2E],                         190,    0, 30, 30),
    ("punct_comma",     [0x2C],                         310, -100, 28, 28),
    ("punct_colon",     [0x3A],                         560,    0, 34, 34),
    ("punct_semicolon", [0x3B],                         660, -100, 32, 32),
    ("punct_apos",      [0x27, 0x2018, 0x2019],         280,  520, 24, 24),
    ("punct_quote",     [0x22, 0x201C, 0x201D],         280,  520, 24, 24),
    ("punct_excl",      [0x21],                         800,    0, 34, 34),
    ("punct_quest",     [0x3F],                         800,    0, 28, 28),
    ("punct_hyphen",    [0x2D],                         105,  345, 28, 28),
    ("punct_emdash",    [0x2013, 0x2014],               145,  325, 26, 26),
    ("punct_slash",     [0x2F],                         840,  -20, 20, 20),
    ("punct_lparen",    [0x28],                         880,  -40, 30, 20),
    ("punct_rparen",    [0x29],                         880,  -40, 20, 30),
    ("punct_amp",       [0x26],                         800,    0, 28, 28),
    ("punct_ast",       [0x2A],                         480,  320, 24, 24),
    ("punct_rupee",     [0x20B9],                       800,    0, 26, 26),
]
PUNCT_NAMES = [x[0] for x in PUNCT_SPECS]
PUNCT_BY_NAME = {x[0]: x for x in PUNCT_SPECS}

# Subtle optical height tweaks so bodies/baselines align with flat-topped letters
TARGET_HEIGHT = {
    "M_M": 830,  # feather plumes rise slightly above guard caps
}

SIDEBEARINGS = {
    "I": (42, 42),
    "I.alt": (40, 40),
    "G": (22, 22),
    "O": (22, 22),
    "O.alt": (22, 22),
    "Q": (22, 16),
    "W": (18, 18),
    "T": (18, 18),
    "T.alt": (18, 18),
    "Y": (16, 16),
    "O_O": (20, 20),
    "M_M": (20, 20),
}
DEFAULT_SB = (26, 26)
NS = {"svg": "http://www.w3.org/2000/svg"}


def load_svg_recording(svg_path: Path):
    tree = ET.parse(svg_path)
    root = tree.getroot()
    rec = RecordingPen()
    for p in root.findall(".//svg:path", NS):
        d = p.attrib.get("d", "")
        if d.strip():
            parse_path(d, rec)
    return rec


def prepare_all_glyphs():
    names = BASE_LETTERS + [f"{ch}.alt" for ch in ALT_LETTERS] + LIG_NAMES + PUNCT_NAMES
    glyphs = {}
    for name in names:
        rec = load_svg_recording(SVG_DIR / f"{name}.svg")
        bp = BoundsPen(None)
        rec.replay(bp)
        x0, y0, x1, y1 = bp.bounds
        raw_h = y1 - y0
        if name in PUNCT_BY_NAME:
            _, _, th, y_bot, lsb, rsb = PUNCT_BY_NAME[name]
        else:
            th = TARGET_HEIGHT.get(name, CAP_HEIGHT)
            y_bot = 0
            lsb, rsb = SIDEBEARINGS.get(name, DEFAULT_SB)
        scale = th / raw_h
        tx = (scale, 0, 0, scale, -x0 * scale + lsb, -y0 * scale + y_bot)

        norm_rec = RecordingPen()
        rec.replay(TransformPen(norm_rec, tx))

        ap = AreaPen(None)
        norm_rec.replay(ap)
        if ap.value < 0:
            fixed = RecordingPen()
            norm_rec.replay(ReverseContourPen(fixed))
            norm_rec = fixed
            ap = AreaPen(None)
            norm_rec.replay(ap)

        bp2 = BoundsPen(None)
        norm_rec.replay(bp2)
        fx0, fy0, fx1, fy1 = bp2.bounds
        adv = int(round(fx1 + rsb))
        print(f"  {name:6s}: {fx1-fx0:4.0f}x{fy1-fy0:3.0f}  adv={adv:4d}  area={ap.value:.0f}")
        glyphs[name] = {"rec": norm_rec, "advance": adv, "lsb": int(round(fx0))}
    return glyphs


def make_fea_text():
    alt_subs = "\n".join(f"  sub {ch} by {ch}.alt;" for ch in ALT_LETTERS)
    salt_subs = "\n".join(f"  sub {ch} from [{ch}.alt];" for ch in ALT_LETTERS)
    lig_subs = "\n".join(f"  sub {a} {b} by {g};" for a, b, g in LIG_PAIRS)
    return f"""languagesystem DFLT dflt;
languagesystem latn dflt;

lookup double_ligs {{
{lig_subs}
}} double_ligs;

feature liga {{
  lookup double_ligs;
}} liga;

feature dlig {{
  lookup double_ligs;
}} dlig;

feature salt {{
{salt_subs}
}} salt;

feature ss01 {{
{alt_subs}
}} ss01;
"""


def make_cmap():
    cmap = {0x20: "space"}
    for ch in BASE_LETTERS:
        cmap[ord(ch)] = ch
        cmap[ord(ch.lower())] = ch
    for gname, cps, *_ in PUNCT_SPECS:
        for cp in cps:
            cmap[cp] = gname
    return cmap


def make_name_table(family, style, ps_name, desc):
    return {
        "familyName": family,
        "styleName": style,
        "uniqueFontIdentifier": f"0.410;MRDL;{ps_name}",
        "fullName": f"{family} {style}",
        "psName": ps_name,
        "version": "Version 0.410",
        "designer": "Mirudhula Typeface Project",
        "description": desc,
        "licenseDescription": "Draft v0.410 — license selection pending before final public release.",
    }


def remap_for_edition(glyphs, swap_alts=False):
    out = dict(glyphs)
    if swap_alts:
        for ch in ALT_LETTERS:
            alt_name = f"{ch}.alt"
            out[ch], out[alt_name] = glyphs[alt_name], glyphs[ch]
    return out


def compile_family(glyphs, family, ps_name, desc, swap_alts=False):
    gmap = remap_for_edition(glyphs, swap_alts=swap_alts)
    glyph_order = [".notdef", "space"] + BASE_LETTERS + [f"{ch}.alt" for ch in ALT_LETTERS] + LIG_NAMES + PUNCT_NAMES
    fea = make_fea_text()

    # --- TTF ---
    ttf_path = DIST / f"{ps_name}.ttf"
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(make_cmap())

    tt_glyphs, metrics = {}, {}
    pen = TTGlyphPen(None)
    pen.moveTo((60, 0)); pen.lineTo((60, 720)); pen.lineTo((440, 720)); pen.lineTo((440, 0)); pen.closePath()
    pen.moveTo((110, 50)); pen.lineTo((390, 50)); pen.lineTo((390, 670)); pen.lineTo((110, 670)); pen.closePath()
    tt_glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (500, 60)

    tt_glyphs["space"] = TTGlyphPen(None).glyph()
    metrics["space"] = (SPACE_WIDTH, 0)

    for name in glyph_order[2:]:
        d = gmap[name]
        gpen = TTGlyphPen(None)
        d["rec"].replay(Cu2QuPen(gpen, max_err=1.5, reverse_direction=True))
        tt_glyphs[name] = gpen.glyph()
        metrics[name] = (d["advance"], d["lsb"])

    fb.setupGlyf(tt_glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENDER, descent=DESCENDER)
    fb.setupNameTable(make_name_table(family, "Regular", ps_name, desc))
    fb.setupOS2(
        sTypoAscender=ASCENDER,
        sTypoDescender=DESCENDER,
        sTypoLineGap=60,
        usWinAscent=ASCENDER,
        usWinDescent=abs(DESCENDER),
        sxHeight=CAP_HEIGHT,
        sCapHeight=CAP_HEIGHT,
        fsSelection=0x0040,  # REGULAR
        fsType=0,            # Installable embedding
    )
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, fea)
    fb.save(str(ttf_path))

    # --- OTF (CFF) ---
    otf_path = DIST / f"{ps_name}.otf"
    fb2 = FontBuilder(UPM, isTTF=False)
    fb2.setupGlyphOrder(glyph_order)
    fb2.setupCharacterMap(make_cmap())

    cs, metrics2 = {}, {}
    p2 = T2CharStringPen(500, None)
    p2.moveTo((60, 0)); p2.lineTo((440, 0)); p2.lineTo((440, 720)); p2.lineTo((60, 720)); p2.closePath()
    p2.moveTo((110, 50)); p2.lineTo((110, 670)); p2.lineTo((390, 670)); p2.lineTo((390, 50)); p2.closePath()
    cs[".notdef"] = p2.getCharString()
    metrics2[".notdef"] = (500, 60)

    cs["space"] = T2CharStringPen(SPACE_WIDTH, None).getCharString()
    metrics2["space"] = (SPACE_WIDTH, 0)

    for name in glyph_order[2:]:
        d = gmap[name]
        cpen = T2CharStringPen(d["advance"], None)
        d["rec"].replay(cpen)
        cs[name] = cpen.getCharString()
        metrics2[name] = (d["advance"], d["lsb"])

    fb2.setupCFF(
        psName=ps_name,
        fontInfo={"FullName": f"{family} Regular", "FamilyName": family, "Weight": "Regular"},
        charStringsDict=cs,
        privateDict={},
    )
    fb2.setupHorizontalMetrics(metrics2)
    fb2.setupHorizontalHeader(ascent=ASCENDER, descent=DESCENDER)
    fb2.setupNameTable(make_name_table(family, "Regular", ps_name, desc))
    fb2.setupOS2(
        sTypoAscender=ASCENDER,
        sTypoDescender=DESCENDER,
        sTypoLineGap=60,
        usWinAscent=ASCENDER,
        usWinDescent=abs(DESCENDER),
        sxHeight=CAP_HEIGHT,
        sCapHeight=CAP_HEIGHT,
        fsSelection=0x0040,  # REGULAR
        fsType=0,            # Installable embedding
    )
    fb2.setupPost()
    addOpenTypeFeaturesFromString(fb2.font, fea)
    fb2.save(str(otf_path))

    # --- WOFF2 ---
    woff2_path = DIST / f"{ps_name}.woff2"
    wf = TTFont(str(ttf_path))
    wf.flavor = "woff2"
    wf.save(str(woff2_path))

    print(f"Built {ps_name}: TTF={ttf_path.stat().st_size:,}B, OTF={otf_path.stat().st_size:,}B, WOFF2={woff2_path.stat().st_size:,}B")


def main():
    print("Normalizing 60 SVG glyphs (26 base + 10 alt + 8 ligatures + 16 punctuation)...")
    glyphs = prepare_all_glyphs()

    compile_family(
        glyphs,
        family="Mirudhula",
        ps_name="Mirudhula-Regular",
        desc="Mirudhula — a Madhubani-style display typeface inspired by a mid-18th century (1750s) classical Indian royal court, with 10 stylistic alternates (ss01/salt) and 8 double-letter ligatures (liga/dlig).",
        swap_alts=False,
    )
    compile_family(
        glyphs,
        family="Mirudhula Alt",
        ps_name="MirudhulaAlt-Regular",
        desc="Alternate-default edition of Mirudhula where E, T, A, O, I, N, S, H, R, D default to their alternate royal court figures (ss01 restores the original A-Z forms).",
        swap_alts=True,
    )


if __name__ == "__main__":
    main()
