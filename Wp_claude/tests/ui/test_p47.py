"""Package 47 P2 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the catalog tab "Mechanics"
(3 entries), Add Ranniag (the first choice is free), the balance shown as the energy with its button, the end of
mission button in the combat block; switching later: refused outside the editor mode, asked first in it ("the rules
will change"). Shot catalog_mechanics_dark.png (dark only).
Run: python Wp_claude/tests/ui/test_p47.py"""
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
    print("test_p47: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p47")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p47_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def page(tag, lang="en"):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    s.new("Hero", Character(bp_current=1, balance_bonus=3, balance_current=4))
    w.character_changed()
    QAPP.processEvents()
    return s, w, open_page(w, "catalogs").page


def mech_tab(p):
    p.types.setCurrentIndex(1 + list(ui_data.catalog_kinds()).index("mechanics"))
    QAPP.processEvents()


def pick(p, eid):
    p.select([r.id for r in p.rows if r is not None].index(eid))
    QAPP.processEvents()


def _ui():
    s, w, p = page("ui")
    mech_tab(p)
    tab = p.types.tabText(p.types.currentIndex())
    ids = sorted(r.id for r in p.rows if r is not None)
    mission_before = w.blocks["combat"].buttons["mission"].isHidden()
    pick(p, "ranniag")
    first = p.act("add").ok
    w.character_changed()
    QAPP.processEvents()
    row = w.blocks["resources"].rows["balance"]
    shown = (row.label.text(), not row.button_widgets["restore_energy"].isHidden(),
             not w.blocks["combat"].buttons["mission"].isHidden())
    pick(p, "classic")
    out = p.act("add")
    refused = (out.ok, out.reason)
    s.editor_mode = True
    w.answer = True
    asked = len(w.messages)
    ok = p.act("add").ok
    mid = s.character.mechanics.mid
    w.close()
    question = w.tr("tabs_page.catalogs.mechanics_ask", name="").split("'")[0]   # package 58: the QUESTION, not
    asked = any(str(m).startswith(question) for m in w.messages[asked:])           # any message (warnings too)
    return tab, ids, mission_before, first, shown, refused, asked, ok, mid


# owner: a NEW catalog tab "Mekhaniki" with Klassik / Godbaund / Ranniag; taking one switches the rule set; Ranniag
# shows the balance max as the energy; switching later: editor mode only, with the warning
S.case("mechanics-tab", "tab Mechanics with 3 entries; Add Ranniag -> Energy + its button + End of mission; Classic "
       "later: refused outside the editor, asked and switched in it",
       ("Mechanics", ["classic", "godbound", "ranniag"], True, True, ("Energy", True, True),
        (False, "editor_mode_needed"), True, True, "classic"))(_ui)


def _shot():
    s, w, p = page("shot", "ru")
    w.set_setting("theme", "dark")
    p.block.resize(1000, 620)
    mech_tab(p)
    pick(p, "ranniag")
    path = os.path.join(SHOTS, "catalog_mechanics_dark.png")
    p.block.grab().save(path)
    w.close()
    return os.path.getsize(path) > 0


S.case("shot", "the Mechanics tab (dark; the owner looks at it)", True)(_shot)

if __name__ == "__main__":
    sys.exit(S.run())
