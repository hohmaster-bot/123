"""Package 92 through the window: what the random presses and the walk found. Run: python Wp_claude/tests/ui/test_p92_ui.py"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts"))
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p92_ui (ui): SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import creation_start, lite_mode  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p92_ui")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p92_")


def settle(n=8):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", Character(hp_rolls=(20,), hit_die=20, hp_current=20))
    s.save()
    w.files.open_name("Hero")
    w.show()
    settle()
    return s, w


def held(keys, session, value, first, second, n):
    """n presses of the first key and n of the second as a held key gives them: (value after, drawings) of each."""
    drawn, out = [], []
    session.subscribe(lambda _t: drawn.append(1))
    for key in (first, second):
        time.sleep(0.05)
        for _i in range(n):
            keys[key].activated.emit()
        time.sleep(0.05)
        settle()
        out.append((value(), len(drawn)))
        del drawn[:]
    return out


@S.case("held", "Ctrl+Z held for 10 presses and Ctrl+Y for 10: all steps are made (damage 1 x 10: HP 10 -> 20 -> 10), the window "
        "is drawn for the first press and once for the rest, not ten times; the same in Lite", [[(20, 2), (10, 2)], [(20, 2), (10, 2)]])
def _():
    s, w = hero("held")
    for _i in range(10):
        s.dispatch("take_damage", amount=1)
    settle()
    full = held(w.undo_keys, s, lambda: s.character.hp_current, "Ctrl+Z", "Ctrl+Y", 10)
    m = lite_mode.of(w)
    m.enter()
    settle()
    lite = held(m.lite.undo_keys, s, lambda: s.character.hp_current, "Ctrl+Z", "Ctrl+Y", 10)
    m.leave()
    w.close()
    return [full, lite]


@S.case("creation", "the same key in the creation window: five names back to the first and again to the last, the draft built twice each way",
        [("", 2), ("N5", 2)])
def _():
    _s, w = hero("creation")
    win = creation_start.new_character(w)
    win.show()
    settle()
    for i in range(1, 6):
        win.session.change(name="N%d" % i)
    settle()
    keys = {k.key().toString(): k for k in win.steps_back}
    out = held(keys, win.session, lambda: win.session.draft.get("name", ""), "Ctrl+Z", "Ctrl+Y", 5)
    win.session.change(name="")
    win.close()
    w.close()
    return out


@S.case("more", "a held key with more presses than steps stops at the first state", 20)
def _():
    s, w = hero("more")
    for _i in range(3):
        s.dispatch("take_damage", amount=1)
    held(w.undo_keys, s, lambda: 0, "Ctrl+Z", "Ctrl+Shift+Z", 9)
    held(w.undo_keys, s, lambda: 0, "Ctrl+Z", "Ctrl+Z", 9)
    hp = s.character.hp_current
    w.close()
    return hp


@S.case("combat in sight", "1366 x 728: the strip of the start of a combat stands whole and no button of the combat block is below the window: "
        "(the strip is there, it is whole, the buttons below) of the scout and the ranger with his animal", [(True, True, [])] * 2)
def _():
    sys.path.insert(0, os.path.join(HERE, "..", "live"))
    import p92_heroes
    from PySide6.QtCore import QPoint
    out = []
    for hid in ("scout", "ranger"):
        s, w = hero("sight_" + hid)
        s.character = p92_heroes.build(hid)
        w.character_changed()
        w.resize(1366, 728)
        settle()
        s.dispatch("start_combat")
        settle()
        r, c = w.blocks["reminders"], w.blocks["combat"]
        whole = r.strip is not None and r.area.viewport().height() >= r.strip.height()
        out.append((r.striking(), whole, [k for k, b in c.buttons.items() if b.isVisible() and b.mapTo(w, QPoint(0, b.height())).y() > w.height()]))
        w.hide()
    return out


if __name__ == "__main__":
    sys.exit(S.run())
