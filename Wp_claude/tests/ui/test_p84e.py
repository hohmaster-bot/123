"""Package 84 part 0.8 through the window: the menu of a status for N attacks (no stack row, "number of attacks" by
hand, the mark beside the name), and the rows 'which attacks' / 'only in this round' of a technique's form.
Run: python Wp_claude/tests/ui/test_p84e.py"""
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
    print("test_p84e (ui): SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.group_boxes import ManeuverForm  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p84e_ui")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p84e_")


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", Character(hp_rolls=(8,)))
    s.save()
    w.files.open_name("Hero")
    w.resize(1440, 900)
    w.show()
    settle()
    return s, w


def box(w):
    return next(b for b in w.blocks["statuses"].boxes if b.it.what == "status")


@S.case("menu", "no stack row; the mark x3; by hand 7 -> x7; 0 takes it off", (0, True, "\u00d73", "\u00d77", False))
def _():
    s, w = hero("menu")
    entry = {"id": "own", "name": "Dragon", "duration": "infinite", "attacks": 3, "effects": []}
    s.dispatch("add_status", status=convert.status_from_entry(entry), active=True)
    settle()
    m = box(w).menu()
    rows, has = len(getattr(m, "stacks", [])), "attacks" in m.acts
    first = box(w).words.split()[-1]
    w.answer_int = 7
    m.acts["attacks"].trigger()
    settle()
    second = box(w).words.split()[-1]
    w.answer_int = 0
    box(w).menu().acts["attacks"].trigger()
    settle()
    return rows, has, first, second, s.character.statuses[0].active


@S.case("form", "the rows show for a status of one's own with a number of attacks; any + this round go to the record",
        ((False, False), (True, True), ("any", True, 3), (True, False)))
def _():
    s, w = hero("form")
    d = ManeuverForm(w, {"name": "Dragon"}, lambda row: None)
    d.show()
    d.fields.more.button.setChecked(True)
    f = d.fields
    form = f.more.form

    def rows():
        return form.isRowVisible(f.status_scope), form.isRowVisible(f.status_round)
    plain = rows()
    f.status.setCurrentIndex(f.status.findData("own_status"))
    f.status_name.setText("Dragon")
    f.status_attacks.setValue(3)
    shown = rows()
    f.status_scope.setCurrentIndex(f.status_scope.findData("any"))
    f.status_round.setChecked(True)
    got = f._status()
    f.status_attacks.setValue(0)
    return plain, shown, (got.get("attack_scope"), got.get("this_round"), got.get("attacks")), \
        (rows()[1], rows()[0])


if __name__ == "__main__":
    sys.exit(S.run())
