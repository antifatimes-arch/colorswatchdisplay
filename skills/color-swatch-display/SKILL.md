---
name: color-swatch-display
description: Use when outputting color values (hex codes, RGB, HSL, named CSS colors) in non-code contexts like design discussions, palette suggestions, color comparisons, or asset descriptions. Triggers on any response containing 3+ color values outside of source code blocks.
---

# Color Swatch Display

## Overview

When you output color values in non-code contexts (design, palettes, comparisons), render them as visual swatches by generating an HTML page and opening it in the browser. Terminal output cannot display colors — always use the swatch script.

## When to Use

- You are about to output 3+ color values (hex, RGB, HSL, named) in a non-code response
- Design discussions, palette suggestions, color comparisons, asset descriptions
- Color tables like the ones generated for art, UI design, or scene descriptions
- Any time the user would benefit from *seeing* colors rather than reading codes

**Do NOT use when:**
- Colors appear inside source code being written/edited (CSS, JS, etc.)
- User explicitly asks for just the hex values
- Single color mention in passing

## Supported Color Formats

`#RGB`, `#RRGGBB`, `#RRGGBBAA`, `rgb()`, `rgba()`, `hsl()`, `hsla()`, and 140+ named CSS colors (coral, steelblue, etc.)

**Important:** Use semicolons instead of commas inside `rgb()`/`hsl()` args and inside `--groups` color lists. The script converts them to commas for valid CSS.

## How to Use

Locate `swatch.py` in this skill's directory and run it:

### Simple list (any format)
```bash
python3 <skill-dir>/swatch.py "#FF6600:Orange" "rgb(34;139;34):Forest" "coral:Named" "hsl(210;80%;50%):Sky"
```

### With a title
```bash
python3 <skill-dir>/swatch.py --title "UI Palette" "#FF6600:Primary" "steelblue:Secondary"
```

### Grouped colors (use semicolons to separate colors within groups)
```bash
python3 <skill-dir>/swatch.py --title "Scene Palette" --groups "Walls:#D4956A;#E0A878|Roof:#C4461A;#A04828|Sky:#87CEEB"
```

Group format: `GroupName:color1;color2|GroupName2:color3;color4`

## Workflow

1. **Still output the text table/list** as normal (user needs color codes for copy-paste)
2. **Then run the swatch script** via Bash tool to open the visual version
3. Tell the user the swatch page opened in their browser

## Quick Reference

| Format | Example |
|--------|---------|
| Hex | `"#FF6600"` or `"#F60"` |
| Hex + label | `"#FF6600:Sunset Orange"` |
| RGB | `"rgb(255;100;0):Bright Orange"` |
| HSL | `"hsl(210;80%;50%):Sky Blue"` |
| Named | `"coral:Coral"` |
| Grouped | `--groups "Name:#c1;#c2\|Name2:#c3"` |
| Title | `--title "My Palette"` |

## Common Mistakes

- **Using commas in rgb()/hsl()** — use semicolons instead, the script converts them to commas for CSS
- **Using commas in --groups** — use semicolons to separate colors within a group
- **Forgetting to also output the text** — users need color codes for copy-paste, the swatch page is supplementary
- **Using ANSI escape codes** — Claude Code captures stdout as plain text, ANSI colors won't render
