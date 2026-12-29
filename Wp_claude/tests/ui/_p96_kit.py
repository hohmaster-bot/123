"""Package 96: the new Lite for the tests: lite(hero, size) -> (session, window, mode), the hero as he was at first; rects = where its parts
stand; apart = the parts that lie over one another; click = a press of the mouse. ASCII only."""
import os

os.environ.setdefault("WP_SCREEN", "new")
os.environ["WP_LITE"] = "corners"
import _ns_kit as nsk  # noqa: E402
from _p75_kit import Keys  # noqa: E402
from PySide6.QtCore import QPoint, QRect, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.ui import lite_mode  # noqa: E402
from wp.ui import overlay_win as ow  # noqa: E402

KEPT = {}
SCREEN = (1366, 768)


class Clip:
    said = ""

    def setText(self, text):
        self.said = text


def lite(hero="rn_ranger", size=SCREEN, fight=True):
    """The hero in Lite, as he was at first."""
    if hero not in KEPT:
        for m in [k[2] for k in KEPT.values()]:
            m.leave()
        s, w = nsk.window(hero, SCREEN, fight=fight)
        w.clipboard = Clip()
        m = lite_mode.of(w)
        m.hotkeys = ow.Hotkeys(Keys())
        m.hotkeys.pressed.connect(m.hotkey)
        KEPT[hero] = (s, w, m, s.character)
    s, w, m, start = KEPT[hero]
    w.gone = False                                             # the window of another hero closed this one
    if m.on:
        m.leave()
    s.settings("settings_set", key="lite_look", value="")
    s.settings("lite_place_reset")
    s.settings("profile_set", mode="lite", pid="default", scale=100)
    if s.editor_mode:
        s.set_editor_mode(False)
    s.character = start
    m.enter()
    m.lite.fixed = QRect(0, 0, *size)
    m.lite.open_rest(False)
    m.lite.say("")
    m.lite.refresh_all()
    nsk.settle(4)
    m.lite.place()
    return s, w, m


def rects(lt):
    return {k.split(":")[1]: lt.placed[k] for k in lt.shown()}


def apart(lt):
    r = {k: v for k, v in rects(lt).items() if k != "rest"}
    names = list(r)
    return [(a, b) for i, a in enumerate(names) for b in names[i + 1:] if r[a].intersects(r[b])]


def click(w, button=Qt.LeftButton):
    QTest.mouseClick(w, button, Qt.NoModifier, QPoint(min(8, w.width() // 2), w.height() // 2))
    nsk.settle(2)
