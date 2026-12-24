"""Package 84 part 0.10 through the window (owner 2026-12-24, "seen at one glance in combat"): round, pain, morale, OT
large in a fight, the colour by the value, on Lite at the top of the combat page; flat-footed and touch with their own
numbers; the series buttons on Lite stand once. Pictures: tests/ui_shots/p84_combat_*.png.
Run: python Wp_claude/tests/ui/test_p84g.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication, QPushButton
except ImportError:
    print("test_p84g (ui): SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.core.pain import PainEntry  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p84g_ui")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p84g_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def settle(n=8):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag, width=1366, height=768):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", Character(hp_rolls=(8,), pain=(PainEntry(4, "test"),), trauma=5))
    s.save()
    w.files.open_name("Hero")
    w.resize(width, height)
    w.show()
    settle()
    return s, w


def fight(s, w):
    assert s.dispatch("start_combat").ok
    for _ in range(2):
        assert s.dispatch("tick").ok
    assert s.dispatch("set_morale", value=-2).ok
    w.character_changed()
    settle()


def look(cells):
    return tuple((c.number.text(), c.number.objectName()) for c in cells)


def shot(widget, name):
    path = os.path.join(SHOTS, name)
    assert widget.grab().save(path, "PNG")
    return path


@S.case("full", "quiet before the fight; in it round 3, pain 4 (danger), morale bonus -1 (bad), OT 5 (warning), all large",
        ((False, ("4", "value_danger"), ("5", "value_warn")),
         (("3", "big"), ("4", "big_danger"), ("-1", "big_bad"), ("5", "big_warn")), False))
def _():
    s, w = hero("full", 1920, 1080)
    cells = w.blocks["identity"].state.cells
    calm = (not cells["round"].isHidden(),) + look((cells["pain"], cells["ot"]))
    fight(s, w)
    got = tuple((c.number.text().replace("\u2212", "-"), c.number.objectName())
                for c in (cells[k] for k in ("round", "pain", "morale", "ot")))
    return calm, got, not w.blocks["combat"].round.isHidden()


@S.case("shots", "pictures at 1024, 1366, 1920: the large numbers are shown somewhere, nothing is lost", (True, True, True))
def _():
    out = []
    for width, height in ((1024, 768), (1366, 768), (1920, 1080)):
        s, w = hero("s%d" % width, width, height)
        fight(s, w)
        state, strip = w.blocks["identity"].state, w.blocks.get("strip")
        shown = [c for (_r, nid), c in strip.cells.items() if nid in ("round", "pain", "morale", "ot")] \
            if strip is not None and strip.main else []
        out.append(state.isVisible() or len(shown) >= 4)
        shot(w, "p84_combat_%d_dark.png" % width)
        w.close()
    return tuple(out)


@S.case("modes", "flat-footed and touch: a number each, its own hover with the parts", (True, True, True))
def _():
    s, w = hero("modes", 1366, 768)
    block = w.blocks["ac_block"]
    flat, touch = block.modes.cells["flat_footed"], block.modes.cells["touch"]
    return (flat.number.objectName() == "value" and flat.number.text() != "",
            flat.toolTip() != touch.toolTip() and flat.toolTip() != "", len(touch.toolTip().splitlines()) > 3)


@S.case("lite", "Lite: round, pain, morale, OT on the combat page, large; the series buttons stand once",
        (("3", "4", "-1", "5"), True, True, 4))
def _():
    s, w = hero("lite", 1366, 768)
    fight(s, w)
    m = lite_mode.of(w)
    m.enter()
    settle()
    block = m.lite.plates["fight"].block
    block.refresh(s)
    settle()
    cells = block.score.cells
    nums = tuple(cells[k].number.text().replace("\u2212", "-") for k in ("round", "pain", "morale", "ot"))
    series = [b for b in m.lite.findChildren(QPushButton) if b.isVisible() and b.isCheckable()
              and b.toolTip() == w.tr("attack.series_tip")]
    once = block.attack_list.side.isHidden()
    large = all(cells[k].number.objectName().startswith("big") for k in cells)
    shot(m.lite, "p84_combat_lite_dark.png")
    m.leave()
    w.close()
    return nums, large, once, len(series)


if __name__ == "__main__":
    sys.exit(S.run())
