"""Package 32: the style sheet of the window shell, wp/theme/qss.py build_qss (pure Python, no Qt). Numbers by hand
from wp/theme/data/themes.json (dark: body 13, caption 12; package 67) and the shell part of qss_template.json (min font 12, space_4 = 16).
Run: python Wp_claude/tests/storage/test_qss_shell.py"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402

from wp.theme import qss, themes  # noqa: E402

S = Suite("test_qss_shell")
SHIPPED = {e["id"]: e for e in themes.shipped().entries}


def rule(text, selector):
    """The body of the first rule with exactly this selector."""
    m = re.search(r"(?m)^%s \{\n(.*?)\}" % re.escape(selector), text, re.S)
    return m.group(1) if m else None


def _colours():
    out = []
    for tid in ("dark", "light", "grey_blue"):
        body = rule(qss.build_qss(SHIPPED[tid]), "QWidget")
        c = SHIPPED[tid]["colors"]
        out.append(("background-color: %s;" % c["background"] in body, "color: %s;" % c["text"] in body))
    return out


S.case("q-colours", "pkg 32: the background and the text colour of each shipped theme are in the QWidget rule",
       [(True, True)] * 3)(_colours)
S.case("q-scale", "package 67 (addendum 1 items 5, 8): dark body 13 px: 100% -> 13 px, 150% -> 19.5 -> 20 px, 80% -> 10.4 -> "
       "never under min_font_px 12",
       ("font-size: 13px;", "font-size: 20px;", "font-size: 12px;"))(
    lambda: tuple(re.search(r"font-size: \d+px;", rule(qss.build_qss(SHIPPED["dark"], s), "QWidget")).group(0)
                  for s in (1.0, 1.5, 0.8)))
S.case("q-min-font", "package 67: the smallest text is the caption 12 px: 12 px at 100%, 12 x 1.5 = 18 px at 150%, 12 px "
       "at 80% (the scale never makes it smaller)", ("font-size: 12px;", "font-size: 18px;", "font-size: 12px;"))(
    lambda: tuple(re.search(r"font-size: \d+px;", rule(qss.build_qss(SHIPPED["dark"], s), "QLabel#muted")).group(0)
                  for s in (1.0, 1.5, 0.8)))
S.case("q-light-no-white", "owner: the light theme never has a pure white background", [])(
    lambda: re.findall(r"background-color: #ffffff;", qss.build_qss(SHIPPED["light"]).lower()))


def _fallback():
    own = {"id": "mine", "name": "Mine", "colors": {"background": "#101010"}}
    text = qss.build_qss(own)
    return (rule(text, "QWidget").splitlines()[0].strip(), "background-color: %s;" % SHIPPED["dark"]["colors"]["surface"]
            in rule(text, "QFrame#block"))


S.case("q-fallback", "pkg 32: a theme without a token takes the dark one (surface of dark in the block rule); its own "
       "background stays", ("background-color: #101010;", True))(_fallback)
S.case("q-rgba", "pkg 32: #rrggbbaa -> rgba (0x26 = 38, 0x80 = 128); #rrggbb unchanged",
       ("rgba(255, 255, 255, 38)", "rgba(0, 0, 0, 128)", "#1b1d21"))(
    lambda: (qss.qt_color("#ffffff26"), qss.qt_color("#00000080"), qss.qt_color("#1b1d21")))
S.case("q-spacing", "package 67 (addendum 1 items 6-7): the gap between blocks space_4 = 16 px; at 150% 24; compact x 0.75 = 12; "
       "roomy x 1.25 = 20", ("16", "24", "12", "20"))(
    lambda: tuple(qss.scaled(SHIPPED["dark"], k, density=d)["space_4"]
                  for k, d in ((1.0, "normal"), (1.5, "normal"), (1.0, "compact"), (1.0, "roomy"))))
S.case("q-switch", "pkg 32: another theme gives another sheet (dark != light)", True)(
    lambda: qss.build_qss(SHIPPED["dark"]) != qss.build_qss(SHIPPED["light"]))
S.case("q-pure", "pkg 32: wp/theme/qss.py imports no Qt", False)(
    lambda: any(ln.lstrip().startswith(("import PySide", "from PySide"))
                for ln in open(os.path.join(ROOT, "wp", "theme", "qss.py"), encoding="ascii")))

if __name__ == "__main__":
    sys.exit(S.run())
