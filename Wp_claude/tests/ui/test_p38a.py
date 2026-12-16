"""Package 38 P2 / P3 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the rerolls (package 68:
a row of the resource column, not a block of their own: name, left / max, the source on hover, Use spends one) and the comfort-per-fight reminder
(its own button text "Take +N comfort", the button adds the comfort). Shots rerolls_* in the three themes.
Run: python Wp_claude/tests/ui/test_p38a.py"""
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
    print("test_p38a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p38a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p38a_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
REF = "feat:goddess_of_humanity:ally_reroll"
_A = next(e for e in cs.load_shipped("race_abilities").entries   # package 39: race abilities are entries
          if e["id"] == "goddess_of_humanity")
SOURCE, RNAME = _A["name"], _A["rerolls"][0]["name"]


def started(tag, ch=None):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", ch or Character(training=2000, comfort_current=1))
    w.character_changed()
    QAPP.processEvents()
    return s, w


def mordon5(tag):
    s, w = started(tag)
    s.dispatch("pack_add", **ui_data.take_params(s, "packs", "mordon"))      # package 40 P3: the race pack
    s.dispatch("catalog_add", **ui_data.take_params(s, "race_abilities", "goddess_of_humanity"))
    w.character_changed()
    QAPP.processEvents()
    return s, w


def _block():
    s, w = mordon5("block")
    b = w.blocks["resources"].rerolls
    row = b.widgets[REF]
    before = row["text"].text(), row["value"].text(), row["use"].isEnabled(), SOURCE in row["text"].toolTip()
    row["use"].click()
    QAPP.processEvents()
    after = b.widgets[REF]
    return before, after["value"].text(), after["use"].isEnabled(), s.character.log[-1].command


S.case("block", "decision 7, package 68: the resource column lists the Mordon reroll 1 / 1, its source (the history "
       "ability) on hover; Use spends it: 0 / 1, the button off, a journal line",
       (("Reroll: " + RNAME, "1 / 1", True, True), "0 / 1", False, "spend_reroll"))(_block)
S.case("block-empty", "package 68 (Q461): a character without rerolls sees no reroll row", True)(
    lambda: started("empty")[1].blocks["resources"].rerolls.isHidden())


def _comfort():
    s, w = started("comfort")
    s.dispatch("start_combat")
    s.dispatch("edit_sheet", morale_scale=-5)
    s.dispatch("end_combat")
    w.character_changed()
    QAPP.processEvents()
    b = w.blocks["reminders"]
    nid = s.character.trigger_notes[-1].nid
    row = b.trigger_rows[nid]
    texts = row["text"].text(), row["action"].text()
    row["action"].click()
    QAPP.processEvents()
    return texts, s.character.comfort_current


# |morale| 5 -> 4 comfort; comfort 1 + 4 = 5
S.case("comfort-button", "decision 5: the combat end shows 'Comfort for the fight: +4' with the button 'Take +4 "
       "comfort'; the button adds it: 1 -> 5", (("Comfort for the fight: +4", "Take +4 comfort"), 5))(_comfort)


def _shots():
    out = []
    for theme in ("dark", "light", "grey_blue"):
        s, w = mordon5("shot_" + theme)
        w.set_setting("theme", theme)
        QAPP.processEvents()
        path = os.path.join(SHOTS, "rerolls_%s.png" % theme)
        w.grab().save(path)
        out.append(os.path.getsize(path) > 0)
    return out


S.case("shots", "the window with the reroll row in the three themes (the owner looks at them)",
       [True, True, True])(_shots)

if __name__ == "__main__":
    sys.exit(S.run())
