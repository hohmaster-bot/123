"""Package 44 P4 (owner decision 5) in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): Add / Buy
of a skill family entry of the catalog (Piloting (x), param) asks the sub-skill name; refused without a name; two
sub-skills of one family allowed; a plain skill asks nothing.
Run: python Wp_claude/tests/ui/test_p44d.py"""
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
    print("test_p44d: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p44d")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p44d_")


def page(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=2000))
    w.character_changed()
    QAPP.processEvents()
    p = open_page(w, "catalogs").page
    p.kind.setCurrentIndex(p.kind.findData("skills"))
    QAPP.processEvents()
    return w, p


def pick(p, eid):
    p.select([getattr(r, "id", None) for r in p.rows].index(eid))
    QAPP.processEvents()


def skills(p):
    return sorted(s.name for s in p.session.character.skills if s.template == "piloting")


def _family():
    w, p = page("family")
    pick(p, "piloting")
    enabled = p.buttons["add"].isEnabled()
    asked = len(w.messages)
    w.answer_text = ""
    none = p.act("add")
    w.answer_text = "air"
    one = p.act("add")
    w.answer_text = " water "
    two = p.act("add")
    w.answer_text = "air"
    again = p.act("add")
    return (enabled, len(w.messages) > asked, (none.ok, none.reason), one.ok, two.ok, (again.ok, again.reason),
            skills(p))


# Add enabled (the dry run uses a probe name); the dialog asked; no name -> skill_needs_sub; air, water -> two
# sub-skills; air again -> skill_already_sheet
S.case("family-add", "decision 5: Add of a family asks the name; refused without a name; two sub-skills allowed; the "
       "same name twice refused",
       (True, True, (False, "skill_needs_sub"), True, True, (False, "skill_already_sheet"),
        ["piloting:air", "piloting:water"]))(_family)


def _buy():
    w, p = page("buy")
    pick(p, "piloting")
    w.answer_text = "space"
    before = len(w.messages)
    r = p.act("buy")
    return len(w.messages) > before, r.ok, r.reason


# Buy asks the name too; a skill has no training price in the catalog, so Buy is then refused as for every skill
S.case("family-buy", "decision 5: Buy of a family asks the name too (skills have no catalog price: refused, no_price)",
       (True, False, "no_price"))(_buy)


def _plain():
    w, p = page("plain")
    return ui_data.needs_sub(p.session, "skills", "piloting"), ui_data.needs_sub(p.session, "skills", "perception"), \
        ui_data.needs_sub(p.session, "feats", "piloting")


S.case("plain", "decision 5: only a skill family asks (piloting yes; perception, a feat no)", (True, False, False))(
    _plain)

if __name__ == "__main__":
    sys.exit(S.run())
