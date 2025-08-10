import json, textwrap, re, sys
from pathlib import Path
from xml.etree import ElementTree as ET

# pip install pillow
from PIL import ImageFont, ImageDraw, Image, ImageColor

SVG_IN  = Path("templates/default/template.svg")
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

def create_png_directly(image_path, subtitle, question, font_size, lines, output_path, template_name="default"):
    """Create PNG directly using PIL without SVG conversion"""
    
    # Create the canvas
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), "#ffffff")  # Pure white background
    draw = ImageDraw.Draw(img)
    
    # Load fonts
    try:
        font_bold = ImageFont.truetype(FONT_BOLD_PATH, 24)
        font_regular = ImageFont.truetype(FONT_REG_PATH, 18)
        font_question = ImageFont.truetype(FONT_BOLD_PATH, font_size)
        font_footer = ImageFont.truetype(FONT_REG_PATH, 14)
    except:
        print("⚠️  Font files not found, using default font")
        font_bold = ImageFont.load_default()
        font_regular = ImageFont.load_default()
        font_question = ImageFont.load_default()
        font_footer = ImageFont.load_default()
    
    # Load and draw logo from template assets
    try:
        logo_path = f"templates/{template_name}/assets/logo.png"
        logo_img = Image.open(logo_path)
        logo_img = logo_img.resize((80, 80), Image.Resampling.LANCZOS)
        img.paste(logo_img, (30, 20), logo_img if logo_img.mode == 'RGBA' else None)
    except Exception as e:
        print(f"⚠️  Could not load logo from {logo_path}: {e}")
        # Draw a placeholder circle
        draw.ellipse([30, 20, 110, 100], fill="#007bff", outline="#0056b3", width=2)
    
    # Draw title and website
    draw.text((130, 40), "PERMIS MOTO", font=font_bold, fill="#2c3e50")
    draw.text((130, 65), "testpermis.com", font=font_regular, fill="#7f8c8d")
    
    # Draw badge
    badge_x, badge_y = 620, 30
    draw.rounded_rectangle([badge_x, badge_y, badge_x + 120, badge_y + 50], 
                          radius=8, fill=None, outline="#3498db", width=3)
    draw.text((badge_x + 60, badge_y + 25), "PERMIS A2", font=font_bold, fill="#3498db", anchor="mm")
    
    # Load and paste scenario image
    try:
        scenario_img = Image.open(image_path)
        # Resize to fit 712x444 while maintaining aspect ratio
        scenario_img.thumbnail((712, 444), Image.Resampling.LANCZOS)
        
        # Create rounded rectangle background
        mask = Image.new('L', (712, 444), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle([0, 0, 712, 444], radius=12, fill=255)
        
        # Create white background with rounded corners
        bg = Image.new('RGB', (712, 444), '#ffffff')
        
        # Center and paste the image
        img_w, img_h = scenario_img.size
        paste_x = (712 - img_w) // 2
        paste_y = (444 - img_h) // 2
        bg.paste(scenario_img, (paste_x, paste_y))
        
        # Apply mask and paste to main image
        bg.putalpha(mask)
        img.paste(bg, (28, 156), bg)
        
    except Exception as e:
        print(f"⚠️  Could not load image {image_path}: {e}")
        # Draw placeholder with rounded corners
        draw.rounded_rectangle([28, 156, 740, 600], radius=12, fill="#e9ecef", outline="#dee2e6", width=2)
        draw.text((384, 378), "Image not found", font=font_regular, fill="#6c757d", anchor="mm")
    
    # Draw subtitle
    draw.text((384, 540), subtitle, font=font_regular, fill="#495057", anchor="mm")
    
    # Draw question box
    draw.rectangle([24, 590, 744, 890], fill="white", outline="#dee2e6", width=2)
    
    # Draw question text with line wrapping
    y_offset = 620
    for line in lines:
        draw.text((BOX_X, y_offset), line, font=font_question, fill="#212529")
        y_offset += int(font_size * LINE_SPACING)
    
    # Draw footer
    draw.rectangle([0, 920, 768, 960], fill="#6c757d")
    draw.text((384, 940), "Préparation à l'examen du permis de conduire", 
              font=font_footer, fill="white", anchor="mm")
    
    # Save the image
    img.save(output_path, "PNG", quality=95)
    return True

def update_svg(svg_path, image_path, subtitle, question, fitted_font_size, fitted_lines):
    """Keep SVG generation for compatibility"""
    ns = {"svg":"http://www.w3.org/2000/svg"}
    ET.register_namespace("", ns["svg"])
    tree = ET.parse(svg_path)
    root = tree.getroot()

    def find(id_):
        return root.find(f".//*[@id='{id_}']")

    # Update image
    img_el = find("bgImage")
    if img_el is not None:
        img_el.set("{http://www.w3.org/1999/xlink}href", image_path)
        img_el.set("href", image_path)

    # Update subtitle
    sub_el = find("subtitle")
    if sub_el is not None:
        sub_el.text = subtitle

    # Replace question node with multiple <tspan> for wrapped lines
    q_el = find("questionText")
    if q_el is not None:
        q_el.clear()
        q_el.set("x", str(BOX_X))
        q_el.set("y", str(BOX_Y + 30))
        q_el.set("class", "question")
        q_el.set("font-size", str(fitted_font_size))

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
    print("🚀 SVGCardKit - TestPermis Card Renderer")
    print("=" * 50)
    
    # Parse command line arguments
    template_name = "default"  # Default template
    data_file = None
    
    if len(sys.argv) > 1:
        template_name = sys.argv[1]
    
    if len(sys.argv) > 2:
        data_file = sys.argv[2]
    else:
        # Try to find matching data file for template
        data_file = f"data/{template_name}.json"
        if not Path(data_file).exists():
            data_file = "data.json"  # Fallback to old data.json
    
    # Update paths based on template
    global SVG_IN
    SVG_IN = Path(f"templates/{template_name}/template.svg")
    
    print(f"🎨 Using template: {template_name}")
    print(f"📊 Using data file: {data_file}")
    
    # Check if template exists
    if not SVG_IN.exists():
        print(f"❌ Template not found: {SVG_IN}")
        print(f"Available templates:")
        templates_dir = Path("templates")
        if templates_dir.exists():
            for template_dir in templates_dir.iterdir():
                if template_dir.is_dir() and (template_dir / "template.svg").exists():
                    print(f"   - {template_dir.name}")
        return
    
    # Check if data file exists
    if not Path(data_file).exists():
        print(f"❌ Data file not found: {data_file}")
        print(f"Available data files:")
        data_dir = Path("data")
        if data_dir.exists():
            for data_file_path in data_dir.glob("*.json"):
                print(f"   - {data_file_path}")
        return
    
    data_list = json.load(open(data_file, "r", encoding="utf-8"))
    print(f"📋 Found {len(data_list)} test cases to process")
    
    successful_images = 0
    
    # Process all items in the data list
    for i, data in enumerate(data_list):
        print(f"\n🔄 Processing case {i+1}/{len(data_list)}")
        
        image_path = data["image_path"]
        
        # Handle different data structures based on template type
        if "question" in data and "subtitle" in data:
            # Question card format
            subtitle = data["subtitle"]
            question = data["question"]
            print(f"   📝 Question: {question[:50]}...")
        elif "answer" in data and "explain" in data:
            # Answer card format
            subtitle = data["answer"]
            question = data["explain"]
            print(f"   💡 Answer: {subtitle}")
            print(f"   📝 Explanation: {question[:50]}...")
        else:
            print(f"   ❌ Unknown data format in case {i+1}")
            continue

        # Create output filenames with index
        svg_out = Path(f"build/{template_name}_card_{i+1:02d}.svg")
        png_out = Path(f"build/{template_name}_card_{i+1:02d}.png")

        # Fit question into the box
        font_size, lines = fit_text_to_box(question, max_font=64, min_font=22)
        
        # Update global variables
        global SVG_OUT, PNG_OUT
        SVG_OUT = svg_out
        PNG_OUT = png_out
        
        # Generate SVG (for compatibility)
        update_svg(SVG_IN, image_path, subtitle, question, font_size, lines)
        print(f"📄 SVG created: {SVG_OUT}")
        
        # Generate PNG directly using PIL
        try:
            success = create_png_directly(image_path, subtitle, question, font_size, lines, PNG_OUT, template_name)
            if success:
                print(f"🎉 PNG created: {PNG_OUT}")
                successful_images += 1
        except Exception as e:
            print(f"❌ PNG creation failed: {e}")
    
    print(f"\n🏁 Processing complete!")
    print(f"📊 Results: {successful_images}/{len(data_list)} images generated successfully")
    if successful_images == len(data_list):
        print("🎯 All images generated - Ready for Instagram!")
    else:
        print("📄 Some images failed - Check the error messages above")

if __name__ == "__main__":
    # Check for help flag
    if len(sys.argv) > 1 and sys.argv[1] in ["-h", "--help", "help"]:
        print("🚀 SVGCardKit - TestPermis Card Renderer")
        print("=" * 50)
        print("\nUsage:")
        print("  python render.py [template_name] [data_file]")
        print("\nParameters:")
        print("  template_name  - Name of template directory (default: 'default')")
        print("  data_file      - Path to JSON data file (default: 'data/{template_name}.json')")
        print("\nExamples:")
        print("  python render.py                    # Use default template with data/default.json")
        print("  python render.py answer01           # Use answer01 template with data/answer01.json")
        print("  python render.py default data.json  # Use default template with custom data file")
        print("\nAvailable templates:")
        templates_dir = Path("templates")
        if templates_dir.exists():
            for template_dir in templates_dir.iterdir():
                if template_dir.is_dir() and (template_dir / "template.svg").exists():
                    print(f"  - {template_dir.name}")
        print("\nAvailable data files:")
        data_dir = Path("data")
        if data_dir.exists():
            for data_file_path in data_dir.glob("*.json"):
                print(f"  - {data_file_path}")
        sys.exit(0)
    
    main()
