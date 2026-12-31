# Darbar Madhubani

An all-caps **Madhubani (Mithila) figurative display typeface** (`v0.100` draft) set in a **mid-18th century (1750s) classical Indian *darbar*** (royal court). Every letter `A`–`Z` is formed directly out of royal figures, dancers, musicians, court animals, weapons, scrolls, and regional *pagadis*/crowns—drawing from **Rajput**, **Peshwa / Maratha**, **Chola**, **Vijayanagara / Mysore**, **North-East (Ahom, Manipuri, Naga)**, and **Punjabi / Sikh** royal traditions.

![Darbar Madhubani rendered in antique gold on charcoal (OTF)](dist/proof_otf_charcoal_gold.png)

![Darbar Madhubani rendered in charcoal on parchment (TTF)](dist/proof_ttf_parchment.png)

## Downloads (`v0.100` Draft)

| Format | File | Size | Use Case |
| :--- | :--- | :---: | :--- |
| **OpenType CFF (`.otf`)** | [`dist/DarbarMadhubaniDraft-Regular.otf`](dist/DarbarMadhubaniDraft-Regular.otf) | ~545 KB | Desktop (macOS, Windows, Figma, Illustrator, Affinity) |
| **TrueType (`.ttf`)** | [`dist/DarbarMadhubaniDraft-Regular.ttf`](dist/DarbarMadhubaniDraft-Regular.ttf) | ~512 KB | Desktop, apps, cross-platform compatibility |
| **Web Font (`.woff2`)** | [`dist/DarbarMadhubaniDraft-Regular.woff2`](dist/DarbarMadhubaniDraft-Regular.woff2) | ~191 KB | Web embeds via `@font-face` |
| **Interactive Tester** | [`dist/specimen.html`](dist/specimen.html) | — | Live browser preview (sizes, tracking, 5 darbar palettes) |

### Quick Install
* **macOS:** Download the `.otf` (or `.ttf`), double-click it, and click **Install Font** in Font Book.
* **Windows:** Right-click the `.ttf` or `.otf` and choose **Install**.
* **Web preview:** Run a local static server from `dist/` (e.g., `python3 -m http.server`) and open `http://localhost:8000/specimen.html`.

> **Draft note (`v0.100`):** Glyphs were traced from an `864 × 1152 px` master specimen sheet (`src/specimen_v11.jpg`). Lowercase `a`–`z` maps to the uppercase `A`–`Z` glyphs plus `space`. Numerals, punctuation, custom kerning pairs, an alternate medium-weight `X`, and higher-resolution vector cleanup are planned for `v0.200`.

## Master Specimen Sheet (`v11`)

![Mid-18th Century Indian Darbar A–Z Specimen Sheet](src/specimen_v11.jpg)

## Heritage Breakdown

* **Rajput (Mewar / Marwar / Jaipur):** `A`, `D`, `P`, `R`, `V`
* **Peshwa / Maratha (Pune / Deccan):** `B`, `G`, `K`, `L`, `S`
* **North-East (Ahom / Manipuri / Naga):** `F`, `I`, `J`, `U`, `X`
* **Chola (Tamil courtly heritage):** `C`, `N`, `O`, `T`
* **Vijayanagara / Mysore:** `E`, `H`, `M`, `W`
* **Punjabi / Sikh Royal (Misls / Pahari):** `Q`, `Y`, `Z`

See [`docs/BLUEPRINT.md`](docs/BLUEPRINT.md) for the complete A–Z character, prop, anatomy, and regional *pagadi*/crown map.

## Rebuild From Source

Requires Python 3.10+ and [`potrace`](https://potrace.sourceforge.net/) (`brew install potrace`).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python3 slice_glyphs.py
.venv/bin/python3 trace_all.py
.venv/bin/python3 build_font.py
.venv/bin/python3 render_proof.py
```

## Inspiration & Cultural Context

This project celebrates the **Madhubani (Mithila)** folk-art tradition of Bihar, India, and takes conceptual inspiration from the figurative storytelling approach demonstrated in *The Ramayana* typeface by **The Typecraft Initiative** (Ishan Khosla with master artists Pushpa Kumari and Pradyumna Kumar). All 26 *Darbar* glyph concepts and designs in this repository are original and distinct.

## License

Draft prototype — license selection pending before final public release (e.g., SIL OFL 1.1 or MIT).
