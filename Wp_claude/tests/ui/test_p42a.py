"""Package 42 P1 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the list / table widget of the
generic form dialog. The Feats Edit form has the tables Triggers and Rerolls; a reroll row added there shows in the
Rerolls block; a bad trigger event in a row shows the message and saves nothing; an item weapon group row is saved.
Run: python Wp_claude/tests/ui/test_p42a.py"""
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
    print("test_p42a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character, Feat, Item  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.form_table import TableField  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p42a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p42a_")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(feats=(Feat(fid="rage", title="Rage"),),
                            items=(Item(iid="sword", name="Sword", kind="WEAPON"),)))
    w.character_changed()
    w.actions["editor"].trigger()
    w.show()
    QAPP.processEvents()
    return s, w


def _reroll():
    s, w = started("reroll")
    d = open_form(w, "feats", "rage")
    t = d.widgets["rerolls"]
    r = t.add_row()
    t.set_cell(r, "name", "Luck")
    t.set_cell(r, "charges_max", "2")
    t.set_cell(r, "charges_current", "2")
    ok = d.save()
    QAPP.processEvents()
    b = w.blocks["resources"].rerolls              # package 68: a row of the resource column
    texts = [x["text"].text() + " " + x["value"].text() for x in b.widgets.values()]
    w.close()
    return isinstance(d.widgets["triggers"], TableField), ok, len(texts), "Luck" in texts[0], "2 / 2" in texts[0]


S.case("reroll", "the Feats form: Triggers and Rerolls are tables; a reroll row Luck 2 / 2 -> one reroll row of the "
       "resource column (package 68)", (True, True, 1, True, True))(_reroll)


def _bad():
    s, w = started("bad")
    d = open_form(w, "feats", "rage")
    t = d.widgets["triggers"]
    r = t.add_row()
    t.set_cell(r, "event", "nonsense")
    ok = d.save()
    msg = d.message.text()
    out = ok, "Event" in msg and "nonsense" in msg, s.character.feats[0].triggers
    w.close()
    return out


S.case("bad-event", "a trigger row with the event 'nonsense' -> not saved, the message names the column and the value",
       (False, True, ()))(_bad)


def _group():
    s, w = started("group")
    d = open_form(w, "items", "sword")
    t = d.widgets["groups"]
    r = t.add_row()
    t.set_cell(r, "group", "contact")
    ok = d.save()
    groups = s.character.items[0].groups
    d2 = open_form(w, "items", "sword")
    t2 = d2.widgets["groups"]
    t2.remove_row(0)
    d2.save()
    out = ok, groups, t2.table.rowCount(), s.character.items[0].groups
    w.close()
    return out


S.case("group", "an item weapon group row contact saved; removed in the next form -> no group",
       (True, ("contact",), 0, ()))(_group)

if __name__ == "__main__":
    sys.exit(S.run())
