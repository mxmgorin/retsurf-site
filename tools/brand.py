#!/usr/bin/env python3
"""Draws the site's brand art from the app's banner: the seam, the shorelines of the sand
band, and the hero's horizon as layers (sun, three sea tiles, surfer, and the 404 page's
wipeout), with brand.css that places and animates them. brand.css also carries the app's
themes, read from its palettes, so the site and the app share one set of colors.

    tools/brand.py [APP_DIR]    # default: ../retsurf

Each theme is a block of custom properties on `[data-theme]`: its colors, the sand band's,
the sun's height and its own copy of the art, recolored the way the app recolors its
banner (Night's colors swapped for the theme's) under images/brand/<theme>/. Dusk, the
app's default, is also the bare `:root`, and Sand stands in for it when the system asks
for light. The colors come from the app's theme files, with the roles a scheme leaves out
worked out by the same rules the app uses.

A Retro theme also gets the app's block logo and its pixel waves, drawn from the app's
patterns in each scheme's own colors, for the hero to show in place of the sea.

Each sea layer is one tile wide and scrolls right by exactly one tile per cycle, so it
loops without a seam. The surfer stays put and rides the front wave: its keyframes sample
that wave's height and slope under it over one cycle. Tiles are anchored to the page
center, so the surfer's offset from the center fixes its phase; the narrow layout's
offset is the wide one less a whole tile, so one set of keyframes serves both.
"""

import math
import os
import re
import sys
import tomllib

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(SITE, "..", "retsurf")
BANNER = os.path.join("resources", "retsurf-banner-bare.svg")
THEMES_DIR = os.path.join("resources", "themes")
ART = os.path.join(SITE, "images", "brand")
CSS = os.path.join(SITE, "brand.css")

# The site's themes: the app's color schemes, as the theme file and scheme id the app
# spells in its config.
THEMES = {"night": "modern", "dusk": "modern", "sand": "modern", "woodgrain": "modern",
          "surf": "retro", "dos": "retro", "amber": "retro", "green": "retro"}
# The theme whose schemes wear the block logo.
RETRO = "retro"
BLOCK_LOGO = os.path.join("src", "ui", "brand", "block_logo.rs")
# The art is drawn in SOURCE's colors and lives at images/brand/ itself, as the app's
# brand SVGs are drawn in Night's; DEFAULT is the page without a picked theme.
SOURCE, DEFAULT, AUTO_LIGHT = "night", "night", "sand"

# The app's colors the site shares: CSS property to the field of a palette.
PALETTE = {
    "bg": "background",
    "surface": "surface",
    "line": "border",
    "keycap": "hairline",
    "ink": "ink",
    "dim": "muted",
    "teal": "accent",
    "coral": "brand.warm",
    "frame": "frame",
    "heading": "heading",
    "on-accent": "on_accent",
}
# The sand band's colors: CSS property to the field of the Sand palette under a dark
# theme; a light theme draws the band in its own colors, from LIGHT_BAND.
SAND_PALETTE = {
    "bg": "surface",
    "surface": "key",
    "line": "border",
    "ink": "ink",
    "dim": "muted",
    "teal": "accent",
    "coral": "brand.warm",
}
LIGHT_BAND = {
    "bg": "field",
    "surface": "key",
    "line": "border",
    "ink": "ink",
    "dim": "muted",
    "teal": "accent",
    "coral": "brand.warm",
}
# Sand under a dark theme, in its sunset: the band and these of its colors mixed this far
# toward the theme's coral; text and accents keep their contrast.
SUNSET_TINT = 0.1
SUNSET_LIT = ["bg", "surface", "line"]
# Swapped for the theme's own in every SVG, as the app does in its banner.
RECOLORED = ["background", "ink", "accent", "brand.warm", "brand.far_wave", "brand.sun_top",
             "brand.mid_wave", "brand.sun_bottom", "border"]
# Those the site also draws translucent: they get an `-rgb` property of bare channels.
TRANSLUCENT = ["bg", "teal", "coral"]
# The primary button's hover: the accent mixed this far toward white.
HOVER_LIGHTEN = 0.12

# The icon's sun, at the icon's own scale: center, radius, halo radius and the stripes
# (top, height) its mask cuts.
ICON_SUN_Y, ICON_SUN_R, ICON_HALO_R = 218, 128, 200
ICON_STRIPES = [(240, 7), (264, 10), (293, 14), (327, 19)]

# The horizon scales from the sun's radius; the ratios follow the banner.
R = 60
SUN_Y = 96
HALO_R = R * ICON_HALO_R / ICON_SUN_R
HORIZON = SUN_Y + 0.67 * R

# Sea layers, back to front: center line, stroke, opacity, tile width, seconds per tile,
# and the sines summed into the wave as (amplitude, harmonics per tile, phase).
WAVES = [
    ("back", HORIZON, 0.10 * R, 0.4, 216, 30, [(3, 2, 0.0), (1.2, 3, 1.3)]),
    ("mid", HORIZON + 0.39 * R, 0.125 * R, 0.7, 336, 20, [(8, 2, 0.7), (2, 4, 2.1)]),
    ("front", HORIZON + 0.8 * R, 0.156 * R, 1.0, 215, 9, [(11, 1, 0.3), (2, 2, 1.0)]),
]
HEIGHT = math.ceil(WAVES[-1][1] + sum(a for a, _, _ in WAVES[-1][6]) + WAVES[-1][2] / 2 + 6)

# Offsets from the page center: the sun under the text column, the surfer under the
# photo; narrow, both on a phone.
SUN_WIDE, SUN_NARROW = -420, -110
SURFER_WIDE = 330
SURFER_NARROW = SURFER_WIDE - WAVES[-1][4]

# Surfer: its scale over the banner's, the board's sink into the wave, the share of the
# wave's slope it leans with, and the keyframes per cycle.
SURFER_SCALE = 1.5 * R / 22 * 0.65
SURFER_SINK = 2
SURFER_LEAN = 0.7
SURFER_FRAMES = 36
# The mascot's box in its own units: its origin sits under the board's center.
MASCOT_BOX = (-15, -29, 32, 29)
BOARD_BOTTOM = -1.4

# Wipeout: the board drifts on alone, tossed by this tilt, and the mascot's legs stick out
# of the water this far behind it. Below the box's bottom is under water: the box cuts it.
WIPEOUT_TILT = -18
WIPEOUT_GAP = 60
# Flips the mascot head down: its hips and the edge of its body clear the waterline.
LEGS_UP = "translate(0 -17.5) rotate(180) rotate(-12 0 -12.7)"

SEAM_PERIOD, SEAM_HEIGHT, SEAM_AMP = 96, 10, 2.5

# Block logo: CSS px per wave pixel, wide and narrow; a mark pixel is two. The pixel sea
# steps one wave pixel at a time, a period per cycle.
PIXEL, PIXEL_NARROW = 4, 2
PIXEL_SEA_SECONDS = 11

# Shoreline tile: its width, height, and the sines of its edge; the sea's foam on the top one.
SHORE_TILE, SHORE_HEIGHT = 240, 20
SHORE_PARTS = [(3.5, 1, 0.0), (1.5, 3, 0.8)]
FOAM = 2


def wave(x, tile, parts):
    return sum(a * math.sin(2 * math.pi * k * x / tile + ph) for a, k, ph in parts)


def slope(x, tile, parts):
    return sum(a * 2 * math.pi * k / tile * math.cos(2 * math.pi * k * x / tile + ph) for a, k, ph in parts)


def polyline(f, x0, x1, step):
    return "M" + " L".join(f"{x} {f(x):.2f}" for x in range(x0, x1 + 1, step))


# The app's role rules in its dependency order: a role a scheme leaves out is another's
# color, a step from the background toward the text (dark, light), or worked out; the
# last field is the role it is read over and the contrast it needs there.
TEXT_CONTRAST, CONTROL_CONTRAST = 4.5, 3.0
WARN_DARK, WARN_LIGHT = (0xe8, 0x73, 0x5a), (0xb4, 0x43, 0x2a)
BUTTON_STEP, HOVER_STEP = (0.20, 0.04), (0.05, 0.06)
SEA_TINT, SUN_TOP_LIFT = 0.3, 0.08
# A light theme's mascot in cream plastic: shell, line, screen and face.
PLASTIC_SHELL, PLASTIC_LINE = (0xdc, 0xd6, 0xc8), (0x8c, 0x87, 0x7b)
PLASTIC_SCREEN, PLASTIC_FACE = (0x4d, 0x53, 0x63), (0x5c, 0xe1, 0xcc)
LIGHT_FROM = 0.6
LIFT_STEP = 0.01


def on_accent(r, light):
    accent, background = r["accent"], r["background"]
    if contrast(background, accent) >= TEXT_CONTRAST:
        return background
    white, black = (255, 255, 255), (0, 0, 0)
    return white if contrast(white, accent) >= contrast(black, accent) else black


ROLES = [
    ("background", None, None),
    ("text", None, ("panel", TEXT_CONTRAST)),
    ("accent", None, ("background", CONTROL_CONTRAST)),
    ("panel", "background", None),
    ("window", "panel", None),
    ("surface", (0.05, -0.06), None),
    ("field", (-0.08, -0.11), None),
    ("border", (0.12, 0.11), None),
    ("button", BUTTON_STEP, None),
    ("button_hover", lambda r, light: oklab_mix(r["background"], r["text"], BUTTON_STEP[light] + HOVER_STEP[light]), None),
    ("key", "button", None),
    ("spent", "button", None),
    ("hairline", (0.30, 0.20), None),
    ("control_line", "hairline", None),
    ("disabled", (0.38, 0.30), None),
    ("muted", (0.60, 0.60), ("panel", CONTROL_CONTRAST)),
    ("dim", "muted", None),
    ("cap", "muted", None),
    ("spent_ink", "muted", None),
    ("ink", "text", ("background", TEXT_CONTRAST)),
    ("control_ink", "text", None),
    ("icon", (0.70, 0.83), ("panel", CONTROL_CONTRAST)),
    ("frame", "accent", ("panel", CONTROL_CONTRAST)),
    ("heading", "accent", None),
    ("on_accent", on_accent, ("accent", CONTROL_CONTRAST)),
    ("warn", lambda r, light: WARN_LIGHT if light else WARN_DARK, ("panel", CONTROL_CONTRAST)),
    ("brand.warm", "warn", None),
    ("brand.far_wave", lambda r, light: oklab_mix(r["accent"], r["background"], 0.5), None),
    ("brand.mid_wave", lambda r, light: oklab_mix(r["accent"], r["background"], 0.25), None),
    ("brand.sea", lambda r, light: tint(r["surface"], r["accent"], SEA_TINT), None),
    ("brand.sun_top", lambda r, light: lighten(r["brand.warm"], SUN_TOP_LIFT), None),
    ("brand.sun_bottom", "accent", None),
    ("brand.mascot", lambda r, light: PLASTIC_SHELL if light else r["ink"], None),
    ("brand.mascot_line", lambda r, light: PLASTIC_LINE if light else r["brand.mascot"], None),
    ("brand.mascot_screen", lambda r, light: PLASTIC_SCREEN if light else r["background"], None),
    ("brand.mascot_face", lambda r, light: PLASTIC_FACE if light else r["accent"], None),
]
# The banner draws its mascot apart from the colors in RECOLORED, in a light theme's
# plastic, as the app's own drawn colors do; each is swapped for the theme's role.
MASCOT_DRAWN = {"brand.mascot": PLASTIC_SHELL, "brand.mascot_line": PLASTIC_LINE,
                "brand.mascot_screen": PLASTIC_SCREEN, "brand.mascot_face": PLASTIC_FACE}


def linear(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def gamma(x):
    c = x * 12.92 if x <= 0.0031308 else 1.055 * max(x, 0) ** (1 / 2.4) - 0.055
    return round(min(max(c, 0), 1) * 255)


def to_lab(rgb):
    r, g, b = map(linear, rgb)
    l = (0.41222147 * r + 0.53633255 * g + 0.051445995 * b) ** (1 / 3)
    m = (0.2119035 * r + 0.6806995 * g + 0.10739696 * b) ** (1 / 3)
    s = (0.08830246 * r + 0.28171885 * g + 0.6299787 * b) ** (1 / 3)
    return (0.21045426 * l + 0.7936178 * m - 0.004072047 * s,
            1.9779985 * l - 2.4285922 * m + 0.4505937 * s,
            0.025904037 * l + 0.78277177 * m - 0.80867577 * s)


def from_lab(lab):
    l, a, b = lab
    l_ = (l + 0.39633778 * a + 0.21580376 * b) ** 3
    m_ = (l - 0.105561346 * a - 0.06385417 * b) ** 3
    s_ = (l - 0.08948418 * a - 1.2914855 * b) ** 3
    return (gamma(4.0767417 * l_ - 3.3077116 * m_ + 0.23096994 * s_),
            gamma(-1.268438 * l_ + 2.6097574 * m_ - 0.34131938 * s_),
            gamma(-0.0041960863 * l_ - 0.7034186 * m_ + 1.7076147 * s_))


def oklab_mix(a, b, t):
    """`a` moved toward `b` by `t` in OKLab, as the app mixes roles."""
    la, lb = to_lab(a), to_lab(b)
    return from_lab([x + (y - x) * t for x, y in zip(la, lb)])


def tint(color, hue, t):
    c, h = to_lab(color), to_lab(hue)
    return from_lab((c[0], c[1] + (h[1] - c[1]) * t, c[2] + (h[2] - c[2]) * t))


def lighten(color, dl):
    l, a, b = to_lab(color)
    return from_lab((min(max(l + dl, 0), 1), a, b))


def contrast(a, b):
    la, lb = (0.2126 * linear(c[0]) + 0.7152 * linear(c[1]) + 0.0722 * linear(c[2]) for c in (a, b))
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def lift(color, over, floor):
    """`color` moved in lightness away from `over` until their contrast reaches `floor`."""
    dl = LIFT_STEP if to_lab(over)[0] < to_lab(color)[0] else -LIFT_STEP
    while contrast(color, over) < floor:
        nxt = lighten(color, dl)
        if nxt == color:
            break
        color = nxt
    return color


def parse_color(text):
    return tuple(int(text[i:i + 2], 16) for i in (1, 3, 5))


def scheme_entries(files, theme, scheme_id):
    """The scheme's roles by key, its palette and its non-color values, its bases' merged
    under its own, as the app merges a scheme over the one it names as `base`."""
    table = files[theme]["schemes"][scheme_id]
    base = table.get("base")
    roles, named, values = {}, {}, {}
    if base:
        base_theme, base_id = base.split("/") if "/" in base else (theme, base)
        roles, named, values = scheme_entries(files, base_theme, base_id)
    for key, value in table.items():
        if key in ("brand", "wheel"):
            for sub, v in value.items():
                if sub == "sun_drop":
                    values[sub] = v
                else:
                    roles[f"{key}.{sub}"] = v
        elif key == "palette":
            named = {**named, **value}
        elif key == "light":
            values[key] = value
        elif key not in ("name", "base"):
            roles[key] = value
    return roles, named, values


def resolve(roles, named, values):
    """Every role's opaque color, the ones left out worked out as the app does, plus
    `light` and `sun_drop`."""
    given = {k: parse_color(named[v[1:]] if v.startswith("$") else v) for k, v in roles.items()}
    light = values.get("light", to_lab(given["background"])[0] >= LIGHT_FROM)
    out = {}
    for key, rule, over in ROLES:
        if key in given:
            out[key] = given[key]
            continue
        if isinstance(rule, str):
            color = out[rule]
        elif isinstance(rule, tuple):
            color = oklab_mix(out["background"], out["text"], rule[light])
        else:
            color = rule(out, light)
        if over and over[0] in out:
            color = lift(color, out[over[0]], over[1])
        out[key] = color
    out["light"] = light
    out["sun_drop"] = values.get("sun_drop", 0.0)
    return out


def palettes(app):
    """Reads the site's themes from the app's theme files; returns each one's roles as
    (r, g, b) by key, with its `sun_drop` and `light`, under the scheme's id."""
    files = {}
    for theme in set(THEMES.values()):
        with open(os.path.join(app, THEMES_DIR, f"{theme}.toml"), "rb") as f:
            files[theme] = tomllib.load(f)
    return {scheme: resolve(*scheme_entries(files, theme, scheme)) for scheme, theme in THEMES.items()}


def block_logo(source):
    """The app's block logo patterns and spacings from its source, as a dict."""
    def rows(name):
        body = re.search(rf"const {name}: \[&str; \d+\] = \[(.*?)\];", source, re.S).group(1)
        return re.findall(r'"([.#a-z]+)"', body)

    def number(name):
        return int(re.search(rf"const {name}: usize = (\d+);", source).group(1))

    letters_body = re.search(r"const LETTERS: \[\[&str; \d+\]; \d+\] = \[(.*?)\n\];", source, re.S).group(1)
    r = rows("R")
    letters = [r if token == "R" else re.findall(r'"([.#]+)"', token)
               for token in re.findall(r"\bR\b|\[[^\]]*\]", letters_body)]
    bands = re.findall(r"Ink::(\w+)", re.search(r"const SUN_BANDS: [^=]+= \[(.*?)\];", source, re.S).group(1))
    out = {"sun": rows("SUN"), "bands": bands, "letters": letters, "waves": rows("WAVES")}
    for name in ["SUN_STRIPE_ROW", "SUN_THIN_ROWS", "SUN_FOOT", "RET", "WARM_ROWS", "SHADOW", "SUN_GAP", "WAVE_GAP"]:
        out[name.lower()] = number(name)
    return out


def runs(cells):
    """Horizontal runs of `cells`, {(x, y): color}, as SVG rects in wave pixels."""
    out = []
    for (x, y), color in sorted(cells.items(), key=lambda c: (c[0][1], c[0][0])):
        last = out[-1] if out else None
        if last and last[1] == y and last[0] + last[2] == x and last[4] == color and last[3] == 1:
            last[2] += 1
        else:
            out.append([x, y, 1, 1, color])
    return out


def rect(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'


def logo_svg(b, p):
    """The block mark, sun and `retsurf`, in wave pixels (a mark pixel is two), in palette
    `p`'s colors; returns the SVG, its size and where the waves start under it."""
    unit = 2
    ink = {"SunTop": "brand.sun_top", "Warm": "brand.warm", "SunBottom": "brand.sun_bottom",
           "Accent": "accent", "Text": "ink", "FarWave": "brand.far_wave"}
    color = lambda name: hex_color(p[ink[name]])
    letter_w = len(b["letters"][0][0])
    letters_at = len(b["sun"][0]) + b["sun_gap"]
    width = letters_at + letter_w * len(b["letters"])
    height = len(b["letters"][0]) + b["shadow"]
    foot = unit * height + b["sun_foot"]
    thin = b["sun_thin_rows"]
    shapes = []
    top = foot - (unit * (len(b["sun"]) - thin) + thin)
    for y, (row, band) in enumerate(zip(b["sun"], b["bands"])):
        step = unit if y < len(b["sun"]) - thin else 1
        h = step - 1 if y == b["sun_stripe_row"] else step
        lit = [x for x, c in enumerate(row) if c == "#"]
        shapes.append(rect(lit[0] * unit, top, (lit[-1] - lit[0] + 1) * unit, h, color(band)))
        top += step
    cells = {}
    for shadow in (True, False):
        fall = b["shadow"] if shadow else 0
        for i, letter in enumerate(b["letters"]):
            left = letters_at + i * letter_w
            for y, row in enumerate(letter):
                for x in (x for x, c in enumerate(row) if c == "#"):
                    if shadow:
                        name = "FarWave"
                    elif i < b["ret"]:
                        name = "Text"
                    elif y < b["warm_rows"] or (y == b["warm_rows"] and (left + x + y) % 2 == 0):
                        name = "Warm"
                    else:
                        name = "Accent"
                    cells[(left + x + fall, y + fall)] = color(name)
    shapes += [rect(x * unit, y * unit, w * unit, h * unit, c) for x, y, w, h, c in runs(cells)]
    w, h = width * unit, max(foot, height * unit)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'shape-rendering="crispEdges">{"".join(shapes)}</svg>\n')
    return svg, (w, h), height * unit + b["wave_gap"]


def pixel_sea_svg(b, p):
    """One period of the block logo's waves in the accent, in wave pixels; returns the SVG
    and its size."""
    cells = {(x, y): hex_color(p["accent"]) for y, row in enumerate(b["waves"]) for x, c in enumerate(row) if c != "."}
    w, h = len(b["waves"][0]), len(b["waves"])
    shapes = "".join(rect(*r) for r in runs(cells))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'shape-rendering="crispEdges">{shapes}</svg>\n')
    return svg, (w, h)


def recolor(svg, swaps):
    """`svg` with each `#rrggbb` in `swaps` replaced, in one pass."""
    return re.sub(r"#[0-9a-f]{6}", lambda m: swaps.get(m.group(0), m.group(0)), svg)


def sun_svg(drop, colors):
    """The icon's striped sun in its halo, `drop` diameters below its Night height and
    cut flat at the horizon; returns the SVG, its top and its height in the strip."""
    c = HALO_R
    center = SUN_Y + drop * 2 * R
    cut = min(2 * c, c + HORIZON - center)
    stripes = "".join(
        f'<rect y="{c + (y - ICON_SUN_Y) / ICON_SUN_R * R:.2f}" width="{2 * c}" height="{h / ICON_SUN_R * R:.2f}"/>'
        for y, h in ICON_STRIPES)
    bottom, coral, top = colors
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{2 * c:g}" height="{cut:.1f}">
  <defs>
    <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="0.3" stop-color="{coral}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
    <radialGradient id="halo"><stop offset="0.62" stop-color="{coral}" stop-opacity="0.22"/><stop offset="1" stop-color="{coral}" stop-opacity="0"/></radialGradient>
    <mask id="stripes"><rect width="{2 * c}" height="{2 * c}" fill="#fff"/><g fill="#000">{stripes}</g></mask>
  </defs>
  <circle cx="{c}" cy="{c}" r="{c}" fill="url(#halo)"/>
  <circle cx="{c}" cy="{c}" r="{R}" fill="url(#sun)" mask="url(#stripes)"/>
</svg>
'''
    return svg, center - c, cut


def hex_color(rgb):
    return "#" + "".join(f"{c:02x}" for c in rgb)


def mix(rgb, toward, share):
    """`rgb` moved `share` of the way to `toward`, channel by channel."""
    return tuple(round(c + (t - c) * share) for c, t in zip(rgb, toward))


def write(name, text):
    with open(name, "w") as out:
        out.write(text)


def main():
    app = sys.argv[1] if len(sys.argv) > 1 else APP
    banner = open(os.path.join(app, BANNER)).read()
    pals = palettes(app)
    blocks = block_logo(open(os.path.join(app, BLOCK_LOGO)).read())
    night, sand = pals[SOURCE], pals["sand"]
    TEAL, CORAL, LINE, SAND = (hex_color(c) for c in (night["accent"], night["brand.warm"], night["border"], sand["background"]))

    # Night's art, in Night's colors; every other theme recolors it.
    art = {}
    seam = polyline(lambda x: SEAM_HEIGHT / 2 + SEAM_AMP * math.sin(2 * math.pi * x / SEAM_PERIOD), -4, SEAM_PERIOD + 4, 2)
    art["seam"] = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SEAM_PERIOD}" height="{SEAM_HEIGHT}">'
                   f'<path d="{seam}" fill="none" stroke="{LINE}" stroke-width="1.5"/></svg>\n')

    # Shorelines: sand below the edge on the top one, above it on the bottom one.
    edge = lambda x: SHORE_HEIGHT / 2 + wave(x, SHORE_TILE, SHORE_PARTS)
    line = polyline(edge, -6, SHORE_TILE + 6, 2)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHORE_TILE}" height="{SHORE_HEIGHT}">'
    art["shore-top"] = (f'{svg}<path d="{line} V{SHORE_HEIGHT} H-6Z" fill="{SAND}"/>'
                        f'<path d="{line}" fill="none" stroke="{TEAL}" stroke-width="{FOAM}"/></svg>\n')
    art["shore-bottom"] = f'{svg}<path d="{line} V0 H-6Z" fill="{SAND}"/></svg>\n'

    css = [f'''/* Generated by tools/brand.py; edit that, not this. */

/* The sand band, in its theme's band colors. */
.band.sand {{
  --bg: var(--sand-bg);
  --surface: var(--sand-surface);
  --line: var(--sand-line);
  --ink: var(--sand-ink);
  --dim: var(--sand-dim);
  --teal: var(--sand-teal);
  --shore-h: {SHORE_HEIGHT}px;
}}
.sand::before {{ background: var(--art-shore-top) 0 100% repeat-x; }}
.sand::after {{ background: var(--art-shore-bottom) 0 0 repeat-x; }}

.hero {{
  --horizon-h: {HEIGHT}px;
  --sun-wide: {SUN_WIDE}px;
  --sun-narrow: {SUN_NARROW}px;
  --surfer-wide: {SURFER_WIDE}px;
  --surfer-narrow: {SURFER_NARROW}px;
}}

.sun {{
  top: var(--sun-top);
  width: {2 * HALO_R:g}px;
  height: var(--sun-h);
  margin-left: -{HALO_R:g}px;
  background: var(--art-sun) 0 0 / 100% 100% no-repeat;
}}
''']

    for name, y, stroke, opacity, tile, seconds, parts in WAVES:
        d = polyline(lambda x: y + wave(x, tile, parts), -6, tile + 6, 2)
        art[f"sea-{name}"] = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{tile}" height="{HEIGHT}">'
                              f'<path d="{d}" fill="none" stroke="{TEAL}" stroke-width="{stroke:.1f}" opacity="{opacity}"/></svg>\n')
        css.append(f'''
.sea-{name} {{
  left: -{tile}px;
  background: var(--art-sea-{name}) 50% 0 repeat-x;
  animation: sea-{name} {seconds}s linear infinite;
}}
@keyframes sea-{name} {{ to {{ transform: translateX({tile}px); }} }}
''')

    mascot = re.search(r'<g transform="translate\([\d. ]+\) rotate\([\d.]+\) scale\([\d.]+\)">(.*)</g>\s*</svg>', banner, re.S).group(1)
    bx, by, bw, bh = MASCOT_BOX
    box = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{bw * SURFER_SCALE:.1f}" height="{bh * SURFER_SCALE:.1f}" '
           f'viewBox="{bx} {by} {bw} {bh}">')
    art["surfer"] = f"{box}{mascot}</svg>\n"
    board, body = re.match(r"\s*(<ellipse[^>]*/>)(.*)", mascot, re.S).groups()
    art["board"] = f'{box}<g transform="rotate({WIPEOUT_TILT} 0 -3.2)">{board}</g></svg>\n'
    art["legs"] = f'{box}<g transform="{LEGS_UP}">{body}</g></svg>\n'

    _, fy, fstroke, _, ftile, fseconds, fparts = WAVES[-1]
    rest = fy - fstroke / 2 + SURFER_SINK - BOARD_BOTTOM * SURFER_SCALE

    def pose(u):
        x = (SURFER_WIDE - ftile * u) % ftile
        lean = math.degrees(math.atan(slope(x, ftile, fparts))) * SURFER_LEAN
        return f"translateY({wave(x, ftile, fparts):.2f}px) rotate({lean:.2f}deg)"

    frames = "\n".join(f"  {100 * i / SURFER_FRAMES:.2f}% {{ transform: {pose(i / SURFER_FRAMES)}; }}"
                       for i in range(SURFER_FRAMES + 1))
    css.append(f'''
.surfer {{
  top: {rest - bh * SURFER_SCALE:.2f}px;
  width: {bw * SURFER_SCALE:.1f}px;
  height: {bh * SURFER_SCALE:.1f}px;
  margin-left: {bx * SURFER_SCALE:.1f}px;
  transform-origin: {-bx * SURFER_SCALE:.1f}px 100%;
  transform: {pose(0)};
  background: var(--art-surfer) 0 0 / 100% 100% no-repeat;
  animation: surf {fseconds}s linear infinite;
}}
@keyframes surf {{
{frames}
}}

.board {{ background-image: var(--art-board); }}
/* The front wave meets a point behind the surfer this much sooner. */
.legs {{
  margin-left: {bx * SURFER_SCALE - WIPEOUT_GAP:.1f}px;
  background-image: var(--art-legs);
  animation-delay: -{fseconds * WIPEOUT_GAP / ftile:.3f}s;
}}
''')

    # The default first: its `:root` would outweigh a picked theme's block coming before it.
    for name in [DEFAULT, *(t for t in THEMES if t != DEFAULT)]:
        p = pals[name]
        theme_id = name
        folder = "" if name == SOURCE else f"{theme_id}/"
        os.makedirs(os.path.join(ART, folder), exist_ok=True)
        band_from, band_map = (p, LIGHT_BAND) if p["light"] else (sand, SAND_PALETTE)
        tint = 0 if p["light"] else SUNSET_TINT
        band_color = mix(p["surface"] if p["light"] else sand["background"], p["brand.warm"], tint)
        band_colors = {prop: band_from[field] for prop, field in band_map.items()}
        band_colors.update({prop: mix(band_colors[prop], p["brand.warm"], tint) for prop in SUNSET_LIT})
        swaps = {hex_color(night[f]): hex_color(p[f]) for f in RECOLORED}
        swaps[SAND] = hex_color(band_color)
        sun, sun_top, sun_h = sun_svg(p["sun_drop"], (hex_color(night["brand.sun_bottom"]), CORAL, hex_color(night["brand.sun_top"])))
        swaps.update({hex_color(drawn): hex_color(p[role]) for role, drawn in MASCOT_DRAWN.items()})
        for key, svg in {**art, "sun": sun}.items():
            write(os.path.join(ART, folder, f"{key}.svg"), recolor(svg, swaps))

        shared = {prop: p[field] for prop, field in PALETTE.items()}
        hover = mix(shared["teal"], (255, 255, 255), HOVER_LIGHTEN)
        # The alternating band: halfway from the page to its surfaces.
        band = tuple((a + b) // 2 for a, b in zip(p["background"], p["surface"]))
        props = [f"color-scheme: {'light' if p['light'] else 'dark'}", f"--scheme: {theme_id}"]
        props += [f"--{prop}: {hex_color(rgb)}" for prop, rgb in shared.items()]
        props += [f"--{prop}-rgb: {', '.join(map(str, shared[prop]))}" for prop in TRANSLUCENT]
        props += [f"--teal-hover: {hex_color(hover)}", f"--band: {hex_color(band)}", f"--sand: {hex_color(band_color)}"]
        props += [f"--sand-{prop}: {hex_color(rgb)}" for prop, rgb in band_colors.items()]
        props += [f"--sun-y: {SUN_Y + p['sun_drop'] * 2 * R:g}px", f"--sun-top: {sun_top:.2f}px", f"--sun-h: {sun_h:.1f}px"]
        # A sun risen past the strip's top needs that much room above it.
        props.append(f"--sun-room: {max(0.0, -sun_top):.2f}px")
        props += [f'--art-{key}: url("images/brand/{folder}{key}.svg")' for key in ["sun", *art]]
        if THEMES[name] == RETRO:
            logo, logo_size, sea_top = logo_svg(blocks, p)
            sea, sea_size = pixel_sea_svg(blocks, p)
            write(os.path.join(ART, folder, "logo.svg"), logo)
            write(os.path.join(ART, folder, "pixel-sea.svg"), sea)
            props += [f'--art-{key}: url("images/brand/{folder}{key}.svg")' for key in ["logo", "pixel-sea"]]
        body = "".join(f"  {line};\n" for line in props)
        selector = f':root,\n[data-theme="{theme_id}"]' if name == DEFAULT else f'[data-theme="{theme_id}"]'
        css.append(f"\n/* The app's `{theme_id}` theme. */\n{selector} {{\n{body}}}\n")
        if name == AUTO_LIGHT:
            nested = "".join(f"    {line};\n" for line in props)
            css.append(f"@media (prefers-color-scheme: light) {{\n  :root:not([data-theme]) {{\n{nested}  }}\n}}\n")
    logo_w, logo_h = logo_size
    tile, sea_h = sea_size
    pixel_css = []
    for px, at in [(PIXEL, ".hero"), (PIXEL_NARROW, None)]:
        rules = f'''{at or "  .hero"} {{
{"  " if not at else ""}  --pixel-h: {(sea_top + sea_h) * px}px;
{"  " if not at else ""}  --logo-w: {logo_w * px}px;
{"  " if not at else ""}  --logo-h: {logo_h * px}px;
{"  " if not at else ""}  --pixel-sea-top: {sea_top * px}px;
{"  " if not at else ""}  --pixel-sea-h: {sea_h * px}px;
{"  " if not at else ""}  --pixel-tile: {tile * px}px;
{"  " if not at else ""}}}
'''
        narrow = "  .pixel-sea { animation-name: pixel-sea-narrow; }\n"
        pixel_css.append(rules if at else f"@media (max-width: 640px) {{\n{rules}{narrow}}}\n")
    css.append(f'''
/* Retro: the app's block logo over its pixel waves, which step a period per cycle. */
{pixel_css[0]}.block-logo {{
  top: 0;
  width: var(--logo-w);
  height: var(--logo-h);
  margin-left: calc(var(--logo-w) / -2);
  background: var(--art-logo) 0 0 / 100% 100% no-repeat;
}}
.pixel-sea {{
  top: var(--pixel-sea-top);
  height: var(--pixel-sea-h);
  left: calc(-1 * var(--pixel-tile));
  right: 0;
  background: var(--art-pixel-sea) 0 0 / var(--pixel-tile) 100% repeat-x;
  animation: pixel-sea {PIXEL_SEA_SECONDS}s steps({tile}) infinite;
}}
{pixel_css[1]}@keyframes pixel-sea {{ to {{ transform: translateX({tile * PIXEL}px); }} }}
@keyframes pixel-sea-narrow {{ to {{ transform: translateX({tile * PIXEL_NARROW}px); }} }}
''')
    write(CSS, "".join(css))


if __name__ == "__main__":
    main()
