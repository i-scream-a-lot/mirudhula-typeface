"""Inline both WOFF2 fonts as base64 data URIs inside dist/specimen.html so
it works offline when double-clicked directly via file:// (no HTTP server / CORS needed).
"""
import base64
from pathlib import Path

ROOT = Path(__file__).parent
DIST = ROOT / "dist"

reg_b64 = base64.b64encode((DIST / "DarbarMadhubani-Regular.woff2").read_bytes()).decode("ascii")
alt_b64 = base64.b64encode((DIST / "DarbarMadhubaniAlt-Regular.woff2").read_bytes()).decode("ascii")

html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Darbar Madhubani v0.201 — Interactive Font Tester</title>
  <style>
    @font-face {{
      font-family: "Darbar Madhubani";
      src: url("data:font/woff2;base64,{reg_b64}") format("woff2");
      font-weight: 400;
      font-style: normal;
      font-display: block;
    }}

    @font-face {{
      font-family: "Darbar Madhubani Alt";
      src: url("data:font/woff2;base64,{alt_b64}") format("woff2");
      font-weight: 400;
      font-style: normal;
      font-display: block;
    }}

    :root {{
      --bg: #ebe3d4;
      --fg: #42403e;
      --panel: rgba(255, 255, 255, 0.58);
      --border: rgba(66, 64, 62, 0.22);
      --active-bg: #42403e;
      --active-fg: #ebe3d4;
    }}

    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--fg);
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
      font-synthesis: none;
      text-rendering: geometricPrecision;
      transition: background 0.2s, color 0.2s;
    }}

    .wrap {{
      max-width: 1260px;
      margin: 0 auto;
      padding: 28px 24px 64px;
    }}

    h1 {{ font-size: 20px; font-weight: 650; margin: 0 0 6px; }}
    .sub {{ margin: 0 0 18px; font-size: 13px; opacity: 0.78; }}
    .tip {{ margin: 10px 0 0; font-size: 12px; opacity: 0.72; }}

    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px 16px;
      align-items: center;
      padding: 14px 16px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      margin-bottom: 20px;
    }}

    .controls label {{
      font-size: 12px;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 7px;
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

    .specimen-box {{
      font-family: "Darbar Madhubani", serif;
      font-size: 185px;
      line-height: 1.25;
      letter-spacing: 0.02em;
      font-feature-settings: "liga" 1, "dlig" 1, "ss01" 0;
      padding: 28px 18px;
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
      min-height: 230px;
      outline: none;
      word-break: break-word;
    }}

    .section-title {{
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.09em;
      opacity: 0.7;
      margin: 32px 0 10px;
    }}

    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(156px, 1fr));
      gap: 12px;
    }}

    .grid-wide {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
      gap: 12px;
    }}

    .card {{
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px 8px 10px;
      text-align: center;
      cursor: pointer;
    }}

    .card:hover {{ background: var(--panel); }}

    .glyph {{
      font-family: "Darbar Madhubani", serif;
      font-size: 132px;
      line-height: 1.05;
    }}

    .glyph-alt {{
      font-family: "Darbar Madhubani Alt", serif;
      font-size: 132px;
      line-height: 1.05;
    }}

    .glyph-lig {{
      font-family: "Darbar Madhubani", serif;
      font-size: 118px;
      line-height: 1.08;
      font-feature-settings: "liga" 1, "dlig" 1;
    }}

    .card-label {{
      font-size: 11px;
      opacity: 0.72;
      margin-top: 6px;
      font-family: ui-monospace, monospace;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Darbar Madhubani (v0.201)</h1>
    <p class="sub">Self-contained tester (works offline via double-click, no server required). 44 custom glyphs with equalized interior cutout lines for crisp browser rendering: 26 base letters (<code>A–Z</code>), 10 stylistic alternates (<code>ss01</code>/<code>salt</code>), and 8 double-letter ligatures (<code>liga</code>/<code>dlig</code>). Click any card to append it.</p>

    <div class="controls">
      <label>Size <input id="size" type="range" min="64" max="280" value="185"> <span id="sizeVal">185px</span></label>
      <label>Tracking <input id="track" type="range" min="-0.04" max="0.20" step="0.01" value="0.02"> <span id="trackVal">0.02em</span></label>
      <button id="toggleAlt" class="btn" type="button">Alternates (ss01): OFF</button>
      <button id="toggleLig" class="btn active" type="button">Double Ligatures (liga): ON</button>
      <button class="btn swatch" data-bg="#ebe3d4" data-fg="#42403e" data-dark="0">Parchment</button>
      <button class="btn swatch" data-bg="#1c1c1e" data-fg="#d0a955" data-dark="1">Charcoal / Gold</button>
      <button class="btn swatch" data-bg="#0b1026" data-fg="#e8303b" data-dark="1">Navy / Crimson</button>
      <button class="btn swatch" data-bg="#9e3418" data-fg="#e6ae44" data-dark="1">Terracotta / Ochre</button>
      <button class="btn swatch" data-bg="#0b1026" data-fg="#e3b12c" data-dark="1">Navy / Marigold</button>
    </div>

    <div id="live" class="specimen-box" contenteditable="true" spellcheck="false">DARBAR MOON</div>
    <p class="tip">Tip: On macOS/Chrome, very fine cutout lines look sharpest on <strong>Parchment</strong> (dark-on-light) or at larger display sizes (200px+); bright-on-dark themes at medium browser sizes apply GPU stem-darkening. Desktop design apps (Figma, Illustrator, Photoshop) render all vector lines cleanly at every size.</p>

    <div class="section-title">10 Stylistic Alternates (ss01 / Alt Edition) — E T A O I N S H R D</div>
    <div id="altGrid" class="grid"></div>

    <div class="section-title">8 Double-Letter Ligatures (liga / dlig) — LL MM FF SS EE OO TT PP</div>
    <div id="ligGrid" class="grid-wide"></div>

    <div class="section-title">Complete Base Alphabet (A–Z)</div>
    <div id="baseGrid" class="grid"></div>
  </div>

  <script>
    const live = document.getElementById("live");
    const size = document.getElementById("size");
    const sizeVal = document.getElementById("sizeVal");
    const track = document.getElementById("track");
    const trackVal = document.getElementById("trackVal");
    const toggleAlt = document.getElementById("toggleAlt");
    const toggleLig = document.getElementById("toggleLig");

    let altOn = false;
    let ligOn = true;

    function applyFeatures() {{
      live.style.fontFeatureSettings = `"liga" ${{ligOn ? 1 : 0}}, "dlig" ${{ligOn ? 1 : 0}}, "ss01" ${{altOn ? 1 : 0}}`;
      toggleAlt.textContent = `Alternates (ss01): ${{altOn ? "ON" : "OFF"}}`;
      toggleAlt.classList.toggle("active", altOn);
      toggleLig.textContent = `Double Ligatures (liga): ${{ligOn ? "ON" : "OFF"}}`;
      toggleLig.classList.toggle("active", ligOn);
    }}

    toggleAlt.addEventListener("click", () => {{ altOn = !altOn; applyFeatures(); }});
    toggleLig.addEventListener("click", () => {{ ligOn = !ligOn; applyFeatures(); }});
    size.addEventListener("input", () => {{ live.style.fontSize = size.value + "px"; sizeVal.textContent = size.value + "px"; }});
    track.addEventListener("input", () => {{ live.style.letterSpacing = track.value + "em"; trackVal.textContent = track.value + "em"; }});

    document.querySelectorAll(".swatch").forEach(btn => {{
      btn.addEventListener("click", () => {{
        const dark = btn.dataset.dark === "1";
        document.documentElement.style.setProperty("--bg", btn.dataset.bg);
        document.documentElement.style.setProperty("--fg", btn.dataset.fg);
        document.documentElement.style.setProperty("--active-bg", btn.dataset.fg);
        document.documentElement.style.setProperty("--active-fg", btn.dataset.bg);
        document.documentElement.style.setProperty("--panel", dark ? "rgba(255,255,255,0.08)" : "rgba(255,255,255,0.58)");
        document.documentElement.style.setProperty("--border", dark ? "rgba(255,255,255,0.22)" : "rgba(66,64,62,0.22)");
      }});
    }});

    function addCard(container, text, cls, label) {{
      const card = document.createElement("div");
      card.className = "card";
      card.innerHTML = `<div class="${{cls}}">${{text}}</div><div class="card-label">${{label}}</div>`;
      card.addEventListener("click", () => {{ live.textContent += text; }});
      container.appendChild(card);
    }}

    const altGrid = document.getElementById("altGrid");
    ["E", "T", "A", "O", "I", "N", "S", "H", "R", "D"].forEach(ch => addCard(altGrid, ch, "glyph-alt", `${{ch}}.alt (ss01)`));

    const ligGrid = document.getElementById("ligGrid");
    ["LL", "MM", "FF", "SS", "EE", "OO", "TT", "PP"].forEach(pair => addCard(ligGrid, pair, "glyph-lig", `${{pair}} (liga/dlig)`));

    const baseGrid = document.getElementById("baseGrid");
    for (let c = 65; c <= 90; c++) {{
      const ch = String.fromCharCode(c);
      addCard(baseGrid, ch, "glyph", `${{ch}} · U+00${{c.toString(16).toUpperCase()}}`);
    }}
  </script>
</body>
</html>
"""

out = DIST / "specimen.html"
out.write_text(html, encoding="utf-8")
print(f"Wrote self-contained {out} ({out.stat().st_size:,} bytes)")
