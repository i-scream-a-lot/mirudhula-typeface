"""Build self-contained dist/specimen.html for Mirudhula v0.400:
  - Trimukha Asura-Oni brand logo (transparent PNG inline) + inline favicon
  - Sharp SVG Vector Mode (default ON) across all 60 glyphs (26 base + 10 alt + 8 lig + 16 punct)
  - Side-by-side Web Font (WOFF2) toggle
  - Live toggles for Alternates (ss01) & Double-Letter Ligatures (liga)
  - One-click Download SVG, Download PNG, and PNG (Transparent) export
"""
import base64
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).parent
SVG_DIR = ROOT / "glyphs_svg"
BRAND = ROOT / "brand"
DIST = ROOT / "dist"

CAP_HEIGHT = 800
TARGET_HEIGHT = {"M_M": 830}
SIDEBEARINGS = {
    "I": (42, 42), "I.alt": (40, 40),
    "G": (22, 22), "O": (22, 22), "O.alt": (22, 22),
    "Q": (22, 16), "W": (18, 18), "T": (18, 18), "T.alt": (18, 18),
    "Y": (16, 16), "O_O": (20, 20), "M_M": (20, 20),
}
DEFAULT_SB = (26, 26)

PUNCT_SPECS = [
    ("punct_period",    ".", 190,    0, 30, 30, "."),
    ("punct_comma",     ",", 310, -100, 28, 28, ","),
    ("punct_colon",     ":", 560,    0, 34, 34, ":"),
    ("punct_semicolon", ";", 660, -100, 32, 32, ";"),
    ("punct_apos",      "'", 280,  520, 24, 24, "'"),
    ("punct_quote",     '"', 280,  520, 24, 24, '"'),
    ("punct_excl",      "!", 800,    0, 34, 34, "!"),
    ("punct_quest",     "?", 800,    0, 28, 28, "?"),
    ("punct_hyphen",    "-", 105,  345, 28, 28, "-"),
    ("punct_emdash",    "—", 145,  325, 26, 26, "—"),
    ("punct_slash",     "/", 840,  -20, 20, 20, "/"),
    ("punct_lparen",    "(", 880,  -40, 30, 20, "("),
    ("punct_rparen",    ")", 880,  -40, 20, 30, ")"),
    ("punct_amp",       "&", 800,    0, 28, 28, "&"),
    ("punct_ast",       "*", 340,  460, 24, 24, "*"),
    ("punct_rupee",     "₹", 800,    0, 26, 26, "₹"),
]
PUNCT_BY_NAME = {p[0]: p for p in PUNCT_SPECS}
PUNCT_CHAR_MAP = {p[1]: p[0] for p in PUNCT_SPECS}
PUNCT_CHAR_MAP.update({"’": "punct_apos", "‘": "punct_apos", "“": "punct_quote", "”": "punct_quote", "–": "punct_emdash"})

NS = {"svg": "http://www.w3.org/2000/svg"}
BASE_LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
ALT_LETTERS = ["A", "D", "E", "H", "I", "N", "O", "R", "S", "T"]
LIG_NAMES = ["L_L", "M_M", "F_F", "S_S", "E_E", "O_O", "T_T", "P_P"]
ALL_NAMES = BASE_LETTERS + [f"{c}.alt" for c in ALT_LETTERS] + LIG_NAMES + [p[0] for p in PUNCT_SPECS]


def extract_glyph_svg(name: str):
    tree = ET.parse(SVG_DIR / f"{name}.svg")
    root = tree.getroot()
    ds = [p.attrib.get("d", "").strip() for p in root.findall(".//svg:path", NS)]
    ds = [d for d in ds if d]

    rec = RecordingPen()
    for d in ds:
        parse_path(d, rec)
    bp = BoundsPen(None)
    rec.replay(bp)
    x0, y0, x1, y1 = bp.bounds
    raw_h = y1 - y0
    if name in PUNCT_BY_NAME:
        _, _, th, y_bot, lsb, rsb, _ = PUNCT_BY_NAME[name]
    else:
        th = TARGET_HEIGHT.get(name, CAP_HEIGHT)
        y_bot = 0
        lsb, rsb = SIDEBEARINGS.get(name, DEFAULT_SB)
    scale = th / raw_h
    adv = round((x1 - x0) * scale + lsb + rsb, 2)
    joined_d = " ".join(re.sub(r"\s+", " ", d) for d in ds)

    # Y-up font coord -> Y-down SVG coord (baseline y=0 sits at fy=CAP_HEIGHT=800)
    e = round(lsb - x0 * scale, 4)
    f = round(CAP_HEIGHT - y_bot + y0 * scale, 4)
    s = round(scale, 6)
    return {"d": joined_d, "a": s, "e": e, "f": f, "w": adv, "th": th, "yb": y_bot}


print("Packing 60 SVG glyphs...")
glyph_data = {name: extract_glyph_svg(name) for name in ALL_NAMES}
glyph_json = json.dumps(glyph_data, separators=(",", ":"))
punct_map_json = json.dumps(PUNCT_CHAR_MAP, separators=(",", ":"))
punct_list_json = json.dumps([{"name": p[0], "char": p[1], "label": p[6]} for p in PUNCT_SPECS], separators=(",", ":"))
print(f"  Glyph JSON size: {len(glyph_json):,} bytes")

reg_b64 = base64.b64encode((DIST / "Mirudhula-Regular.woff2").read_bytes()).decode("ascii")
alt_b64 = base64.b64encode((DIST / "MirudhulaAlt-Regular.woff2").read_bytes()).decode("ascii")
logo_b64 = base64.b64encode((BRAND / "mirudhula_icon_256.png").read_bytes()).decode("ascii")
fav_b64 = base64.b64encode((BRAND / "mirudhula_favicon_64.png").read_bytes()).decode("ascii")

html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Mirudhula v0.400 — Sharp SVG &amp; Font Studio</title>
  <link rel="icon" type="image/png" href="data:image/png;base64,{fav_b64}">
  <style>
    @font-face {{
      font-family: "Mirudhula";
      src: url("data:font/woff2;base64,{reg_b64}") format("woff2");
      font-weight: 400; font-style: normal; font-display: block;
    }}
    @font-face {{
      font-family: "Mirudhula Alt";
      src: url("data:font/woff2;base64,{alt_b64}") format("woff2");
      font-weight: 400; font-style: normal; font-display: block;
    }}

    :root {{
      --bg: #9e3418;
      --fg: #e6ae44;
      --panel: rgba(255, 255, 255, 0.08);
      --border: rgba(255, 255, 255, 0.24);
      --active-bg: #e6ae44;
      --active-fg: #9e3418;
    }}

    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--fg);
      -webkit-font-smoothing: antialiased;
      font-synthesis: none;
      transition: background 0.2s, color 0.2s;
    }}

    .wrap {{
      max-width: 1320px;
      margin: 0 auto;
      padding: 24px 24px 64px;
    }}

    .hero {{
      display: flex;
      align-items: center;
      gap: 18px;
      margin-bottom: 18px;
    }}
    .brand-logo {{
      width: 78px;
      height: 78px;
      object-fit: contain;
      flex-shrink: 0;
    }}
    h1 {{ font-size: 22px; font-weight: 700; margin: 0 0 4px; letter-spacing: 0.01em; }}
    .sub {{ margin: 0; font-size: 13px; opacity: 0.86; line-height: 1.45; }}

    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px 14px;
      align-items: center;
      padding: 13px 16px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      margin-bottom: 12px;
    }}
    .controls label {{
      font-size: 12px; font-weight: 600;
      display: flex; align-items: center; gap: 7px;
    }}

    .text-input {{
      width: 100%;
      padding: 12px 14px;
      font-size: 16px;
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      background: var(--panel);
      color: var(--fg);
      border: 1px solid var(--border);
      border-radius: 8px;
      outline: none;
      margin-bottom: 16px;
      font-family: ui-monospace, SFMono-Regular, monospace;
    }}

    .btn {{
      border: 1px solid var(--border);
      padding: 6px 11px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      background: transparent;
      color: inherit;
    }}
    .btn.active {{
      background: var(--active-bg);
      color: var(--active-fg);
      border-color: var(--active-bg);
    }}
    .btn:hover {{ opacity: 0.9; }}

    .stage {{
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
      padding: 28px 12px;
      min-height: 220px;
      overflow-x: auto;
    }}

    #svgOutput svg {{
      display: block;
      max-width: 100%;
      height: auto;
      shape-rendering: geometricPrecision;
    }}

    #fontOutput {{
      display: none;
      font-family: "Mirudhula", serif;
      line-height: 1.25;
      word-break: break-word;
      text-rendering: geometricPrecision;
    }}

    .hint {{ margin: 10px 0 0; font-size: 12px; opacity: 0.8; }}

    .section-title {{
      font-size: 11px; font-weight: 700; text-transform: uppercase;
      letter-spacing: 0.09em; opacity: 0.78; margin: 30px 0 10px;
    }}

    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
      gap: 12px;
    }}
    .grid-wide {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
      gap: 12px;
    }}

    .card {{
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px 10px 10px;
      text-align: center;
      cursor: pointer;
      display: flex; flex-direction: column;
      align-items: center; justify-content: space-between;
    }}
    .card:hover {{ background: var(--panel); }}
    .card svg {{
      height: 112px;
      width: auto;
      max-width: 100%;
      shape-rendering: geometricPrecision;
    }}
    .card-label {{
      font-size: 11px; opacity: 0.78; margin-top: 8px;
      font-family: ui-monospace, monospace;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <img class="brand-logo" src="data:image/png;base64,{logo_b64}" alt="Mirudhula Trimukha Asura-Oni emblem">
      <div>
        <h1>Mirudhula (v0.400) — Sharp SVG Vector Studio</h1>
        <p class="sub"><strong>Mirudhula</strong> is a Madhubani-style display typeface inspired by a mid-18th century (1750s) classical Indian royal court, enriched with <strong>Mauryan</strong> and <strong>Bengali</strong> punctuation. <strong>60 custom glyphs</strong>: 26 base letters, 10 alternates, 8 double-letter ligatures, and 16 punctuation/symbol marks. Click any card below to append it, or export crisp <strong>SVG / High-Res PNG</strong>.</p>
      </div>
    </header>

    <div class="controls">
      <button id="toggleMode" class="btn active" type="button">Renderer: Sharp SVG</button>
      <button id="toggleAlt" class="btn active" type="button">Alternates (ss01): ON</button>
      <button id="toggleLig" class="btn active" type="button">Double Ligatures (liga): ON</button>
      <label>Size <input id="size" type="range" min="64" max="320" value="175"> <span id="sizeVal">175px</span></label>
      <label>Tracking <input id="track" type="range" min="-30" max="140" value="10"> <span id="trackVal">10</span></label>
      <button id="dlSvg" class="btn" type="button">Download SVG</button>
      <button id="dlPng" class="btn" type="button">Download PNG</button>
      <button id="dlPngTrans" class="btn" type="button">PNG (Transparent)</button>
    </div>

    <div class="controls">
      <span style="font-size:12px;font-weight:600;opacity:0.8;">Palette:</span>
      <button class="btn swatch" data-bg="#9e3418" data-fg="#e6ae44" data-dark="1">Terracotta / Ochre</button>
      <button class="btn swatch" data-bg="#ebe3d4" data-fg="#42403e" data-dark="0">Parchment</button>
      <button class="btn swatch" data-bg="#1c1c1e" data-fg="#d0a955" data-dark="1">Charcoal / Gold</button>
      <button class="btn swatch" data-bg="#0b1026" data-fg="#e8303b" data-dark="1">Navy / Crimson</button>
      <button class="btn swatch" data-bg="#0b1026" data-fg="#e3b12c" data-dark="1">Navy / Marigold</button>
    </div>

    <input id="textInput" class="text-input" type="text" value="MIRUDHULA!" placeholder="Type A-Z, spaces, or . , : ; ' &quot; ! ? - — / ( ) &amp; * ₹" aria-label="Text to render">

    <div class="stage">
      <div id="svgOutput"></div>
      <div id="fontOutput"></div>
    </div>
    <p class="hint">Tip: Toggle <strong>Renderer: Sharp SVG</strong> vs <strong>Web Font (WOFF2)</strong> to compare crisp inline vector paths against browser text stem-darkening. Use <strong>PNG (Transparent)</strong> for WhatsApp stickers or Instagram overlays.</p>

    <div class="section-title">16 Punctuation &amp; Symbol Marks — Mauryan &amp; Bengali Royal Court Heritage</div>
    <div id="punctGrid" class="grid"></div>

    <div class="section-title">10 Stylistic Alternates (ss01 / Alt Edition) — E T A O I N S H R D</div>
    <div id="altGrid" class="grid"></div>

    <div class="section-title">8 Double-Letter Ligatures (liga / dlig) — LL MM FF SS EE OO TT PP</div>
    <div id="ligGrid" class="grid-wide"></div>

    <div class="section-title">Complete Base Alphabet (A–Z)</div>
    <div id="baseGrid" class="grid"></div>
  </div>

  <script>
    const GLYPHS = {glyph_json};
    const PUNCT_MAP = {punct_map_json};
    const PUNCT_LIST = {punct_list_json};
    const ALT_SET = new Set(["A","D","E","H","I","N","O","R","S","T"]);
    const LIG_SET = new Set(["LL","MM","FF","SS","EE","OO","TT","PP"]);
    const SPACE_W = 340;
    const CAP_H = 800;
    const TOP_PAD = 70;
    const BOT_PAD = 120;

    let svgMode = true;
    let altOn = true;
    let ligOn = true;
    let curBg = "#9e3418";
    let curFg = "#e6ae44";
    let currentSvgString = "";
    let currentViewW = 1000;
    let currentViewH = 990;

    const input = document.getElementById("textInput");
    const svgOut = document.getElementById("svgOutput");
    const fontOut = document.getElementById("fontOutput");
    const sizeSlider = document.getElementById("size");
    const sizeVal = document.getElementById("sizeVal");
    const trackSlider = document.getElementById("track");
    const trackVal = document.getElementById("trackVal");
    const toggleMode = document.getElementById("toggleMode");
    const toggleAlt = document.getElementById("toggleAlt");
    const toggleLig = document.getElementById("toggleLig");

    function tokenize(text) {{
      const upper = text.toUpperCase();
      return upper.split("\\n").map(line => {{
        const tokens = [];
        let i = 0;
        while (i < line.length) {{
          const ch = line[i];
          if (ch === " ") {{
            tokens.push({{ type: "space" }});
            i += 1;
            continue;
          }}
          if (PUNCT_MAP[ch]) {{
            tokens.push({{ type: "glyph", name: PUNCT_MAP[ch] }});
            i += 1;
            continue;
          }}
          if (ligOn && i + 1 < line.length && LIG_SET.has(ch + line[i + 1])) {{
            tokens.push({{ type: "glyph", name: ch + "_" + line[i + 1] }});
            i += 2;
            continue;
          }}
          if (GLYPHS[ch]) {{
            tokens.push({{ type: "glyph", name: (altOn && ALT_SET.has(ch)) ? (ch + ".alt") : ch }});
          }}
          i += 1;
        }}
        return tokens;
      }});
    }}

    function buildWordSvg(text, fg, tracking, transparentBg, bgHex) {{
      const lines = tokenize(text);
      const lineStep = CAP_H + 220;
      const sidePad = 36;
      let maxW = 200;
      const parts = [];

      lines.forEach((tokens, li) => {{
        let x = sidePad;
        const yOff = TOP_PAD + li * lineStep;
        tokens.forEach((t, ti) => {{
          if (t.type === "space") {{ x += SPACE_W; return; }}
          const g = GLYPHS[t.name];
          if (!g) return;
          parts.push(`<g transform="translate(${{x.toFixed(2)}},${{yOff}}) matrix(${{g.a}},0,0,${{-g.a}},${{g.e}},${{g.f}})"><path d="${{g.d}}"/></g>`);
          x += g.w + (ti < tokens.length - 1 ? tracking : 0);
        }});
        if (x + sidePad > maxW) maxW = x + sidePad;
      }});

      const totalH = TOP_PAD + Math.max(1, lines.length) * CAP_H + Math.max(0, lines.length - 1) * 220 + BOT_PAD;
      currentViewW = Math.ceil(maxW);
      currentViewH = Math.ceil(totalH);
      const bgRect = transparentBg ? "" : `<rect width="100%" height="100%" fill="${{bgHex}}"/>`;
      return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${{currentViewW}} ${{currentViewH}}" width="${{currentViewW}}" height="${{currentViewH}}" shape-rendering="geometricPrecision">${{bgRect}}<g fill="${{fg}}" fill-rule="nonzero">${{parts.join("")}}</g></svg>`;
    }}

    function render() {{
      const text = input.value || "";
      const sz = parseInt(sizeSlider.value, 10);
      const trk = parseInt(trackSlider.value, 10);
      sizeVal.textContent = sz + "px";
      trackVal.textContent = trk;

      toggleMode.textContent = svgMode ? "Renderer: Sharp SVG" : "Renderer: Web Font (WOFF2)";
      toggleMode.classList.toggle("active", svgMode);
      toggleAlt.textContent = `Alternates (ss01): ${{altOn ? "ON" : "OFF"}}`;
      toggleAlt.classList.toggle("active", altOn);
      toggleLig.textContent = `Double Ligatures (liga): ${{ligOn ? "ON" : "OFF"}}`;
      toggleLig.classList.toggle("active", ligOn);

      currentSvgString = buildWordSvg(text, curFg, trk, true, curBg);

      if (svgMode) {{
        svgOut.style.display = "block";
        fontOut.style.display = "none";
        const displayH = Math.round(sz * (currentViewH / 1000));
        svgOut.innerHTML = currentSvgString.replace(
          `width="${{currentViewW}}" height="${{currentViewH}}"`,
          `style="height:${{displayH}}px;width:auto;max-width:100%;"`
        );
      }} else {{
        svgOut.style.display = "none";
        fontOut.style.display = "block";
        fontOut.style.fontSize = sz + "px";
        fontOut.style.letterSpacing = (trk / 1000).toFixed(3) + "em";
        fontOut.style.fontFeatureSettings = `"liga" ${{ligOn ? 1 : 0}}, "dlig" ${{ligOn ? 1 : 0}}, "ss01" ${{altOn ? 1 : 0}}`;
        fontOut.textContent = text;
      }}
    }}

    function makeCardSvg(name) {{
      const g = GLYPHS[name];
      const pad = 28;
      const vw = Math.ceil(g.w + pad);
      const top = Math.max(24, (g.yb + g.th) > CAP_H ? (g.yb + g.th - CAP_H + 24) : 24);
      const bot = Math.max(24, g.yb < 0 ? (-g.yb + 24) : 24);
      const vh = CAP_H + top + bot;
      return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${{vw}} ${{vh}}" shape-rendering="geometricPrecision"><g fill="currentColor" fill-rule="nonzero" transform="translate(${{pad/2}},${{top}}) matrix(${{g.a}},0,0,${{-g.a}},${{g.e}},${{g.f}})"><path d="${{g.d}}"/></g></svg>`;
    }}

    function populateGrids() {{
      const punctGrid = document.getElementById("punctGrid");
      PUNCT_LIST.forEach(p => {{
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = makeCardSvg(p.name) + `<div class="card-label">${{p.label}}</div>`;
        card.onclick = () => {{ input.value += p.char; render(); }};
        punctGrid.appendChild(card);
      }});

      const altGrid = document.getElementById("altGrid");
      ["E","T","A","O","I","N","S","H","R","D"].forEach(ch => {{
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = makeCardSvg(ch + ".alt") + `<div class="card-label">${{ch}}.alt (ss01)</div>`;
        card.onclick = () => {{ input.value += ch; render(); }};
        altGrid.appendChild(card);
      }});

      const ligGrid = document.getElementById("ligGrid");
      ["LL","MM","FF","SS","EE","OO","TT","PP"].forEach(pair => {{
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = makeCardSvg(pair[0] + "_" + pair[1]) + `<div class="card-label">${{pair}} (liga/dlig)</div>`;
        card.onclick = () => {{ input.value += pair; render(); }};
        ligGrid.appendChild(card);
      }});

      const baseGrid = document.getElementById("baseGrid");
      for (let c = 65; c <= 90; c++) {{
        const ch = String.fromCharCode(c);
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = makeCardSvg(ch) + `<div class="card-label">${{ch}} · U+00${{c.toString(16).toUpperCase()}}</div>`;
        card.onclick = () => {{ input.value += ch; render(); }};
        baseGrid.appendChild(card);
      }}
    }}

    function slugName() {{
      return (input.value || "mirudhula").trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 40) || "mirudhula";
    }}

    document.getElementById("dlSvg").addEventListener("click", () => {{
      const trk = parseInt(trackSlider.value, 10);
      const svg = buildWordSvg(input.value || "MIRUDHULA", curFg, trk, false, curBg);
      const blob = new Blob([svg], {{ type: "image/svg+xml;charset=utf-8" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `mirudhula-${{slugName()}}.svg`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1500);
    }});

    function exportPng(transparent) {{
      const trk = parseInt(trackSlider.value, 10);
      const svg = buildWordSvg(input.value || "MIRUDHULA", curFg, trk, transparent, curBg);
      const targetW = 2400;
      const scale = targetW / currentViewW;
      const cw = Math.round(currentViewW * scale);
      const ch = Math.round(currentViewH * scale);
      const blob = new Blob([svg], {{ type: "image/svg+xml;charset=utf-8" }});
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => {{
        const canvas = document.createElement("canvas");
        canvas.width = cw; canvas.height = ch;
        const ctx = canvas.getContext("2d");
        if (!transparent) {{ ctx.fillStyle = curBg; ctx.fillRect(0, 0, cw, ch); }}
        ctx.drawImage(img, 0, 0, cw, ch);
        URL.revokeObjectURL(url);
        canvas.toBlob(b => {{
          const a = document.createElement("a");
          a.href = URL.createObjectURL(b);
          a.download = `mirudhula-${{slugName()}}${{transparent ? "-transparent" : ""}}.png`;
          a.click();
          setTimeout(() => URL.revokeObjectURL(a.href), 1500);
        }}, "image/png");
      }};
      img.src = url;
    }}

    document.getElementById("dlPng").addEventListener("click", () => exportPng(false));
    document.getElementById("dlPngTrans").addEventListener("click", () => exportPng(true));

    input.addEventListener("input", render);
    sizeSlider.addEventListener("input", render);
    trackSlider.addEventListener("input", render);
    toggleMode.addEventListener("click", () => {{ svgMode = !svgMode; render(); }});
    toggleAlt.addEventListener("click", () => {{ altOn = !altOn; render(); }});
    toggleLig.addEventListener("click", () => {{ ligOn = !ligOn; render(); }});

    document.querySelectorAll(".swatch").forEach(btn => {{
      btn.addEventListener("click", () => {{
        curBg = btn.dataset.bg;
        curFg = btn.dataset.fg;
        const dark = btn.dataset.dark === "1";
        document.documentElement.style.setProperty("--bg", curBg);
        document.documentElement.style.setProperty("--fg", curFg);
        document.documentElement.style.setProperty("--active-bg", curFg);
        document.documentElement.style.setProperty("--active-fg", curBg);
        document.documentElement.style.setProperty("--panel", dark ? "rgba(255,255,255,0.08)" : "rgba(255,255,255,0.58)");
        document.documentElement.style.setProperty("--border", dark ? "rgba(255,255,255,0.24)" : "rgba(66,64,62,0.22)");
        render();
      }});
    }});

    populateGrids();
    render();
  </script>
</body>
</html>
"""

out = DIST / "specimen.html"
out.write_text(html, encoding="utf-8")
print(f"Wrote Mirudhula v0.400 studio -> {out} ({out.stat().st_size:,} bytes)")
