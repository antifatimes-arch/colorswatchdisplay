#!/usr/bin/env python3
"""Generate an HTML color swatch page and open it in the browser.

Usage:
    python swatch.py "#FF6600:Orange" "#3366CC:Blue" "rgb(34;139;34):Forest"
    python swatch.py --title "My Palette" "#FF6600:Orange" "hsl(210;80%;50%):Sky"
    python swatch.py --groups "Walls:#D4956A;#E0A878|Roof:#C4461A;#A04828"

Each argument is COLOR:LABEL (label optional).
Supports: #RGB, #RRGGBB, #RRGGBBAA, rgb(), rgba(), hsl(), hsla(), named CSS colors.

IMPORTANT: Use semicolons (;) instead of commas inside rgb()/hsl() and inside --groups
color lists, because commas conflict with shell parsing and group splitting.
The script auto-converts semicolons to commas for valid CSS output.
"""

import sys
import os
import re
import math
import tempfile
import webbrowser
import platform
import subprocess

# Common CSS named colors -> RGB for contrast calculation
NAMED_COLORS = {
    "black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0),
    "green": (0, 128, 0), "blue": (0, 0, 255), "yellow": (255, 255, 0),
    "cyan": (0, 255, 255), "magenta": (255, 0, 255), "orange": (255, 165, 0),
    "purple": (128, 0, 128), "pink": (255, 192, 203), "brown": (165, 42, 42),
    "gray": (128, 128, 128), "grey": (128, 128, 128), "lime": (0, 255, 0),
    "navy": (0, 0, 128), "teal": (0, 128, 128), "maroon": (128, 0, 0),
    "olive": (128, 128, 0), "aqua": (0, 255, 255), "silver": (192, 192, 192),
    "gold": (255, 215, 0), "coral": (255, 127, 80), "salmon": (250, 128, 114),
    "khaki": (240, 230, 140), "plum": (221, 160, 221), "orchid": (218, 112, 214),
    "tan": (210, 180, 140), "crimson": (220, 20, 60), "indigo": (75, 0, 130),
    "turquoise": (64, 224, 208), "tomato": (255, 99, 71), "sienna": (160, 82, 45),
    "skyblue": (135, 206, 235), "slategray": (112, 128, 144),
    "steelblue": (70, 130, 180), "violet": (238, 130, 238),
    "wheat": (245, 222, 179), "firebrick": (178, 34, 34),
    "forestgreen": (34, 139, 34), "dodgerblue": (30, 144, 255),
    "darkred": (139, 0, 0), "darkgreen": (0, 100, 0), "darkblue": (0, 0, 139),
    "darkgray": (169, 169, 169), "darkgrey": (169, 169, 169),
    "lightgray": (211, 211, 211), "lightgrey": (211, 211, 211),
    "lightblue": (173, 216, 230), "lightgreen": (144, 238, 144),
    "lightyellow": (255, 255, 224), "lightpink": (255, 182, 193),
    "lavender": (230, 230, 250), "beige": (245, 245, 220),
    "ivory": (255, 255, 240), "linen": (250, 240, 230),
    "mintcream": (245, 255, 250), "mistyrose": (255, 228, 225),
    "peachpuff": (255, 218, 185), "seashell": (255, 245, 238),
    "snow": (255, 250, 250), "honeydew": (240, 255, 240),
    "aliceblue": (240, 248, 255), "ghostwhite": (248, 248, 255),
    "whitesmoke": (245, 245, 245), "gainsboro": (220, 220, 220),
    "floralwhite": (255, 250, 240), "oldlace": (253, 245, 230),
    "cornsilk": (255, 248, 220), "blanchedalmond": (255, 235, 205),
    "bisque": (255, 228, 196), "navajowhite": (255, 222, 173),
    "moccasin": (255, 228, 181), "papayawhip": (255, 239, 213),
    "lemonchiffon": (255, 250, 205), "antiquewhite": (250, 235, 215),
    "chartreuse": (127, 255, 0), "lawngreen": (124, 252, 0),
    "greenyellow": (173, 255, 47), "palegreen": (152, 251, 152),
    "springgreen": (0, 255, 127), "mediumspringgreen": (0, 250, 154),
    "mediumaquamarine": (102, 205, 170), "aquamarine": (127, 255, 212),
    "mediumseagreen": (60, 179, 113), "seagreen": (46, 139, 87),
    "darkseagreen": (143, 188, 143), "darkcyan": (0, 139, 139),
    "lightcyan": (224, 255, 255), "paleturquoise": (175, 238, 238),
    "darkturquoise": (0, 206, 209), "mediumturquoise": (72, 209, 204),
    "cadetblue": (95, 158, 160), "powderblue": (176, 224, 230),
    "cornflowerblue": (100, 149, 237), "royalblue": (65, 105, 225),
    "midnightblue": (25, 25, 112), "mediumblue": (0, 0, 205),
    "darkslateblue": (72, 61, 139), "slateblue": (106, 90, 205),
    "mediumslateblue": (123, 104, 238), "mediumpurple": (147, 112, 219),
    "darkviolet": (148, 0, 211), "darkorchid": (153, 50, 204),
    "mediumorchid": (186, 85, 211), "darkmagenta": (139, 0, 139),
    "deeppink": (255, 20, 147), "hotpink": (255, 105, 180),
    "palevioletred": (219, 112, 147), "mediumvioletred": (199, 21, 133),
    "lightsalmon": (255, 160, 122), "darksalmon": (233, 150, 122),
    "lightcoral": (240, 128, 128), "indianred": (205, 92, 92),
    "rosybrown": (188, 143, 143), "sandybrown": (244, 164, 96),
    "goldenrod": (218, 165, 32), "darkgoldenrod": (184, 134, 11),
    "peru": (205, 133, 63), "chocolate": (210, 105, 30),
    "saddlebrown": (139, 69, 19), "darkorange": (255, 140, 0),
    "orangered": (255, 69, 0), "dimgray": (105, 105, 105),
    "dimgrey": (105, 105, 105), "darkslategray": (47, 79, 79),
    "darkslategrey": (47, 79, 79),
}


def normalize_color(color: str) -> str:
    """Convert semicolons to commas for valid CSS, strip whitespace."""
    return color.strip().replace(";", ",")


def parse_color_arg(arg: str) -> dict:
    """Parse 'COLOR:LABEL' into {'color': str, 'label': str}.
    Handles hex (#xxx, #xxxxxx), rgb(), hsl(), and named colors.
    The colon delimiter works because CSS color functions use () not colons."""
    arg = arg.strip()
    # Check if there's a label after the color value
    # For function colors like rgb(...), find the closing paren first
    if "(" in arg:
        paren_end = arg.index(")") + 1
        rest = arg[paren_end:]
        color = arg[:paren_end]
        label = rest.lstrip(":").strip() if ":" in rest else ""
    elif arg.startswith("#"):
        # Hex: split on first colon after the hex value
        match = re.match(r"(#[0-9a-fA-F]{3,8})(.*)", arg)
        if match:
            color = match.group(1)
            rest = match.group(2)
            label = rest.lstrip(":").strip() if rest.startswith(":") else ""
        else:
            color, label = arg, ""
    elif ":" in arg:
        color, label = arg.split(":", 1)
    else:
        color, label = arg, ""

    return {"color": normalize_color(color.strip()), "label": label.strip()}


def parse_groups(group_str: str) -> list:
    """Parse 'GroupName:color1;color2|GroupName2:color3;color4'.
    Uses | to separate groups, ; to separate colors within a group
    (since commas conflict with rgb()/hsl() syntax)."""
    groups = []
    for part in group_str.split("|"):
        if ":" in part:
            name, colors_str = part.split(":", 1)
            colors = [c.strip() for c in colors_str.split(";") if c.strip()]
            groups.append({"name": name.strip(), "colors": colors})
    return groups


def hsl_to_rgb(h, s, l) -> tuple:
    """Convert HSL to RGB. h in [0,360], s and l in [0,100]."""
    s /= 100
    l /= 100
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2
    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return (round((r + m) * 255), round((g + m) * 255), round((b + m) * 255))


def color_to_rgb(color: str) -> tuple:
    """Convert any supported color format to (r, g, b) for contrast calculation."""
    color = normalize_color(color.strip().lower())

    # Named color
    if color in NAMED_COLORS:
        return NAMED_COLORS[color]

    # Hex
    if color.startswith("#"):
        h = color.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) in (6, 8):  # 8 = with alpha
            return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    # rgb() / rgba()
    m = re.match(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", color)
    if m:
        return int(m.group(1)), int(m.group(2)), int(m.group(3))

    # hsl() / hsla()
    m = re.match(r"hsla?\(\s*(\d+)\s*,\s*(\d+)%?\s*,\s*(\d+)%?", color)
    if m:
        return hsl_to_rgb(float(m.group(1)), float(m.group(2)), float(m.group(3)))

    return (128, 128, 128)  # fallback gray


def luminance(r, g, b) -> float:
    """Relative luminance for contrast ratio (WCAG 2.0)."""
    def channel(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def text_color(color: str) -> str:
    """Return black or white text for readability on any color format."""
    try:
        r, g, b = color_to_rgb(color)
        return "#000" if luminance(r, g, b) > 0.179 else "#fff"
    except Exception:
        return "#000"


def generate_swatch_html(color_args: list, title: str = "Color Swatches", groups: list = None) -> str:
    """Generate a complete HTML page with color swatches."""
    swatches_html = ""

    if groups:
        for group in groups:
            swatches_html += f'<div class="group-label">{group["name"]}</div>\n<div class="swatch-row">\n'
            for c in group["colors"]:
                parsed = parse_color_arg(c)
                tc = text_color(parsed["color"])
                label = parsed["label"] or parsed["color"]
                swatches_html += f'''  <div class="swatch" style="background:{parsed['color']}; color:{tc}">
    <span class="swatch-label">{label}</span>
    <span class="swatch-hex">{parsed['color']}</span>
  </div>\n'''
            swatches_html += "</div>\n"
    else:
        swatches_html += '<div class="swatch-row">\n'
        for arg in color_args:
            parsed = parse_color_arg(arg)
            tc = text_color(parsed["color"])
            label_text = f'<span class="swatch-label">{parsed["label"]}</span>' if parsed["label"] else ""
            swatches_html += f'''  <div class="swatch" style="background:{parsed['color']}; color:{tc}">
    {label_text}
    <span class="swatch-hex">{parsed['color']}</span>
  </div>\n'''
        swatches_html += "</div>\n"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: #1a1a2e;
    color: #e0e0e0;
    padding: 2rem;
    min-height: 100vh;
  }}
  h1 {{
    font-size: 1.5rem;
    font-weight: 600;
    margin-bottom: 1.5rem;
    color: #fff;
  }}
  .group-label {{
    font-size: 1rem;
    font-weight: 600;
    margin: 1.5rem 0 0.5rem 0;
    color: #aaa;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }}
  .group-label:first-child {{ margin-top: 0; }}
  .swatch-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
    margin-bottom: 1rem;
  }}
  .swatch {{
    width: 120px;
    height: 120px;
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 4px;
    font-size: 0.75rem;
    font-weight: 600;
    box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    transition: transform 0.15s ease;
    cursor: default;
    position: relative;
  }}
  .swatch:hover {{
    transform: scale(1.08);
    z-index: 1;
  }}
  .swatch-label {{
    font-size: 0.8rem;
    font-weight: 700;
    text-align: center;
    line-height: 1.2;
  }}
  .swatch-hex {{
    font-family: 'Cascadia Code', 'Fira Code', monospace;
    font-size: 0.7rem;
    opacity: 0.85;
  }}
</style>
</head>
<body>
<h1>{title}</h1>
{swatches_html}
</body>
</html>"""


def open_file(path: str):
    """Open a file with the default application, cross-platform."""
    if platform.system() == "Windows":
        os.startfile(path)
    elif platform.system() == "Darwin":
        subprocess.run(["open", path], check=False)
    else:
        webbrowser.open(f"file://{path}")


def main():
    args = sys.argv[1:]
    title = "Color Swatches"
    groups = None
    color_args = []

    i = 0
    while i < len(args):
        if args[i] == "--title" and i + 1 < len(args):
            title = args[i + 1]
            i += 2
        elif args[i] == "--groups" and i + 1 < len(args):
            groups = parse_groups(args[i + 1])
            i += 2
        else:
            color_args.append(args[i])
            i += 1

    if not color_args and not groups:
        print("Usage: python swatch.py [--title NAME] [--groups 'Group:c1;c2|Group2:c3'] '#HEX:Label' ...")
        sys.exit(1)

    html = generate_swatch_html(color_args, title, groups)

    fd, path = tempfile.mkstemp(suffix=".html", prefix="swatches_")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(html)

    open_file(path)
    print(f"Opened: {path}")


if __name__ == "__main__":
    main()
