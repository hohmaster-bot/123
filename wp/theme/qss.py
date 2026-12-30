"""QSS from theme tokens (package 21; package 67: the design tokens): pure Python, no Qt, testable without PySide6.

tokens(theme) -> {flat token: text}: colors by name, fonts as font_<name>, and the scalars of the theme.
build(theme, template=None) -> the QSS text: for each rule of the template (data: qss_template.json)
    "<selector> {\n    <property>: <value>;\n}\n" with {token} replaced; rules are joined by an empty line.
A {token} the theme does not have -> ThemeError (reason missing_token).
build_qss(theme, scale=1.0, fallback=None, density=...) (package 32): the style sheet of the window. A token the theme
lacks comes from its own colours ("derived" of the schema), else from the fallback theme (default: the shipped dark or
light one, by the brightness of its background); #rrggbbaa colours become rgba(r, g, b, a) (Qt reads an 8-digit #hex
as #aarrggbb). scaled(...) gives the same token values to the UI (gaps of the layouts, colours of the flasks).
Package 33 (owner, closes Q216): fonts(theme, family, numbers, size, installed, system) -> the font tokens: the app
setting font_family over the theme family over the system UI font; font_family_numbers over fonts.numbers over the
family; a family that is not installed falls back. The body size = the app setting font_size; the other sizes keep
their ratio to the body (the whole scale moves); ui_scale multiplies on top.
Package 67 (UI/DESIGN_SYSTEM.md 12, UI/DESIGN_ADDENDUM_1.md 5-8), all computed by scaled() and never stored:
    font_*    never under min_font_px AFTER the scale (80 % does not make a 10 px text);
    line_*    the line height of each font size (16 / 18 / 20 / 24 / 30 / 36 at 100 %);
    space_1 .. space_8 = 4 .. 32 px, times the scale and the density (compact 0.75 / normal 1 / roomy 1.25);
    control, control_main = the height of a button 28 and of the main button 32, times the scale only, never under
    min_target (24): the density never makes a control smaller; *_in = the same without the 1 px border, *_focus
    without the 2 px focus ring; pad / pad_focus the same for the side padding;
    accent_hover, accent_pressed = the accent moved away from its text (the text only gets easier to read);
    icon_* = the small pictures of check boxes and arrows, for a dark or a light window.
Qt reads px of a style sheet as LOGICAL pixels: the Windows scale (125 %, 150 %) is applied once by Qt itself on top of
ui_scale, never by this module.
"""
import functools
import io
import json
import os
import re

from wp.theme import contrast as ct

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
TEMPLATE = os.path.join(FOLDER, "qss_template.json")
SCHEMA = os.path.join(FOLDER, "theme_schema.json")
ICONS = os.path.join(FOLDER, "icons")
SKINS = os.path.join(FOLDER, "skins")   # package 97: the pictures of the skins
_TOKEN = re.compile(r"\{([a-z_0-9]+)\}")
INDENT = "    "
SIZES = ("caption", "body", "label", "number", "number_big", "number_hero")
BODY = "body"
NORMAL = "normal"                      # the density when none is given
BRIGHT = 0.18                          # a background over this luminance = a light theme
SIDES = 2                              # a border stands on both sides
HEX, RGB_AT, NEWLINE = 16, (1, 3, 5), "\n"      # "#rrggbb"


class ThemeError(ValueError):
    def __init__(self, text, reason, **params):
        super().__init__(text)
        self.reason = reason
        self.params = params


def _json(path):
    """A data file of the look, read once while it is the same (package 90: it was read for every painted number). Read only."""
    return _read(path, os.stat(path).st_mtime_ns)


@functools.lru_cache(maxsize=None)
def _read(path, _changed):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def load_template(path=TEMPLATE):
    return _json(path)["rules"]


def tokens(theme):
    out = {k: str(v) for k, v in dict(theme.get("colors", {})).items()}
    for k, v in dict(theme.get("fonts", {})).items():
        out["font_" + k] = str(v)
    for k in ("radius", "border_width", "icon_style", "overlay_opacity", "tube_gloss"):
        if k in theme:
            out[k] = str(theme[k])
    out["skin"] = str(theme.get("skin") or "")       # package 97: who paints it (wp/ui/skins); "" = this style sheet alone
    return out


def _fill(text, toks):
    def sub(m):
        if m.group(1) not in toks:
            raise ThemeError("the theme has no token %r" % m.group(1), "missing_token", values=(m.group(1),),
                             token=m.group(1))
        return toks[m.group(1)]
    return _TOKEN.sub(sub, text)


def _render(rules, toks):
    blocks = []
    for r in rules:
        body = "".join("%s%s: %s;\n" % (INDENT, prop, _fill(value, toks)) for prop, value in r["declarations"])
        blocks.append("%s {\n%s}\n" % (r["selector"], body))
    return "\n".join(blocks)


def build(theme, template=None):
    return _render(load_template() if template is None else template, tokens(theme))


def load_shell(path=TEMPLATE):
    return _json(path)["shell"]


_HEX8 = re.compile(r"^#([0-9A-Fa-f]{2})([0-9A-Fa-f]{2})([0-9A-Fa-f]{2})([0-9A-Fa-f]{2})$")


def qt_color(value):
    """#rrggbbaa -> rgba(r, g, b, a); anything else unchanged."""
    m = _HEX8.match(str(value))
    if not m:
        return str(value)
    return "rgba(%s)" % ", ".join(str(int(x, 16)) for x in m.groups())


# ------------------------------------------------------------------ what an own theme lacks

def is_light(theme):
    back = dict(theme.get("colors", {})).get("background")
    return bool(back) and ct.luminance(back) > BRIGHT


def fallback_of(theme):
    """The shipped theme that gives the missing tokens: dark, or light for a theme with a bright background."""
    from wp.theme import themes
    tid = themes.LIGHT if is_light(theme) else themes.DEFAULT
    return next(e for e in themes.shipped().entries if e["id"] == tid)


def all_colors(theme, base):
    """Every colour: the own ones, then the derived ones (own colours too), then the fallback theme."""
    return dict(derived(base["colors"]), **derived(theme.get("colors", {})))


def derived(own):
    """With the colours that come from other ones; a source may be derived itself (the order of the schema)."""
    out = dict(own)
    for k, src in _json(SCHEMA)["derived"].items():
        if k not in out and src in out:
            out[k] = out[src]
    return out


# ------------------------------------------------------------------ fonts

def fonts(theme, family="", numbers="", size=None, installed=None, system=None):
    """The font tokens before the scale: {font_family, font_numbers, font_caption .. font_number_hero}."""
    f = dict(theme.get("fonts", {}))
    have = None if installed is None else set(installed)

    def ok(name):
        return bool(name) and (have is None or name in have)

    if not family and have:            # package 67: Segoe UI Variable (Windows 11) in the place of Segoe UI
        better = load_shell()["family_better"].get(f.get("family"), ())
        family = next((n for n in better if n in have), "")
    fam = family if ok(family) else (f.get("family") if ok(f.get("family")) else (system or f.get("family") or ""))
    num = numbers if ok(numbers) else (f.get("numbers") if ok(f.get("numbers")) else fam)
    tbase = float(f.get(BODY) or 0) or None
    base = float(size) if size else (tbase or 0.0)
    out = {"font_family": fam, "font_numbers": num, "font_body": _num(base)}
    for k in SIZES:
        if k != BODY and f.get(k) is not None:
            out["font_" + k] = _num(float(f[k]) * base / tbase if tbase else float(f[k]))
    return out


def _num(v):
    return str(int(v)) if float(v) == int(v) else str(v)


def _px(v):
    return str(int(round(v)))


# ------------------------------------------------------------------ the tokens of the window

def _sizes(toks, shell, scale, density):
    """The computed sizes (package 67): line heights, spaces, the heights of the controls."""
    out, step = {}, scale * float(shell["density"][density])
    for name in SIZES:
        if "font_" + name in toks:
            ref, line = shell["line_heights"][name]
            out["line_" + name] = _px(float(toks["font_" + name]) * line / ref)
    for name, v in shell["spaces"].items():
        out[name] = _px(max(1.0, v * step))
    if "font_body" in toks:                     # the small picture beside a name grows with the text
        out["icon"] = _px(float(toks["font_body"]) * shell["icon_px"] / shell["icon_text_px"])
    border, ring = float(toks.get("border_width", 1)), shell["focus_px"]
    for name, v in shell["controls"].items():
        h = max(float(shell["min_target"]), v * scale)        # the density never makes a control smaller
        out[name] = _px(h)
        out[name + "_in"], out[name + "_focus"] = _px(h - SIDES * border), _px(h - SIDES * ring)
    for name, v in shell["cards"].items():        # package 93: the small card of a number
        out[name] = _px(v * scale)
    for name, v in shell["grid"].items():         # package 94: the buttons and the cells of the new screen
        h = v * scale
        out[name], out[name + "_in"], out[name + "_focus"] = _px(h), _px(h - SIDES * border), _px(h - SIDES * ring)
        out[name + "_key"] = _px(h - border - shell["key_edge_px"])         # package 94B: the thick lower edge of a key
        out[name + "_part"] = _px(h - SIDES * (border + 1))                 # a part of a strip: its frame and its margin
        out[name + "_part_on"] = _px(h - SIDES * (border + 1 + ring))
        out[name + "_double"] = _px(h - SIDES * shell["key_edge_px"])
    out["key_px"] = _px(shell["key_edge_px"])
    if "font_body" in toks:
        out["font_value"] = _px(float(toks["font_body"]) * shell["value_px"] / shell["icon_text_px"])
        out["font_big_tab"] = out["font_value"]
    if "font_label" in toks:                      # package 101, B6: a heading is one px larger than its block's words
        out["font_heading"] = _px(float(toks["font_label"]) + scale)
    pad = float(out["space_2"])
    out["pad"], out["pad_focus"] = _px(pad), _px(max(0.0, pad + border - ring))
    target = max(float(shell["min_target"]), shell["min_target"] * scale)
    out["target"], out["target_in"], out["target_next"] = _px(target), _px(target - SIDES * border), _px(target + border)
    out["pad_small"] = _px(max(float(shell["spaces"]["space_1"]), float(out["space_1"])))    # "-1" stays a hit area wide
    out["pad_small_focus"] = _px(max(0.0, float(out["pad_small"]) + border - ring))     # package 87B: the ring takes no letter
    out["target_pair"] = _px(SIDES * (target + border))       # the two arrows of a number field side by side
    out["control_tab"] = _px(float(out["control"]) - border - shell["tab_line_px"])
    out["focus_px"], out["tab_line"] = _px(ring), _px(shell["tab_line_px"])
    for name, side in (("", pad + border), ("_small", float(out["pad_small"]) + border)):      # package 97: the ends of a painted button lie in its padding
        end = min(float(shell["skin_end_px"]), side)
        out["skin_end" + name], out["skin_pad" + name] = _px(end), _px(side - end)
    if "line_label" in out:                       # a title of a skin is as high as that of the plain styles, whatever its letters are
        out["title_line"] = _px(float(out["line_label"]))             # package 101: a heading is one px larger
    out["scroll_bar"] = _px(shell["scroll_bar_px"] * max(scale, 1.0))
    return out


def _colours(toks, shell):
    """Computed colours: the accent under the mouse / pressed (away from its text), the little pictures."""
    accent, text = toks["accent"], toks["accent_text"]
    away = ct.WHITE if ct.luminance(text) < ct.luminance(accent) else ct.BLACK
    side = "light" if ct.luminance(toks["background"]) > BRIGHT else "dark"
    on = "light" if ct.luminance(accent) > BRIGHT else "dark"
    out = {"accent_" + k: ct.mix(accent, away, share) for k, share in shell["accent_shift"].items()}
    out["key_edge_main"] = toks.get("key_edge_main") or ct.mix(accent, ct.BLACK, shell["key_edge_shade"])      # always darker: the key stands out
    for name in shell["icons"]:
        out["icon_" + name] = os.path.join(ICONS, "%s_%s.svg" % (name, on if name == "check" else side)).replace(
            os.sep, "/")
    return out


def scaled(theme, scale=1.0, fallback=None, shell=None, fonts=None, density=NORMAL):
    """Flat tokens of the theme over the fallback theme; fonts and spaces times the scale, no text under min_font_px;
    `fonts` (package 33: the result of fonts()) replaces the theme fonts before the scale."""
    shell = load_shell() if shell is None else shell
    base = fallback_of(theme) if fallback is None else fallback
    toks = tokens(base)
    toks.update(tokens(theme))
    toks.update(all_colors(theme, base))
    toks.setdefault("font_numbers", toks.get("font_family", ""))
    toks.update(dict(fonts or {}))
    for k in shell["scaled"]:
        if k in toks:
            v = float(toks[k]) * float(scale)
            toks[k] = _px(max(v, float(shell["min_font_px"])))
    toks.update(_sizes(toks, shell, float(scale), density))
    toks.setdefault("disabled_text", toks["muted"])
    toks.setdefault("note_mark_text", toks["accent_text"])
    toks.update(_colours(toks, shell))
    return {k: qt_color(v) for k, v in toks.items()}


def build_qss(theme, scale=1.0, fallback=None, template=None, fonts=None, density=NORMAL):
    """The QSS text of the window shell (package 32): the template rules, then the shell rules."""
    shell = load_shell()
    rules = (load_template() + shell["rules"]) if template is None else template
    toks = scaled(theme, scale, fallback, shell, fonts, density)
    if template is None and toks.get("skin"):          # package 97: what the painter of the skin does not paint itself
        rules = rules + _json(TEMPLATE)["skin"]
        toks.update(skin_pictures=os.path.join(SKINS, toks["skin"]).replace(os.sep, "/"), font_title=str(theme["fonts"].get("title") or toks["font_family"]),
                    font_title_px=_px(float(toks["font_label"]) * float(theme["fonts"].get("title_size", 100)) / 100))
    return _render(rules, toks)


def lite_qss(toks, opacity, sizes):
    """The rules of the Lite mode over the same style (package 75): the plate of `opacity` percent, the sizes of section 9."""
    rgb = ", ".join(str(int(toks["surface"][i:i + SIDES], HEX)) for i in RGB_AT)
    own = dict(toks, plate="rgba(%s, %d%%)" % (rgb, int(opacity)), **{"lite_" + k: str(v) for k, v in sizes.items()})
    rules = _json(TEMPLATE)["lite"]
    if toks.get("skin"):                         # package 97: the plate is painted; its square must not look out behind it
        rules = rules + _json(TEMPLATE)["skin"][:1]
    return NEWLINE + _render(rules, own)
