"""Package 75 D: the Lite mode (UI/DESIGN_SYSTEM.md 9; ARCH/surfaces.md "Lite"): the two modes exclude each other, the window,
the global keys, folding, the clicks through, the settings, the exit."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402
from _p75_kit import SHOTS, click, hp, lite, press_key, ru, settle, shot  # noqa: E402

from PySide6.QtCore import QPoint, Qt  # noqa: E402

from wp.settings import store as st  # noqa: E402
from wp.ui import key_edit  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p75e")


@S.case("modes", "View > Lite: the full window goes, Lite is there; Ctrl+Shift+W = back; the tray menu does the same; never both",
        [(False, True), (True, False), (False, True), (True, False)])
def _():
    s, w, m = lite("modes")
    out = [(w.isVisible(), m.lite.isVisible())]
    for step in (lambda: press_key(m, "Ctrl+Shift+W"), m.tray.acts["lite"].trigger, m.tray.acts["full"].trigger):
        step()
        settle()
        out.append((w.isVisible(), m.lite.isVisible()))
    return out


@S.case("start", "\"open at the start: Lite\" can be chosen in the settings; the program then starts in Lite", (True, True, True))
def _():
    s, w, m = lite("start", enter=False)
    page = open_page(w, "settings").page
    box = page.w["default_mode"]
    can = box.model().item(box.findData("lite")).isEnabled()
    page.set("default_mode", "lite")
    return can, m.start(), m.on and not w.isVisible()


@S.case("window", "always on top, no frame, does not take the keyboard when it appears; the window exists only on its plates: a "
        "click between them goes to the program underneath", (True, True, True, [True] * 7, False))
def _():
    s, w, m = lite("window")
    lt = m.lite
    f = lt.windowFlags()
    centres = [lt.mask().contains(lt.placed[p].center()) for p in lt.shown()]
    return (bool(f & Qt.WindowStaysOnTopHint), bool(f & Qt.FramelessWindowHint), lt.testAttribute(Qt.WA_ShowWithoutActivating),
            centres, lt.mask().contains(QPoint(1200, 300)))


@S.case("plate", "the ground of a plate is 85 % of the surface, without a plate there is nothing; 40 % in the settings = 40 %",
        ([85, 0], 40))
def _():
    s, w, m = lite("plate")
    img, lt = m.lite.grab().toImage(), m.lite

    def ground(image):
        r = lt.placed["quick"]
        return round(image.pixelColor(r.left() + 4, r.center().y()).alphaF() * 100)
    first = [ground(img), round(img.pixelColor(1200, 300).alphaF() * 100)]
    s.settings("profile_set", mode="lite", pid="default", opacity=40)
    settle()
    return first, ground(lt.grab().toImage())


@S.case("keys", "the full window holds only two keys: the switch and the exit; Lite also fold, through, four pages (the fourth: a character with spells, package 80) and the eight cells of "
        "the first row, the menus on F1-F5 and the skills on F8 (package 81: an empty one takes no key; package 96; package 83 E: everybody has ten maneuvers, so F4 is never empty); folded Lite gives F1-F5 back", (["Ctrl+Alt+Q", "Ctrl+Shift+W"], 4 + 4 + 8 + 5 + 1, ["Ctrl+Alt+H", "Ctrl+Alt+O", "Ctrl+Alt+Q", "Ctrl+Shift+W"], False, "F2"))
def _():
    s, w, m = lite("keys", enter=False)
    m.sync()
    full = sorted(m.hotkeys.keys.values())
    m.enter()
    many = len(m.hotkeys.keys)
    m.fold()
    folded = sorted(m.hotkeys.keys.values())
    return full, many, folded, press_key(m, "F3"), w.actions["character_sheet"].shortcut().toString()


@S.case("fold", "Ctrl+Alt+H, the button and a click on the pill: one pill at the edge with the name, HP and the balance", (
    [("pill",), True, "4 / 4"], 0, 7, 7))
def _():
    s, w, m = lite("fold")
    lt = m.lite
    press_key(m, "Ctrl+Alt+H")
    pill = lt.plates["pill"].block
    first = [lt.shown(), pill.name.text().startswith("\u041a\u043b\u0435\u043c"), pill.values["hp"].text().replace("\u202f", " ")]
    left = lt.placed["pill"].left()
    shot(lt, "lite_pill_dark")
    click(pill)
    back = len(lt.shown())
    click(lt.bar.fold)
    press_key(m, "Ctrl+Alt+H")
    return first, left, back, len(lt.shown())


@S.case("through", "Ctrl+Alt+O: the mouse goes through the plates, the message line and the icon at the clock say it and how to take "
        "it back; again = back; it cannot be switched on when neither the key nor the icon could take it back; the full window "
        "resets it", (True, True, True, False, False, False))
def _():
    s, w, m = lite("through")
    press_key(m, "Ctrl+Alt+O")
    on, told = m.passing, "Ctrl+Alt+O" in m.lite.bar.message.text()
    tray = ru("lite.state.through") in m.tray.tooltip() and m.tray.acts["through"].isChecked()
    press_key(m, "Ctrl+Alt+O")
    off = m.passing
    m.tray.acts["through"].trigger()
    m.leave()
    reset = m.passing
    s2, w2, m2 = lite("through2", held=("Ctrl+Alt+O",))
    m2.through()
    return on, told, tray, off, reset, m2.passing


@S.case("settings", "Settings > Lite: \"Change\" and another key for a page: the new key works at once and the old one no longer; the "
        "opacity", (True, False, "F7", 60))
def _():
    s, w, m = lite("settings")
    box = m.settings().page.lite
    row = box.pages["skills"]
    click(row.buttons["change"])
    row.edit.setKeySequence(key_edit.to_qt("F7"))
    row.edit.done()
    press_key(m, "F7")
    new = m.lite.now == "skills"
    press_key(m, "F2")                             # the combat page again
    press_key(m, "F3")                             # package 81: F3 is the key of the wheel "actions" too, so it stays registered
    old = m.lite.now == "skills"                   # but it opens the skills no longer
    box.opacity.setValue(60)
    box.opacity.editingFinished.emit()
    box.window().resize(900, 900)
    box.window().grab().save(os.path.join(SHOTS, "lite_settings_dark.png"))
    return new, old, row.key.text(), s.profile("lite")["opacity"]


@S.case("no-scale", "a lite profile of the time before the release has no scale: the settings open and show 100 % (owner 2026-12-24)",
        (True, 100))
def _():
    s, w, m = lite("noscale", enter=False)
    old = [{k: v for k, v in p.items() if k != "scale"} for p in s.app.profiles["lite"]]
    s.app = st.replace(s.app, profiles=st.freeze(dict(s.app.profiles, lite=old)))
    page = open_page(w, "settings").page
    return all("scale" not in p for p in s.app.profiles["lite"]), page.lite.scale.value()


@S.case("taken", "a key held by another program: Lite says which one, the others work, the settings say it under the key; a bare letter "
        "warns; the last page stays", (True, True, True, True, "last_page"))
def _():
    s, w, m = lite("taken", held=("F3",))
    told = any("F3" in t and ru("tab.skills") in t for t in w.messages)
    box = m.settings().page.lite
    under = ru("keys.taken") in box.pages["skills"].note.text()
    works = press_key(m, "F4")
    s.settings("key_set", action="page:doll", key="K")
    plain = ru("keys.plain") in box.pages["doll"].note.text()
    s.settings("lite_page_remove", pid="doll")
    s.settings("lite_page_remove", pid="skills")
    s.settings("lite_page_remove", pid="spells")
    return told, under, works, plain, s.settings("lite_page_remove", pid="combat").reason


@S.case("typing-a-key", "while a key is chosen in the settings the global keys wait, or F3 would switch the page", (0, 4 + 4 + 8 + 1 + 1))
def _():
    from PySide6.QtGui import QFocusEvent
    s, w, m = lite("typing")
    edit = m.settings().page.lite.pages["skills"].edit
    edit.focusInEvent(QFocusEvent(QFocusEvent.FocusIn))
    waiting = len(m.hotkeys.api.now)
    edit.focusOutEvent(QFocusEvent(QFocusEvent.FocusOut))
    return waiting, len(m.hotkeys.api.now)


@S.case("exit", "Ctrl+Alt+Q and \"Exit\" close the program with the question about unsaved changes: \"Cancel\" leaves Lite as it was",
        (True, False, {}))
def _():
    s, w, m = lite("exit")
    s.settings("settings_set", key="autosave", value=False)
    m.lite.life.run("adjust_value", resource="hp", delta=-1)
    w.answer_choice = "cancel"
    press_key(m, "Ctrl+Alt+Q")
    stays = m.on and m.lite.isVisible()
    w.answer_choice = "discard"
    press_key(m, "Ctrl+Alt+Q")
    return stays, m.lite.isVisible(), m.hotkeys.keys


@S.case("no-pages", "a lite profile whose pages have no panels shows the shipped ones", (["combat", "skills", "doll", "spells"], True))
def _():
    s, w, m = lite("nopages")
    s.settings("profile_set", mode="lite", pid="default", pages=[{"id": "x"}])
    settle()
    return [p["id"] for p in m.lite.pages()], press_key(m, "F4")


sys.exit(S.run())
