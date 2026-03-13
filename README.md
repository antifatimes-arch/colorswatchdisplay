# Color Swatch Display

A Claude Code plugin that renders visual color swatches in the browser when Claude outputs color values in non-code contexts.

## The Problem

When Claude outputs color palettes in the terminal, you get this:

```
| Role    | Hex                       | Description          |
|---------|---------------------------|----------------------|
| Walls   | #D4956A, #E0A878          | Warm wood/plaster    |
| Roof    | #C4461A, #A04828          | Rich terracotta      |
| Sky     | #87CEEB                   | Light blue           |
```

You can't actually *see* the colors. This plugin fixes that by opening a visual swatch page in your browser.

## Installation

```bash
claude plugin add AntifaTimes/color-swatch-display
```

Or add this repository as a marketplace source and install from there.

## What It Does

When Claude is about to output 3+ color values in a non-code context (design discussions, palette suggestions, color comparisons), it will:

1. Output the color table/list as text (so you can copy hex codes)
2. Automatically generate an HTML swatch page and open it in your browser

The swatch page features:
- Dark themed background for accurate color perception
- Rounded color blocks with color codes
- Auto-contrast text (black/white) based on luminance
- Hover-to-zoom for closer inspection
- Grouped layout for comparing categories (walls, roof, trim, etc.)

## Supported Color Formats

- `#RGB`, `#RRGGBB`, `#RRGGBBAA` (hex)
- `rgb()`, `rgba()` (e.g. `rgb(255;100;0)`)
- `hsl()`, `hsla()` (e.g. `hsl(210;80%;50%)`)
- 140+ named CSS colors (`coral`, `steelblue`, `forestgreen`, etc.)

**Note:** Use semicolons instead of commas inside `rgb()`/`hsl()` and in group color lists (the script converts them to commas for valid CSS output).

## Standalone Usage

You can also run the swatch script directly:

```bash
# Simple list with mixed formats
python3 swatch.py "#FF6600:Orange" "rgb(34;139;34):Forest" "coral:Named" "hsl(210;80%;50%):Sky"

# With title
python3 swatch.py --title "My Palette" "#FF6600:Primary" "steelblue:Secondary"

# Grouped by category (semicolons separate colors within groups)
python3 swatch.py --title "Scene Palette" \
  --groups "Walls:#D4956A;#E0A878|Roof:#C4461A;#A04828|Sky:#87CEEB"
```

## Requirements

- Python 3.6+
- A web browser (HTML page opens automatically)
- Works on Windows, macOS, and Linux

## Plugin Structure

```
color-swatch-display/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   └── color-swatch-display/
│       ├── SKILL.md
│       └── swatch.py
├── LICENSE
└── README.md
```

## License

MIT
