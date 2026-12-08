"""Package 36 P3 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the Race tab (replaces the
placeholder; Class stays one). Package 40 P3 (decision 4): the race is a free name (the name field, set_race_name) and
the race abilities are listed under their race (user catalog files with one test race pack). Shots race_*.
Run: python Wp_claude/tests/ui/test_race36.py"""
import io
import json
import os
import shutil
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
    print("test_race36: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.theme import themes  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_race36")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_race36_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
T = "zz_testling"
ABILITIES = [{"id": "zz_stats", "race": T, "name": "Testling: stats", "effects": [{"target": "stat:str", "value": 2}]},
             {"id": "zz_speed", "race": T, "name": "Testling: speed", "speed": 25},
             {"id": "zz_languages", "race": T, "name": "Testling: languages", "languages": ["Old tongue"]},
             {"id": "zz_type", "race": T, "name": "Testling: type", "type_tags": ["humanoid"]},
             {"id": "keen", "race": T, "name": "Keen", "text": "+1 to saves.",
              "effects": [{"target": "save", "value": 1}], "quirks": [{"id": "oath", "name": "Oath"}]},
             {"id": "wings", "race": T, "name": "Wings", "price": 600, "text": "Fly 20 ft (average).",
              "effects": [{"target": "move:fly", "value": 20, "note": "average"}]}]
PACKS = [{"id": T, "name": "Testling", "pack_kind": "race",
          "entries": ["race_abilities:" + a["id"] for a in ABILITIES if not a.get("price")]}]


def _file(user, kind, entries):
    with io.open(os.path.join(user, "catalogs", kind + ".json"), "w", encoding="utf-8") as f:
        json.dump({"kind": kind, "format": 1, "title": "test", "counter": 0, "retired": [], "meta": {},
                   "entries": entries}, f)


def started(tag):
    user = os.path.join(TMP, tag, "settings")
    os.makedirs(os.path.join(user, "catalogs"), exist_ok=True)
    _file(user, "race_abilities", ABILITIES)
    _file(user, "packs", PACKS)
    s = Session(os.path.join(TMP, tag, "characters"), user)
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=1000))
    w.character_changed()
    w.blocks["tabs"].select("race")
    QAPP.processEvents()
    return s, w, w.blocks["combat"].pages["race"]


def take(s, w):
    from wp.app import ui_data
    s.dispatch("pack_add", **ui_data.take_params(s, "packs", T))
    s.dispatch("catalog_buy", **ui_data.take_params(s, "race_abilities", "wings"))
    w.character_changed()
    QAPP.processEvents()


def _flow():
    s, w, p = started("flow")
    empty = p.summary.text(), p.table.rowCount(), p.empty.text()
    take(s, w)
    rows = [p.table.item(r, 0).text() for r in range(p.table.rowCount())]
    taken = p.summary.text(), rows, p.table.item(rows.index("    Keen"), 0).toolTip(), p.name.text()
    p.name.setText("Hill folk")
    p.act("set_name")
    named = s.character.race_name, len(s.character.feats), p.summary.text().split(";")[0]
    s.undo()
    return empty, taken, named, s.character.race_name, s.character.training


S.case("r-flow", "decision 4 (package 40): no race abilities -> the empty state; the Testling pack + Wings (1000 - 600 "
       "= 400): the summary (speed 25, Old tongue native), the abilities under their race with the text on hover, the "
       "name field = the pack name; Set the name 'Hill folk' keeps the 6 abilities; undo -> Testling",
       (("unnamed race; ; speed 20 ft; languages: ", 0,
         "No race abilities yet: take them in the catalog (one by one or as a ready pack)"),
        ("Testling; humanoid; speed 25 ft; languages: Old tongue *",
         ["Testling", "    Testling: stats", "    Testling: speed", "    Testling: languages", "    Testling: type",
          "    Keen", "    Wings"], "+1 to saves.", "Testling"),
        ("Hill folk", 6, "Hill folk"), "Testling", 400))(_flow)


def _class_placeholder():
    s, w, p = started("class")
    w.blocks["tabs"].select("class")
    c = w.blocks["combat"]
    return c.stack.currentWidget() is c.placeholder, c.placeholder.text()


S.case("r-class", "pkg 36: the Class tab stayed a placeholder; package 52: it has content (no placeholder)", (False, ""))(
    _class_placeholder)


def _shots():
    s, w, p = started("shots")
    take(s, w)
    w.resize(1280, 800)
    w.show()
    out = []
    for tid in themes.shipped_ids():
        w.choose_theme(tid)
        w.blocks["tabs"].select("race")
        QAPP.processEvents()
        path = os.path.join(SHOTS, "race_%s.png" % tid)
        out.append(bool(w.blocks["combat"].grab().save(path, "PNG")))
    w.close()
    return out


S.case("r-shots", "pkg 36 P3: screenshots race_* in the three shipped themes", [True] * 3)(_shots)

if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
