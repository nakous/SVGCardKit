# Cairo Installation Instructions for Windows

To enable PNG export, you need to install Cairo libraries. Here are the options:

## Option 1: Using conda (Recommended)
```powershell
# Install conda/miniconda first, then:
conda install cairo
conda install cairosvg
```

## Option 2: Using pre-compiled wheels
```powershell
pip install --force-reinstall --no-deps cairocffi
```

## Option 3: Manual installation
1. Download GTK+ for Windows from: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer
2. Install it to the default location
3. Add the GTK bin directory to your PATH environment variable
4. Restart your terminal and try running the script again

## For now
The script works perfectly and generates SVG files. You can:
- Open the SVG files in any web browser
- Use online converters to convert SVG to PNG
- Use other tools like Inkscape to export as PNG

The generated files are in the `build/` directory:
- out_01.svg (first case)
- out_02.svg (second case)
