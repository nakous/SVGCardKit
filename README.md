# SVGCardKit - TestPermis Card Renderer

Generate Instagram-ready images from **multiple SVG templates** by swapping:

* the scenario **image**
* the **subtitle** (e.g., "La circulation routière") 
* the **question** text
* the **template design**

The script **auto-fits** long questions inside a fixed box (no overflow) and exports both **SVG** and **PNG** at the exact size of your design.

---

## Features

* 🔁 **Data-driven via JSON** - Each template has its own data file
* 🎨 **Multiple template support** - switch designs easily
* 🔤 Auto line-wrap + **binary-search font sizing** to avoid overflow
* 🧱 Fixed canvas size (768×960) for pixel-perfect layouts
* 🖼️ Replace scenario image while preserving crop (`preserveAspectRatio="xMidYMid slice"`)
* 🧩 Clean output (`<tspan>` lines inside the SVG), still editable later
* 📱 **Direct PNG generation** - no external dependencies needed
* 📊 **Flexible data formats** - supports question cards and answer cards

---

## Project Structure

```
permisMock/
├── templates/           # Template designs
│   ├── default/        # Question card template
│   │   └── template.svg
│   └── answer01/       # Answer card template
│       └── template.svg
├── data/               # Data files for each template
│   ├── default.json    # Questions data
│   └── answer01.json   # Answers data
├── fonts/              # Font files
│   ├── Inter-Regular.ttf
│   └── Inter-Bold.ttf
├── build/              # Generated output files
└── render.py           # Main script
```

---

## Usage

### Command Line Interface

```bash
# Use default template with matching data file
python render.py

# Use specific template (automatically finds data/template_name.json)
python render.py answer01

# Use specific template with custom data file
python render.py default data/custom.json

# Show help and available templates/data files
python render.py --help
```

### Data File Formats

**Question Cards** (`data/default.json`):
```json
[
    {
        "image_path": "assets/case_01.png",
        "subtitle": "La circulation routière",
        "question": "Dans ce cas, quel véhicule n'a pas respecté le code de la route ?"
    }
]
```

**Answer Cards** (`data/answer01.json`):
```json
[
    {
        "image_path": "assets/case_01.png", 
        "answer": "Le véhicule A",
        "explain": "Le véhicule A n'a pas respecté le code de la route."
    }
]
```

---

## Requirements

* Python 3.9+
* Packages: `Pillow`
* Fonts: `Inter-Regular.ttf`, `Inter-Bold.ttf` (or your own)

> Windows/macOS/Linux all supported.

---

## Install

```bash
git clone https://github.com/nakous/SVGCardKit.git
cd SVGCardKit
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install pillow
```

---

## Template Anatomy

Each template's `template.svg` must include the following IDs:

* `bgImage` — the `<image>` node for the scenario
* `subtitleText` — the `<text>` node for the subtitle
* `questionText` — the `<text>` node for the main text (question/explanation)

Example SVG structure:
```xml
<svg width="768" height="960" xmlns="http://www.w3.org/2000/svg">
  <image id="bgImage" x="24" y="24" width="720" height="540"/>
  <text id="subtitleText" x="50" y="620" class="subtitle">Subtitle here</text>
  <text id="questionText" x="50" y="660" class="question">Question text here</text>
</svg>
```

---

## Examples

### Generate Question Cards
```bash
python render.py default
# Output: build/default_card_01.png, build/default_card_02.png, etc.
```

### Generate Answer Cards  
```bash
python render.py answer01
# Output: build/answer01_card_01.png, build/answer01_card_02.png, etc.
```

### Custom Data File
```bash
python render.py default data/my_questions.json
# Uses default template with your custom question data
```

---

## Creating New Templates

1. Create a new directory in `templates/`: `templates/my_template/`
2. Copy an existing `template.svg` and modify the design
3. Create a corresponding data file: `data/my_template.json`
4. Run: `python render.py my_template`

---

## License

MIT License - see [LICENSE](LICENSE) file for details.
