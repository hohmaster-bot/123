"""Package 58 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0). Klementin (make_clementine).
- P1 pressure (GP20): the combat tab shows the pressure row only in combat; +1 / +1 / +1 -> scale +3, bonus +1
  (trunc 3 / 2); -1 -> +2; "Zadat'" 7 -> 7, "My pobezhdaem!"; 12 -> 10 with the warning (the scale is -10..10);
  the hover names the bonus and the rolls; out of combat the command refuses (morale_out_of_combat); the end of combat
  sets 0. Screenshot combat_pressure_dark.png.
- P2 injuries (GP21): "Travma vylechena" removes the selected injury by remove_injury (no OT returned or spent); its
  hover names the healing rating; a permanent one warns; "Vzyat' travmu" at OT 0 says "Ne khvataet OT".
  Screenshot injuries_tab_dark.png.
Run: python Wp_claude/tests/ui/test_p58.py"""
import os
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p58: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p58")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p58_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
WINNING = "\u041c\u044b \u043f\u043e\u0431\u0435\u0436\u0434\u0430\u0435\u043c!"
NO_OT = "\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442 \u041e\u0422"
HEALED = "\u0422\u0440\u0430\u0432\u043c\u0430 \u0432\u044b\u043b\u0435\u0447\u0435\u043d\u0430"


def klementin(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.show()
    QAPP.processEvents()
    return s, w


def combat(w):
    b = w.blocks["combat"]
    w.blocks["tabs"].select("combat") if "tabs" in w.blocks else b.show_tab("combat")
    QAPP.processEvents()
    return b


def shot(widget, name, size=(560, 520)):
    widget.resize(*size)
    QAPP.processEvents()
    os.makedirs(SHOTS, exist_ok=True)
    return bool(widget.grab().save(os.path.join(SHOTS, name), "PNG"))


# ------------------------------------------------------------------ P1 pressure
def _pressure():
    s, w = klementin("pressure")
    b = combat(w)
    hidden = b.pressure.isVisible()
    out_reason = s.dispatch("set_morale", delta=1).reason
    b.press("combat")
    QAPP.processEvents()
    shown = b.pressure.isVisible()
    for _ in range(3):
        b.pressure.buttons["plus"].click()
    three = (s.character.morale_scale, b.pressure.data["bonus"], b.pressure.label.text())
    b.pressure.buttons["minus"].click()
    two = (s.character.morale_scale, b.pressure.data["bonus"])
    w.answer_int = 7
    b.pressure.buttons["set"].click()
    QAPP.processEvents()
    seven = (s.character.morale_scale, b.pressure.data["bonus"], b.pressure.mood.text())
    tip = b.pressure.label.toolTip()
    pic = shot(b, "combat_pressure_dark.png")
    w.answer_int = 12
    b.pressure.buttons["set"].click()
    ten = (s.character.morale_scale, "\u043e\u0433\u0440\u0430\u043d\u0438\u0447\u0435\u043d\u0430" in b.message.text())
    b.press("combat")
    QAPP.processEvents()
    end = (s.character.morale_scale, b.pressure.isVisible())
    return (hidden, out_reason, shown, three[:2], "+3" in three[2], two, seven, "+3" in tip and
            "\u0438\u043d\u0438\u0446\u0438\u0430\u0442\u0438\u0432\u0430" in tip, ten, end, pic)


S.case("pressure", "GP20: the pressure row only in combat; +1 x3 = 3 (bonus +1); -1 = 2 (+1); set 7 (bonus +3, "
       "'My pobezhdaem!'); 12 -> 10 with the warning; refused out of combat; end of combat = 0, hidden",
       (False, "morale_out_of_combat", True, (3, 1), True, (2, 1), (7, 3, WINNING), True, (10, True), (0, False),
        True))(_pressure)


# ------------------------------------------------------------------ P2 injuries
def klementin_hurt(tag, trauma):
    """Klementin with OT `trauma` and a permanent injury "Shram" (the file written before it is opened)."""
    from wp.core.injuries import Injury
    from wp.storage import character_io as cio
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    ch = cio.load(mk.PATH)
    ch = replace(ch, trauma=trauma, injuries=ch.injuries + (Injury(SCAR, "heavy", 1, permanent=True),))
    cio.save(ch, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.show()
    QAPP.processEvents()
    return s, w


SCAR = "\u0428\u0440\u0430\u043c"


def _injuries():
    s, w = klementin_hurt("injuries", 7)
    b = combat(w)
    page = b.tab_page("injuries")
    b.show_tab("injuries")
    QAPP.processEvents()
    page.severity.setCurrentIndex(0)                       # light: -2 OT
    page.buttons["take"].click()
    ot = s.character.trauma
    names = [r[1] for r in page.rows]
    light = next(i for i, r in enumerate(page.rows) if not r[4])
    page.select(light)
    QAPP.processEvents()
    heal_text, tip = page.buttons["heal"].text(), page.buttons["heal"].toolTip()
    rl = page.rows[light][3]
    pic = shot(b, "injuries_tab_dark.png")
    page.buttons["heal"].click()
    after = (len(s.character.injuries), s.character.trauma)
    scar = next(i for i, r in enumerate(page.rows) if r[4])
    page.select(scar)
    QAPP.processEvents()
    page.buttons["heal"].click()
    warned = "\u0441\u044e\u0436\u0435\u0442\u0443" in b.message.text()
    left = len(s.character.injuries)
    page.severity.setCurrentIndex(1)                       # medium: needs 5 OT, 5 left -> taken; then 0 left
    page.buttons["take"].click()
    page.buttons["take"].click()
    refused = NO_OT in b.message.text()
    return (ot, len(names), heal_text, ("(%d)" % rl) in tip, after, warned, left, s.character.trauma, refused, pic)


S.case("injuries", "GP21: OT 7, a light injury taken (-2 = 5); 'Travma vylechena' with the RL in the hover removes it, "
       "OT stays 5; a permanent one is removed with the warning; medium (-5 = 0), again: 'Ne khvataet OT'",
       (5, 2, HEALED, True, (1, 5), True, 0, 0, True, True))(_injuries)


if __name__ == "__main__":
    sys.exit(S.run())
