"""Package 97, A and A2: six styles in one list; the three special ones are painted by their own classes: no box changes, no word is cut, the six
kinds of buttons stay apart without colour, every pair of colours can be read, an older or an unknown theme stays calm.
Run: python Wp_claude/tests/ui/test_p97_skins.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("WP_SCREEN", "new")
sys.path.insert(0, HERE)
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import QPoint, QRect, Qt  # noqa: E402
from PySide6.QtGui import QImage, QPainter  # noqa: E402
from PySide6.QtWidgets import QLabel  # noqa: E402

from wp.theme import contrast as ct  # noqa: E402
from wp.theme import qss, themes  # noqa: E402
from wp.ui import look, skins  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402
from wp.ui import ns_look as lk  # noqa: E402

S = Suite("test_p97_skins")
SPECIAL = themes.STYLES[themes.SPECIAL]
ALL = themes.STYLES[themes.PLAIN] + SPECIAL
SHIPPED = {e["id"]: e for e in themes.shipped().entries}

S.case("six", "owner 28 Dec: one list of six styles, the plain ones first; an own one stands below them",
       (("plain", ("light", "dark", "grey_blue")), ("special", ("gold", "neon", "parchment")), ("own", ("mine",))))(
    lambda: tuple((g, tuple(r[0] for r in rows)) for g, rows in themes.groups([("mine",)] + [(t,) for t in sorted(SHIPPED)])))
S.case("blue", "the blue style, colours of the task (package 101, B6: ergo/plain_values.md)", ("#0e1728", "#203354", "#2e4670", "#5f7aa8", "#8aa6d0", "#101a2c", "#b4c4dc", "#8fbcf0", "#0c1526", "#3a5279", "#3f6198"))(
    lambda: tuple(SHIPPED["grey_blue"]["colors"][k] for k in ("background", "surface", "button_secondary", "border", "control_outline", "tube_empty", "muted", "accent",
                                                              "accent_text", "action_spent", "thumb")))
S.case("light", "A2.3: the light style: the chosen part #fffdf7, the strip and the empty bar #cfc6b4", ("#fffdf7", "#cfc6b4", "#cfc6b4"))(
    lambda: tuple(SHIPPED["light"]["colors"][k] for k in ("thumb", "trough", "tube_empty")))


def _pairs():
    out = []
    for tid, e in SHIPPED.items():
        for t in (e, themes.over_game(e)):
            out += [(tid,) + r[:3] for r in themes.contrast_rows(themes.complete(t)) if not r[4]]
            out += [(tid,) + r for r in ct.flask_rows(t) if min(r[1:]) < 3]
        if e.get("skin"):
            c = themes.over_game(e)["colors"]
            glass = c["background_overlay"][:7] + "%02x" % round(255 * e["overlay_through"] / 100)         # 4.2: "through" too
            out += [(tid, k) for k in ("overlay_text", "overlay_bad", "overlay_good", "muted", "disabled_text") if ct.pair_ratio(c[k], glass) < 4.5]
    return out


S.case("pairs", "1.1, A2.6: every pair of colours can be read in the six styles, on the plates of Lite over black and over white too", [])(_pairs)
S.case("tokens", "1.1: a skin gives every token itself, nothing comes from another theme", [])(
    lambda: [(t, k) for t in SPECIAL for k in list(themes.SCHEMA["colors"]) + list(themes.SCHEMA["derived"]) if k not in SHIPPED[t]["colors"]])


def _old():
    """A theme made before the package: no new token; and a skin of a later version."""
    old = {"id": "mine", "colors": {k: v for k, v in SHIPPED["dark"]["colors"].items() if k in themes.SCHEMA["colors"]},
           "fonts": {k: v for k, v in SHIPPED["dark"]["fonts"].items()}, "radius": 4, "border_width": 1, "icon_style": "outline", "overlay_opacity": 85, "tube_gloss": 35}
    toks = qss.scaled(old)
    return themes.check(old), toks["on_fill"] == toks["accent"], toks["skin"], skins.painter(""), skins.painter("of_2030"), "border-image" in qss.build_qss(old)


S.case("old", "an own theme of an older version opens and stays calm; an unknown skin is calm, no fault", (None, True, "", None, None, False))(_old)

KEPT = {}


def window(size=(1366, 768), scale=1.0):
    if (size, scale) not in KEPT:              # a new window closes the one before: only the last one lives
        KEPT.clear()
        KEPT[(size, scale)] = nsk.window("full_ranger", size, scale, fight=True)[1]
    return KEPT[(size, scale)]


def wear(w, tid):
    w.choose_theme(tid)
    nsk.settle(5)
    w.refit()
    nsk.settle(3)


def boxes(w):
    """Every block, button and cell of the screen: its name and its rectangle."""
    out = {}
    for kind in (nk.Button, nk.Cell):
        for n, x in enumerate(w.board.findChildren(kind)):
            if x.isVisibleTo(w.board):
                out["%s %d %s" % (kind.__name__, n, x.text())] = QRect(x.mapTo(w.board, QPoint(0, 0)), x.size()).getRect()
    for bid, b in w.board.parts.items():
        if b.isVisibleTo(w.board):
            out["block " + bid] = b.geometry().getRect()
    return out


def _boxes():
    bad = []
    for size, scale in (((1366, 768), 1.0), ((1024, 768), 1.0), ((1920, 1080), 1.25)):
        w = window(size, scale)
        wear(w, "dark")
        was = boxes(w)
        for tid in ALL:
            wear(w, tid)
            now = boxes(w)
            far = {k: (was[k], now.get(k)) for k in was if now.get(k) != was[k]}
            if far:
                bad.append((size, scale, tid, len(far), sorted(far.items())[:int(os.environ.get("P97_SHOW", 2))]))
    return bad


S.case("boxes", "6.2: no block, button or cell of the main screen has another box in any of the six styles", [])(_boxes)


def _cut():
    bad = []
    for tid in SPECIAL:
        w = window()
        wear(w, tid)
        bad += [(tid, b.text()) for b in w.board.findChildren(nk.Button) if b.isVisibleTo(w.board) and b.cut()]
    return bad


S.case("words", "6.2, C1: no word of a button is cut in a special style (1366 x 768, 100 %)", [])(_cut)


def drawn(tid, kind, **st):
    """One kind as a grey picture: colour tells nothing."""
    p_ = skins.fresh(qss.scaled(SHIPPED[tid]))
    im = QImage(120, 26, QImage.Format_ARGB32)
    im.fill(Qt.black)
    p = QPainter(im)
    p_.button(p, QRect(0, 0, 120, 26), kind, skins.State(**st))
    p.end()
    g = im.convertToFormat(QImage.Format_Grayscale8)
    return tuple(g.pixelColor(x, y).red() for x in range(0, 120, 3) for y in range(26))


def _kinds():
    bad = []
    for tid in SPECIAL:
        pics = {n: drawn(tid, k, **st) for n, k, st in (("act", lk.ACT, {}), ("main", lk.ACT, {"main": True}), ("danger", lk.ACT, {"danger": True}), ("off", lk.ACT, {"off": True}),
                                                        ("over", lk.ACT, {"over": True}), ("down", lk.ACT, {"down": True}), ("focus", lk.ACT, {"focus": True}),
                                                        ("part", lk.PICK, {}), ("part on", lk.PICK, {"on": True}), ("tab", lk.TAB, {}), ("tab on", lk.TAB, {"on": True}),
                                                        ("flat", lk.OPEN, {}), ("flat on", lk.OPEN, {"on": True}))}
        names = list(pics)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if sum(abs(x - y) > 24 for x, y in zip(pics[a], pics[b])) < 12:
                    bad.append((tid, a, b))
    return bad


S.case("kinds", "A.1, ux5: the kinds of buttons and their states are told apart in grey", [])(_kinds)


def _small():
    """A painter gets any size: an empty block, one pixel, a narrow button."""
    for tid in SPECIAL:
        p_ = skins.fresh(qss.scaled(SHIPPED[tid]))
        im = QImage(400, 400, QImage.Format_ARGB32)
        p = QPainter(im)
        for w, h in ((1, 1), (3, 40), (40, 3), (18, 20), (300, 26), (380, 390)):
            r = QRect(0, 0, w, h)
            for k in lk.LOOKS:
                for st in ({}, {"on": True, "focus": True}, {"off": True}, {"danger": True, "over": True}, {"armed": True}):
                    p_.button(p, r, k, skins.State(**st))
            for kind in ("panel", "ac", "strip", "plate", "card"):
                p_.sheet(p, r, kind, 1.25)
            for throws in (False, True):
                p_.cell(p, r, skins.State(over=True), throws)
            p_.bar(p, r, 0.5, "hp", (0.2, 0.8), extra=0.4, extra_ticks=(0.1,))
            p_.bar(p, r, 0.0, "hp")
            p_.you(p, r)
            p_.strip(p, r)
            p_.counter(p, r, True, False, False)
            p_.rank(p, r, "x", True)
            p_.editing(p, r)
            p_.bare(p, r, skins.State(over=True))
            for free in (True, False):
                p_.jewel(p, r, free, not free, skins.State())
        p.end()
    return True


S.case("sizes", "a painter draws any size and any state without a fault (a fault while painting ends the program)", True)(_small)


def _live():
    """The change at once, back to calm without a rest."""
    w = window()
    out = []
    for tid in ("gold", "dark"):
        wear(w, tid)
        out.append((skins.now() is not None, "border-image" in w.styleSheet(), look.theme(w)["id"]))
    return out


S.case("live", "1.3: the style changes at once, without a restart, and back", [(True, True, "gold"), (False, False, "dark")])(_live)


def _titles():
    w = window()
    wear(w, "parchment")
    got = {x.property("hero"): x.font().family() for x in w.board.findChildren(QLabel) if x.property("ns") == "title" and x.isVisibleTo(w.board)}
    numbers = {x.font().family() for x in w.board.findChildren(QLabel) if x.property("ns") == "value"}
    wear(w, "dark")
    return got.get(None), got.get(True), numbers


S.case("titles", "1.4: titles in the font of the skin; the name of the hero and the numbers in Inter", ("Marck Script", "Inter", {"Inter"}))(_titles)

def _parted():
    """The name in the wheel: 12 px Inter, the width of the drawing."""
    from PySide6.QtGui import QFont, QFontMetrics
    from wp.ui import strike_paint as sp
    f = QFont("Inter")
    f.setPixelSize(12)
    m = QFontMetrics(f)
    word = "\u0410\u0433\u0440\u0435\u0441\u0441\u0438\u0432\u043d\u0430\u044f"
    return sp.broken(word, m, m.horizontalAdvance(word[:6] + "-") + 1)


S.case("parted", "3.3: 'Agres-/sivnaya': a doubled letter is parted between the two lines", ["\u0410\u0433\u0440\u0435\u0441-", "\u0441\u0438\u0432\u043d\u0430\u044f"])(_parted)

if __name__ == "__main__":
    sys.exit(S.run())
