"""Contrast of the theme colours (package 67, design addendum 1, items 1-4 and 13): pure numbers, no Qt.

luminance(color), contrast_ratio(a, b): WCAG 2.x on opaque colours (an alpha part is ignored there).
over(color, under): an #rrggbbaa colour composited over an opaque one (sRGB values, as the screen does it).
pair_ratio(fg, bg): the WORST contrast of the pair: a background with alpha is checked over black and over white.
text_limit(px, bold): 4.5, or 3.0 for a large text (24 px, or 18.66 px bold): a number of 18 px is NOT large.
pairs(schema) / check_pairs(theme, schema): the real token pairs of theme_schema.json ("pairs") with their limits.
fill_range(color): the lightest and the darkest colour of the glass gradient of a flask (LIQUID, like QColor.lighter).
flask_rows(theme): every resource colour against the empty part: its own ratio and that of the darkest place of the glass.
overlay_contrast(theme): the text on the plate of the Lite overlay (surface with overlay_opacity) over black and white.
"""
import colorsys

CHANNEL_MAX = 255.0                    # WCAG 2 relative luminance (not a game rule)
LOW_LIMIT = 0.03928
LOW_DIVISOR = 12.92
GAMMA_OFFSET = 0.055
GAMMA = 2.4
WEIGHT_R, WEIGHT_G, WEIGHT_B = 0.2126, 0.7152, 0.0722
FLARE = 0.05
HEX = 16
HALF = 0.5
PLACES = 2                             # a ratio is shown with 2 decimals
BLACK, WHITE = "#000000", "#ffffff"
BACKDROPS = (BLACK, WHITE)             # what may lie behind a half-transparent plate: the two extremes
RGB = (1, 3, 5)                        # where the channels start in "#rrggbbaa"
ALPHA_AT = 7
PCT = 100.0
LIQUID = (120, 106)                    # the glass gradient in percent: the top lighter, the bottom darker (wp/ui/tube.py)
FLASKS = ("hp", "balance", "mana", "spirit", "comfort", "pool", "temp_hp")
UI = "ui"                              # the kind of a pair that is not a text: 3 : 1


def linear(c):
    """One sRGB channel 0..255 -> linear light 0..1."""
    c = c / CHANNEL_MAX
    return c / LOW_DIVISOR if c <= LOW_LIMIT else ((c + GAMMA_OFFSET) / (1 + GAMMA_OFFSET)) ** GAMMA


def channels(color):
    return tuple(int(color[i:i + 2], HEX) for i in RGB)


def alpha(color):
    return int(color[ALPHA_AT:ALPHA_AT + 2], HEX) / CHANNEL_MAX if len(color) > ALPHA_AT else 1.0


def hex_of(values):
    return "#" + "".join("%02x" % max(0, min(int(CHANNEL_MAX), int(v + HALF))) for v in values)


def luminance(color):
    """The relative luminance of #rrggbb (the alpha part, if any, is ignored: composite first, over())."""
    r, g, b = channels(color)
    return WEIGHT_R * linear(r) + WEIGHT_G * linear(g) + WEIGHT_B * linear(b)


def contrast_ratio(color_a, color_b):
    """(lighter + 0.05) / (darker + 0.05), 1 .. 21 (WCAG 2.x)."""
    la, lb = luminance(color_a), luminance(color_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + FLARE) / (lo + FLARE)


def mix(color, other, share):
    """`share` 0..1 of `other` in `color` (opaque)."""
    return hex_of(a * (1 - share) + b * share for a, b in zip(channels(color), channels(other)))


def over(color, under):
    return mix(under, color, alpha(color))


def pair_ratio(fg, bg):
    """The worst ratio of a token pair: alpha of both is composited, a half-transparent background over every backdrop."""
    out = []
    for back in (BACKDROPS if alpha(bg) < 1 else (bg,)):
        ground = over(bg, back)
        out.append(contrast_ratio(over(fg, ground), ground))
    return min(out)


def text_limit(px, bold, schema):
    large = px >= schema["large_px"] or (bold and px >= schema["large_bold_px"])
    return schema["contrast_min_large"] if large else schema["contrast_min"]


def limit_of(kind, schema):
    """The limit of a pair: "ui" = 3 : 1; else `kind` is the smallest font token the pair is used with."""
    if kind == UI:
        return schema["contrast_min_ui"]
    px, weight = schema["type"][kind]["px"], schema["type"][kind]["weight"]
    return text_limit(px, weight >= schema["bold_weight"], schema)


def check_pairs(theme, schema):
    """((fg, bg, ratio rounded, limit, ok, element), ...) for every pair whose colours the theme has; `element` names
    what becomes hard to read (i18n contrast.<element>)."""
    colors = theme.get("colors") or {}
    out = []
    for fg, bg, kind, element in schema["pairs"]:
        if fg in colors and bg in colors:
            r, need = pair_ratio(colors[fg], colors[bg]), limit_of(kind, schema)
            out.append((fg, bg, round(r, PLACES), need, r >= need, element))
    return tuple(out)


def _valued(color, factor):
    """The brightness (HSV value) times `factor`; what is over the white loses colour, as QColor.lighter does."""
    h, s, v = colorsys.rgb_to_hsv(*(c / CHANNEL_MAX for c in channels(color)))
    v *= factor
    if v > 1:
        s, v = max(0.0, s - (v - 1)), 1.0
    return hex_of(c * CHANNEL_MAX for c in colorsys.hsv_to_rgb(h, s, v))


def fill_range(color):
    return _valued(color, LIQUID[0] / PCT), _valued(color, PCT / LIQUID[1])


def flask_rows(theme):
    """((token, ratio of the colour to the empty part, ratio of the darkest place), ...)."""
    c = theme["colors"]
    return tuple((t, round(contrast_ratio(c[t], c["tube_empty"]), PLACES),
                  round(contrast_ratio(fill_range(c[t])[1], c["tube_empty"]), PLACES)) for t in FLASKS)


def overlay_contrast(theme):
    """(the worst ratio, {backdrop: ratio}) of the text on the Lite plate: surface at overlay_opacity percent."""
    share = float(theme["overlay_opacity"]) / PCT
    text, surface = theme["colors"]["text"], theme["colors"]["surface"]
    got = {back: contrast_ratio(text, mix(back, surface, share)) for back in BACKDROPS}
    return min(got.values()), got
