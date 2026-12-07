"""Package 49 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0):
- owner D-C3 "Esli eto aktivka, to ee nuzhno vynesti na panel' i imet' vozmozhnost' navesti myshkoj i uvidet' KS,
  uron tekushchij i tak dalee": the reminders panel has a button per class ability active; its hover shows the live
  numbers (Kontrol' polya: the cantrips left 5 / 5); pressed -> overload 4, cantrips 4.
- owner 2026-11-26 (RULES/summons.md): an active creature with rounds shows "Prizyv X (N raundov)" in the statuses
  block (the audit of package 49).
Run: python Wp_claude/tests/ui/test_p49.py"""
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
    print("test_p49: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.catalog import packs  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p49")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p49_")
KEY = ("volsh_prof_field_control", "field_control")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=2000))
    w.character_changed()
    QAPP.processEvents()
    return s, w


def _active():
    s, w = started("active")
    s.dispatch("pack_add", **packs.shipped_params("volshebnik_1"))
    s.dispatch("buy_professionalism")
    QAPP.processEvents()
    b = w.blocks["reminders"].active_buttons[KEY]
    tip, on = b.toolTip(), b.isEnabled()
    b.click()
    QAPP.processEvents()
    spell = next(f for f in s.character.feats if f.fid == "volsh_spellcasting")
    return "Charges: 5 / 5" in tip, on, s.character.overload, spell.usage.charges_current


# the hover names the cantrips left 5 / 5; the button is on; pressed: overload 4, cantrips 4
S.case("active-button", "D-C3: Kontrol' polya button, hover 'Charges: 5 / 5', pressed -> overload 4, cantrips 4",
       (True, True, 4, 4))(_active)


def _summon():
    s, w = started("summon")
    wolf = next(e for e in cs.load_shipped("summon_templates").entries if e["id"] == "sample_wolf")
    s.dispatch("summon_from_template", entry=wolf)
    QAPP.processEvents()
    rows = w.blocks["statuses"].summon_rows
    return [lab.text() for lab in rows.values()]


# the sample wolf has 5 rounds: "Summon <name> (5 rounds)"
S.case("summon-row", "owner: an active creature with rounds shows 'Summon X (N rounds)'", True)(
    lambda: any(t.endswith("(5 rounds)") for t in _summon()))

if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
