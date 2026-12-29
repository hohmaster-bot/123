"""Package 97 B: the window of the first setup: when it comes, what it offers, every choice is the setting of the settings window, "Skip" and Esc
leave everything as it was, the example leaves nothing behind. And C: the names and the buttons of the training.
Run: python Wp_claude/tests/ui/test_p97_setup.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("WP_SCREEN", "new")
sys.path.insert(0, HERE)
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QPushButton  # noqa: E402

from wp.i18n import abbreviations as abb  # noqa: E402
from wp.theme import themes  # noqa: E402
from wp.ui import auto_scale as asc  # noqa: E402
from wp.ui import creation_start, setup_window  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402
from wp.ui import ns_look as lk  # noqa: E402

S = Suite("test_p97_setup")
W = {}


def main():
    if not W:
        s, W["w"] = nsk.window("empty", (1366, 768), 1.0)
        s.settings("settings_reset", key=asc.KEY)
    return W["w"]


def chosen(w):
    return {k: v for k, v in w.session.app.values.items() if k in setup_window.KEYS}


def opened(first=True):
    d = setup_window.open_setup(main(), first)
    d.resize(1366, 720)
    d.show()
    nsk.settle(5)
    return d


def _start():
    d = opened()
    now = {k: st.now for k, st in d.strips.items()}
    got = [t for t, b in d.tiles.items() if b.isChecked()], now, d.roll_row.isHidden(), d.go.text(), d.skip.text()
    d.reject()
    return got


S.case("start", "B2, B4: Dark, Usual (14), Auto, the first set of abbreviations, Copy; the lamp and the check of Roll20 are hidden for Copy",
       (["dark"], {"font_size": 14, "ui_scale": "", "abbreviations": "mixed", "roll_target": "copy"}, True,
        "\u0421\u043e\u0437\u0434\u0430\u0442\u044c \u043f\u0435\u0440\u0441\u043e\u043d\u0430\u0436\u0430", "\u041f\u0440\u043e\u043f\u0443\u0441\u0442\u0438\u0442\u044c"))(_start)


def _offers():
    d = opened(False)
    got = (tuple(d.tiles), tuple(d.strips["font_size"].parts), tuple(d.strips["ui_scale"].parts),
           [b.text() for b in d.strips["abbreviations"].parts.values()] == [", ".join(abb.words(n).values()) for n in abb.SETS],
           d.go.text())
    d.reject()
    return got


S.case("offers", "B1, B2: six styles in the order of the list, four sizes, Auto first; each set of abbreviations says its own words; later the button says Done",
       (themes.STYLES[themes.PLAIN] + themes.STYLES[themes.SPECIAL], (13, 14, 16, 18), ("", 1.0, 1.1, 1.25, 1.4, 1.5), True, "\u0413\u043e\u0442\u043e\u0432\u043e"))(_offers)


def press(d):
    d.tiles["neon"].click()
    d.strips["font_size"].parts[16].click()
    d.strips["ui_scale"].parts[1.25].click()
    d.strips["abbreviations"].parts["latin"].click()
    d.strips["roll_target"].parts["roll20"].click()
    d.read.click()
    nsk.settle(4)


def _keep():
    w = main()
    d = opened()
    first = d.whole.toImage()
    press(d)
    seen = d.roll_row.isHidden(), d.whole.toImage() != first
    folder = d.example.folder
    was = os.path.isdir(folder)
    d.accept()
    got = chosen(w), seen, was, os.path.exists(folder), w.theme()["id"], "dialog_sizes" in w.session.app.values
    for k in setup_window.KEYS:
        w.session_settings("settings_reset", key=k)
    return got


S.case("keep", "B3-B5: a choice is a setting at once, the example follows it; the folder of the example is gone; no size of the window is stored",
       ({"theme": "neon", "font_size": 16, "ui_scale": 1.25, "abbreviations": "latin", "roll_target": "roll20", "roll_read": True}, (False, True), True, False, "neon", False))(_keep)


def _back():
    w = main()
    w.set_setting("theme", "gold")
    w.set_setting("font_size", 18)
    was, out = chosen(w), []
    for how in ("skip", "esc"):
        d = opened()
        press(d)
        d.skip.click() if how == "skip" else QTest.keyClick(d, Qt.Key_Escape)
        nsk.settle(3)
        out.append((d.isHidden(), chosen(w) == was, lk.INK["accent"] == w.tokens["accent"]))
    for k in setup_window.KEYS:
        w.session_settings("settings_reset", key=k)
    return out


S.case("back", "B5: Skip and Esc: every setting is as it was before the window opened, also one that was not stored", [(True, True, True)] * 2)(_back)


def _first():
    """What the first start opens, in its order."""
    w, seen = main(), []
    real_setup, real_new = setup_window.open_setup, creation_start.new_character
    setup_window.open_setup = lambda win, first=False: seen.append(("setup", first))
    creation_start.new_character = lambda win: seen.append(("creation",))
    try:
        creation_start.first_start(w, setup=True)
        creation_start.first_start(w)
    finally:
        setup_window.open_setup, creation_start.new_character = real_setup, real_new
    return seen, w.actions["setup"].text()


S.case("first", "B1: before the creation of the first hero; whoever has settings does not get it by itself; later from the menu View",
       ([("setup", True), ("creation",), ("creation",)], "\u041d\u0430\u0441\u0442\u0440\u043e\u0438\u0442\u044c \u043f\u043e\u0434 \u0441\u0435\u0431\u044f..."))(_first)


def _training():
    s, w = nsk.window("full_ranger", (1366, 768), 1.0)
    W.clear()
    tabs = next(b for b in w.board.parts.values() if hasattr(b, "show_tab"))
    tabs.show_tab("training")
    nsk.settle(5)
    page = tabs.pages["training"]
    names = [k["name"] for k in page.kept.values() if isinstance(k, dict) and "name" in k]
    heads = [b for k, b in page.kept.items() if k.startswith("group:")]
    cut = [b.text() for b in page.inner.findChildren(nk.Button) if b.isVisibleTo(page) and b.cut()]
    lost = [k["change"].full for k in page.kept.values() if isinstance(k, dict) and "change" in k and k["change"].cut()]
    from wp.ui import ns_width as nw
    narrow = [k["buy"].text() for k in page.kept.values() if isinstance(k, dict) and "buy" in k and k["buy"].width() < nw.natural(nk.Button(k["buy"].text(), "b"), 0) - 6]
    return narrow, bool(names), {b.property("bare") for b in names}, {b.property("ns") for b in heads}, cut, lost


S.case("training", "C1, C2: the name of a row is words without a frame, so is the head of a group; no word of a button and no change is cut",
       ([], True, {True}, {"plain"}, [], []))(_training)


def _kinds():
    """C3: the buttons of the creation are of the six kinds."""
    s, w = nsk.window("empty", (1366, 768), 1.0)
    d = creation_start.new_character(w)
    d.show()
    nsk.settle(5)
    bad = set()
    steps = [b for b in d.findChildren(QPushButton) if hasattr(b, "chosen")]
    for i in range(len(steps)):
        [b for b in d.findChildren(QPushButton) if hasattr(b, "chosen")][i].click()
        nsk.settle(4)
        bad |= {(i, b.text()) for b in d.findChildren(QPushButton) if b.isVisibleTo(d) and not isinstance(b, nk.Button) and not hasattr(b, "chosen") and not b.property("gift")}
    return len(steps), bad


S.case("kinds", "C3: every button of the six steps of the creation is one of the six kinds (besides the steps themselves and the gift boxes)", (6, set()))(_kinds)

if __name__ == "__main__":
    sys.exit(S.run())
