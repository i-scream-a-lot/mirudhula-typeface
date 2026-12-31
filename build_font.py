"""Compile potrace SVG glyphs (A-Z) into real TTF, OTF, and WOFF2 font files."""
import xml.etree.ElementTree as ET
from pathlib import Path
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

FAMILY = "Darbar Madhubani Draft"
STYLE = "Regular"
PS_NAME = "DarbarMadhubaniDraft-Regular"
UPM = 1000
CAP_HEIGHT = 800
ASCENDER = 840
DESCENDER = -100
SPACE_WIDTH = 340

# Custom subtle sidebearings for visual balance
SIDEBEARINGS = {
    "I": (42, 42),
    "G": (22, 22),
    "O": (22, 22),
    "Q": (22, 16),
    "W": (18, 18),
    "T": (18, 18),
    "Y": (16, 16),
}
DEFAULT_SB = (26, 26)

LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
NS = {"svg": "http://www.w3.org/2000/svg"}


def load_svg_recording(svg_path: Path):
    """Parse all <path d="..."> from a potrace SVG into a Y-up RecordingPen."""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    rec = RecordingPen()
    for p in root.findall(".//svg:path", NS):
        d = p.attrib.get("d", "")
        if d.strip():
            parse_path(d, rec)
    return rec


def prepare_glyph_data():
    """Normalize every glyph to baseline=0, height=CAP_HEIGHT, left=LSB."""
    glyphs = {}
    for letter in LETTERS:
        rec = load_svg_recording(SVG_DIR / f"{letter}.svg")
        # Measure raw Y-up bounds
        bp = BoundsPen(None)
        rec.replay(bp)
        x0, y0, x1, y1 = bp.bounds
        raw_w = x1 - x0
        raw_h = y1 - y0
        scale = CAP_HEIGHT / raw_h

        lsb, rsb = SIDEBEARINGS.get(letter, DEFAULT_SB)
        # Transform: shift (x0, y0)->(0,0), scale uniformly, shift x by lsb
        tx = (scale, 0, 0, scale, -x0 * scale + lsb, -y0 * scale)

        # Measure signed area after transform to verify CCW outer winding (area > 0 in Y-up)
        norm_rec = RecordingPen()
        tpen = TransformPen(norm_rec, tx)
        rec.replay(tpen)

        ap = AreaPen(None)
        norm_rec.replay(ap)
        if ap.value < 0:
            # Flip so outer contour is CCW (positive area) for CFF baseline
            fixed = RecordingPen()
            norm_rec.replay(ReverseContourPen(fixed))
            norm_rec = fixed
            ap = AreaPen(None)
            norm_rec.replay(ap)

        bp2 = BoundsPen(None)
        norm_rec.replay(bp2)
        fx0, fy0, fx1, fy1 = bp2.bounds
        adv = int(round(fx1 + rsb))
        n_contours = sum(1 for op, _ in norm_rec.value if op == "moveTo")
        n_ops = len(norm_rec.value)
        print(f"  {letter}: size={fx1-fx0:.0f}x{fy1-fy0:.0f}, adv={adv}, contours={n_contours}, ops={n_ops}, area={ap.value:.0f}")
        glyphs[letter] = {"rec": norm_rec, "advance": adv, "lsb": int(round(fx0))}
    return glyphs


def make_name_table():
    return {
        "familyName": FAMILY,
        "styleName": STYLE,
        "uniqueFontIdentifier": f"0.100;DRBR;{PS_NAME}",
        "fullName": f"{FAMILY} {STYLE}",
        "psName": PS_NAME,
        "version": "Version 0.100",
        "designer": "Darbar Madhubani Typeface Prototype",
        "description": "Draft Madhubani-style display typeface inspired by a mid-18th century (1750s) classical Indian darbar.",
        "licenseDescription": "Draft prototype for personal testing and review.",
    }


def build_cmap():
    cmap = {0x20: "space"}
    for letter in LETTERS:
        cmap[ord(letter)] = letter
        cmap[ord(letter.lower())] = letter  # Map lowercase to caps so normal typing works
    return cmap


def build_ttf(glyphs, out_path: Path):
    glyph_order = [".notdef", "space"] + LETTERS
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(build_cmap())

    tt_glyphs = {}
    metrics = {}

    # Simple hollow rectangle .notdef
    pen = TTGlyphPen(None)
    pen.moveTo((60, 0))
    pen.lineTo((60, 720))
    pen.lineTo((440, 720))
    pen.lineTo((440, 0))
    pen.closePath()
    pen.moveTo((110, 50))
    pen.lineTo((390, 50))
    pen.lineTo((390, 670))
    pen.lineTo((110, 670))
    pen.closePath()
    tt_glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (500, 60)

    # Empty space glyph
    tt_glyphs["space"] = TTGlyphPen(None).glyph()
    metrics["space"] = (SPACE_WIDTH, 0)

    for letter in LETTERS:
        data = glyphs[letter]
        gpen = TTGlyphPen(None)
        # TrueType uses CW outer (negative area) -> reverse CCW baseline, then convert cubic to quadratic
        qpen = Cu2QuPen(gpen, max_err=1.5, reverse_direction=True)
        data["rec"].replay(qpen)
        tt_glyphs[letter] = gpen.glyph()
        metrics[letter] = (data["advance"], data["lsb"])

    fb.setupGlyf(tt_glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENDER, descent=DESCENDER)
    fb.setupNameTable(make_name_table())
    fb.setupOS2(
        sTypoAscender=ASCENDER,
        sTypoDescender=DESCENDER,
        sTypoLineGap=60,
        usWinAscent=ASCENDER,
        usWinDescent=abs(DESCENDER),
        sxHeight=CAP_HEIGHT,
        sCapHeight=CAP_HEIGHT,
    )
    fb.setupPost()
    fb.save(str(out_path))
    print(f"Saved TTF: {out_path} ({out_path.stat().st_size:,} bytes)")


def build_otf(glyphs, out_path: Path):
    glyph_order = [".notdef", "space"] + LETTERS
    fb = FontBuilder(UPM, isTTF=False)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(build_cmap())

    charstrings = {}
    metrics = {}

    pen = T2CharStringPen(500, None)
    pen.moveTo((60, 0))
    pen.lineTo((440, 0))
    pen.lineTo((440, 720))
    pen.lineTo((60, 720))
    pen.closePath()
    pen.moveTo((110, 50))
    pen.lineTo((110, 670))
    pen.lineTo((390, 670))
    pen.lineTo((390, 50))
    pen.closePath()
    charstrings[".notdef"] = pen.getCharString()
    metrics[".notdef"] = (500, 60)

    sp = T2CharStringPen(SPACE_WIDTH, None)
    charstrings["space"] = sp.getCharString()
    metrics["space"] = (SPACE_WIDTH, 0)

    for letter in LETTERS:
        data = glyphs[letter]
        # CFF uses CCW outer (positive area) -> replay directly
        cpen = T2CharStringPen(data["advance"], None)
        data["rec"].replay(cpen)
        charstrings[letter] = cpen.getCharString()
        metrics[letter] = (data["advance"], data["lsb"])

    fb.setupCFF(
        psName=PS_NAME,
        fontInfo={"FullName": f"{FAMILY} {STYLE}", "FamilyName": FAMILY, "Weight": STYLE},
        charStringsDict=charstrings,
        privateDict={},
    )
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENDER, descent=DESCENDER)
    fb.setupNameTable(make_name_table())
    fb.setupOS2(
        sTypoAscender=ASCENDER,
        sTypoDescender=DESCENDER,
        sTypoLineGap=60,
        usWinAscent=ASCENDER,
        usWinDescent=abs(DESCENDER),
        sxHeight=CAP_HEIGHT,
        sCapHeight=CAP_HEIGHT,
    )
    fb.setupPost()
    fb.save(str(out_path))
    print(f"Saved OTF: {out_path} ({out_path.stat().st_size:,} bytes)")


def build_woff2(ttf_path: Path, woff2_path: Path):
    font = TTFont(str(ttf_path))
    font.flavor = "woff2"
    font.save(str(woff2_path))
    print(f"Saved WOFF2: {woff2_path} ({woff2_path.stat().st_size:,} bytes)")


def main():
    print("Preparing glyphs from SVG...")
    glyphs = prepare_glyph_data()
    ttf_path = DIST / f"{PS_NAME}.ttf"
    otf_path = DIST / f"{PS_NAME}.otf"
    woff2_path = DIST / f"{PS_NAME}.woff2"
    build_ttf(glyphs, ttf_path)
    build_otf(glyphs, otf_path)
    build_woff2(ttf_path, woff2_path)


if __name__ == "__main__":
    main()
