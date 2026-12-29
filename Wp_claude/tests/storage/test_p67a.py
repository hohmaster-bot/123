"""Package 67 part A (pure, no Qt): the tokens, the contrast of the real pairs, the flasks, the colour-blind check, the
plate of the Lite overlay, the sizes. Expected numbers by hand from UI/DESIGN_ADDENDUM_1.md, WCAG 2 and Sharma 2005.
Run: python Wp_claude/tests/storage/test_p67a.py"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from _runner import ROOT, Suite  # noqa: E402

import ui_spacing  # noqa: E402

from wp.theme import contrast as ct  # noqa: E402
from wp.theme import qss, system_contrast, themes, vision  # noqa: E402

S = Suite("test_p67a")
IDS = ("dark", "light", "grey_blue")
SHIPPED = {t: themes.shipped().find(t) for t in IDS}
SCHEMA = themes.SCHEMA
SHELL = qss.load_shell()
DENSITIES = ("compact", "normal", "roomy")


def i18n(lang):
    with io.open(os.path.join(ROOT, "wp", "i18n", lang + ".json"), encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ contrast
# #ffffff at alpha 0x80 = 128 / 255 = 0.502 over black = 0.502 x 255 = 128 = #808080; over itself (white) = white
S.case("alpha", "addendum 1: alpha is composited over the background: half white over black #808080, over white #ffffff",
       ("#808080", "#ffffff"))(lambda: (ct.over("#ffffff80", "#000000"), ct.over("#ffffff80", "#ffffff")))
# black text on a half-transparent white plate: over black the plate is #808080: luminance 0.2159 -> 0.2659 / 0.05 = 5.32
S.case("alpha-worst", "addendum 1: a half-transparent background counts with its WORST backdrop: black on half white over "
       "black = 5.32", 5.32)(lambda: round(ct.pair_ratio("#000000", "#ffffff80"), 2))
# white text on a half-transparent black plate: over white it is 255 x 127 / 255 = 127 = #7f7f7f, luminance 0.2122 ->
# 1.05 / 0.2622 = 4.00; over black it is 21: here the worst is the WHITE behind it
S.case("alpha-worst-white", "addendum 1: ... and white on half black over white = 4.00, not 21", 4.0)(
    lambda: round(ct.pair_ratio("#ffffff", "#00000080"), 2))
S.case("large", "addendum 1 item 1: 4.5 for 18 px and for 18 px bold; 3 from 24 px and from 18.66 px bold",
       (4.5, 4.5, 4.5, 3, 3))(lambda: tuple(ct.text_limit(px, b, SCHEMA) for px, b in (
           (18, False), (18, True), (20, False), (24, False), (18.66, True))))
S.case("shipped-pass", "addendum 1 item 1: a failing pair of a shipped theme FAILS this test", [])(
    lambda: [(t, r) for t in IDS for r in ct.check_pairs(SHIPPED[t], SCHEMA) if not r[4]])


def _pairs_there():
    """The pairs the addendum names + every chip background the theme has."""
    have = {(p[0], p[1]) for p in SCHEMA["pairs"]}
    want = {("text", "background"), ("text", "surface"), ("muted", "background"), ("muted", "surface"),
            ("accent_text", "accent"), ("button_secondary_text", "button_secondary"),
            ("button_danger_text", "button_secondary"), ("overlay_text", "background_overlay")}
    want |= {("chip_text", c) for c in SCHEMA["colors"] if c.startswith("chip_") and c != "chip_text"}
    want |= {("chip_text", "overload_chip")}
    want |= {(a, b) for a in ("focus_ring", "control_outline") for b in ("background", "surface")}
    return sorted(want - have)


S.case("pairs-there", "addendum 1 item 1: every pair it names is checked", [])(_pairs_there)
S.case("not-low-on-purpose", "addendum 1 item 2: muted passes 4.5 in every shipped theme (Grey-blue had 4.36 / 3.82)",
       [True] * 3)(lambda: [min(ct.contrast_ratio(SHIPPED[t]["colors"]["muted"], SHIPPED[t]["colors"][b])
                                for b in ("background", "surface")) >= 4.5 for t in IDS])


def _own_warns():
    own = json.loads(json.dumps(SHIPPED["dark"]))
    own["colors"]["muted"] = "#333333"
    names = {w[1][4] for w in themes.warnings(own)}
    text = i18n("ru")
    return bool(names), [n for n in names if "contrast." + n not in text], themes.check(own) in (None, (), [])


S.case("own-named", "addendum 1 item 1: an own theme only warns, and the warning NAMES the element", (True, [], True))(
    _own_warns)
S.case("names-all", "addendum 1 item 1: every element name of the pairs has its Russian and English text", [])(
    lambda: [(lang, p[3]) for lang in ("ru", "en") for p in SCHEMA["pairs"] if "contrast." + p[3] not in i18n(lang)])


def _semantic():
    """success / info / danger are fills; as a text colour only the checked tokens are allowed."""
    rules = qss.load_template() + SHELL["rules"]
    return sorted({v for r in rules for k, v in r["declarations"] if k == "color"} & {"{success}", "{info}", "{danger}"})


S.case("semantic", "addendum 1 item 2: success / info / danger are never a plain text colour", [])(_semantic)

# ------------------------------------------------------------------ flasks
S.case("flask-fill", "addendum 1 item 3: the full part is 3 : 1 from the empty part, at the darkest place of the glass too",
       [])(lambda: [(t, r) for t in IDS for r in ct.flask_rows(SHIPPED[t]) if min(r[1:]) < 3])
S.case("flask-outline", "addendum 1 item 3: the outline of the flask is 3 : 1 from the block", [True] * 3)(
    lambda: [ct.contrast_ratio(SHIPPED[t]["colors"]["control_outline"], SHIPPED[t]["colors"]["surface"]) >= 3
             for t in IDS])
S.case("flask-dark", "package 97 A2.3 (over addendum 1 item 3): the empty part is dark in the dark and the blue style, sand in the light one",
       [True, "#cfc6b4", True])(
    lambda: [SHIPPED[t]["colors"]["tube_empty"] if t == "light" else ct.luminance(SHIPPED[t]["colors"]["tube_empty"]) < 0.05 for t in IDS])
# #804020 x 1.2 = 153.6, 76.8, 38.4 = #9a4d26; / 1.06 = 120.75, 60.4, 30.2 = #793c1e
S.case("flask-range", "the glass gradient: #804020 at 120 % and at 1 / 1.06 of its brightness", ("#9a4d26", "#793c1e"))(
    lambda: ct.fill_range("#804020"))

# ------------------------------------------------------------------ colour vision
SHARMA = (((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425), ((50, 2.5, 0), (73, 25, -18), 27.1492),
          ((50, 2.5, 0), (50, 3.1736, 0.5854), 1.0), ((50, -1, 2), (50, 0, 0), 2.3669),
          ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644))
S.case("ciede2000", "Sharma, Wu, Dalal 2005, the test table of CIEDE2000", [x[2] for x in SHARMA])(
    lambda: [round(vision.ciede2000(a, b), 4) for a, b, _v in SHARMA])
S.case("grey-stays", "Machado 2009: a grey looks the same with every colour vision (the rows add up to 1)",
       ["#808080"] * 3)(lambda: [vision.simulate("#808080", k) for k in vision.KINDS])


def _red_green():
    """Pure red and the green of the same lightness: far apart normally, much closer for a red-green blind eye."""
    red, green = "#d02020", "#507f00"
    d = {k: vision.delta_e(vision.simulate(red, k), vision.simulate(green, k)) for k in ("normal",) + tuple(vision.KINDS)}
    return d["normal"] > 50, d["deuteranopia"] < d["normal"] / 2, d["protanopia"] < d["normal"] / 2


S.case("simulates", "Machado 2009: red and green come together with protanopia and deuteranopia", (True, True, True))(
    _red_green)
S.case("closest-simulated", "addendum 1 item 12: the closest pair is looked for AFTER the simulation: red and green are the "
       "closest for a deuteranope, the two blues for a normal eye", (("blue", "sky"), ("red", "green")))(
    lambda: tuple(vision.closest({"colors": {"red": "#b04020", "green": "#6f6b00", "blue": "#1040c0", "sky": "#3070e8"}},
                                 ("red", "green", "blue", "sky"), k)[0][1:] for k in ("normal", "deuteranopia")))
S.case("unmarked", "addendum 1 item 12: a pair with the same sign, the same name or no sign at all is named",
       (("a", "b"), ("a", "c"), ("a", "d")))(
    lambda: vision.unmarked(((1, "a", "b"), (1, "a", "c"), (1, "a", "d"), (1, "a", "e")),
                            {"a": ("A", "*"), "b": ("B", "*"), "c": ("A", "+"), "e": ("E", "o")}))


def _all_pairs():
    signs, bad = vision.marks(SCHEMA), []
    for t in IDS:
        for group, tokens in vision.GROUPS.items():
            for kind in vision.KINDS:
                got = vision.closest(SHIPPED[t], tokens, kind)
                bad += [(t, group, kind) + p for p in vision.unmarked(got, signs)]
    return bad


S.case("marked", "addendum 1 item 12: colour is never the only sign: every pair has two names and two signs", [])(_all_pairs)
S.case("marks-names", "addendum 1 item 12: the name of every mark exists in Russian and English", [])(
    lambda: [(lang, k) for lang in ("ru", "en") for k, _s in vision.marks(SCHEMA).values() if k not in i18n(lang)])
S.case("groups", "addendum 1 item 12: every AC layer colour and every resource colour of the themes is in the check",
       ([], 8, 13))(lambda: (sorted({c for c in SCHEMA["colors"] if c.startswith("ac_")} - set(vision.GROUPS["ac"])),
                             len(vision.GROUPS["resources"]), len(vision.GROUPS["ac"])))

# ------------------------------------------------------------------ the Lite plate
# dark surface at 85 % over white is not the plain surface: the worst backdrop counts
S.case("overlay", "addendum 1 item 13: the text on the plate (overlay_opacity) passes 4.5 over black and over white; the "
       "opacity is 85 at least", [(True, True)] * 3)(
    lambda: [(ct.overlay_contrast(SHIPPED[t])[0] >= 4.5, SHIPPED[t]["overlay_opacity"] >= 85) for t in IDS])
# text white, surface black at 50 %: over black 21, over white the plate is #808080 -> 1.05 / 0.2659 = 3.95
S.case("overlay-math", "white text on a black plate at 50 %: 3.95 over white, 21 over black", (3.95, 21.0))(
    lambda: (lambda got: (round(got[0], 2), round(got[1]["#000000"], 2)))(ct.overlay_contrast(
        {"overlay_opacity": 50, "colors": {"text": "#ffffff", "surface": "#000000"}})))

# ------------------------------------------------------------------ sizes
TYPE = {"caption": "12", "body": "13", "label": "14", "number": "18", "number_big": "24", "number_hero": "28"}
LINES = {"caption": "16", "body": "18", "label": "20", "number": "24", "number_big": "30", "number_hero": "36"}
S.case("type", "addendum 1 item 5: the scale 12 / 13 / 14 / 18 / 24 / 28 and the lines 16 / 18 / 20 / 24 / 30 / 36; "
       "font_small is gone", [(TYPE, LINES, False)] * 3)(
    lambda: [(lambda q: ({k: q["font_" + k] for k in TYPE}, {k: q["line_" + k] for k in LINES}, "font_small" in q))(
        qss.scaled(SHIPPED[t])) for t in IDS])


def _small():
    """Every font token and every font-size of the sheet at every scale, density and text size."""
    bad = []
    for t in IDS:
        for scale in (0.8, 0.9, 1.0, 1.25, 1.5):
            for size in (12, 13, 20):
                f = qss.fonts(SHIPPED[t], "", "", size, None)
                for d in DENSITIES:
                    for px in re.findall(r"font-size: (\d+)px", qss.build_qss(SHIPPED[t], scale, fonts=f, density=d)):
                        if int(px) < 12:
                            bad.append((t, scale, size, d, px))
    return bad


S.case("min-font", "addendum 1 item 8: no text under 12 px after any scale (80-150 %), text size or density", [])(_small)
S.case("spaces", "addendum 1 item 6: 4 / 8 / 12 / 16 / 24 / 32 at 100 %", ("4", "8", "12", "16", "24", "32"))(
    lambda: tuple(qss.scaled(SHIPPED["dark"])[k] for k in ("space_1", "space_2", "space_3", "space_4", "space_6",
                                                           "space_8")))
S.case("density", "addendum 1 item 7: compact / normal / roomy = 12 / 16 / 20 px between blocks; the button stays 28, the "
       "main one 32, the hit area 24", [("12", "28", "32", "24"), ("16", "28", "32", "24"), ("20", "28", "32", "24")])(
    lambda: [tuple(qss.scaled(SHIPPED["dark"], density=d)[k] for k in ("space_4", "control", "control_main", "target"))
             for d in DENSITIES])
S.case("density-scale", "addendum 1 item 7: at the scale 80 % no control is under 24 px (28 x 0.8 = 22.4 -> 24)",
       [("24", "24")] * 3)(lambda: [tuple(qss.scaled(SHIPPED["dark"], 0.8, density=d)[k] for k in ("control", "target"))
                                    for d in DENSITIES])
S.case("weights", "addendum 1 item 5: no Light / Thin: every font-weight of the sheet is 400, 600 or 700", [])(
    lambda: sorted(set(re.findall(r"font-weight: (\w+)", qss.build_qss(SHIPPED["dark"]))) - {"400", "600", "700"}))

# ------------------------------------------------------------------ the Windows contrast theme
SYSTEM = {"window": "#000000", "text": "#ffffff", "highlight": "#1aebff", "highlight_text": "#000000",
          "disabled": "#3ff23f"}


def _contrast_theme():
    own = dict(SHIPPED["light"], colors=dict(SHIPPED["light"]["colors"], text="#ff00ff"))       # a user theme
    c = system_contrast.build(own, SYSTEM)["colors"]
    text = qss.build_qss(system_contrast.build(own, SYSTEM))
    return (c["background"], c["surface"], c["text"], c["accent"], c["accent_text"], "#ff00ff" in text,
            "#3ff23f" in text)


S.case("system-colours", "addendum 1 item 11: a Windows contrast theme gives its own five colours and an own theme cannot "
       "override them", ("#000000", "#000000", "#ffffff", "#1aebff", "#000000", False, True))(_contrast_theme)

# ------------------------------------------------------------------ the list of plain paddings (report only)
CODE = "GAP = 6\nlay.setSpacing(GAP)\nlay.setContentsMargins(0, 0, 0, 0)\nlay.setContentsMargins(4, 0, 4, 0)\n" \
       "lay.setSpacing(gap)\n"
S.case("spacing-tool", "package 67 A: the tool lists the paddings written as numbers (a literal or a module constant), "
       "not the zeros and the tokens", ((2, "setSpacing", (6,)), (4, "setContentsMargins", (4, 4))))(
    lambda: ui_spacing.found(CODE))

if __name__ == "__main__":
    ROWS = ui_spacing.violations()
    print("report only: paddings written as numbers in wp/ui: %d (Wp_claude/tools/ui_spacing.py --list)" % len(ROWS))
    sys.exit(S.run())
