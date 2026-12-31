# Mirudhula

**Mirudhula** is an all-caps **Madhubani (Mithila) figurative display typeface** (`v0.300`) inspired by a **mid-18th century (1750s) classical Indian royal court**. Every letter is formed directly out of royal figures, dancers, musicians, court animals, weapons, scrolls, and regional *pagadis*/crowns—drawing from **Rajput**, **Peshwa / Maratha**, **Chola**, **Vijayanagara / Mysore**, **North-East (Ahom, Manipuri, Naga)**, and **Punjabi / Sikh** royal traditions.

**44 custom glyphs included:** 26 base letters (`A`–`Z`), **10 stylistic alternates** (`E, T, A, O, I, N, S, H, R, D`), and **8 interlocking double-letter ligatures** (`LL, MM, FF, SS, EE, OO, TT, PP`).

### [Launch the Live Sharp SVG & Font Studio →](https://i-scream-a-lot.github.io/mirudhula-typeface/)

Type any word or name online, toggle **Sharp SVG** vs **Web Font (WOFF2)**, switch **Alternates (`ss01`)** and **Double Ligatures (`liga`)**, pick from 5 royal court palettes, and export **SVG**, **PNG**, or **transparent PNG** stickers directly from your browser.

![Mirudhula v0.300 in antique gold on charcoal (OTF)](dist/proof_otf_charcoal_gold.png)

## Downloads (`v0.300`)

### 1. Standard Edition — `Mirudhula` *(Base `A–Z` + OpenType `ss01`/`salt` Alternates + `liga`/`dlig` Ligatures)*

| Format | File | Size |
| :--- | :--- | :---: |
| **OpenType CFF (`.otf`)** | [`dist/Mirudhula-Regular.otf`](dist/Mirudhula-Regular.otf) | ~1.03 MB |
| **TrueType (`.ttf`)** | [`dist/Mirudhula-Regular.ttf`](dist/Mirudhula-Regular.ttf) | ~980 KB |
| **Web Font (`.woff2`)** | [`dist/Mirudhula-Regular.woff2`](dist/Mirudhula-Regular.woff2) | ~375 KB |

### 2. Alternates-Default Edition — `Mirudhula Alt` *(For apps without OpenType toggles — Canva, Word, Google Docs, Keynote)*

| Format | File | Size |
| :--- | :--- | :---: |
| **OpenType CFF (`.otf`)** | [`dist/MirudhulaAlt-Regular.otf`](dist/MirudhulaAlt-Regular.otf) | ~1.03 MB |
| **TrueType (`.ttf`)** | [`dist/MirudhulaAlt-Regular.ttf`](dist/MirudhulaAlt-Regular.ttf) | ~980 KB |
| **Web Font (`.woff2`)** | [`dist/MirudhulaAlt-Regular.woff2`](dist/MirudhulaAlt-Regular.woff2) | ~375 KB |

> Install **both** fonts so you can freely mix and match base and alternate glyphs even in apps that don't expose OpenType switches.

* **Interactive Sharp SVG & Font Studio:** [`dist/specimen.html`](dist/specimen.html) — **Sharp SVG Vector Mode** (default ON, bypasses browser/macOS text stem-darkening so every bead, eye, and feather stays razor-sharp!), side-by-side **Web Font (WOFF2)** toggle, **Alternates (`ss01`)** & **Double Ligatures (`liga`)** toggles, 5 royal court palettes, click-to-insert SVG cards, and one-click **Download SVG / PNG / Transparent PNG** export. *(Built by `build_svg_specimen.py`; works offline on double-click.)*

## Uniform-Height A–Z Poster (`v0.300`)

![Uniform-height A-Z specimen rendered from Mirudhula](dist/proof_az_uniform.png)

## Alternates & Double-Letter Ligatures

![Mirudhula 10 stylistic alternates and 8 double-letter ligatures](dist/proof_alternates_ligatures.png)

![Mirudhula Regular vs Alt edition in charcoal on parchment](dist/proof_ttf_parchment.png)

### How to Use the OpenType Alternates & Ligatures
* **Figma / Illustrator / InDesign / Affinity / Photoshop:** Select **Mirudhula**, then toggle **Stylistic Set 1 (`ss01`)** or **Stylistic Alternates (`salt`)** to swap `E, T, A, O, I, N, S, H, R, D` individually or together. Double-letter ligatures (`LL, MM, FF, SS, EE, OO, TT, PP`) turn on automatically via **Standard Ligatures (`liga`)** and are also listed under **Discretionary Ligatures (`dlig`)**.
* **CSS / Web:**
  ```css
  /* Enable alternates + double ligatures */
  font-feature-settings: "ss01" 1, "liga" 1, "dlig" 1;
  /* Turn double ligatures off */
  font-feature-settings: "liga" 0, "dlig" 0;
  ```
* **Canva / Word / Keynote:** Pick **`Mirudhula Alt`** directly from your font menu for the 10 alternate letters (`ss01` inside that edition switches back to the original `A–Z` glyphs).

## Quick Install
* **macOS:** Download the `.otf` (or `.ttf`), double-click, and click **Install Font** in Font Book.
* **Windows:** Right-click the `.ttf` or `.otf` and choose **Install**.
* **Web / Mobile stickers:** Open the [live studio](https://i-scream-a-lot.github.io/mirudhula-typeface/) and click **PNG (Transparent)** or **Download SVG**.

## Can I Use Mirudhula on Google Keyboard (Gboard)?
**Gboard does not allow installing custom `.ttf`/`.otf` fonts** directly into the keyboard—messaging apps send plain Unicode characters and let the *receiver's* device choose the font. Instead, use the [live studio](https://i-scream-a-lot.github.io/mirudhula-typeface/) to export **transparent PNG stickers** for WhatsApp, Telegram, or Instagram Stories, or upload the `.ttf`/`.otf` files into **Canva Pro**, **Adobe Express**, **Phonto**, or **CapCut**.

## Heritage Breakdown (`A`–`Z` Base Set)
* **Rajput (Mewar / Marwar / Jaipur):** `A`, `D`, `P`, `R`, `V`
* **Peshwa / Maratha (Pune / Deccan):** `B`, `G`, `K`, `L`, `S`
* **North-East (Ahom / Manipuri / Naga):** `F`, `I`, `J`, `U`, `X`
* **Chola (Tamil courtly heritage):** `C`, `N`, `O`, `T`
* **Vijayanagara / Mysore:** `E`, `H`, `M`, `W`
* **Punjabi / Sikh Royal (Misls / Pahari):** `Q`, `Y`, `Z`

See [`docs/BLUEPRINT.md`](docs/BLUEPRINT.md) for the complete character, prop, anatomy, alternate, ligature, and regional *pagadi*/crown map.

## Rebuild From Source
Requires Python 3.10+ and [`potrace`](https://potrace.sourceforge.net/) (`brew install potrace`).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python3 slice_glyphs.py
.venv/bin/python3 slice_extras.py
.venv/bin/python3 trace_all.py
.venv/bin/python3 build_font.py
.venv/bin/python3 render_proof.py
.venv/bin/python3 build_svg_specimen.py
```

## Inspiration & Cultural Context
**Mirudhula** celebrates the **Madhubani (Mithila)** folk-art tradition of Bihar, India, and takes conceptual inspiration from the figurative storytelling approach demonstrated in *The Ramayana* typeface by **The Typecraft Initiative** (Ishan Khosla with master artists Pushpa Kumari and Pradyumna Kumar). All 44 **Mirudhula** glyph designs in this repository are original and distinct.

## License
Draft release (`v0.300`) — license selection pending before final public release (e.g., SIL OFL 1.1 or MIT).
