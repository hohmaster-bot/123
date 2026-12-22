"""Package 40 P4 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decision 5. The
Feats, Inventory, Race, Training, Narrative (quirks) lists and the statuses block have a "Remove" button only in the
editor mode; it runs remove_taken on the selected record (everything it brought goes with it). Hero: training 2000,
Wall of Bones taken from the catalog (with Toughness), the ring of guard, the Dynamo ability (the static pool).
Run: python Wp_claude/tests/ui/test_p40c.py"""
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
    print("test_p40c: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p40c")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p40c_")
TABS = ("feats", "inventory", "race", "training", "narrative")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=2000))
    s.dispatch("catalog_add", **ui_data.take_params(s, "race_abilities", "wall_of_bones"))
    s.dispatch("catalog_add", **ui_data.take_params(s, "items", "ring_of_guard"))
    s.dispatch("catalog_add", **ui_data.take_params(s, "statuses", s.catalog("statuses").shipped.entries[0]["id"]))
    w.character_changed()
    QAPP.processEvents()
    return s, w


def visible(w):
    out = []
    for t in TABS:
        w.blocks["tabs"].select(t)
        if t == "narrative":                   # package 77: only a quirk is removed this way, so only there is the button
            page = w.blocks["tabs"].pages[t]
            page.kind.setCurrentIndex(page.kind.findData("quirk"))
        QAPP.processEvents()
        out.append(w.blocks["tabs"].pages[t].buttons["remove_taken"].isVisible())
    out.append("remove" in next(iter(w.blocks["statuses"].rows.values()))["box"].menu().acts)
    return out


def _visibility():
    s, w = started("vis")
    w.show()
    hidden = visible(w)
    w.actions["editor"].trigger()
    QAPP.processEvents()
    shown = visible(w)
    w.close()
    return hidden, shown


S.case("editor-only", "decision 5: no Remove outside the editor mode (5 lists + statuses); all six in the editor mode",
       ([False] * 6, [True] * 6))(_visibility)


def _remove():
    s, w = started("remove")
    w.actions["editor"].trigger()
    w.blocks["tabs"].select("feats")
    QAPP.processEvents()
    p = w.blocks["tabs"].pages["feats"]
    p.select([r[0] for r in p.rows].index("wall_of_bones"))
    r = p.press("remove_taken")
    feats = [f.fid for f in s.character.feats]
    w.blocks["tabs"].select("inventory")
    q = w.blocks["tabs"].pages["inventory"]
    QAPP.processEvents()
    q.select(0)
    q.press("remove_taken")
    sid = next(iter(w.blocks["statuses"].rows))
    w.blocks["statuses"].remove(sid)
    return r.ok, feats, s.character.items, s.character.statuses, s.character.training


S.case("remove", "decision 5: Remove Wall of Bones in the Feats tab -> Toughness gone too; the ring and the status "
       "removed; training 2000", (True, [], (), (), 2000))(_remove)

if __name__ == "__main__":
    sys.exit(S.run())
