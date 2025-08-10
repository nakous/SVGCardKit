import json, textwrap, re
from pathlib import Path
from xml.etree import ElementTree as ET

# pip install pillow
from PIL import ImageFont, ImageDraw, Image

SVG_IN  = Path("template.svg")
SVG_OUT = Path("build/out.svg")
PNG_OUT = Path("build/out.png")

# Fixed canvas & question box taken from template.svg
CANVAS_W, CANVAS_H = 768, 960
BOX_X, BOX_Y, BOX_W, BOX_H = 24, 590, 720, 300
LINE_SPACING = 1.12  # multiplier

# Choose fonts you bundled next to the script
FONT_REG_PATH = "fonts/Inter-Regular.ttf"
FONT_BOLD_PATH = "fonts/Inter-Bold.ttf"

def measure_wrapped(text, font, max_width, draw):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            test = cur + " " + w
            if draw.textlength(test, font=font) <= max_width:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    heights = 0
    ascent, descent = font.getmetrics()
    line_h = (ascent + descent) * LINE_SPACING
    heights = int(len(lines) * line_h)
    return lines, heights, line_h

def fit_text_to_box(text, max_font=64, min_font=20):
    # Render on dummy image to measure
    dummy = Image.new("RGB", (CANVAS_W, CANVAS_H), "white")
    draw = ImageDraw.Draw(dummy)

    low, high = min_font, max_font
    best = None

    while low <= high:
        mid = (low + high) // 2
        font = ImageFont.truetype(FONT_BOLD_PATH, mid)
        lines, total_h, line_h = measure_wrapped(text, font, BOX_W, draw)
        if total_h <= BOX_H:
            best = (mid, lines, total_h, line_h)
            low = mid + 1  # try bigger
        else:
            high = mid - 1 # too big, go smaller

    if best is None:
        # Even min font doesn't fit — clamp and add ellipsis to last line
        font = ImageFont.truetype(FONT_BOLD_PATH, min_font)
        lines, total_h, line_h = measure_wrapped(text, font, BOX_W, draw)
        # remove trailing lines until height fits
        while total_h > BOX_H and len(lines) > 1:
            lines.pop()
            total_h = int(len(lines) * line_h)
        if lines:
            # ellipsize last line if still too wide
            last = lines[-1]
            while draw.textlength(last + "…", font=font) > BOX_W and len(last) > 0:
                last = last[:-1]
            lines[-1] = (last + "…") if last else "…"
        return min_font, lines
    else:
        size, lines, _, _ = best
        return size, lines

def update_svg(svg_path, image_path, subtitle, question, fitted_font_size, fitted_lines):
    ns = {"svg":"http://www.w3.org/2000/svg"}
    ET.register_namespace("", ns["svg"])
    tree = ET.parse(svg_path)
    root = tree.getroot()

    def find(id_):
        # //svg:*[@id='foo']
        return root.find(f".//*[@id='{id_}']")

    # Update image
    img_el = find("bgImage")
    if img_el is not None:
        img_el.set("{http://www.w3.org/1999/xlink}href", image_path)  # for xlink href
        img_el.set("href", image_path)  # and plain href for modern viewers

    # Update subtitle
    sub_el = find("subtitle")
    if sub_el is not None:
        sub_el.text = subtitle

    # Replace question node with multiple <tspan> for wrapped lines
    q_el = find("questionText")
    if q_el is not None:
        q_el.clear()
        q_el.set("x", str(BOX_X))
        q_el.set("y", str(BOX_Y + 30))  # first baseline
        q_el.set("class", "question")
        q_el.set("font-size", str(fitted_font_size))

        dy = 0
        for i, line in enumerate(fitted_lines):
            tspan = ET.SubElement(q_el, "tspan")
            tspan.set("x", str(BOX_X))
            if i == 0:
                tspan.set("dy", "0")
            else:
                tspan.set("dy", f"{int(fitted_font_size * LINE_SPACING)}")
            tspan.text = line

    tree.write(SVG_OUT, encoding="utf-8", xml_declaration=True)

def main():
    data_list = json.load(open("data.json", "r", encoding="utf-8"))
    
    # Process all items in the data list
    for i, data in enumerate(data_list):
        image_path = data["image_path"]
        subtitle   = data["subtitle"]
        question   = data["question"]

        # Create output filenames with index
        svg_out = Path(f"build/out_{i+1:02d}.svg")
        png_out = Path(f"build/out_{i+1:02d}.png")

        # Fit question into the box
        font_size, lines = fit_text_to_box(question, max_font=64, min_font=22)
        
        # Update SVG_OUT and PNG_OUT for this iteration
        global SVG_OUT, PNG_OUT
        SVG_OUT = svg_out
        PNG_OUT = png_out
        
        update_svg(SVG_IN, image_path, subtitle, question, font_size, lines)

        # Export PNG (optional)
        try:
            import cairosvg
            cairosvg.svg2png(url=str(SVG_OUT), write_to=str(PNG_OUT), output_width=768, output_height=960)
            print(f"Done: {SVG_OUT}, {PNG_OUT}")
        except ImportError:
            print(f"SVG created successfully: {SVG_OUT}")
            print("PNG export skipped (cairosvg not available - install Cairo libraries)")
        except Exception as e:
            print(f"PNG export failed: {e}")
            print(f"SVG created successfully: {SVG_OUT}")
    
    print(f"\nProcessed {len(data_list)} items successfully!")

if __name__ == "__main__":
    main()
