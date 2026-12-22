"""Package 41 P2 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decision 1. In the
editor mode the Feats, Inventory, Race, Narrative, Injuries and Drives tabs have "Edit" (the generic form of the
selected record) and the statuses block has Edit per status; the Drives tab has "New drive"; none of them outside.
Run: python Wp_claude/tests/ui/test_p41b.py"""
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
    print("test_p41b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character, Feat  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p41b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p41b_")
TABS = ("feats", "inventory", "race", "narrative", "injuries", "drives")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(feats=(Feat(fid="rage", title="Rage"),)))
    w.character_changed()
    w.show()
    QAPP.processEvents()
    return s, w


def visible(w):
    out = []
    for t in TABS:
        w.blocks["tabs"].select(t)
        QAPP.processEvents()
        page = w.blocks["tabs"].pages[t]
        if t == "narrative":           # package 77: there the button works for the quirks only (the others have "card")
            page.kind.setCurrentIndex(page.kind.findData("quirk"))
        out.append(page.buttons["edit_record"].isVisible())
    out.append(w.blocks["tabs"].pages["drives"].buttons["add_drive"].isVisible())
    return out


def _visibility():
    s, w = started("vis")
    hidden = visible(w)
    w.actions["editor"].trigger()
    QAPP.processEvents()
    shown = visible(w)
    w.close()
    return hidden, shown


S.case("editor-only", "decision 2: Edit (6 tabs) and New drive only in the editor mode", ([False] * 7, [True] * 7))(
    _visibility)


def _edit_feat():
    s, w = started("feat")
    w.actions["editor"].trigger()
    w.blocks["tabs"].select("feats")
    p = w.blocks["tabs"].pages["feats"]
    QAPP.processEvents()
    p.select(0)
    d = p.press("edit_record")
    d.set_text("title", "Fury")
    ok = d.save()
    QAPP.processEvents()
    w.blocks["tabs"].select("drives")
    q = w.blocks["tabs"].pages["drives"]
    QAPP.processEvents()
    nd = q.press("add_drive")
    nd.set_text("level", "2")
    nd.save()
    QAPP.processEvents()
    return ok, p.table.item(0, 0).text(), [(x.name, x.level) for x in s.character.drives]


S.case("edit", "decision 1: Edit the feat -> Fury in its tab; New drive opens its form: level 2",
       (True, "Fury", [("New drive", 2)]))(_edit_feat)

if __name__ == "__main__":
    sys.exit(S.run())
