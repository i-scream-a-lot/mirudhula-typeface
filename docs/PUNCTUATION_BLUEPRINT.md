# Mirudhula — Punctuation & Symbols Blueprint

Extending **Mirudhula** (`v0.300`) with matching punctuation drawn from **mid-18th century (1750s) classical Indian royal courts**, now specifically enriching the set with **Mauryan** *(Pataliputra / Ashokan stone edicts, `stambha` pillars, `dhamma-chakra` wheels, `torana` gateways)* and **Bengali** *(Bishnupur / Pala / Murshidabad terracotta temples, `alpana` lotus whorls, `kalka` paisley, `shankha` conch, `pradeep` lamps, `baluchari` borders)* royal heritage alongside the existing six regional traditions.

---

## Core Design Rule (Readability First)
* **Small marks (`.`, `,`, `:`, `;`, `'`, `"`, `-`, `—`, `…`)** → **Pure objects & ornaments** (never squeeze whole human figures into tiny dots).
* **Full-height hero marks (`!`, `?`, `&`, `@`, `#`, `*`, `₹`, `%`)** → **Larger court pillars, conchs, wheels, vines & weapons** aligned to `capHeight = 800` / `baseline = 0` (`descender` down to `-120` for `,`, `;`, `(` `)`).
* **Paired marks (`( )`, `[ ]`, `{ }`, `“ ”`)** → **Mirrored symmetrical pairs** framing text like carved palace stonework or temple terracotta.
* **Cutout weight rule:** Keep interior white/cream lines **bold (~8–10 px at 1000 px working height)** so punctuation stays razor-sharp in both Sharp SVG Mode and `.otf`/`.ttf`/`.woff2`.

---

## 1. Sentence Enders & Micro-Marks

| Glyph | Char | Heritage | Royal Concept | Placement / Notes |
| :---: | :---: | :--- | :--- | :--- |
| Period | `.` | Mauryan / Bengali | **Circular *dhamma-chakra* wheel-seal** or **Bengali *alpana* lotus rosette** | Baseline `0`, diameter ~`190–220` UPM |
| Comma | `,` | Bengali | **Inverted *kalka* (*alpana* paisley / mango) drop** with curled tail | Anchored on baseline, tail dips to `-110` |
| Colon | `:` | Mauryan / Bengali | Two stacked **miniature *chakra* edict seals** or **terracotta *pradeep* flames** | Lower at `0`, upper at `~440` UPM |
| Semicolon | `;` | Bengali | **Upper *pradeep* flame / lotus seal** over **lower *kalka* paisley drop** | Tail dips to `-110` |
| Apostrophe | `'` / `’` | Bengali | Elevated single ***shankha* (conch) tip** or ***paan* (betel-leaf) drop** | Top-aligned near `580–800` UPM |
| Quotes | `“ ”` | Bengali | Paired **mirrored *shankha* conch drops** or ***kalka* paisley curls** | Opening curves inward right; closing curves left |
| Ellipsis | `…` | Bengali | Three progressive ***alpana* lotus stages** (bud → half-bloom → full wheel) | Evenly spaced along baseline `0` |

---

## 2. Full-Height Hero Marks

| Glyph | Char | Heritage | Royal Concept | Silhouette Structure |
| :---: | :---: | :--- | :--- | :--- |
| Exclamation | `!` | **Mauryan** | **Ashokan *stambha* stone pillar** (inverted lotus bell capital + tapered shaft) above a **miniature *dhamma-chakra* wheel dot** | Shaft (`220–800`) + round wheel dot (`0–170`) |
| Question | `?` | **Bengali / Chola** | **Coiled *alpana* peacock/cobra neck & *shankha* hook** arching over a **terracotta *pradeep* oil flame dot** | Graceful curved top (`220–800`) + dot (`0–170`) |
| Ampersand | `&` | **Bengali (Pala)** | **Intertwined terracotta floral-vine / *naga* ribbons** looping cleanly into a figure-8 | Full `0–800` height; lower loop cradles a tiny lotus |
| At Sign | `@` | **Mauryan / Bengali** | **Spiraling *chakra* stone-edict seal** unwinding into a curling ***alpana* scroll tail** | Round outer coil matching `O`'s circular poise |
| Hash | `#` | **Bengali (Bishnupur)** | **Terracotta *jali* temple lattice:** 2 horizontal edict/scroll rods crossed by 2 slightly slanted spears | Clean architectural grid, crisp open center square |
| Asterisk | `*` | **Bengali** | **8-pointed *alpana* solar lotus star** (alternating pointed petals & beaded rays) | Hovering upper-mid (`460–800` UPM) |

---

## 3. Dashes, Slashes & Dividers

| Glyph | Char | Heritage | Royal Concept |
| :---: | :---: | :--- | :--- |
| Hyphen | `-` | Mauryan | Short horizontal **carved Brahmi-era stone-edict bar** centered at `~380` UPM |
| En / Em Dash | `–` / `—` | Peshwa / Mauryan | **Horizontal unrolled *farman* scroll** with rolled lotus finials at both ends |
| Underscore | `_` | Bengali | Flat **woven *baluchari* silk border strip** along baseline `0` |
| Forward / Back Slash | `/` `\` | Mauryan / Naga | Diagonal **Mauryan royal lance** (`/`) and **Naga ceremonial *dao* spear** (`\`) |
| Pipe | `\|` | Mauryan | Slender **full-height *stambha* pillar** with inverted bell-lotus capital (`-60` to `820` UPM) |

---

## 4. Framing Brackets (Mirrored Pairs)

| Pair | Heritage | Royal Concept |
| :---: | :--- | :--- |
| `( )` | Rajput / Bengali | Mirrored **curved composite bow limbs** or sweeping ***bangla-chala* eave arcs** |
| `[ ]` | **Mauryan** | Mirrored **carved *torana* stone-gateway posts** with flat lintel & plinth steps |
| `{ }` | **Bengali (Bishnupur)** | Mirrored **terracotta *chala* / *makara* scroll brackets** peaking at a central lotus-bud point |

---

## 5. Bonus Symbols for Posters, Invites & Pricing

| Glyph | Char | Heritage | Concept |
| :---: | :---: | :--- | :--- |
| Rupee | `₹` | **Mauryan / Bengali** | Twin horizontal **edict scroll bars** + vertical *stambha* stem & sweeping *shankha*-curve tail |
| Percent | `%` | **Mauryan** | Diagonal royal lance flanked by **twin *dhamma-chakra* / *alpana* rosettes** |
| Plus / Equals | `+` / `=` | Rajput / Mauryan | Crossed **short *katar* daggers** (`+`) and **twin stacked edict bars** (`=`) |

---

## Full Heritage Coverage Across Mirudhula (`A–Z` + Punctuation)
Rajput · Peshwa/Maratha · Chola · Vijayanagara/Mysore · North-East *(Ahom, Manipuri, Naga)* · Punjabi/Sikh · **Mauryan** · **Bengali**

## Ready After Quota Reset (~4:17 PM PST)
Generate **1 single crisp landscape sheet** of the core 16 marks (`.`, `,`, `:`, `;`, `'`, `"`, `!`, `?`, `-`, `—`, `/`, `(`, `)`, `&`, `*`, `₹`), trace with our equalized cutout pipeline, compile into **Mirudhula `v0.400`** + the Sharp SVG Studio, and push to GitHub.
