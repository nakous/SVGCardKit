# TestPermis Card Renderer

Generate Instagram-ready images from a single **SVG template** by swapping:

* the scenario **image**
* the **subtitle** (e.g., “La circulation routière”)
* the **question** text

The script **auto-fits** long questions inside a fixed box (no overflow) and exports both **SVG** and **PNG** at the exact size of your design (**768×960**).

---

## Features

* 🔁 Data-driven via **JSON**
* 🔤 Auto line-wrap + **binary-search font sizing** to avoid overflow
* 🧱 Fixed canvas size (768×960) for pixel-perfect layouts
* 🖼️ Replace scenario image while preserving crop (`preserveAspectRatio="xMidYMid slice"`)
* 🧩 Clean output (`<tspan>` lines inside the SVG), still editable later

---

## Requirements

* Python 3.9+
* Packages: `Pillow`, `cairosvg`
* Fonts: `Inter-Regular.ttf`, `Inter-Bold.ttf` (or your own)

> Windows/macOS/Linux all supported.
> If CairoSVG complains about system libraries, install Cairo:
>
> * macOS: `brew install cairo`
> * Linux (Debian/Ubuntu): `sudo apt-get install libcairo2`
> * Windows: wheels usually include what’s needed; if not, install GTK/Cairo.

---

## Install

```bash
git clone <your-repo-url>
cd <your-repo>
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install pillow cairosvg
```

Place your fonts next to the scripts:

```
Inter-Regular.ttf
Inter-Bold.ttf
```

---

## Project Structure

```
.
├─ template.svg          # Master SVG (768×960) with element ids
├─ render.py             # JSON → SVG inject → PNG export
├─ data.json             # Example single-card JSON
├─ assets/
│  └─ case_01.png        # Example scenario image
└─ fonts/
   ├─ Inter-Regular.ttf
   └─ Inter-Bold.ttf
```

> If you move fonts into `fonts/`, update `FONT_REG_PATH` and `FONT_BOLD_PATH` in `render.py`.

---

## Template Anatomy

`template.svg` must include the following IDs:

* `bgImage` — the `<image>` node for the scenario
* `subtitle` — a `<text>` node for the subtitle line
* `questionText` — a `<text>` node; script replaces its content with wrapped `<tspan>`s

The script uses this **question box** (change in `render.py` if you redesign):

```
BOX_X=24, BOX_Y=590, BOX_W=720, BOX_H=300
```

Canvas: `width="768" height="960"`

---

## JSON Schema

**data.json**

```json
{
  "image_path": "assets/case_01.png",
  "subtitle": "La circulation routière",
  "question": "Dans ce cas, quel véhicule n’a pas respecté le code de la route ?"
}
```

> You can also use absolute paths. PNG/JPG/SVG for `image_path` are fine.

---

## Run (single card)

```bash
python render.py
```

Outputs:

* `out.svg` — updated, editable SVG
* `out.png` — flattened PNG (768×960), ready for Instagram

---

## Batch Rendering (many cards)

Create `batch.jsonl` (one JSON per line):

```jsonl
{"image_path":"assets/case_01.png","subtitle":"La circulation routière","question":"Qui passe le premier ?"}
{"image_path":"assets/case_02.png","subtitle":"Priorités","question":"À cette intersection, à qui céder le passage ?"}
```

Modify the bottom of `render.py` to loop over that file, writing `out_001.png`, `out_002.png`, etc.
(Ask me and I’ll drop the ready code snippet.)

---

## Text Fitting Rules

* Font family: **Inter-Bold** for the question (configurable)
* Font size range: **22–64 px** (binary search)
* Line wrap uses **measured** width (no guessing)
* If nothing fits, last line is ellipsized (`…`) to stay within the box
* Line spacing: `1.12×` font size (can tweak via `LINE_SPACING`)

---

## Customization

**Change fonts**

* Replace `Inter-Regular.ttf` / `Inter-Bold.ttf` files, or
* Update `FONT_REG_PATH` / `FONT_BOLD_PATH` in `render.py`
* Update the `@font-face` in `template.svg` if you embed fonts there too

**Move/resize the question area**

* Adjust `BOX_X/Y/W/H` in `render.py`
* Move the `questionText` anchor in `template.svg` if needed

**Preserve exact crop for images**

* `preserveAspectRatio="xMidYMid slice"` keeps images filling the 720×360 slot without distortion

**Export only SVG or only PNG**

* Comment out either the `tree.write(...)` or `cairosvg.svg2png(...)` line

---

## Troubleshooting

* **Text still overflows**
  Increase `BOX_H` or lower `min_font` in `render.py`. Very long strings will ellipsize.

* **Fonts don’t look right / fallback font used**
  Ensure font files exist at the paths in `render.py`. On some systems, embedding fonts via `@font-face` in SVG helps; keep the font files next to the SVG.

* **CairoSVG errors on Windows**
  Try: `pip install --upgrade cairosvg cairocffi tinycss2 cssselect2`
  If issues persist, install a Cairo runtime or export **SVG only** and rasterize with another tool (Inkscape CLI).

* **Image appears stretched**
  Keep `preserveAspectRatio="xMidYMid slice"` and ensure your image has reasonable resolution (≥ 1440×720 recommended).

---

## FAQ

**Can I keep only SVG and let IG compress it?**
Instagram doesn’t accept SVG. Export PNG (already handled).

**Can I add more dynamic fields (badge, footer, colors)?**
Yes—give elements unique `id`s (e.g., `badgeText`, `ctaText`, `brandColor`) and update `render.py` to set their text/attributes.

**Can I generate multiple size variants (stories, reels)?**
Yes—clone `template.svg` per ratio (e.g., 1080×1920), update `CANVAS_W/H` and the box coordinates, then render each.

---

## License

Your choice. If unsure, add: `MIT` for the code; your graphics/fonts under your own terms.

---

## Credits

* Fonts: [Inter](https://rsms.me/inter/) by Rasmus Andersson (SIL Open Font License)
* Rendering: `Pillow` + `CairoSVG`

---

Need me to:

* add the **batch mode** code,
* switch to **Node.js** instead of Python,
* or add a **CLI** with arguments (paths, sizes, colors)?
  Say the word and I’ll wire it up.
