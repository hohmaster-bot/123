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
from PySide6.QtWidgets import QLineEdit  # noqa: E402

from wp.ui import lite_settings  # noqa: E402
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
        "click between them goes to the program underneath", (True, True, True, [True] * 5, False))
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


@S.case("keys", "the full window holds only two keys: the switch and the exit; Lite six more; folded Lite gives F2, F3, F4 back",
        (["Ctrl+Alt+Q", "Ctrl+Shift+W"], 7, ["Ctrl+Alt+H", "Ctrl+Alt+O", "Ctrl+Alt+Q", "Ctrl+Shift+W"], False, "F2"))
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
    [("pill",), True, "4 / 4"], 0, 5, 5))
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


@S.case("settings", "Settings > Lite: another key for a page, one more page with its key, the opacity; the new key works at once and "
        "the old one no longer", (True, False, ["combat", "skills", "doll", "spells"], "F6", True, 60))
def _():
    s, w, m = lite("settings")
    box = m.settings().page.lite
    row = box.pages["skills"]["key"]
    row.setKeySequence(lite_settings.to_qt("F7"))
    row.done()
    press_key(m, "F7")
    new, old = m.lite.now == "skills", press_key(m, "F3")
    click(box.add)
    pid = s.profile("lite")["pages"][-1]["id"]
    key = box.pages[pid]["key"]
    assert key.findChild(QLineEdit).placeholderText() == ru("lite.set.no_key")
    key.setKeySequence(lite_settings.to_qt("F6"))
    key.done()
    press_key(m, "F6")
    box.opacity.setValue(60)
    box.opacity.editingFinished.emit()
    box.window().resize(900, 900)
    box.window().grab().save(os.path.join(SHOTS, "lite_settings_dark.png"))
    return (new, old, [p["kind"] for p in s.profile("lite")["pages"]], s.profile("lite")["pages"][-1]["key"],
            m.lite.shown()[-1] == "page:" + pid, s.profile("lite")["opacity"])


@S.case("taken", "a key held by another program: Lite says which one, the others work, the settings say it under the key; the same key "
        "for two things is refused; a bare letter warns", (True, True, True, "hotkey_conflict", True, "last_page"))
def _():
    s, w, m = lite("taken", held=("F3",))
    told = any("F3" in t and ru("tab.skills") in t for t in w.messages)
    box = m.settings().page.lite
    under = box.pages["skills"]["note"].text() == ru("lite.set.taken")
    works = press_key(m, "F4")
    twice = s.settings("lite_page_set", pid="doll", key="F2").reason
    s.settings("lite_page_set", pid="doll", key="K")
    plain = box.pages["doll"]["note"].text() == ru("lite.set.plain")
    s.settings("lite_page_remove", pid="doll")
    s.settings("lite_page_remove", pid="skills")
    return told, under, works, twice, plain, s.settings("lite_page_remove", pid="combat").reason


@S.case("typing-a-key", "while a key is chosen in the settings the global keys wait, or F3 would switch the page", (0, 7))
def _():
    from PySide6.QtGui import QFocusEvent
    s, w, m = lite("typing")
    edit = m.settings().page.lite.pages["skills"]["key"]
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


@S.case("old-file", "a lite profile from before the Lite mode (no pages) gives way to the shipped one: F2, F3, F4 and 85 %",
        (["F2", "F3", "F4"], None))
def _():
    from wp.settings import store as st
    data = {"kind": st.KIND, "format": st.FORMAT, "profiles": {"lite": [{"id": "default", "name": "Default", "opacity": 100}]}}
    prof = st.profile(st.from_data(data), "lite")
    return [p["key"] for p in prof["pages"]], prof.get("opacity")


sys.exit(S.run())
