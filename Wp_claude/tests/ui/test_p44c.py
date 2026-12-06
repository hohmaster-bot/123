"""Package 44 P3 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the status hover shows the
damage dice text, the status form has the dice field, a bad dice text typed in the form is refused.
Run: python Wp_claude/tests/ui/test_p44c.py"""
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
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p44c: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.ui import app as ua  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p44c")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p44c_")
BLEED = Status("Bleeding", sid="bleeding", duration="ticks", full_ticks=3, per_tick_dice="1d4")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    ua.start_character(w)
    s.dispatch("add_status", status=BLEED, active=True)
    QAPP.processEvents()
    return s, w


def _hover():
    s, w = started("hover")
    return "Damage per tick: 1d4" in w.blocks["statuses"].rows["bleeding"]["name"].toolTip()


S.case("hover", "decision 4: the status hover names the dice text (Damage per tick: 1d4)", True)(_hover)


def _form():
    s, w = started("form")
    keys = [f.key for f in forms.fields(s, "statuses", "bleeding")]
    bad = s.dispatch("edit_entry", collection="statuses", oid="bleeding", per_tick_dice="1q4")
    good = s.dispatch("edit_entry", collection="statuses", oid="bleeding", per_tick_dice="2d6+1")
    return "per_tick_dice" in keys, bad.ok, bad.reason, good.ok, s.character.statuses[0].per_tick_dice


S.case("form", "decision 4: the status form has the dice field; a bad text refused (bad_dice), a good one kept",
       (True, False, "bad_dice", True, "2d6+1"))(_form)

if __name__ == "__main__":
    sys.exit(S.run())
